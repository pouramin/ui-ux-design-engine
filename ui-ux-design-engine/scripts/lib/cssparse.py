"""A small, tolerant CSS declaration extractor (standard library only).

It is not a full CSS parser. It extracts (selector, property, value, line, at-rule context)
tuples from stylesheets, <style> blocks, inline style attributes and JSX style objects,
which is enough for design-consistency heuristics. Nested rules (SCSS / CSS nesting) are
handled by tracking a selector stack.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Decl:
    file: str
    line: int
    selector: str
    prop: str
    value: str
    at_rules: tuple = ()
    source: str = "css"  # css | style-attr | jsx-style

    @property
    def is_custom_property_definition(self) -> bool:
        return self.prop.startswith("--")


_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)


def _blank(m: re.Match) -> str:
    # keep newlines so line numbers stay correct
    return re.sub(r"[^\n]", " ", m.group(0))


def strip_comments(text: str, scss: bool = False) -> str:
    text = _COMMENT_RE.sub(_blank, text)
    if scss:
        text = re.sub(r"(?<![:\"'])//[^\n]*", lambda m: " " * len(m.group(0)), text)
    return text


def parse_css(text: str, file: str = "<css>", line_offset: int = 0, scss: bool = False) -> list[Decl]:
    """Extract declarations from CSS text."""
    text = strip_comments(text, scss)
    decls: list[Decl] = []
    stack: list[str] = []  # selector / at-rule headers
    buf = []
    buf_start = 0
    line = 1 + line_offset
    i = 0
    n = len(text)
    in_str = None
    paren = 0
    while i < n:
        ch = text[i]
        if in_str:
            buf.append(ch)
            if ch == in_str and text[i - 1] != "\\":
                in_str = None
        elif ch in "\"'":
            in_str = ch
            buf.append(ch)
        elif ch == "(":
            paren += 1
            buf.append(ch)
        elif ch == ")":
            paren = max(0, paren - 1)
            buf.append(ch)
        elif ch == "{" and paren == 0:
            header = "".join(buf).strip()
            # a header may be preceded by declarations in nested syntax: "color:red; .x {"
            if ";" in header:
                pre, header = header.rsplit(";", 1)
                _emit_decls(pre, stack, decls, file, buf_start)
                header = header.strip()
            stack.append(header)
            buf = []
            buf_start = line
        elif ch == "}" and paren == 0:
            _emit_decls("".join(buf), stack, decls, file, buf_start)
            if stack:
                stack.pop()
            buf = []
            buf_start = line
        elif ch == ";" and paren == 0 and stack:
            _emit_decls("".join(buf), stack, decls, file, buf_start)
            buf = []
            buf_start = line
        else:
            if not buf and not ch.isspace():
                buf_start = line
            buf.append(ch)
        if ch == "\n":
            line += 1
        i += 1
    return decls


_DECL_RE = re.compile(r"^\s*(--[\w-]+|-?[a-zA-Z][\w-]*)\s*:\s*(.+?)\s*$", re.S)


def _emit_decls(chunk: str, stack, decls, file, line):
    chunk = chunk.strip()
    if not chunk or not stack:
        return
    # count leading newlines in chunk for accurate line
    for part in chunk.split(";"):
        m = _DECL_RE.match(part)
        if not m:
            continue
        prop, value = m.group(1).lower() if not m.group(1).startswith("--") else m.group(1), m.group(2)
        value = re.sub(r"\s*!important\s*$", " !important", value.strip())
        selectors = [s for s in stack if not s.startswith("@")]
        at_rules = tuple(s for s in stack if s.startswith("@"))
        if any(s.startswith("@font-face") for s in at_rules):
            selector = "@font-face"
        else:
            selector = " ".join(selectors) if selectors else ""
        decls.append(Decl(file, line, selector, prop, value, at_rules))


def parse_inline_style(style: str, file: str, line: int, selector: str = "[style]") -> list[Decl]:
    out = []
    for part in style.split(";"):
        m = _DECL_RE.match(part)
        if m:
            out.append(Decl(file, line, selector, m.group(1).lower(), m.group(2).strip(), (), "style-attr"))
    return out


_JSX_STYLE_RE = re.compile(r"style=\{\{(.*?)\}\}", re.S)
_JSX_PAIR_RE = re.compile(r"([a-zA-Z]+)\s*:\s*(['\"`][^'\"`]*['\"`]|-?\d+(?:\.\d+)?)")
_UNITLESS = {"opacity", "z-index", "font-weight", "line-height", "flex", "flex-grow", "flex-shrink", "order", "zoom"}


def camel_to_kebab(name: str) -> str:
    return re.sub(r"(?<!^)([A-Z])", r"-\1", name).lower()


def parse_jsx_styles(text: str, file: str) -> list[Decl]:
    out = []
    for m in _JSX_STYLE_RE.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        for pm in _JSX_PAIR_RE.finditer(m.group(1)):
            prop = camel_to_kebab(pm.group(1))
            raw = pm.group(2)
            if raw[0] in "'\"`":
                value = raw[1:-1]
            else:
                value = raw if prop in _UNITLESS or raw == "0" else raw + "px"
            out.append(Decl(file, line, "[jsx style]", prop, value, (), "jsx-style"))
    return out


_STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
_STYLE_ATTR_RE = re.compile(r"\sstyle\s*=\s*(\"([^\"]*)\"|'([^']*)')", re.I)


def extract_from_markup(text: str, file: str) -> list[Decl]:
    """Declarations from <style> blocks, style="" attributes and JSX style objects."""
    decls = []
    for m in _STYLE_BLOCK_RE.finditer(text):
        offset = text.count("\n", 0, m.start(1))
        decls.extend(parse_css(m.group(1), file, offset))
    for m in _STYLE_ATTR_RE.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        decls.extend(parse_inline_style(m.group(2) or m.group(3) or "", file, line))
    decls.extend(parse_jsx_styles(text, file))
    return decls


_LENGTH_RE = re.compile(r"(-?\d*\.?\d+)(px|rem|em)\b")


def lengths_px(value: str, root_px: float = 16.0) -> list[float]:
    """All px/rem/em lengths in a value, converted to px (em treated as rem)."""
    out = []
    for num, unit in _LENGTH_RE.findall(value):
        v = float(num)
        out.append(v if unit == "px" else v * root_px)
    return out


_COLOR_TOKEN_RE = re.compile(
    r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab)\([^()]*\)", re.I)


def color_literals(value: str) -> list[str]:
    return [m.group(0) for m in _COLOR_TOKEN_RE.finditer(value)]
