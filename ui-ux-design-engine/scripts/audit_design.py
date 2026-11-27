#!/usr/bin/env python3
"""Static design-quality audit of source files (CSS/SCSS/LESS, HTML, JSX/TSX, Vue, Svelte, Astro,
PHP/WordPress templates and other markup).

What it does
  Extracts declarations, class lists and markup structure, then reports *evidence-backed
  heuristic signals* in five categories:
    tokens         hard-coded colours, font-size/radius/shadow/font-family sprawl, off-scale
                   spacing, z-index escalation, !important overuse
    anti-generic   purple/blue gradient defaults, glass/neon overuse, oversized radii, emoji
                   used as UI icons, generic marketing copy, placeholder text and imagery,
                   nested cards, badge overuse, gradient text, heavy shadows
    accessibility  zoom disabled, missing lang, missing alt, unlabeled controls, removed focus
                   outlines, tiny text, motion without reduced-motion support, click handlers on
                   non-interactive elements, positive tabindex, unnamed buttons, heading skips
    responsive /   fixed wide widths, 100vh, missing media/container queries, images without
    performance    dimensions, @font-face without font-display, `transition: all`, animated
                   layout properties, large inline data URIs
    i18n           physical (left/right) CSS properties and utilities; letter-spacing in RTL

What it does NOT do
  It cannot judge visual quality, hierarchy, brand fit or originality. Anti-generic findings
  are contextual: a technique is fine when the product's art direction justifies it. Always
  confirm findings on rendered screenshots (scripts/capture_screenshots.js) before acting.

Usage
  python3 scripts/audit_design.py src/
  python3 scripts/audit_design.py index.html styles/ --rtl --json --out audit.json
  python3 scripts/audit_design.py . --fail-on critical --base-spacing 8 --ignore AG05,I18N01

Exit codes: 0 no findings at/above --fail-on (default: major); 1 findings at/above threshold;
2 usage error.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.colorlib import ColorParseError, parse_color  # noqa: E402
from lib.common import (EXIT_FINDINGS, EXIT_OK, SEVERITY_RANK, at_or_above, count_by_severity,  # noqa: E402
                        die, emit)
from lib.cssparse import color_literals, extract_from_markup, lengths_px, parse_css  # noqa: E402

CSS_EXT = {".css", ".scss", ".less", ".pcss"}
MARKUP_EXT = {".html", ".htm", ".vue", ".svelte", ".astro", ".php", ".twig", ".erb", ".hbs",
              ".handlebars", ".liquid", ".njk", ".jsx", ".tsx", ".blade.php", ".cshtml", ".razor"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", "coverage",
             "vendor", ".cache", "__pycache__", ".venv", "venv", "storybook-static", ".turbo"}
MAX_BYTES = 2_000_000

GENERIC_COPY = [
    "unlock the power", "unleash", "revolutioniz", "seamless", "cutting-edge", "cutting edge",
    "elevate your", "supercharge", "next-generation", "next generation", "game-changer", "game changer",
    "take your .* to the next level", "empower your", "harness the power", "transform your workflow",
    "all-in-one platform", "best-in-class", "world-class", "state-of-the-art", "effortless",
    "streamline your", "boost your productivity", "redefin", "innovative solution",
]
PLACEHOLDER_TEXT = [r"lorem ipsum", r"dolor sit amet", r"consectetur adipiscing", r"your company name",
                    r"company name here", r"\bfeature (one|two|three|[123])\b", r"insert text here"]
PLACEHOLDER_IMG = re.compile(r"(via\.placeholder\.com|placehold\.co|placehold\.it|picsum\.photos|"
                             r"source\.unsplash\.com|dummyimage\.com|placekitten\.com|loremflickr\.com|"
                             r"fakeimg\.pl|placeimg\.com)", re.I)
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF⭐⭕⏰-⏺]")
PHYSICAL_PROPS = {"margin-left", "margin-right", "padding-left", "padding-right", "left", "right",
                  "border-left", "border-right", "border-left-width", "border-right-width",
                  "border-left-color", "border-right-color", "border-top-left-radius",
                  "border-top-right-radius", "border-bottom-left-radius", "border-bottom-right-radius",
                  "scroll-margin-left", "scroll-margin-right", "scroll-padding-left", "scroll-padding-right"}
PHYSICAL_VALUES = {("text-align", "left"), ("text-align", "right"), ("float", "left"), ("float", "right"),
                   ("clear", "left"), ("clear", "right")}
TW_PHYSICAL = re.compile(r"(?<![\w-])(-?(?:ml|mr|pl|pr|left|right|rounded-[lr]|rounded-[tb][lr]|border-[lr]|"
                         r"scroll-m[lr]|scroll-p[lr])-[\w./\[\]-]+|text-left|text-right|float-left|float-right)(?![\w-])")
TW_LOGICAL_HINT = {"ml": "ms", "mr": "me", "pl": "ps", "pr": "pe", "left": "start", "right": "end",
                   "text-left": "text-start", "text-right": "text-end", "float-left": "float-start",
                   "float-right": "float-end", "border-l": "border-s", "border-r": "border-e",
                   "rounded-l": "rounded-s", "rounded-r": "rounded-e"}
TW_GRADIENT = re.compile(r"from-(purple|violet|indigo|fuchsia)-\d{2,3}[^\"'`]*?(to|via)-(blue|indigo|cyan|pink|violet|purple|sky)-\d{2,3}")
TW_ROUNDED_BIG = re.compile(r"(?<![\w-])rounded-(2xl|3xl|\[(2[4-9]|[3-9]\d)px\])(?![\w-])")
TW_ARBITRARY = re.compile(r"(?<![\w-])(?:p|px|py|pt|pb|ps|pe|m|mx|my|mt|mb|ms|me|gap|text|w|h)-\[\d+(?:\.\d+)?px\]")
INTERACTIVE_TAGS = {"a", "button", "input", "select", "textarea", "summary", "details", "option", "label"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
CLICK_ATTRS = {"onclick", "@click", "v-on:click", "(click)", "on:click", "onClick".lower()}


# ---------------------------------------------------------------------------
# Markup scanning
# ---------------------------------------------------------------------------

def shadow_lengths(part: str) -> list[float]:
    """Numeric lengths of one shadow layer, treating unitless 0 as a length."""
    out = []
    for tok in re.sub(r"\([^()]*\)", " ", part).split():
        m = re.fullmatch(r"(-?\d*\.?\d+)(px|rem|em)?", tok)
        if m and (m.group(2) or float(m.group(1)) == 0):
            v = float(m.group(1))
            out.append(v * 16 if m.group(2) in ("rem", "em") else v)
    return out


class Element:
    __slots__ = ("tag", "attrs", "line", "parent", "children", "text", "named_child")

    def __init__(self, tag, attrs, line, parent):
        self.tag, self.attrs, self.line, self.parent = tag, attrs, line, parent
        self.children, self.text, self.named_child = [], [], False

    def classes(self):
        return (self.attrs.get("class") or self.attrs.get("classname") or "").split()

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    def all_text(self):
        out = list(self.text)
        for c in self.children:
            out.append(c.all_text())
        return " ".join(t for t in out if t).strip()


class Scanner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element("#root", {}, 0, None)
        self.cur = self.root
        self.elements: list[Element] = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        el = Element(tag, a, self.getpos()[0], self.cur)
        self.cur.children.append(el)
        self.elements.append(el)
        if tag in ("img",) and a.get("alt", "").strip():
            self.cur.named_child = True
        if tag == "svg" and (a.get("aria-label") or a.get("aria-labelledby")):
            self.cur.named_child = True
        if tag not in VOID:
            self.cur = el
        if tag in ("script", "style"):
            self.skip_depth += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.lower() not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in ("script", "style"):
            self.skip_depth = max(0, self.skip_depth - 1)
        node = self.cur
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is self.root:
            return
        if node.named_child and node.parent is not None:
            pass
        if tag == "title" and node.parent is not None and node.parent.tag == "svg":
            node.parent.named_child = True
            if node.parent.parent is not None:
                node.parent.parent.named_child = True
        if node.tag == "svg" and node.named_child and node.parent is not None:
            node.parent.named_child = True
        self.cur = node.parent

    def handle_data(self, data):
        if self.skip_depth == 0 and data.strip():
            self.cur.text.append(data.strip())


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------

class Audit:
    def __init__(self, base_spacing=4, rtl=False, max_evidence=8):
        self.base = base_spacing
        self.rtl_forced = rtl
        self.max_ev = max_evidence
        self.decls = []
        self.files = []
        self.markup = {}       # file -> (text, scanner)
        self.raw = {}          # file -> text
        self.findings = {}

    # ---- collection
    def collect(self, paths):
        for p in paths:
            if not os.path.exists(p):
                die(f"path not found: {p}")
            if os.path.isdir(p):
                for dirpath, dirnames, filenames in os.walk(p):
                    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
                    for fn in sorted(filenames):
                        self._file(os.path.join(dirpath, fn))
            else:
                self._file(p, explicit=True)

    def _file(self, path, explicit=False):
        low = path.lower()
        ext = ".blade.php" if low.endswith(".blade.php") else os.path.splitext(low)[1]
        if ext not in CSS_EXT and ext not in MARKUP_EXT:
            if explicit:
                print(f"warning: skipping unsupported file type {path}", file=sys.stderr)
            return
        if low.endswith((".min.css", ".min.js")):
            return
        try:
            if os.path.getsize(path) > MAX_BYTES:
                print(f"warning: skipping large file {path}", file=sys.stderr)
                return
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            print(f"warning: cannot read {path}: {exc}", file=sys.stderr)
            return
        try:
            rel = os.path.relpath(path)
        except ValueError:  # Windows: path and cwd on different drives
            rel = os.path.abspath(path)
        self.files.append(rel)
        self.raw[rel] = text
        if ext in CSS_EXT:
            self.decls.extend(parse_css(text, rel, scss=ext in (".scss", ".less")))
        else:
            self.decls.extend(extract_from_markup(text, rel))
            sc = Scanner()
            try:
                sc.feed(text)
                sc.close()
            except Exception as exc:  # noqa: BLE001 - tolerate odd template syntax
                print(f"warning: markup parse issue in {path}: {exc}", file=sys.stderr)
            self.markup[rel] = (text, sc)

    # ---- finding helper
    def add(self, rid, severity, category, title, message, recommendation, evidence=None,
            wcag=None, contextual=False, count=None):
        f = self.findings.get(rid)
        if f is None:
            f = {"id": rid, "severity": severity, "category": category, "title": title, "message": message,
                 "recommendation": recommendation, "evidence": [], "count": 0, "contextual": contextual}
            if wcag:
                f["wcag"] = wcag
            self.findings[rid] = f
        for ev in evidence or []:
            f["count"] += 1
            if len(f["evidence"]) < self.max_ev:
                f["evidence"].append(ev)
        if count is not None:
            f["count"] = count
        return f

    @staticmethod
    def ev(file, line, snippet):
        snippet = re.sub(r"\s+", " ", str(snippet)).strip()
        return {"file": file, "line": line, "snippet": snippet[:160]}

    def is_rtl_project(self):
        if self.rtl_forced:
            return True
        for text in self.raw.values():
            if re.search(r"""dir\s*=\s*["']rtl["']|lang\s*=\s*["'](fa|ar|he|ur|ps|ku|ckb|yi)\b|direction\s*:\s*rtl""", text, re.I):
                return True
        return False

    # ---- rules
    def run(self):
        d = [x for x in self.decls]
        usage = [x for x in d if not x.is_custom_property_definition]
        rtl = self.is_rtl_project()
        self.metrics = {"files": len(self.files), "declarations": len(d), "rtl_project": rtl}

        # ---------------- tokens & consistency
        colors = Counter()
        color_ev = {}
        var_uses = sum(x.value.count("var(--") for x in usage)
        for x in usage:
            if x.prop in ("content",) or x.value.startswith("url("):
                continue
            for lit in color_literals(x.value):
                try:
                    key = parse_color(lit).to_hex()
                except ColorParseError:
                    continue
                colors[key] += 1
                color_ev.setdefault(key, self.ev(x.file, x.line, f"{x.prop}: {x.value}"))
        self.metrics.update({"distinct_literal_colors": len(colors), "custom_property_uses": var_uses,
                             "literal_color_uses": sum(colors.values())})
        if len(colors) > 12:
            self.add("DS01", "major" if len(colors) > 24 else "minor", "tokens", "Hard-coded colour sprawl",
                     f"{len(colors)} distinct literal colours are used outside custom-property definitions.",
                     "Define semantic colour tokens (scripts/generate_tokens.py) and reference them via "
                     "var(--color-*) so palette and themes stay coherent.",
                     [color_ev[c] | {"snippet": f"{c} x{n}: {color_ev[c]['snippet']}"} for c, n in colors.most_common(self.max_ev)],
                     count=len(colors))

        sizes = Counter()
        size_ev = {}
        for x in usage:
            if x.prop == "font-size" or (x.prop == "font" and re.search(r"\d", x.value)):
                if "var(" in x.value or "clamp(" in x.value:
                    continue
                for px in lengths_px(x.value)[:1]:
                    sizes[round(px, 1)] += 1
                    size_ev.setdefault(round(px, 1), self.ev(x.file, x.line, f"{x.prop}: {x.value}"))
                    if px < 12:
                        self.add("A11Y06", "major" if px < 10 else "minor", "accessibility", "Very small text",
                                 "Text below 12px is hard to read for many users and often fails at 200% zoom expectations.",
                                 "Use at least 12px for auxiliary text and 14-16px+ for body copy; Persian/Arabic body "
                                 "text usually needs 15-16px+.",
                                 [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")], wcag="1.4.4 (related)")
        self.metrics["distinct_font_sizes"] = len(sizes)
        if len(sizes) > 9:
            self.add("DS02", "major" if len(sizes) > 14 else "minor", "tokens", "Font-size sprawl",
                     f"{len(sizes)} distinct literal font sizes: {', '.join(f'{s:g}px' for s in sorted(sizes))}.",
                     "Collapse sizes onto a modular type scale (6-9 steps) with named roles (body, h1-h4, caption).",
                     [size_ev[s] for s in sorted(sizes)][: self.max_ev], count=len(sizes))

        spacing_props = {"margin", "padding", "gap", "row-gap", "column-gap", "margin-top", "margin-bottom",
                         "margin-left", "margin-right", "padding-top", "padding-bottom", "padding-left",
                         "padding-right", "margin-inline", "margin-block", "padding-inline", "padding-block",
                         "margin-inline-start", "margin-inline-end", "padding-inline-start", "padding-inline-end",
                         "margin-block-start", "margin-block-end", "padding-block-start", "padding-block-end", "inset"}
        total_sp, off = 0, []
        half = self.base / 2
        for x in usage:
            if x.prop in spacing_props and "var(" not in x.value and "calc(" not in x.value:
                for px in lengths_px(x.value):
                    if abs(px) <= 2:
                        continue
                    total_sp += 1
                    if abs(px) % half > 0.01:
                        off.append(self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}"))
        self.metrics["spacing_values"] = total_sp
        self.metrics["off_scale_spacing"] = len(off)
        if total_sp and len(off) / total_sp > 0.15 and len(off) >= 3:
            self.add("DS03", "minor", "tokens", "Arbitrary spacing values",
                     f"{len(off)} of {total_sp} spacing values ({round(100 * len(off) / total_sp)}%) are not on the "
                     f"{self.base:g}px grid.",
                     f"Use a spacing scale (multiples of {self.base:g}px, exposed as --space-* tokens). Off-grid values "
                     "produce uneven rhythm that reads as unintentional.", off)
        for f in self.markup:
            for m in TW_ARBITRARY.finditer(self.raw[f]):
                val = float(re.search(r"\[(\d+(?:\.\d+)?)px\]", m.group(0)).group(1))
                if val % half > 0.01 and not m.group(0).startswith(("w-", "h-", "text-")):
                    line = self.raw[f].count("\n", 0, m.start()) + 1
                    self.add("DS03", "minor", "tokens", "Arbitrary spacing values",
                             "Arbitrary off-scale utility values found.",
                             f"Prefer the spacing scale over arbitrary [Npx] utilities (base {self.base:g}px).",
                             [self.ev(f, line, m.group(0))])

        radii, radius_ev, big_radius = Counter(), {}, []
        for x in usage:
            if x.prop.endswith("radius") and "var(" not in x.value:
                radii[x.value.strip()] += 1
                radius_ev.setdefault(x.value.strip(), self.ev(x.file, x.line, f"{x.prop}: {x.value}"))
                px = lengths_px(x.value)
                if px and 24 <= max(px) < 999:
                    big_radius.append(self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}"))
        for f in self.markup:
            for m in TW_ROUNDED_BIG.finditer(self.raw[f]):
                big_radius.append(self.ev(f, self.raw[f].count("\n", 0, m.start()) + 1, m.group(0)))
        self.metrics["distinct_radii"] = len(radii)
        if len(radii) > 5:
            self.add("DS04", "minor", "tokens", "Border-radius sprawl",
                     f"{len(radii)} distinct radius values: {', '.join(list(radii)[:12])}.",
                     "Use 3-5 radius tokens tied to component size (e.g. sm for inputs/badges, md for cards, full for pills).",
                     list(radius_ev.values()), count=len(radii))
        if len(big_radius) >= 5:
            self.add("AG04", "minor", "anti-generic", "Uniformly large corner radii",
                     f"{len(big_radius)} declarations/utilities use radii of 24px or more.",
                     "Large radii everywhere flatten hierarchy and read as template default. Reserve them for "
                     "elements where softness is part of the art direction; nested elements need smaller radii "
                     "(inner = outer - padding).", big_radius, contextual=True)

        shadows, shadow_ev, heavy, neon = Counter(), {}, [], []
        for x in usage:
            if x.prop in ("box-shadow", "text-shadow") and "var(" not in x.value and x.value.strip() != "none":
                shadows[x.value.strip()] += 1
                shadow_ev.setdefault(x.value.strip(), self.ev(x.file, x.line, f"{x.prop}: {x.value}"))
                lens = shadow_lengths(re.split(r",(?![^()]*\))", x.value)[0])
                if len(lens) >= 3 and lens[2] > 40:
                    heavy.append(self.ev(x.file, x.line, f"{x.prop}: {x.value}"))
                for part in re.split(r",(?![^()]*\))", x.value):
                    pl = shadow_lengths(part)
                    cols = color_literals(part)
                    if len(pl) >= 3 and abs(pl[0]) < 1 and abs(pl[1]) < 1 and pl[2] >= 12 and cols:
                        try:
                            h, s, light = parse_color(cols[0]).to_hsl()
                        except ColorParseError:
                            continue
                        if s > 0.65 and 0.35 < light < 0.75:
                            neon.append(self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}"))
                            break
        self.metrics["distinct_shadows"] = len(shadows)
        if len(shadows) > 5:
            self.add("DS05", "minor", "tokens", "Shadow sprawl",
                     f"{len(shadows)} distinct shadow definitions.",
                     "Define 3-5 elevation tokens with a consistent light source; elevation should communicate layering.",
                     list(shadow_ev.values()), count=len(shadows))
        if heavy:
            self.add("AG12", "info", "anti-generic", "Very heavy shadows",
                     f"{len(heavy)} shadows use blur radii above 40px.",
                     "Large diffuse shadows on many elements cause muddy, floating layouts. Use them sparingly for "
                     "true overlays (dialogs, popovers).", heavy, contextual=True)
        if neon:
            self.add("AG03", "minor", "anti-generic", "Neon glow effects",
                     f"{len(neon)} glow shadows with saturated colours.",
                     "Glow reads as generic 'AI/cyber' styling unless the brand is built on it. Prefer contrast, "
                     "weight and position for emphasis.", neon, contextual=True)

        fams = Counter()
        fam_ev = {}
        generic = {"serif", "sans-serif", "monospace", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace",
                   "-apple-system", "inherit", "initial", "unset", "cursive", "fantasy", "blinkmacsystemfont"}
        for x in usage:
            if x.prop == "font-family" and "var(" not in x.value:
                first = x.value.split(",")[0].strip().strip("'\"")
                if first.lower() not in generic:
                    fams[first] += 1
                    fam_ev.setdefault(first, self.ev(x.file, x.line, f"font-family: {x.value}"))
        self.metrics["font_families"] = sorted(fams)
        if len(fams) > 3:
            self.add("DS06", "minor", "tokens", "Too many typefaces",
                     f"{len(fams)} primary font families: {', '.join(sorted(fams))}.",
                     "Most interfaces need 1-2 families (plus mono for code/data). Define them as font tokens.",
                     list(fam_ev.values()), count=len(fams))

        zs = []
        for x in usage:
            if x.prop == "z-index" and re.fullmatch(r"-?\d+", x.value.strip()):
                zs.append((int(x.value), self.ev(x.file, x.line, f"{x.selector} {{ z-index: {x.value} }}")))
        if zs and (max(z for z, _ in zs) >= 10000 or len({z for z, _ in zs}) > 8):
            self.add("DS07", "minor", "tokens", "z-index escalation",
                     f"{len({z for z, _ in zs})} distinct z-index values (max {max(z for z, _ in zs)}).",
                     "Use a named layer scale (dropdown, sticky, overlay, modal, toast, tooltip) instead of ad-hoc numbers.",
                     [e for _, e in sorted(zs, key=lambda t: -t[0])])

        imp = [self.ev(x.file, x.line, f"{x.prop}: {x.value}") for x in usage if x.value.endswith("!important")]
        if len(imp) > 10:
            self.add("DS08", "minor", "tokens", "!important overuse", f"{len(imp)} !important declarations.",
                     "Fix specificity at the source (layers, lower-specificity selectors) instead.", imp)

        # ---------------- anti-generic
        for x in usage:
            if "gradient(" in x.value and not x.prop.startswith("--"):
                hues = []
                for lit in color_literals(x.value):
                    try:
                        h, s, l = parse_color(lit).to_hsl()
                    except ColorParseError:
                        continue
                    if s > 0.45 and 0.25 < l < 0.8:
                        hues.append(h)
                if len(hues) >= 2 and sum(1 for h in hues if 200 <= h <= 330) >= 2 and \
                        any(255 <= h <= 330 for h in hues):
                    self.add("AG01", "minor", "anti-generic", "Default purple/blue gradient",
                             "Purple-to-blue gradients are the most common AI-template signature.",
                             "Derive colour from the brand and content. If a gradient is justified, use brand hues, keep "
                             "it to one hero element, and check text contrast over every part of it.",
                             [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")], contextual=True)
            if x.prop == "background-clip" and "text" in x.value or x.prop == "-webkit-background-clip" and "text" in x.value:
                self.add("AG11", "info", "anti-generic", "Gradient text",
                         "Gradient-filled text is a frequent template flourish and is hard to keep legible.",
                         "Use it at most once, for display sizes, with a solid-colour fallback.",
                         [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")], contextual=True)
        for f in self.markup:
            for m in TW_GRADIENT.finditer(self.raw[f]):
                self.add("AG01", "minor", "anti-generic", "Default purple/blue gradient",
                         "Purple-to-blue gradients are the most common AI-template signature.",
                         "Derive colour from the brand and content; reserve gradients for justified moments.",
                         [self.ev(f, self.raw[f].count("\n", 0, m.start()) + 1, m.group(0))], contextual=True)
        glass = [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}") for x in usage
                 if x.prop in ("backdrop-filter", "-webkit-backdrop-filter") and "blur" in x.value]
        for f in self.markup:
            glass += [self.ev(f, self.raw[f].count("\n", 0, m.start()) + 1, m.group(0))
                      for m in re.finditer(r"(?<![\w-])backdrop-blur(-\w+)?", self.raw[f])]
        if len(glass) >= 3:
            self.add("AG02", "minor", "anti-generic", "Glassmorphism overuse",
                     f"{len(glass)} blurred translucent surfaces.",
                     "Frosted surfaces cost contrast and GPU time. Use them for one overlay layer (e.g. a sticky "
                     "header over imagery) and verify text contrast against the busiest background behind them.",
                     glass, contextual=True)

        # ---------------- markup rules
        heading_re = re.compile(r"^h([1-6])$")
        for f, (text, sc) in self.markup.items():
            lowered = text.lower()
            for phrase in GENERIC_COPY:
                for m in re.finditer(phrase, lowered):
                    line = text.count("\n", 0, m.start()) + 1
                    self.add("AG06", "minor", "anti-generic", "Generic marketing copy",
                             "Stock phrases make products indistinguishable and say nothing specific.",
                             "Replace with concrete claims: what the product does, for whom, with what measurable result. "
                             "See references/ux-writing.md.",
                             [self.ev(f, line, text[m.start(): m.start() + 80].split("\n")[0])], contextual=True)
            for pat in PLACEHOLDER_TEXT:
                for m in re.finditer(pat, lowered):
                    line = text.count("\n", 0, m.start()) + 1
                    sev = "major" if "lorem" in pat or "dolor" in pat or "consectetur" in pat else "minor"
                    self.add("AG07", sev, "anti-generic", "Placeholder content",
                             "Placeholder text hides real content problems (length, hierarchy, tone) and must not ship.",
                             "Design with realistic content: real product names, plausible numbers, real-length copy "
                             "(including long and translated strings).", [self.ev(f, line, m.group(0))])
            for m in PLACEHOLDER_IMG.finditer(text):
                self.add("AG08", "minor", "anti-generic", "Placeholder or random stock imagery",
                         "Random/placeholder image services produce irrelevant imagery and are not final assets.",
                         "Use real product imagery or clearly labelled placeholders; see references/visual-assets.md.",
                         [self.ev(f, text.count("\n", 0, m.start()) + 1, m.group(0))])

            ids_labelled = {el.attrs.get("for") for el in sc.elements if el.tag == "label" and el.attrs.get("for")}
            badges = 0
            headings = []
            has_viewport_meta = False
            for el in sc.elements:
                a = el.attrs
                cls = " ".join(el.classes()).lower()
                if el.tag == "meta" and a.get("name", "").lower() == "viewport":
                    has_viewport_meta = True
                    content = a.get("content", "").replace(" ", "").lower()
                    ms = re.search(r"maximum-scale=([\d.]+)", content)
                    if "user-scalable=no" in content or "user-scalable=0" in content or (ms and float(ms.group(1)) < 2):
                        self.add("A11Y01", "critical", "accessibility", "Zoom disabled",
                                 "The viewport meta tag prevents users from zooming.",
                                 "Remove user-scalable=no and maximum-scale; users must be able to zoom to 200%.",
                                 [self.ev(f, el.line, f'<meta name="viewport" content="{a.get("content")}">')], wcag="1.4.4")
                if el.tag == "html" and not a.get("lang"):
                    self.add("A11Y02", "major", "accessibility", "Missing document language",
                             "<html> has no lang attribute; screen readers may use the wrong voice and pronunciation.",
                             'Add lang (e.g. lang="en", lang="fa" with dir="rtl").', [self.ev(f, el.line, "<html>")], wcag="3.1.1")
                if el.tag == "img":
                    if "alt" not in a:
                        self.add("A11Y03", "major", "accessibility", "Image without alt attribute",
                                 "Images need a text alternative, or alt=\"\" if purely decorative.",
                                 "Write alt text that conveys the image's purpose in context; use alt=\"\" for decoration.",
                                 [self.ev(f, el.line, f'<img src="{a.get("src", "")}">')], wcag="1.1.1")
                    if not (a.get("width") and a.get("height")) and "aspect" not in cls:
                        self.add("P01", "minor", "performance", "Image without intrinsic dimensions",
                                 "Images without width/height (or aspect-ratio) cause layout shift as they load.",
                                 "Set width and height attributes (CSS can still scale them) or aspect-ratio.",
                                 [self.ev(f, el.line, f'<img src="{a.get("src", "")}">')])
                    src = a.get("src", "")
                    if src.startswith("data:") and len(src) > 13000:
                        self.add("P05", "minor", "performance", "Large inline data URI",
                                 "Large base64 images bloat HTML/CSS and cannot be cached separately.",
                                 "Serve as a file with modern formats (AVIF/WebP) and responsive srcset.",
                                 [self.ev(f, el.line, src[:40] + "...")])
                if el.tag in ("input", "select", "textarea"):
                    t = a.get("type", "text").lower()
                    if t not in ("hidden", "submit", "button", "reset", "image"):
                        labelled = (a.get("id") in ids_labelled or a.get("aria-label") or a.get("aria-labelledby")
                                    or a.get("title") or any(p.tag == "label" for p in el.ancestors()))
                        if not labelled:
                            self.add("A11Y04", "major", "accessibility", "Form control without a label",
                                     "Placeholders are not labels; unlabeled fields are unusable with screen readers "
                                     "and lose context once typing starts.",
                                     "Add a visible <label for>, or aria-labelledby pointing to visible text.",
                                     [self.ev(f, el.line, f'<{el.tag} type="{t}" name="{a.get("name", "")}" placeholder="{a.get("placeholder", "")}">')],
                                     wcag="1.3.1, 3.3.2, 4.1.2")
                if el.tag in ("div", "span", "li", "img", "section", "article", "td", "tr", "p") and \
                        any(k in a for k in CLICK_ATTRS) and not (a.get("role") and a.get("tabindex") is not None):
                    self.add("A11Y08", "major", "accessibility", "Click handler on a non-interactive element",
                             "Mouse-only interaction: keyboard and assistive-technology users cannot activate it.",
                             "Use <button> or <a href>. If impossible, add role, tabindex=\"0\" and Enter/Space handling.",
                             [self.ev(f, el.line, f"<{el.tag} {' '.join(k for k in a if k in CLICK_ATTRS)}>")], wcag="2.1.1, 4.1.2")
                ti = a.get("tabindex")
                if ti and re.fullmatch(r"\d+", ti) and int(ti) > 0:
                    self.add("A11Y09", "minor", "accessibility", "Positive tabindex",
                             "Positive tabindex values override the natural focus order.",
                             "Use tabindex=\"0\" or DOM order.", [self.ev(f, el.line, f'<{el.tag} tabindex="{ti}">')], wcag="2.4.3")
                if el.tag in ("button", "a") and not (el.all_text() or a.get("aria-label") or a.get("aria-labelledby")
                                                       or a.get("title") or el.named_child or a.get("value")):
                    if el.tag == "a" and "href" not in a:
                        pass
                    else:
                        self.add("A11Y10", "major", "accessibility", "Control without an accessible name",
                                 "Icon-only buttons/links need a text name for screen readers and voice control.",
                                 "Add aria-label (or visually hidden text) describing the action, e.g. \"Close dialog\".",
                                 [self.ev(f, el.line, f"<{el.tag} class=\"{' '.join(el.classes())}\">")], wcag="4.1.2, 2.5.3")
                if el.tag in ("button", "a", "label", "th", "h1", "h2", "h3", "h4", "nav", "li", "summary", "option") \
                        or "btn" in cls or "nav" in cls or "menu" in cls:
                    own = " ".join(el.text)
                    if EMOJI_RE.search(own):
                        self.add("AG05", "minor", "anti-generic", "Emoji used as interface icons",
                                 "Emoji render differently per platform, cannot be styled with the type system, and read "
                                 "as unprofessional in product UI. Screen readers announce their full names.",
                                 "Use one consistent icon set (SVG) with aria-hidden and a text label; keep emoji for "
                                 "user-generated or deliberately playful content.",
                                 [self.ev(f, el.line, f"<{el.tag}> {own[:60]}")], contextual=True)
                if re.search(r"(^|[\s_-])card($|[\s_-])", cls) and any(
                        re.search(r"(^|[\s_-])card($|[\s_-])", " ".join(p.classes()).lower()) for p in el.ancestors()):
                    self.add("AG09", "minor", "anti-generic", "Nested cards",
                             "Cards inside cards multiply borders, padding and shadows and blur the hierarchy.",
                             "Use one container level; group inner content with spacing, dividers or headings.",
                             [self.ev(f, el.line, f"<{el.tag} class=\"{' '.join(el.classes())}\">")], contextual=True)
                if re.search(r"(^|[\s_-])(badge|pill|chip)($|[\s_-])", cls):
                    badges += 1
                m = heading_re.match(el.tag)
                if m:
                    headings.append((int(m.group(1)), el.line))
                if el.tag == "video" and "autoplay" in a and "muted" not in a:
                    self.add("A11Y12", "minor", "accessibility", "Autoplaying video with sound",
                             "Autoplaying audio interferes with screen readers and surprises users.",
                             "Do not autoplay; if you must, mute it and provide pause controls.",
                             [self.ev(f, el.line, "<video autoplay>")], wcag="1.4.2, 2.2.2")
            if badges > 20:
                self.add("AG10", "info", "anti-generic", "Badge/pill overuse",
                         f"{badges} badge/pill/chip elements in {f}.",
                         "When everything is tagged, nothing stands out. Keep badges for status that changes decisions.",
                         [self.ev(f, 1, f"{badges} badges")], contextual=True)
            prev = None
            for lvl, line in headings:
                if prev is not None and lvl > prev + 1:
                    self.add("A11Y11", "minor", "accessibility", "Skipped heading level",
                             "Heading levels jump (e.g. h1 to h3), which breaks the document outline for screen readers.",
                             "Choose heading levels by structure, style them by role tokens.",
                             [self.ev(f, line, f"h{prev} -> h{lvl}")], wcag="1.3.1 (best practice)")
                prev = lvl
            if re.search(r"<html\b", text, re.I) and not has_viewport_meta:
                self.add("R04", "major", "responsive", "Missing viewport meta tag",
                         "Without a viewport meta tag mobile browsers render a zoomed-out desktop layout.",
                         'Add <meta name="viewport" content="width=device-width, initial-scale=1">.',
                         [self.ev(f, 1, "<head>")])

        # ---------------- focus, motion, responsive, perf (CSS)
        has_focus_visible = any(":focus-visible" in x.selector or ":focus-within" in x.selector for x in d) or \
            any("focus-visible:" in t for t in self.raw.values())
        for x in usage:
            if x.prop == "outline" and re.match(r"^(none|0)(\s|$|!)", x.value.strip()):
                sel = x.selector
                global_kill = re.search(r"(^|,|\s)(\*|a|button|input|:focus)(\s|,|$|:)", sel) and ":focus-visible" not in sel
                if ":focus" in sel and ":focus-visible" not in sel or (global_kill and not has_focus_visible):
                    self.add("A11Y05", "major", "accessibility", "Focus indicator removed",
                             "Removing outlines without a visible replacement leaves keyboard users without a focus "
                             "indicator.",
                             "Keep a visible focus style: e.g. :focus-visible { outline: 2px solid var(--color-focus-ring); "
                             "outline-offset: 2px }.", [self.ev(x.file, x.line, f"{sel} {{ outline: {x.value} }}")], wcag="2.4.7, 2.4.11")
        has_keyframes = any("@keyframes" in t for t in self.raw.values())
        has_anim = has_keyframes or any(x.prop in ("animation", "animation-name") and x.value != "none" for x in usage)
        has_trans = any(x.prop in ("transition", "transition-property") and x.value != "none" for x in usage)
        has_rm = any("prefers-reduced-motion" in t for t in self.raw.values()) or \
            any("motion-safe:" in t or "motion-reduce:" in t for t in self.raw.values())
        if (has_anim or has_trans) and not has_rm:
            ev = [self.ev(x.file, x.line, f"{x.prop}: {x.value}") for x in usage if x.prop in ("animation", "transition")]
            self.add("A11Y07", "major" if has_anim else "minor", "accessibility", "Motion without reduced-motion support",
                     "Animations run regardless of the user's prefers-reduced-motion setting.",
                     "Wrap non-essential motion in @media (prefers-reduced-motion: no-preference) or neutralise it "
                     "under (prefers-reduced-motion: reduce). See references/motion-design.md.", ev[: self.max_ev],
                     wcag="2.3.3 (AAA), 2.2.2")
        for x in usage:
            if x.prop in ("transition", "transition-property") and re.search(r"(^|,|\s)all(\s|,|$)", x.value):
                self.add("P03", "minor", "performance", "transition: all",
                         "Transitioning 'all' animates unintended properties (including layout) and hurts performance.",
                         "List the properties: transition: background-color 120ms, color 120ms, box-shadow 120ms.",
                         [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")])
            if x.prop in ("transition", "transition-property") and re.search(r"\b(width|height|top|left|right|bottom|margin[\w-]*|padding[\w-]*)\b", x.value):
                self.add("P04", "minor", "performance", "Animating layout properties",
                         "Animating width/height/position/margins triggers layout on every frame.",
                         "Animate transform and opacity; for size changes consider grid-template-rows or the View "
                         "Transitions API.", [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")])
            if x.prop in ("width", "min-width") and "var(" not in x.value:
                px = lengths_px(x.value)
                if px and px[0] > 480 and x.value.strip().endswith("px"):
                    self.add("R01", "minor", "responsive", "Fixed wide width",
                             "Fixed widths above small-screen widths cause horizontal scrolling (reflow failure at 320px).",
                             "Use max-width with width:100%, fluid units, grid minmax() or container queries.",
                             [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")], wcag="1.4.10")
            if x.prop in ("height", "min-height") and re.search(r"\b100vh\b", x.value):
                self.add("R02", "info", "responsive", "100vh on mobile",
                         "100vh ignores mobile browser chrome; content can be hidden behind toolbars.",
                         "Use 100dvh/100svh with a 100vh fallback.", [self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}")])
            if x.selector == "@font-face" and x.prop == "src":
                pass
        faces = defaultdict(set)
        for x in d:
            if x.selector == "@font-face":
                faces[(x.file, x.line if x.prop == "font-family" else None)]
        for f, t in self.raw.items():
            for m in re.finditer(r"@font-face\s*\{([^}]*)\}", t):
                if "font-display" not in m.group(1):
                    self.add("P02", "minor", "performance", "@font-face without font-display",
                             "Without font-display, text can stay invisible while the web font loads.",
                             "Add font-display: swap (or optional for non-critical fonts) and preload the primary face.",
                             [self.ev(f, t.count("\n", 0, m.start()) + 1, m.group(0)[:100])])
        css_layout = any(x.prop in ("display", "grid-template-columns", "flex", "width") for x in usage)
        has_mq = any(re.search(r"@media[^{]*(min|max)-width|@media[^{]*width\s*[<>]|@container", t) for t in self.raw.values()) or \
            any(re.search(r"(?<![\w-])(sm|md|lg|xl|2xl):", t) for f, t in self.raw.items() if f in self.markup)
        has_fluid = any("clamp(" in x.value or "minmax(" in x.value or "auto-fit" in x.value for x in usage)
        if css_layout and not has_mq and not has_fluid and len(usage) > 30:
            self.add("R03", "info", "responsive", "No responsive rules found",
                     "No media queries, container queries or intrinsic (clamp/minmax/auto-fit) layout found.",
                     "Verify on 320-1920px with scripts/check_responsive.js; add intrinsic layouts or breakpoints.",
                     [self.ev(self.files[0], 1, "project-wide")])

        # ---------------- i18n / RTL
        phys = []
        for x in usage:
            if x.prop in PHYSICAL_PROPS or (x.prop, x.value.strip().lower()) in PHYSICAL_VALUES:
                phys.append(self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }}"))
            elif x.prop in ("margin", "padding") and "var(" not in x.value:
                parts = x.value.replace("!important", "").split()
                if len(parts) == 4 and parts[1] != parts[3]:
                    phys.append(self.ev(x.file, x.line, f"{x.selector} {{ {x.prop}: {x.value} }} (asymmetric shorthand)"))
        for f in self.markup:
            for m in TW_PHYSICAL.finditer(self.raw[f]):
                phys.append(self.ev(f, self.raw[f].count("\n", 0, m.start()) + 1, m.group(0)))
        self.metrics["physical_direction_declarations"] = len(phys)
        if phys:
            self.add("I18N01", "major" if rtl else "info", "i18n", "Physical direction properties",
                     f"{len(phys)} left/right-specific declarations or utilities"
                     + (" in a project that renders RTL." if rtl else "; they will not mirror for RTL languages."),
                     "Use logical properties (margin-inline-start, padding-inline-end, inset-inline-start, "
                     "text-align: start, border-start-start-radius) or logical utilities (ms-/me-/ps-/pe-/start-/end-/"
                     "text-start). See references/persian-rtl.md.", phys)
        if rtl:
            for x in usage:
                if x.prop == "letter-spacing" and x.value.strip() not in ("0", "normal", "0px", "0em", "inherit") \
                        and "var(" not in x.value:
                    self.add("I18N02", "major", "i18n", "Letter-spacing in an RTL/Arabic-script project",
                             "Letter-spacing breaks the joining of Persian/Arabic letters.",
                             "Reset letter-spacing to 0 for :lang(fa), :lang(ar) and [dir=rtl] content.",
                             [self.ev(x.file, x.line, f"{x.selector} {{ letter-spacing: {x.value} }}")])
        return self.result()

    def result(self):
        findings = sorted(self.findings.values(), key=lambda f: (SEVERITY_RANK[f["severity"]], f["id"]))
        return {"tool": "audit_design", "metrics": self.metrics, "findings": findings,
                "summary": count_by_severity(findings),
                "note": ("Static heuristics only. They point at likely problems with evidence; they cannot measure "
                         "visual quality. Confirm on rendered screenshots before changing code. 'contextual' findings "
                         "are acceptable when the art direction intentionally uses the technique.")}


def human(r):
    m = r["metrics"]
    lines = [f"Design audit: {m['files']} files, {m['declarations']} declarations, "
             f"{m.get('distinct_literal_colors', 0)} literal colours, {m.get('distinct_font_sizes', 0)} font sizes, "
             f"RTL project: {'yes' if m['rtl_project'] else 'no'}", ""]
    for f in r["findings"]:
        ctx = " (contextual)" if f["contextual"] else ""
        w = f" [WCAG {f['wcag']}]" if f.get("wcag") else ""
        lines.append(f"{f['severity'].upper():8} {f['id']:7} {f['title']}{ctx}{w}  x{f['count']}")
        lines.append(f"         {f['message']}")
        for e in f["evidence"][:3]:
            lines.append(f"         - {e['file']}:{e['line']}  {e['snippet']}")
        lines.append(f"         fix: {f['recommendation']}")
    s = r["summary"]
    lines.append("")
    lines.append(f"Summary: {s['critical']} critical, {s['major']} major, {s['minor']} minor, {s['info']} info")
    lines.append(r["note"])
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="files or directories to scan")
    ap.add_argument("--base-spacing", type=float, default=4.0, help="spacing grid unit in px (default 4)")
    ap.add_argument("--rtl", action="store_true", help="treat the project as RTL (physical properties become major)")
    ap.add_argument("--fail-on", default="major", choices=["critical", "major", "minor", "info", "none"])
    ap.add_argument("--ignore", default="", help="comma-separated rule ids to suppress (e.g. AG05,I18N01)")
    ap.add_argument("--max-evidence", type=int, default=8)
    ap.add_argument("--json", action="store_true"); ap.add_argument("--out")
    args = ap.parse_args(argv)
    if args.base_spacing <= 0:
        die("--base-spacing must be positive")
    a = Audit(args.base_spacing, args.rtl, args.max_evidence)
    a.collect(args.paths)
    if not a.files:
        die("no supported files found (css/scss/less/html/jsx/tsx/vue/svelte/astro/php/...)")
    r = a.run()
    ignored = {i.strip().upper() for i in args.ignore.split(",") if i.strip()}
    if ignored:
        r["findings"] = [f for f in r["findings"] if f["id"] not in ignored]
        r["summary"] = count_by_severity(r["findings"])
    emit(r, args.json, human, args.out)
    if args.fail_on == "none":
        return EXIT_OK
    return EXIT_FINDINGS if any(at_or_above(f["severity"], args.fail_on) for f in r["findings"]) else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
