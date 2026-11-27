#!/usr/bin/env python3
"""Validate design-token files against the DTCG Format Module 2025.10 and design-system rules.

Checks
  structure   groups vs tokens, objects with both $value and child tokens, reserved names
  names       no '{', '}', '.' or leading '$' (except $root); kebab-case advice; case collisions
  types       $type resolution order: explicit -> alias target -> nearest group $type
  values      per-type value shape (color, dimension, fontFamily, fontWeight, duration,
              cubicBezier, number, strokeStyle, border, transition, shadow, gradient, typography)
  aliases     curly-brace references and $ref JSON Pointers resolve; no cycles; type agreement;
              references to deprecated tokens
  layering    (optional) tokens under given prefixes must be aliases, not raw values
  contrast    (optional) colour pairs meet WCAG ratios: explicit --pairs file, $extensions
              "com.ui-ux-design-engine".contrast entries, or --auto-contrast for the
              color.text.* / color.bg.* naming convention used by generate_tokens.py

Multiple files are merged in order (later files override earlier ones; overrides are reported),
so pass primitives + semantic + one theme together:

  python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json \\
      tokens/tokens.theme.light.json --auto-contrast
  python3 scripts/validate_tokens.py tokens.json --require-aliases color.bg --require-aliases color.text
  python3 scripts/validate_tokens.py tokens.json --pairs pairs.json --json

pairs.json: [{"fg": "color.text.primary", "bg": "color.bg.canvas", "min": 4.5}, ...]

Legacy (pre-2025.10 draft) string values such as "#ff0000", "16px" or "200ms" are accepted
with a warning, because many existing projects still use them.

Exit codes: 0 valid (warnings allowed unless --strict), 1 errors found, 2 usage/input error.
"""
from __future__ import annotations

import argparse
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.colorlib import ColorParseError, contrast_ratio, parse_color  # noqa: E402
from lib.common import EXIT_FINDINGS, EXIT_OK, die, emit, load_json  # noqa: E402

EXT = "com.ui-ux-design-engine"
TYPES = {"color", "dimension", "fontFamily", "fontWeight", "duration", "cubicBezier", "number",
         "strokeStyle", "border", "transition", "shadow", "gradient", "typography"}
FONT_WEIGHT_ALIASES = {"thin", "hairline", "extra-light", "ultra-light", "light", "normal", "regular",
                       "book", "medium", "semi-bold", "demi-bold", "bold", "extra-bold", "ultra-bold",
                       "black", "heavy", "extra-black", "ultra-black"}
STROKE_STYLES = {"solid", "dashed", "dotted", "double", "groove", "ridge", "outset", "inset"}
COLOR_SPACES = {"srgb", "srgb-linear", "hsl", "hwb", "lab", "lch", "oklab", "oklch", "display-p3",
                "a98-rgb", "prophoto-rgb", "rec2020", "xyz-d65", "xyz-d50"}
REF_RE = re.compile(r"^\{([^{}]+)\}$")
KEBAB_RE = re.compile(r"^(\$root|[a-z0-9]+(?:[-_][a-z0-9]+)*)$")


class Validator:
    def __init__(self):
        self.findings = []
        self.tokens = {}       # path -> {"node":..., "file":..., "group_type":...}
        self.sources = {}      # path -> file

    def add(self, sev, code, path, msg, file=None):
        self.findings.append({"severity": sev, "code": code, "path": path, "message": msg,
                              "file": file or self.sources.get(path)})

    # ------------------------------------------------------------ loading
    def merge(self, files):
        merged = {}
        for f in files:
            data = load_json(f)
            if not isinstance(data, dict):
                die(f"{f}: top level must be a JSON object")
            self._merge_into(merged, data, f, ())
        return merged

    def _merge_into(self, dst, src, file, path):
        for k, v in src.items():
            p = path + (k,)
            if isinstance(v, dict) and ("$value" in v or "$ref" in v):
                key = ".".join(p)
                if k in dst and isinstance(dst[k], dict) and ("$value" in dst[k] or "$ref" in dst[k]):
                    self.add("warning", "override", key, f"token redefined by {file} (was {self.sources.get(key)})", file)
                dst[k] = copy.deepcopy(v)
                self.sources[key] = file
            elif isinstance(v, dict) and not k.startswith("$"):
                if k not in dst or not isinstance(dst[k], dict):
                    dst[k] = {}
                self._merge_into(dst[k], v, file, p)
                self.sources.setdefault(".".join(p), file)
            else:
                dst[k] = copy.deepcopy(v)

    # ------------------------------------------------------------ walking
    def walk(self, node, path=(), group_type=None, deprecated=False, root=None):
        root = root if root is not None else node
        if "$type" in node and not ("$value" in node or "$ref" in node):
            if node["$type"] not in TYPES:
                self.add("error", "unknown-type", ".".join(path) or "<root>", f"unknown group $type {node['$type']!r}")
            group_type = node["$type"]
        if "$deprecated" in node and not ("$value" in node or "$ref" in node):
            deprecated = node["$deprecated"] not in (False, None)
        names = {}
        for k, v in node.items():
            if k.startswith("$") and k != "$root":
                if k not in ("$type", "$description", "$extensions", "$deprecated", "$schema", "$extends", "$value", "$ref"):
                    self.add("warning", "unknown-property", ".".join(path + (k,)), f"unknown reserved property {k!r}")
                continue
            p = path + (k,)
            key = ".".join(p)
            self._check_name(k, key)
            low = k.lower()
            if low in names and names[low] != k:
                self.add("warning", "case-collision", key, f"differs from sibling {names[low]!r} only by case")
            names[low] = k
            if not isinstance(v, dict):
                self.add("error", "invalid-node", key, "group members must be objects (token or group)")
                continue
            is_token = "$value" in v or "$ref" in v
            if is_token:
                children = [c for c, cv in v.items() if not c.startswith("$") and isinstance(cv, dict)]
                if children:
                    self.add("error", "token-with-children", key,
                             f"an object with $value must not contain child tokens/groups ({', '.join(children)})")
                dep = v.get("$deprecated", deprecated)
                self.tokens[key] = {"node": v, "group_type": group_type, "deprecated": dep not in (False, None)}
            else:
                self.walk(v, p, group_type, deprecated, root)

    def _check_name(self, name, key):
        if name == "$root":
            return
        if name.startswith("$"):
            self.add("error", "invalid-name", key, "names must not begin with '$'")
        for ch in "{}.":
            if ch in name:
                self.add("error", "invalid-name", key, f"names must not contain {ch!r}")
        if not KEBAB_RE.match(name):
            self.add("warning", "naming", key, "prefer lowercase kebab-case names for portable exports")

    # ------------------------------------------------------------ references
    def resolve_ref(self, ref: str, root):
        """Return (path, token) for '{a.b}' references or None."""
        m = REF_RE.match(ref)
        if not m:
            return None
        target = m.group(1)
        return target, self.tokens.get(target)

    def pointer(self, ptr: str, root):
        if not ptr.startswith("#/"):
            raise KeyError(ptr)
        cur = root
        for part in ptr[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            if isinstance(cur, list):
                cur = cur[int(part)]
            else:
                cur = cur[part]
        return cur

    def token_type(self, path, seen=None):
        seen = seen or set()
        info = self.tokens.get(path)
        if info is None:
            return None
        node = info["node"]
        if "$type" in node:
            return node["$type"]
        v = node.get("$value")
        if isinstance(v, str) and REF_RE.match(v):
            target = REF_RE.match(v).group(1)
            if target not in seen:
                seen.add(path)
                resolved = self.token_type(target, seen)
                if resolved:
                    return resolved
        return info["group_type"]

    def resolved_value(self, path, root, chain=None):
        chain = chain or []
        if path in chain:
            raise RecursionError(" -> ".join(chain + [path]))
        info = self.tokens.get(path)
        if info is None:
            raise KeyError(path)
        node = info["node"]
        if "$ref" in node and "$value" not in node:
            return self._deref(self.pointer(node["$ref"], root), root, chain + [path])
        return self._deref(node["$value"], root, chain + [path])

    def _deref(self, v, root, chain):
        if isinstance(v, str):
            m = REF_RE.match(v)
            if m:
                return self.resolved_value(m.group(1), root, chain)
            return v
        if isinstance(v, list):
            return [self._deref(x, root, chain) for x in v]
        if isinstance(v, dict):
            if "$ref" in v and len(v) == 1:
                return self._deref(self.pointer(v["$ref"], root), root, chain)
            return {k: self._deref(x, root, chain) for k, x in v.items()}
        return v

    # ------------------------------------------------------------ values
    def check_all(self, root):
        for path, info in self.tokens.items():
            node = info["node"]
            t = self.token_type(path)
            if t is None:
                self.add("error", "no-type", path,
                         "type cannot be determined (no $type, no typed alias target, no group $type)")
                continue
            if t not in TYPES:
                self.add("error", "unknown-type", path, f"unknown $type {t!r}")
                continue
            # alias checks
            raw = node.get("$value")
            if "$ref" in node and "$value" not in node:
                try:
                    self.pointer(node["$ref"], root)
                except (KeyError, IndexError, ValueError, TypeError):
                    self.add("error", "broken-ref", path, f"JSON Pointer {node['$ref']!r} does not resolve")
                    continue
            self._check_refs_in(raw, path, t, root)
            try:
                value = self.resolved_value(path, root)
            except RecursionError as exc:
                self.add("error", "circular-alias", path, f"circular reference: {exc}")
                continue
            except (KeyError, IndexError, ValueError, TypeError) as exc:
                self.add("error", "broken-alias", path, f"reference does not resolve: {exc}")
                continue
            if isinstance(raw, str) and REF_RE.match(raw):
                target = REF_RE.match(raw).group(1)
                tt = self.token_type(target)
                if "$type" in node and tt and tt != node["$type"]:
                    self.add("error", "type-mismatch", path, f"declared {node['$type']} but aliases {target} ({tt})")
                if self.tokens.get(target, {}).get("deprecated"):
                    self.add("warning", "deprecated-alias", path, f"aliases deprecated token {target}")
            self.check_value(path, t, value, raw)

    def _check_refs_in(self, raw, path, t, root):
        if isinstance(raw, str):
            m = REF_RE.match(raw)
            if m and m.group(1) not in self.tokens:
                if m.group(1).replace(".$root", "") in self.tokens or any(
                        k.startswith(m.group(1) + ".") for k in self.tokens):
                    self.add("error", "group-reference", path,
                             f"{raw} points at a group; reference a token (e.g. {{{m.group(1)}.$root}})")
        elif isinstance(raw, dict):
            for v in raw.values():
                self._check_refs_in(v, path, t, root)
        elif isinstance(raw, list):
            for v in raw:
                self._check_refs_in(v, path, t, root)

    def check_value(self, path, t, v, raw):
        err = lambda msg: self.add("error", "invalid-value", path, f"{t}: {msg}")  # noqa: E731
        legacy = lambda msg: self.add("warning", "legacy-format", path, msg)  # noqa: E731
        if t == "color":
            self._color(path, v, err, legacy)
        elif t == "dimension":
            self._dimension(v, err, legacy)
        elif t == "duration":
            if isinstance(v, str) and re.fullmatch(r"-?\d*\.?\d+(ms|s)", v):
                legacy(f"string duration {v!r}; 2025.10 uses {{\"value\": n, \"unit\": \"ms\"|\"s\"}}")
            elif not (isinstance(v, dict) and isinstance(v.get("value"), (int, float)) and v.get("unit") in ("ms", "s")):
                err("expected {value: number, unit: 'ms'|'s'}")
        elif t == "cubicBezier":
            if not (isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v)):
                err("expected an array of four numbers")
            elif not (0 <= v[0] <= 1 and 0 <= v[2] <= 1):
                err("x coordinates (P1x, P2x) must be within [0, 1]")
        elif t == "number":
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                err("expected a JSON number")
        elif t == "fontFamily":
            if not (isinstance(v, str) or (isinstance(v, list) and v and all(isinstance(x, str) for x in v))):
                err("expected a string or a non-empty array of strings")
            elif isinstance(v, list) and v[-1] not in ("serif", "sans-serif", "monospace", "system-ui", "cursive",
                                                         "fantasy", "ui-sans-serif", "ui-serif", "ui-monospace"):
                self.add("warning", "font-fallback", path, "font stack has no generic family fallback")
        elif t == "fontWeight":
            if isinstance(v, bool) or not ((isinstance(v, (int, float)) and 1 <= v <= 1000) or v in FONT_WEIGHT_ALIASES):
                err("expected a number in [1, 1000] or a predefined weight alias")
        elif t == "strokeStyle":
            if isinstance(v, str):
                if v not in STROKE_STYLES:
                    err(f"unknown stroke style {v!r}")
            elif isinstance(v, dict):
                if not isinstance(v.get("dashArray"), list) or v.get("lineCap") not in ("round", "butt", "square"):
                    err("object form needs dashArray (dimensions) and lineCap")
            else:
                err("expected a string or {dashArray, lineCap}")
        elif t == "border":
            if not isinstance(v, dict) or not {"color", "width", "style"} <= set(v):
                err("expected {color, width, style}")
            else:
                self._color(path, v["color"], err, legacy)
                self._dimension(v["width"], err, legacy)
        elif t == "transition":
            if not isinstance(v, dict) or not {"duration", "delay", "timingFunction"} <= set(v):
                err("expected {duration, delay, timingFunction}")
        elif t == "shadow":
            items = v if isinstance(v, list) else [v]
            for s in items:
                if not isinstance(s, dict) or not {"color", "offsetX", "offsetY", "blur", "spread"} <= set(s):
                    err("each shadow needs color, offsetX, offsetY, blur and spread")
                    break
                self._color(path, s["color"], err, legacy)
                for k in ("offsetX", "offsetY", "blur", "spread"):
                    self._dimension(s[k], err, legacy)
                if isinstance(s.get("blur"), dict) and s["blur"].get("value", 0) < 0:
                    err("blur must not be negative")
        elif t == "gradient":
            if not isinstance(v, list) or not v:
                err("expected a non-empty array of stops")
            else:
                for stop in v:
                    if not isinstance(stop, dict) or "color" not in stop or "position" not in stop:
                        err("each stop needs color and position")
                        break
                    if isinstance(stop["position"], (int, float)) and not 0 <= stop["position"] <= 1:
                        self.add("warning", "gradient-position", path, "positions outside [0, 1] are clamped")
                    self._color(path, stop["color"], err, legacy)
        elif t == "typography":
            need = {"fontFamily", "fontSize", "fontWeight", "letterSpacing", "lineHeight"}
            if not isinstance(v, dict):
                err("expected an object")
            else:
                missing = need - set(v)
                if missing:
                    err(f"missing {', '.join(sorted(missing))}")
                if "fontSize" in v:
                    self._dimension(v["fontSize"], err, legacy)
                if isinstance(v.get("lineHeight"), (int, float)) and v["lineHeight"] < 1:
                    self.add("warning", "line-height", path, "lineHeight below 1 causes overlapping lines")

    def _color(self, path, v, err, legacy):
        if isinstance(v, str):
            try:
                parse_color(v)
                legacy(f"string colour {v!r}; 2025.10 uses {{colorSpace, components, alpha?, hex?}}")
            except ColorParseError as exc:
                err(str(exc))
            return
        if not isinstance(v, dict):
            err("expected a colour object")
            return
        if v.get("colorSpace") not in COLOR_SPACES:
            err(f"unknown colorSpace {v.get('colorSpace')!r}")
            return
        comps = v.get("components")
        if not (isinstance(comps, list) and len(comps) == 3 and all(isinstance(c, (int, float)) or c == "none" for c in comps)):
            err("components must be an array of three numbers (or 'none')")
            return
        if v["colorSpace"] in ("srgb", "srgb-linear", "display-p3", "a98-rgb", "prophoto-rgb", "rec2020") and \
                any(isinstance(c, (int, float)) and not -1e-6 <= c <= 1 + 1e-6 for c in comps):
            err("RGB-family components must be within [0, 1]")
        a = v.get("alpha", 1)
        if not isinstance(a, (int, float)) or not 0 <= a <= 1:
            err("alpha must be a number in [0, 1]")
        if "hex" in v and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v["hex"])):
            err("hex fallback must be a 6-digit #rrggbb string")

    def _dimension(self, v, err, legacy):
        if isinstance(v, str) and re.fullmatch(r"-?\d*\.?\d+(px|rem)", v):
            legacy(f"string dimension {v!r}; 2025.10 uses {{\"value\": n, \"unit\": \"px\"|\"rem\"}}")
            return
        if isinstance(v, (int, float)) and v == 0:
            err("unit is required even for 0")
            return
        if not (isinstance(v, dict) and isinstance(v.get("value"), (int, float)) and v.get("unit") in ("px", "rem")):
            err(f"expected {{value: number, unit: 'px'|'rem'}}, got {v!r}")

    # ------------------------------------------------------------ layering & contrast
    def require_aliases(self, prefixes):
        for path, info in self.tokens.items():
            if any(path == p or path.startswith(p + ".") for p in prefixes):
                v = info["node"].get("$value")
                if not (isinstance(v, str) and REF_RE.match(v)) and "$ref" not in info["node"]:
                    self.add("warning", "raw-semantic-value", path,
                             "semantic token holds a raw value; alias a primitive so themes stay consistent")

    def contrast(self, root, pairs, auto):
        todo = list(pairs)
        for path, info in self.tokens.items():
            spec = info["node"].get("$extensions", {}).get(EXT, {}).get("contrast")
            for entry in (spec or []):
                todo.append({"fg": path, "bg": entry.get("against", "").strip("{}"), "min": entry.get("min", 4.5)})
        if auto:
            bgs = [p for p in ("color.bg.canvas", "color.bg.surface") if p in self.tokens]
            for path in self.tokens:
                if path.startswith("color.text.") and not path.endswith((".disabled", ".inverse", ".on-accent")):
                    for bg in bgs:
                        todo.append({"fg": path, "bg": bg, "min": 7.0 if path.endswith(".primary") else 4.5})
            if "color.text.on-accent" in self.tokens and "color.accent.default" in self.tokens:
                todo.append({"fg": "color.text.on-accent", "bg": "color.accent.default", "min": 4.5})
            if "color.text.inverse" in self.tokens and "color.bg.inverse" in self.tokens:
                todo.append({"fg": "color.text.inverse", "bg": "color.bg.inverse", "min": 4.5})
            if "color.border.control" in self.tokens and "color.bg.surface" in self.tokens:
                todo.append({"fg": "color.border.control", "bg": "color.bg.surface", "min": 3.0})
        results = []
        for pair in todo:
            try:
                fg = parse_color(self.resolved_value(pair["fg"], root))
                bg = parse_color(self.resolved_value(pair["bg"], root))
            except (KeyError, RecursionError, ColorParseError, TypeError) as exc:
                self.add("error", "contrast-unresolvable", pair.get("fg", "?"), f"cannot evaluate pair: {exc}")
                continue
            r = round(contrast_ratio(fg, bg), 2)
            ok = r >= float(pair.get("min", 4.5))
            results.append({**pair, "ratio": r, "pass": ok})
            if not ok:
                self.add("error", "contrast", pair["fg"], f"{r}:1 against {pair['bg']} (needs {pair.get('min', 4.5)}:1)")
        return results


def human(r):
    lines = [f"Validated {r['summary']['tokens']} tokens from {len(r['files'])} file(s)."]
    for f in r["findings"]:
        lines.append(f"  {f['severity'].upper():7} [{f['code']}] {f['path']}: {f['message']}")
    if r.get("contrast"):
        passed = sum(c["pass"] for c in r["contrast"])
        lines.append(f"Contrast pairs: {passed}/{len(r['contrast'])} pass.")
    s = r["summary"]
    lines.append(f"Result: {'VALID' if s['valid'] else 'INVALID'} ({s['errors']} errors, {s['warnings']} warnings)")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="DTCG JSON files, merged in order")
    ap.add_argument("--pairs", help="JSON file of {fg, bg, min} token-path pairs")
    ap.add_argument("--auto-contrast", action="store_true", help="check color.text.* against color.bg.* etc.")
    ap.add_argument("--require-aliases", action="append", default=[], metavar="PREFIX",
                    help="tokens under PREFIX must be aliases (repeatable)")
    ap.add_argument("--no-naming", action="store_true", help="suppress kebab-case naming advice")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    ap.add_argument("--json", action="store_true"); ap.add_argument("--out")
    args = ap.parse_args(argv)

    v = Validator()
    root = v.merge(args.files)
    v.walk(root)
    v.check_all(root)
    if args.require_aliases:
        v.require_aliases(args.require_aliases)
    pairs = []
    if args.pairs:
        data = load_json(args.pairs)
        if not isinstance(data, list):
            die("--pairs must contain a JSON array")
        pairs = data
    contrast = v.contrast(root, pairs, args.auto_contrast)
    if args.no_naming:
        v.findings = [f for f in v.findings if f["code"] != "naming"]
    errors = sum(f["severity"] == "error" for f in v.findings)
    warnings = sum(f["severity"] == "warning" for f in v.findings)
    valid = errors == 0 and (warnings == 0 or not args.strict)
    result = {"tool": "validate_tokens", "files": args.files, "findings": v.findings, "contrast": contrast,
              "summary": {"tokens": len(v.tokens), "errors": errors, "warnings": warnings, "valid": valid}}
    emit(result, args.json, human, args.out)
    return EXIT_OK if valid else EXIT_FINDINGS


if __name__ == "__main__":
    sys.exit(main())
