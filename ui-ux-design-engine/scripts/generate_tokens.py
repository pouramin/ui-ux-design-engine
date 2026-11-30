#!/usr/bin/env python3
"""Generate a complete, contrast-verified design-token set from a few brand decisions.

Outputs DTCG 2025.10 JSON (the W3C Design Tokens Community Group stable format) plus CSS
custom properties, SCSS variables, an ES module, and a flat resolved JSON per theme.

Token layers
  tokens.primitives.json    raw values: colour ramps (OKLCH-generated), type scale, spacing,
                            radii, borders, durations, easings, breakpoints, z-index, sizes
  tokens.semantic.json      theme-independent roles: typography roles, spacing roles,
                            control sizes, motion roles (aliases to primitives)
  tokens.theme.light.json   colour roles + elevation for the light theme (aliases)
  tokens.theme.dark.json    colour roles + elevation for the dark theme (aliases)
  tokens.css / tokens.scss / tokens.js / tokens.flat.json
  contrast-report.json      every semantic text/UI pair, measured, per theme

Semantic colour roles are *chosen by measurement*: e.g. text.secondary is the lightest
neutral step that still reaches 4.5:1 on canvas and surface; accent.default is the brand step
nearest the brand colour whose on-colour reaches 4.5:1. Pairs that cannot meet the target
are reported, not hidden.

Usage
  python3 scripts/generate_tokens.py --brand "#0f766e" --out design-tokens
  python3 scripts/generate_tokens.py --config tokens.config.json --out tokens --formats dtcg,css
  python3 scripts/generate_tokens.py --preset editorial --brand "#9a3412" --out tokens --json
  python3 scripts/generate_tokens.py --list-presets

Config file keys (all optional; CLI flags override config, config overrides preset):
  name, preset,
  color.brand, color.neutralHue (number | "brand"), color.neutralChroma, color.status{success,
    warning,danger,info}, color.canvas ("tinted" | "white"),
  typography.sans/serif/mono/display (font stacks), typography.body, typography.heading
    ("sans"|"serif"|"display"|"mono"), typography.baseSize (px), typography.scaleRatio,
    typography.fluid (bool), typography.minViewport, typography.maxViewport,
    typography.script ("latin" | "arabic" | "cjk"),
  spacing.base (px), spacing.density ("compact" | "comfortable" | "spacious"),
  shape.radius ("sharp" | "soft" | "round" | number), shape.borderWidth (px),
  elevation.style ("soft" | "crisp" | "flat"), motion.style ("minimal" | "standard" | "expressive"),
  breakpoints { name: px }

Exit codes: 0 generated and all contrast targets met; 1 generated but some targets unmet;
2 usage/input error.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.colorlib import Color, ColorParseError, contrast_ratio, oklch_to_color, parse_color  # noqa: E402
from lib.common import EXIT_FINDINGS, EXIT_OK, die, load_json, write_json  # noqa: E402

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESETS_PATH = os.path.join(SKILL_ROOT, "assets", "visual-references", "style-presets.json")
EXT = "com.ui-ux-design-engine"
SCHEMA = "https://www.designtokens.org/schemas/2025.10/format.json"

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
L_TARGET = {50: 0.975, 100: 0.945, 200: 0.89, 300: 0.82, 400: 0.72, 500: 0.63,
            600: 0.545, 700: 0.465, 800: 0.385, 900: 0.305, 950: 0.235}
C_CURVE = {50: 0.10, 100: 0.20, 200: 0.38, 300: 0.62, 400: 0.85, 500: 1.0,
           600: 1.0, 700: 0.92, 800: 0.80, 900: 0.66, 950: 0.52}
# Vibrance: (chroma scale for ramp steps other than the exact brand colour, default neutral tint chroma).
# "balanced" reproduces the generator's original output exactly.
VIBRANCE = {"muted": (0.8, 0.006), "balanced": (1.0, 0.012), "vivid": (1.15, 0.02)}
# Colour schemes: hue offset (degrees, OKLCH) of the derived secondary colour from the brand hue.
SCHEMES = {"none": None, "analogous": 30.0, "split": 150.0, "triad": 120.0, "complementary": 180.0}
STATUS_DEFAULTS = {"success": (0.60, 0.15, 150), "warning": (0.75, 0.16, 75),
                   "danger": (0.58, 0.20, 27), "info": (0.60, 0.14, 245)}

DEFAULTS = {
    "name": "design-system",
    "color": {"brand": "#2f5d8a", "neutralHue": "brand", "neutralChroma": 0.012,
              "status": {}, "canvas": "tinted", "secondary": None, "scheme": "none", "vibrance": "balanced"},
    "typography": {
        "sans": ["system-ui", "-apple-system", "Segoe UI", "Roboto", "Helvetica Neue", "Arial", "sans-serif"],
        "serif": ["Iowan Old Style", "Charter", "Georgia", "Cambria", "Times New Roman", "serif"],
        "mono": ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "Liberation Mono", "monospace"],
        "display": None, "body": "sans", "heading": "sans", "baseSize": 16, "scaleRatio": 1.25,
        "fluid": True, "minViewport": 360, "maxViewport": 1440, "script": "latin",
    },
    "spacing": {"base": 4, "density": "comfortable"},
    "shape": {"radius": "soft", "borderWidth": 1},
    "elevation": {"style": "soft"},
    "motion": {"style": "standard"},
    "breakpoints": {"sm": 640, "md": 768, "lg": 1024, "xl": 1280, "2xl": 1536},
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def deep_merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def tok(value, type_=None, desc=None, ext=None):
    t = {"$value": value}
    if type_:
        t["$type"] = type_
    if desc:
        t["$description"] = desc
    if ext:
        t["$extensions"] = {EXT: ext}
    return t


def dim(v: float, unit: str = "px"):
    return {"value": round(v, 4), "unit": unit}


def rem(px: float, base: float = 16.0):
    return dim(px / base, "rem")


def load_presets() -> dict:
    if not os.path.exists(PRESETS_PATH):
        return {}
    with open(PRESETS_PATH, encoding="utf-8") as fh:
        return json.load(fh).get("presets", {})


# ---------------------------------------------------------------------------
# colour ramps
# ---------------------------------------------------------------------------

def make_ramp(L0: float, C0: float, H: float, exact: Color | None = None, scale: float = 1.0):
    """11-step ramp at fixed lightness targets; if `exact` is given it replaces its nearest step.

    `scale` (vibrance) multiplies chroma of the generated steps; 1.0 is the original behaviour."""
    cap = 0.26 if scale <= 1.0 else 0.30
    ramp = {s: oklch_to_color(L_TARGET[s], min(C0 * scale, cap) * C_CURVE[s], H) for s in STEPS}
    anchor = None
    if exact is not None:
        anchor = min(STEPS, key=lambda s: abs(L_TARGET[s] - L0))
        ramp[anchor] = exact
    return ramp, anchor


def neutral_ramp(H: float, C: float):
    ramp = {s: oklch_to_color(L_TARGET[s] if s != 50 else 0.985, C * (0.6 if s in (50, 950) else 1.0), H)
            for s in STEPS}
    return ramp


def best_on_color(bg: Color, light: Color, dark: Color):
    rl, rd = contrast_ratio(light, bg), contrast_ratio(dark, bg)
    return ("light", light, rl) if rl >= rd else ("dark", dark, rd)


class Picker:
    """Chooses ramp steps that satisfy contrast constraints; records outcomes."""

    def __init__(self):
        self.checks = []

    def pick(self, role, ramp_name, ramp, candidates, against, minimum, kind):
        """First candidate meeting `minimum` against every colour in `against`."""
        best = None
        for step in candidates:
            ratios = [contrast_ratio(ramp[step], c) for _, c in against]
            worst = min(ratios)
            if worst >= minimum:
                self._record(role, f"{ramp_name}.{step}", ramp[step], against, minimum, kind)
                return step
            if best is None or worst > best[1]:
                best = (step, worst)
        step = best[0]
        self._record(role, f"{ramp_name}.{step}", ramp[step], against, minimum, kind)
        return step

    def _record(self, role, ref, color, against, minimum, kind):
        for name, c in against:
            r = contrast_ratio(color, c)
            self.checks.append({"role": role, "token": ref, "against": name, "ratio": round(r, 2),
                                "required": minimum, "kind": kind, "pass": r >= minimum})

    def check(self, role, ref, color, against_name, against, minimum, kind, advisory=False, note=None):
        r = contrast_ratio(color, against)
        entry = {"role": role, "token": ref, "against": against_name, "ratio": round(r, 2),
                 "required": minimum, "kind": kind, "pass": r >= minimum}
        if advisory:
            entry["advisory"] = True
            entry["note"] = note or ("Only required when the fill alone identifies the control (WCAG 1.4.11); a "
                                     "labelled button is identified by its text. Add a border.control outline if "
                                     "the fill is the only boundary cue.")
        self.checks.append(entry)


def secondary_roles(mode, ramps, anchor, bgs, picker: Picker):
    """Interactive-safe secondary colour roles, chosen by the same measured method as the main accent."""
    light = mode == "light"
    white = Color(1, 1, 1)
    n, sec = ramps["neutral"], ramps["secondary"]

    def ref(r, st):
        return f"{{color.{r}.{st}}}"

    cands = sorted([x for x in STEPS if (min(300, anchor) <= x <= 800)], key=lambda x: (abs(x - anchor), -x))
    if not light:
        cands = sorted([x for x in STEPS if 200 <= x <= 600], key=lambda x: (abs(x - 400), x))
    step, kind, best = None, None, None
    for x in cands:
        k, _, r = best_on_color(sec[x], white, n[950])
        if r >= 4.5:
            step, kind = x, k
            break
        if best is None or r > best[2]:
            best = (x, k, r)
    if step is None:
        step, kind = best[0], best[1]
    on_col, on_ref = (white, "{color.white}") if kind == "light" else (n[950], ref("neutral", 950))
    idx = STEPS.index(step)
    d = 1 if kind == "light" else -1
    hover = STEPS[max(0, min(len(STEPS) - 1, idx + d))]
    active = STEPS[max(0, min(len(STEPS) - 1, idx + 2 * d))]
    picker.check(f"{mode}:secondary.on", on_ref, on_col, "secondary.default", sec[step], 4.5, "text")
    picker.check(f"{mode}:secondary.on", on_ref, on_col, "secondary.hover", sec[hover], 4.5, "text")
    text = picker.pick(f"{mode}:secondary.text", "secondary", sec,
                       [600, 700, 800, 900] if light else [300, 200, 400, 100], bgs, 4.5, "text")
    sub_step = 100 if light else 900
    sub_fg = picker.pick(f"{mode}:secondary.subtle-fg", "secondary", sec,
                         [700, 800, 900] if light else [200, 100, 300],
                         [("secondary.subtle", sec[sub_step])], 4.5, "text")
    return {
        "default": tok(ref("secondary", step), desc="Secondary action fill"),
        "hover": tok(ref("secondary", hover)),
        "active": tok(ref("secondary", active)),
        "on": tok(on_ref, desc="Text/icons on secondary.default"),
        "text": tok(ref("secondary", text), desc="Secondary-coloured text, >= 4.5:1"),
        "subtle": tok(ref("secondary", sub_step), desc="Tinted backgrounds, badges"),
        "subtle-fg": tok(ref("secondary", sub_fg), desc="Text on secondary.subtle"),
        "vivid": tok(ref("secondary", anchor), desc="Decorative fills, illustration, gradients. Never body text."),
    }


def tint_step(ramp, candidates, texts):
    """First ramp step whose colour keeps every (text colour, minimum) pair legible."""
    for st in candidates:
        if all(contrast_ratio(c, ramp[st]) >= m for c, m in texts):
            return st
    return candidates[-1]


def build_theme(mode, ramps, brand_anchor, cfg, picker: Picker, sec_anchor=None):
    """Return (semantic colour tree, resolved colours) for 'light' or 'dark'."""
    n, b = ramps["neutral"], ramps["brand"]
    light = mode == "light"
    white = Color(1, 1, 1)
    sel = {}  # role -> (ramp, step) or ("absolute", color)

    def ref(r, s):
        return f"{{color.{r}.{s}}}"

    if light:
        canvas = ("neutral", 50) if cfg["color"].get("canvas", "tinted") == "tinted" else ("white", None)
        surface = ("white", None)
        subtle, muted, inverse = ("neutral", 100), ("neutral", 200), ("neutral", 900)
    else:
        canvas, surface = ("neutral", 950), ("neutral", 900)
        subtle, muted, inverse = ("neutral", 800), ("neutral", 700), ("neutral", 100)

    def col(sel_):
        r, s = sel_
        return white if r == "white" else ramps[r][s]

    def ref_of(sel_):
        r, s = sel_
        return "{color.white}" if r == "white" else ref(r, s)

    bgs = [("bg.canvas", col(canvas)), ("bg.surface", col(surface))]
    order_dark_text = [900, 950] if light else [50, 100]
    order_secondary = [600, 700, 800] if light else [400, 300, 200]
    t_primary = picker.pick(f"{mode}:text.primary", "neutral", n, order_dark_text, bgs, 7.0, "text")
    # text.secondary also sits on subtle panels (table headers, hovered rows); check that pair too,
    # otherwise it passes on canvas/surface and fails on bg.subtle (4.2:1 seen in practice).
    bgs_secondary = bgs + [("bg.subtle", col(subtle))]
    t_secondary = picker.pick(f"{mode}:text.secondary", "neutral", n, order_secondary, bgs_secondary, 4.5, "text")
    t_tertiary = picker.pick(f"{mode}:text.tertiary", "neutral", n, order_secondary, [bgs[1]], 4.5, "text")
    t_disabled = 400 if light else 600
    b_control = picker.pick(f"{mode}:border.control", "neutral", n,
                            [400, 500, 600, 700] if light else [600, 500, 400, 300], bgs, 3.0, "ui")

    # accent fill + on-accent text
    near = brand_anchor
    fill_candidates = sorted([s for s in STEPS if (min(300, near) <= s <= 800)], key=lambda s: (abs(s - near), -s))
    if not light:
        fill_candidates = sorted([s for s in STEPS if 200 <= s <= 600], key=lambda s: (abs(s - 400), s))
    on_light, on_dark = white, n[950]
    accent_step, on_kind, best = None, None, None
    for s in fill_candidates:
        kind, oc, r = best_on_color(b[s], on_light, on_dark)
        if r >= 4.5:
            accent_step, on_kind = s, kind
            break
        if best is None or r > best[2]:
            best = (s, kind, r)
    if accent_step is None:
        accent_step, on_kind = best[0], best[1]
    on_ref = "{color.white}" if on_kind == "light" else ref("neutral", 950)
    on_col = white if on_kind == "light" else n[950]
    idx = STEPS.index(accent_step)
    # hover/active move away from the on-colour so text contrast increases on interaction
    step_dir = 1 if on_kind == "light" else -1
    hover = STEPS[max(0, min(len(STEPS) - 1, idx + step_dir))]
    active = STEPS[max(0, min(len(STEPS) - 1, idx + 2 * step_dir))]
    picker.check(f"{mode}:text.on-accent", on_ref, on_col, "accent.default", b[accent_step], 4.5, "text")
    picker.check(f"{mode}:text.on-accent", on_ref, on_col, "accent.hover", b[hover], 4.5, "text")
    accent_text = picker.pick(f"{mode}:accent.text", "brand", b,
                              [600, 700, 800, 900] if light else [300, 200, 400, 100], bgs, 4.5, "text")
    accent_subtle = 100 if light else 900
    accent_subtle_fg = picker.pick(f"{mode}:accent.subtle-fg", "brand", b,
                                   [700, 800, 900] if light else [200, 100, 300],
                                   [("accent.subtle", b[accent_subtle])], 4.5, "text")
    focus = picker.pick(f"{mode}:focus.ring", "brand", b,
                        [600, 700, 500, 800] if light else [400, 300, 500, 200], bgs, 3.0, "ui")
    picker.check(f"{mode}:accent.default (fill vs surface)", ref("brand", accent_step), b[accent_step],
                 "bg.surface", col(surface), 3.0, "ui", advisory=True)

    # tinted section backgrounds: colour without changing text contrast (checked, not assumed)
    texts = [(n[t_primary], 7.0), (n[t_secondary], 4.5)]
    tint_c = ([50, 100] if light else [950, 900])
    tint_strong_c = ([100, 200, 50] if light else [900, 800, 950])
    tint = tint_step(b, tint_c, texts)
    tint_strong = tint_step(b, tint_strong_c, texts)
    for nm, st in (("bg.tint", tint), ("bg.tint-strong", tint_strong)):
        picker.check(f"{mode}:text.primary", ref("neutral", t_primary), n[t_primary], nm, b[st], 7.0, "text")
        picker.check(f"{mode}:text.secondary", ref("neutral", t_secondary), n[t_secondary], nm, b[st], 4.5, "text")
    # the exact brand colour as a decorative fill; its legibility with text is reported, not promised
    v_kind, v_col, v_ratio = best_on_color(b[brand_anchor], white, n[950])
    picker.check(f"{mode}:accent.vivid", "on-vivid", v_col, "accent.vivid", b[brand_anchor], 3.0, "ui", advisory=True,
                 note="accent.vivid is for decorative fills, illustration and gradients. Text on it must be large "
                      "(>= 3:1) or avoided; use accent.default for buttons and accent.text for links.")
    sec_tree = None
    if "secondary" in ramps:
        sec_tree = secondary_roles(mode, ramps, sec_anchor, bgs_secondary, picker)
        tint_sec = tint_step(ramps["secondary"], tint_c, texts)
        picker.check(f"{mode}:text.secondary", ref("neutral", t_secondary), n[t_secondary], "bg.tint-secondary",
                     ramps["secondary"][tint_sec], 4.5, "text")

    tree = {
        "bg": {
            "canvas": tok(ref_of(canvas), desc="Page background"),
            "surface": tok(ref_of(surface), desc="Cards, panels, inputs"),
            "subtle": tok(ref(*subtle), desc="Hovered rows, secondary panels"),
            "muted": tok(ref(*muted), desc="Selected rows, tracks, wells"),
            "inverse": tok(ref(*inverse), desc="Inverse surfaces (tooltips, snackbars)"),
            "tint": tok(ref("brand", tint), desc="Brand-tinted section background; text.primary/secondary stay legible"),
            "tint-strong": tok(ref("brand", tint_strong), desc="Stronger brand-tinted band (hero, feature, footer-top)"),
        },
        "text": {
            "primary": tok(ref("neutral", t_primary), desc=">= 7:1 on canvas and surface"),
            "secondary": tok(ref("neutral", t_secondary), desc=">= 4.5:1 on canvas, surface and bg.subtle"),
            "tertiary": tok(ref("neutral", t_tertiary), desc=">= 4.5:1 on surface (placeholders, metadata)"),
            "disabled": tok(ref("neutral", t_disabled),
                            desc="Inactive UI only (WCAG 1.4.3 exempts disabled controls); never for content"),
            "inverse": tok(ref("neutral", 50 if light else 950), desc="Text on bg.inverse"),
            "on-accent": tok(on_ref, desc="Text/icons on accent.default"),
        },
        "border": {
            "subtle": tok(ref("neutral", 200 if light else 800), desc="Decorative dividers (no contrast requirement)"),
            "default": tok(ref("neutral", 300 if light else 700), desc="Card and table borders"),
            "control": tok(ref("neutral", b_control), desc=">= 3:1 boundary for inputs/checkboxes (WCAG 1.4.11)"),
            "strong": tok(ref("neutral", t_secondary), desc="Emphasised separators"),
        },
        "accent": {
            "default": tok(ref("brand", accent_step), desc="Primary action fill"),
            "hover": tok(ref("brand", hover)),
            "active": tok(ref("brand", active)),
            "text": tok(ref("brand", accent_text), desc="Links and accent text, >= 4.5:1"),
            "subtle": tok(ref("brand", accent_subtle), desc="Tinted backgrounds (selected nav, badges)"),
            "subtle-fg": tok(ref("brand", accent_subtle_fg), desc="Text on accent.subtle"),
            "vivid": tok(ref("brand", brand_anchor), desc="The brand colour at full strength: decorative fills, "
                                                           "illustration, gradients. Never body text."),
        },
        "focus": {"ring": tok(ref("brand", focus), desc="Focus indicator, >= 3:1 against adjacent colours")},
        "scrim": tok({"colorSpace": "srgb", "components": list(n[950].to_dtcg()["components"]),
                      "alpha": 0.56 if light else 0.72, "hex": n[950].to_hex(False)},
                     desc="Modal backdrop"),
        "shadow": tok({"colorSpace": "srgb", "components": list(n[950].to_dtcg()["components"]),
                       "alpha": 0.14 if light else 0.5, "hex": n[950].to_hex(False)},
                      desc="Base shadow colour"),
        "status": {},
    }
    if sec_tree is not None:
        tree["secondary"] = sec_tree
        tree["bg"]["tint-secondary"] = tok(ref("secondary", tint_sec), desc="Secondary-tinted section background")
    for st in ("success", "warning", "danger", "info"):
        r = ramps[st]
        fg = picker.pick(f"{mode}:status.{st}.fg", st, r,
                         [700, 800, 900] if light else [300, 200, 100], bgs + [("status.bg", r[100 if light else 950])],
                         4.5, "text")
        kind, oc, _ = best_on_color(r[600 if light else 400], white, n[950])
        solid = 600 if light else 400
        picker.check(f"{mode}:status.{st}.on-solid", "on-solid", oc, f"status.{st}.solid", r[solid], 4.5, "text")
        tree["status"][st] = {
            "fg": tok(ref(st, fg)),
            "bg": tok(ref(st, 100 if light else 950)),
            "border": tok(ref(st, 300 if light else 800)),
            "solid": tok(ref(st, solid)),
            "on-solid": tok("{color.white}" if kind == "light" else ref("neutral", 950)),
        }
    return tree


# ---------------------------------------------------------------------------
# non-colour scales
# ---------------------------------------------------------------------------

RADII = {
    "sharp": {"none": 0, "xs": 0, "sm": 2, "md": 2, "lg": 4, "xl": 4},
    "soft": {"none": 0, "xs": 2, "sm": 4, "md": 6, "lg": 10, "xl": 16},
    "round": {"none": 0, "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24},
}
DURATIONS = {
    "minimal": {"instant": 0, "fast": 80, "base": 140, "slow": 200, "deliberate": 280},
    "standard": {"instant": 0, "fast": 120, "base": 200, "slow": 320, "deliberate": 480},
    "expressive": {"instant": 0, "fast": 150, "base": 260, "slow": 420, "deliberate": 640},
}
EASINGS = {
    "standard": [0.2, 0.0, 0.0, 1.0], "decelerate": [0.0, 0.0, 0.2, 1.0],
    "accelerate": [0.4, 0.0, 1.0, 1.0], "linear": [0.0, 0.0, 1.0, 1.0],
    "overshoot": [0.34, 1.4, 0.64, 1.0],
}
CONTROL_HEIGHTS = {"compact": (28, 32, 40), "comfortable": (32, 40, 48), "spacious": (40, 48, 56)}
DENSITY_FACTOR = {"compact": 0.75, "comfortable": 1.0, "spacious": 1.25}
SPACE_MULTIPLES = [0, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32]
MIN_PX = {"xs": 12.0, "sm": 13.0}   # a modular scale steps below 12 px at the small end; never emit that
TYPE_STEPS = [("xs", -2), ("sm", -1), ("base", 0), ("lg", 1), ("xl", 2), ("2xl", 3), ("3xl", 4),
              ("4xl", 5), ("5xl", 6)]
ROLES = [  # role, size step, weight, family-key, line-height override
    ("display", "5xl", 700, "heading"), ("h1", "4xl", 700, "heading"), ("h2", "3xl", 650, "heading"),
    ("h3", "2xl", 600, "heading"), ("h4", "xl", 600, "heading"), ("body-lg", "lg", 400, "body"),
    ("body", "base", 400, "body"), ("body-sm", "sm", 400, "body"), ("caption", "xs", 400, "body"),
    ("label", "sm", 550, "body"), ("code", "sm", 400, "mono"),
]


def line_height_for(px: float, script: str, role_kind: str) -> float:
    if role_kind == "body":
        return {"arabic": 1.75, "cjk": 1.7}.get(script, 1.5 if px <= 18 else 1.45)
    if px <= 20:
        lh = 1.4
    elif px <= 32:
        lh = 1.25
    else:
        lh = 1.1
    return round(lh + (0.2 if script == "arabic" else 0.0), 2)


def tracking_for(px: float, script: str) -> float:
    if script != "latin":
        return 0.0  # letter-spacing breaks cursive joining (Arabic/Persian) and harms CJK
    if px >= 40:
        return -0.02
    if px >= 28:
        return -0.01
    if px <= 12:
        return 0.01
    return 0.0


def fluid_clamp(min_px, max_px, vmin, vmax, base=16.0) -> str:
    if abs(max_px - min_px) < 0.5:
        return f"{round(max_px / base, 4)}rem"
    slope = (max_px - min_px) / (vmax - vmin)
    intercept = min_px - slope * vmin
    return (f"clamp({round(min_px / base, 4)}rem, {round(intercept / base, 4)}rem + "
            f"{round(slope * 100, 4)}vw, {round(max_px / base, 4)}rem)")


# ---------------------------------------------------------------------------
# main build
# ---------------------------------------------------------------------------

def build(cfg: dict):
    try:
        brand = parse_color(cfg["color"]["brand"])
    except (ColorParseError, KeyError, TypeError) as exc:
        die(f"invalid color.brand: {exc}")
    bL, bC, bH = brand.to_oklch()
    vib = cfg["color"].get("vibrance", "balanced")
    if vib not in VIBRANCE:
        die("color.vibrance must be muted, balanced or vivid")
    scale, vib_neutral = VIBRANCE[vib]
    nH = bH if cfg["color"].get("neutralHue", "brand") == "brand" else float(cfg["color"]["neutralHue"])
    nC = float(cfg["color"].get("neutralChroma", 0.012))
    if vib != "balanced" and abs(nC - DEFAULTS["color"]["neutralChroma"]) < 1e-9:
        nC = vib_neutral  # vibrance sets the neutral tint unless the config chose one explicitly
    brand_ramp, anchor = make_ramp(bL, max(bC, 0.02), bH, exact=brand, scale=scale)
    ramps = {"brand": brand_ramp, "neutral": neutral_ramp(nH, nC)}
    # optional second hue: explicit colour, or derived from the brand with a colour scheme
    scheme = cfg["color"].get("scheme", "none") or "none"
    if scheme not in SCHEMES:
        die(f"color.scheme must be one of {', '.join(SCHEMES)}")
    sec_anchor = None
    sec_src = cfg["color"].get("secondary")
    if sec_src:
        try:
            sec = parse_color(sec_src)
        except ColorParseError as exc:
            die(f"invalid color.secondary: {exc}")
    elif SCHEMES[scheme] is not None:
        sec = oklch_to_color(bL, max(bC, 0.06), (bH + SCHEMES[scheme]) % 360.0)
    else:
        sec = None
    if sec is not None:
        sL, sC, sH = sec.to_oklch()
        ramps["secondary"], sec_anchor = make_ramp(sL, max(sC, 0.02), sH, exact=sec, scale=scale)
    for st, (L, C, H) in STATUS_DEFAULTS.items():
        given = cfg["color"].get("status", {}).get(st)
        if given:
            try:
                g = parse_color(given)
            except ColorParseError as exc:
                die(f"invalid color.status.{st}: {exc}")
            gL, gC, gH = g.to_oklch()
            ramps[st], _ = make_ramp(gL, gC, gH, exact=g)
        else:
            ramps[st], _ = make_ramp(L, C, H)

    ty = cfg["typography"]
    base = float(ty["baseSize"])
    ratio = float(ty["scaleRatio"])
    if not (1.05 <= ratio <= 1.7):
        die("typography.scaleRatio must be between 1.05 and 1.7")
    script = ty.get("script", "latin")
    sp = cfg["spacing"]
    unit = float(sp["base"])
    density = sp.get("density", "comfortable")
    if density not in CONTROL_HEIGHTS:
        die("spacing.density must be compact, comfortable or spacious")
    shape = cfg["shape"]
    radius = shape.get("radius", "soft")
    if isinstance(radius, (int, float)):
        r0 = float(radius)
        radii = {"none": 0, "xs": r0 / 2, "sm": r0, "md": r0 * 1.5, "lg": r0 * 2.5, "xl": r0 * 4}
    elif radius in RADII:
        radii = RADII[radius]
    else:
        die("shape.radius must be sharp, soft, round or a number")
    motion = cfg["motion"].get("style", "standard")
    if motion not in DURATIONS:
        die("motion.style must be minimal, standard or expressive")
    elev = cfg["elevation"].get("style", "soft")
    if elev not in ("soft", "crisp", "flat"):
        die("elevation.style must be soft, crisp or flat")

    families = {k: ty.get(k) for k in ("sans", "serif", "mono", "display")}
    if not families["display"]:
        families["display"] = families[ty.get("heading", "sans")] if ty.get("heading") != "display" else families["sans"]

    # ---------------- primitives
    prim = {"$schema": SCHEMA, "color": {"$type": "color", "white": tok(Color(1, 1, 1).to_dtcg()),
                                         "black": tok(Color(0, 0, 0).to_dtcg())}}
    for name, ramp in ramps.items():
        prim["color"][name] = {str(s): tok(ramp[s].to_dtcg()) for s in STEPS}
    prim["color"]["brand"][str(anchor)]["$extensions"] = {EXT: {"exactBrandColor": True}}

    prim["font"] = {
        "family": {"$type": "fontFamily", **{k: tok(v) for k, v in families.items()}},
        "weight": {"$type": "fontWeight", **{str(w): tok(w) for w in (300, 400, 500, 550, 600, 650, 700, 800)}},
        "size": {"$type": "dimension"},
        "line-height": {"$type": "number"},
        "tracking": {"$type": "number", "$description": "letter-spacing in em"},
    }
    vmin, vmax = float(ty.get("minViewport", 360)), float(ty.get("maxViewport", 1440))
    ratio_min = max(1.1, ratio - 0.08)
    css_sizes = {}
    for name, exp in TYPE_STEPS:
        max_px = round(max(base * ratio ** exp, MIN_PX.get(name, 0)), 2)
        min_px = round(base * ratio_min ** exp, 2) if exp > 1 else max_px
        ext = None
        if ty.get("fluid", True) and exp > 1:
            css = fluid_clamp(min_px, max_px, vmin, vmax, 16.0)
            ext = {"fluid": {"minPx": min_px, "maxPx": max_px, "minViewportPx": vmin, "maxViewportPx": vmax},
                   "css": css}
            css_sizes[name] = css
        prim["font"]["size"][name] = tok(rem(max_px), ext=ext)
    for k, v in (("tight", 1.1), ("snug", 1.25), ("normal", 1.4), ("relaxed", 1.5), ("loose", 1.75)):
        prim["font"]["line-height"][k] = tok(v)
    for k, v in (("tighter", -0.02), ("tight", -0.01), ("normal", 0.0), ("wide", 0.01), ("wider", 0.04)):
        prim["font"]["tracking"][k] = tok(v)

    prim["space"] = {"$type": "dimension"}
    for m in SPACE_MULTIPLES:
        key = str(m).replace(".", "_") if m % 1 else str(int(m))
        prim["space"][key] = tok(rem(m * unit))
    prim["radius"] = {"$type": "dimension", **{k: tok(dim(v)) for k, v in radii.items()},
                      "full": tok(dim(9999))}
    bw = float(shape.get("borderWidth", 1))
    prim["border-width"] = {"$type": "dimension", "thin": tok(dim(bw)), "thick": tok(dim(bw * 2)),
                            "focus": tok(dim(2))}
    prim["duration"] = {"$type": "duration",
                        **{k: tok({"value": v, "unit": "ms"}) for k, v in DURATIONS[motion].items()}}
    prim["easing"] = {"$type": "cubicBezier", **{k: tok(v) for k, v in EASINGS.items()}}
    prim["breakpoint"] = {"$type": "dimension",
                          **{k: tok(dim(v)) for k, v in cfg["breakpoints"].items()}}
    prim["z"] = {"$type": "number", **{k: tok(v) for k, v in (
        ("base", 0), ("raised", 10), ("dropdown", 1000), ("sticky", 1100), ("overlay", 1200),
        ("modal", 1300), ("popover", 1400), ("toast", 1500), ("tooltip", 1600))}}
    prim["size"] = {"$type": "dimension",
                    "icon": {k: tok(dim(v)) for k, v in (("xs", 12), ("sm", 16), ("md", 20), ("lg", 24), ("xl", 32))},
                    "target": {"minimum": tok(dim(24), desc="WCAG 2.2 SC 2.5.8 (AA) minimum target"),
                               "comfortable": tok(dim(44), desc="Recommended for touch (Apple HIG 44pt; Material 48dp)")},
                    "measure": {k: tok(dim(v, "rem")) for k, v in (("narrow", 30), ("base", 40), ("wide", 48))}}

    # ---------------- semantic (theme independent)
    sem = {"$schema": SCHEMA, "typography": {"$type": "typography"}}
    fam_ref = {"body": f"{{font.family.{ty.get('body', 'sans')}}}",
               "heading": f"{{font.family.{'display' if ty.get('heading') == 'display' else ty.get('heading', 'sans')}}}",
               "mono": "{font.family.mono}"}
    role_css = {}
    for role, size, weight, fam in ROLES:
        px = max(base * ratio ** dict(TYPE_STEPS)[size], MIN_PX.get(size, 0))
        lh = line_height_for(px, script, "body" if fam == "body" or role == "code" else "heading")
        tr = tracking_for(px, script)
        if role == "caption" and script == "latin":
            tr = 0.01
        sem["typography"][role] = tok({
            "fontFamily": fam_ref[fam], "fontSize": f"{{font.size.{size}}}",
            "fontWeight": f"{{font.weight.{weight}}}", "lineHeight": lh,
            "letterSpacing": dim(round(tr * px, 3)),
        }, ext={"letterSpacingEm": tr})
        role_css[role] = (fam, size, weight, lh, tr)
    f = DENSITY_FACTOR[density]
    hs, hm, hl = CONTROL_HEIGHTS[density]
    sem["control"] = {"$type": "dimension",
                      "height": {"sm": tok(dim(hs)), "md": tok(dim(hm)), "lg": tok(dim(hl))},
                      "padding-inline": {"sm": tok(dim(round(8 * f))), "md": tok(dim(round(12 * f))),
                                         "lg": tok(dim(round(16 * f)))},
                      "gap": tok(dim(round(8 * f)))}
    sem["layout"] = {"$type": "dimension",
                     "gutter": tok(rem(unit * (4 if density != "compact" else 3))),
                     "section-gap": tok(rem(unit * {"compact": 10, "comfortable": 16, "spacious": 24}[density])),
                     "stack": {"xs": tok(rem(unit * 1)), "sm": tok(rem(unit * 2)), "md": tok(rem(unit * 4)),
                               "lg": tok(rem(unit * 6)), "xl": tok(rem(unit * 10))},
                     "page-max": tok(dim(80, "rem"))}
    sem["motion"] = {
        "feedback": tok({"duration": "{duration.fast}", "delay": {"value": 0, "unit": "ms"},
                         "timingFunction": "{easing.standard}"}, "transition", "Hover, press, toggle"),
        "enter": tok({"duration": "{duration.base}", "delay": {"value": 0, "unit": "ms"},
                      "timingFunction": "{easing.decelerate}"}, "transition", "Elements appearing"),
        "exit": tok({"duration": "{duration.fast}", "delay": {"value": 0, "unit": "ms"},
                     "timingFunction": "{easing.accelerate}"}, "transition", "Elements leaving"),
        "move": tok({"duration": "{duration.slow}", "delay": {"value": 0, "unit": "ms"},
                     "timingFunction": "{easing.standard}"}, "transition", "Layout/position changes"),
    }

    # ---------------- themes
    picker = Picker()
    themes = {}
    for mode in ("light", "dark"):
        theme_tree = {"$schema": SCHEMA, "color": {"$type": "color", **build_theme(mode, ramps, anchor, cfg, picker, sec_anchor)}}
        theme_tree["elevation"] = elevation_tokens(elev, mode)
        themes[mode] = theme_tree

    meta = {"brand": brand.to_hex(False), "brandAnchorStep": anchor, "oklch": [round(bL, 3), round(bC, 3), round(bH, 1)],
            "density": density, "radius": radius, "motion": motion, "elevation": elev, "script": script,
            "fluidSizes": css_sizes, "roleCss": role_css}
    return prim, sem, themes, picker.checks, meta


def elevation_tokens(style: str, mode: str) -> dict:
    def sh(x, y, blur, spread, alpha_mul=1.0):
        return {"color": "{color.shadow}", "offsetX": dim(x), "offsetY": dim(y), "blur": dim(blur),
                "spread": dim(spread)}
    tree = {"$type": "shadow"}
    if style == "flat":
        for lvl in range(5):
            tree[str(lvl)] = tok(sh(0, 0, 0, 0))
        tree["$description"] = "Flat style: express depth with borders and surface colour, not shadows"
        return tree
    if style == "crisp":
        for lvl, off in enumerate((0, 2, 4, 6, 8)):
            tree[str(lvl)] = tok(sh(off, off, 0, 0))
        tree["$description"] = "Crisp offset shadows (neo-brutalist / print-like)"
        return tree
    specs = {0: [(0, 0, 0, 0)], 1: [(0, 1, 2, 0), (0, 1, 3, 0)], 2: [(0, 2, 4, -1), (0, 4, 8, -2)],
             3: [(0, 4, 8, -2), (0, 12, 24, -4)], 4: [(0, 8, 16, -4), (0, 24, 48, -8)]}
    for lvl, layers in specs.items():
        v = [sh(*l) for l in layers]
        tree[str(lvl)] = tok(v if len(v) > 1 else v[0])
    if mode == "dark":
        tree["$description"] = "In dark themes shadows read weakly; pair elevation with lighter surfaces"
    return tree


# ---------------------------------------------------------------------------
# resolution and exporters
# ---------------------------------------------------------------------------

def flatten(tree, prefix=()):
    out = {}
    for k, v in tree.items():
        if k.startswith("$"):
            continue
        if isinstance(v, dict) and "$value" in v:
            out[".".join(prefix + (k,))] = v
        elif isinstance(v, dict):
            out.update(flatten(v, prefix + (k,)))
    return out


_REF = re.compile(r"^\{([^{}]+)\}$")


def resolve(value, table, depth=0):
    if depth > 20:
        raise ValueError("alias depth exceeded")
    if isinstance(value, str):
        m = _REF.match(value)
        if m:
            target = table.get(m.group(1))
            if target is None:
                raise KeyError(m.group(1))
            return resolve(target["$value"], table, depth + 1)
        return value
    if isinstance(value, list):
        return [resolve(v, table, depth + 1) for v in value]
    if isinstance(value, dict):
        return {k: resolve(v, table, depth + 1) for k, v in value.items()}
    return value


def css_name(path: str) -> str:
    return "--" + path.replace(".", "-").replace("_", "-")


def css_value(path, token, table, use_vars=True):
    v = token["$value"]
    if isinstance(v, str) and _REF.match(v) and use_vars:
        return f"var({css_name(_REF.match(v).group(1))})"
    v = resolve(v, table)
    if path.startswith("font.tracking."):
        return f"{v:g}em"
    return to_css_literal(v, path, token)


def to_css_literal(v, path="", token=None):
    if isinstance(v, dict) and "colorSpace" in v:
        return parse_color(v).to_css()
    if isinstance(v, dict) and "unit" in v and "value" in v:
        if token and token.get("$extensions", {}).get(EXT, {}).get("css"):
            return token["$extensions"][EXT]["css"]
        val = v["value"]
        val = int(val) if float(val).is_integer() else val
        return "0" if val == 0 and v["unit"] in ("px", "rem") else f"{val}{v['unit']}"
    if isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v):
        return f"cubic-bezier({', '.join(str(x) for x in v)})"
    if isinstance(v, list) and v and all(isinstance(x, str) for x in v):
        return ", ".join(f'"{x}"' if (" " in x and not x.startswith("-")) else x for x in v)
    if isinstance(v, list) and v and isinstance(v[0], dict) and "offsetX" in v[0]:
        return ", ".join(shadow_css(s) for s in v)
    if isinstance(v, dict) and "offsetX" in v:
        return shadow_css(v)
    return str(v)


def shadow_css(s):
    parts = [to_css_literal(s[k]) for k in ("offsetX", "offsetY", "blur", "spread")]
    col = s["color"]
    c = to_css_literal(col) if not isinstance(col, str) else col
    return ("inset " if s.get("inset") else "") + " ".join(parts) + " " + c


def export_css(prim, sem, themes, meta) -> str:
    lines = ["/* Generated by ui-ux-design-engine/scripts/generate_tokens.py. Edit the config, not this file. */",
             ":root {", "  color-scheme: light dark;"]
    table = {}
    for t in (prim, sem, themes["light"]):
        table.update(flatten(t))
    p_flat, s_flat = flatten(prim), flatten(sem)
    for path, token in p_flat.items():
        lines.append(f"  {css_name(path)}: {css_value(path, token, table, use_vars=False)};")
    for path, token in s_flat.items():
        if token.get("$type", "") == "typography" or path.startswith("typography."):
            continue
        if path.startswith("motion."):
            v = token["$value"]
            lines.append(f"  {css_name(path)}: var({css_name(v['duration'][1:-1])}) "
                         f"var({css_name(v['timingFunction'][1:-1])});")
            continue
        lines.append(f"  {css_name(path)}: {css_value(path, token, table)};")
    for role, (fam, size, weight, lh, tr) in meta["roleCss"].items():
        famkey = {"body": "body", "heading": "heading", "mono": "mono"}[fam]
        fam_path = sem["typography"][role]["$value"]["fontFamily"][1:-1]
        lines += [f"  --type-{role}-family: var({css_name(fam_path)});",
                  f"  --type-{role}-size: var(--font-size-{size});",
                  f"  --type-{role}-weight: {weight};",
                  f"  --type-{role}-line-height: {lh};",
                  f"  --type-{role}-tracking: {tr:g}em;"]
        del famkey
    lines.append("}")

    def theme_block(selector, theme, indent="  "):
        out = [f"{indent[:-2]}{selector} {{"] if selector else []
        tab = dict(table)
        tab.update(flatten(theme))
        for path, token in flatten(theme).items():
            out.append(f"{indent}{css_name(path)}: {css_value(path, token, tab)};")
        if selector:
            out.append(f"{indent[:-2]}}}")
        return out

    lines.append("")
    lines += theme_block(":root, [data-theme=\"light\"]", themes["light"])
    lines.append("")
    lines += theme_block("[data-theme=\"dark\"]", themes["dark"])
    lines.append("")
    lines.append("@media (prefers-color-scheme: dark) {")
    lines += theme_block(":root:not([data-theme=\"light\"])", themes["dark"], "    ")
    lines.append("}")
    lines += ["", "@media (prefers-reduced-motion: reduce) {", "  :root {"]
    for k in DURATIONS["standard"]:
        if k != "instant":
            lines.append(f"    --duration-{k}: 0ms;")
    lines += ["  }", "}", ""]
    return "\n".join(lines)


def resolved_flat(prim, sem, theme) -> dict:
    table = {}
    for t in (prim, sem, theme):
        table.update(flatten(t))
    out = {}
    for path, token in table.items():
        try:
            out[path] = to_css_literal(resolve(token["$value"], table), path, token) \
                if not (isinstance(token["$value"], dict) and "fontFamily" in token["$value"]) \
                else {k: to_css_literal(resolve(v, table)) for k, v in token["$value"].items()}
        except KeyError as exc:
            out[path] = f"<unresolved {exc}>"
    return out


def export_scss(flat_light, flat_dark) -> str:
    lines = ["// Generated by ui-ux-design-engine. Raw (light theme) values; prefer the CSS custom properties at runtime."]
    for k, v in flat_light.items():
        if isinstance(v, dict):
            continue
        lines.append(f"${k.replace('.', '-').replace('_', '-')}: {v};")
    lines.append("\n$themes: (")
    for name, flat in (("light", flat_light), ("dark", flat_dark)):
        lines.append(f"  {name}: (")
        for k, v in flat.items():
            if k.startswith(("color.bg", "color.text", "color.border", "color.accent", "color.secondary", "color.focus", "color.status")):
                lines.append(f"    \"{k.replace('color.', '')}\": {v},")
        lines.append("  ),")
    lines.append(");\n")
    return "\n".join(lines)


def export_preview(css: str, name: str, has_secondary: bool) -> str:
    """One self-contained HTML page showing the palette in use, light and dark side by side.

    It is a colour review aid (screenshot it and look), not a design: hero, tinted bands, cards, buttons,
    badges and a gradient built only from the generated roles."""
    sec = "var(--color-secondary-default)" if has_secondary else "var(--color-accent-hover)"
    sec_on = "var(--color-secondary-on)" if has_secondary else "var(--color-text-on-accent)"
    sec_vivid = "var(--color-secondary-vivid)" if has_secondary else "var(--color-brand-300)"
    sec_sub = "var(--color-secondary-subtle)" if has_secondary else "var(--color-accent-subtle)"
    sec_sub_fg = "var(--color-secondary-subtle-fg)" if has_secondary else "var(--color-accent-subtle-fg)"
    sec_tint = "var(--color-bg-tint-secondary)" if has_secondary else "var(--color-bg-subtle)"
    frame = lambda theme: f"""
<section class="frame" data-theme="{theme}">
  <header class="bar"><b>{name}</b><span>Stays</span><span>Guides</span><span class="btn">Sign in</span></header>
  <div class="hero">
    <div class="blob" aria-hidden="true"></div>
    <p class="eyebrow">{theme} theme</p>
    <h1>Find the place you will love next</h1>
    <p class="lede">Colour roles in context: tinted bands, cards, buttons and a brand gradient, all from the generated tokens.</p>
    <p><span class="btn primary">Start exploring</span> <span class="btn second">Add a listing</span> <span class="btn ghost">Learn more</span></p>
  </div>
  <div class="band tint">
    <div class="cards">
      <div class="card"><span class="badge a">New</span><h3>Old Town stay</h3><p>Primary text on a surface card with a subtle border.</p><a>Read more</a></div>
      <div class="card"><span class="badge b">Popular</span><h3>Harbour dinner</h3><p>Secondary text keeps 4.5:1 on every surface.</p><a>Read more</a></div>
      <div class="card"><span class="badge a">Verified</span><h3>Garden studio</h3><p>Links use accent text, not the vivid fill.</p><a>Read more</a></div>
    </div>
  </div>
  <div class="band tint2"><h2>A second band</h2><p>Alternating tints add colour without touching contrast.</p></div>
  <div class="band strong"><h2>Strong tint call to action</h2><span class="btn primary">Book now</span></div>
</section>"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} - colour preview</title>
<style>
{css}
*{{box-sizing:border-box}} body{{margin:0;font:15px/1.5 system-ui,sans-serif;background:#8884;padding:16px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
.frame{{background:var(--color-bg-canvas);color:var(--color-text-primary);border-radius:12px;overflow:hidden;border:1px solid var(--color-border-default)}}
.bar{{display:flex;gap:18px;align-items:center;padding:12px 20px;background:var(--color-bg-surface);border-bottom:1px solid var(--color-border-subtle)}}
.bar b{{margin-inline-end:auto;color:var(--color-accent-text)}} .bar span{{color:var(--color-text-secondary)}}
.hero{{position:relative;padding:36px 24px;background:linear-gradient(135deg,color-mix(in oklch,var(--color-accent-vivid) 22%,var(--color-bg-canvas)),color-mix(in oklch,{sec_vivid} 22%,var(--color-bg-canvas)));overflow:hidden}}
.blob{{position:absolute;inset-inline-end:-40px;inset-block-start:-40px;width:200px;height:200px;border-radius:50%;background:linear-gradient(135deg,var(--color-accent-vivid),{sec_vivid});opacity:.9}}
.eyebrow{{margin:0;color:var(--color-accent-text);font-weight:600;text-transform:uppercase;font-size:12px;letter-spacing:.06em}}
h1{{font-size:30px;line-height:1.15;margin:6px 0 10px;max-width:16ch}} h2{{margin:0 0 6px}} h3{{margin:8px 0 4px}}
.lede{{color:var(--color-text-secondary);max-width:42ch}}
.btn{{display:inline-block;padding:9px 16px;border-radius:8px;font-weight:600;font-size:14px}}
.bar .btn{{border:1px solid var(--color-border-control);color:var(--color-text-primary)}}
.primary{{background:var(--color-accent-default);color:var(--color-text-on-accent)}}
.second{{background:{sec};color:{sec_on}}} .ghost{{border:1px solid var(--color-border-control);color:var(--color-text-primary)}}
.band{{padding:24px}} .tint{{background:var(--color-bg-tint)}} .tint2{{background:{sec_tint}}}
.strong{{background:var(--color-bg-tint-strong);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}
.card{{background:var(--color-bg-surface);border:1px solid var(--color-border-default);border-radius:10px;padding:14px}}
.card p{{margin:0 0 6px;color:var(--color-text-secondary);font-size:13px}} .card a{{color:var(--color-accent-text);font-weight:600;font-size:13px}}
.badge{{font-size:11px;font-weight:700;padding:2px 8px;border-radius:99px}}
.badge.a{{background:var(--color-accent-subtle);color:var(--color-accent-subtle-fg)}} .badge.b{{background:{sec_sub};color:{sec_sub_fg}}}
.tint2 p{{color:var(--color-text-secondary);margin:0}}
</style></head><body><div class="grid">{frame("light")}{frame("dark")}</div></body></html>"""


def export_js(flat_light, flat_dark) -> str:
    return ("// Generated by ui-ux-design-engine. Resolved values per theme.\n"
            f"export const light = {json.dumps(flat_light, indent=2, ensure_ascii=False)};\n\n"
            f"export const dark = {json.dumps(flat_dark, indent=2, ensure_ascii=False)};\n\n"
            "export default { light, dark };\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="JSON config file")
    ap.add_argument("--preset", help="style preset id from assets/visual-references/style-presets.json")
    ap.add_argument("--list-presets", action="store_true")
    ap.add_argument("--brand", help="brand colour (any CSS colour syntax)")
    ap.add_argument("--name")
    ap.add_argument("--radius", help="sharp | soft | round | <px>")
    ap.add_argument("--density", choices=["compact", "comfortable", "spacious"])
    ap.add_argument("--scale-ratio", type=float)
    ap.add_argument("--base-size", type=float)
    ap.add_argument("--script", choices=["latin", "arabic", "cjk"],
                    help="adjust line-height/tracking for the primary writing system (arabic covers Persian)")
    ap.add_argument("--motion", choices=["minimal", "standard", "expressive"])
    ap.add_argument("--secondary", help="second brand colour (any CSS colour syntax); adds secondary.* roles")
    ap.add_argument("--scheme", choices=list(SCHEMES),
                    help="derive the secondary colour from the brand hue: analogous (+30deg), split (+150), "
                         "triad (+120) or complementary (+180)")
    ap.add_argument("--preview", metavar="FILE.html",
                    help="also write a colour preview page (hero, tinted bands, cards, buttons, light and dark) "
                         "to screenshot and review")
    ap.add_argument("--vibrance", choices=list(VIBRANCE),
                    help="muted | balanced (default, original output) | vivid: ramp chroma and neutral tint")
    ap.add_argument("--elevation", choices=["soft", "crisp", "flat"])
    ap.add_argument("--no-fluid", action="store_true", help="disable fluid clamp() type sizes")
    ap.add_argument("--out", default="design-tokens", help="output directory (default ./design-tokens)")
    ap.add_argument("--formats", default="dtcg,css,scss,js,flat",
                    help="comma list of dtcg,css,scss,js,flat (default all)")
    ap.add_argument("--json", action="store_true", help="print a JSON summary")
    args = ap.parse_args(argv)

    presets = load_presets()
    if args.list_presets:
        for pid, p in presets.items():
            print(f"{pid:18} {p.get('label', '')} - {p.get('summary', '')}")
        return EXIT_OK

    cfg = copy.deepcopy(DEFAULTS)
    file_cfg = load_json(args.config) if args.config else {}
    if not isinstance(file_cfg, dict):
        die("config must be a JSON object")
    preset_id = args.preset or file_cfg.get("preset")
    if preset_id:
        if preset_id not in presets:
            die(f"unknown preset {preset_id!r}; available: {', '.join(sorted(presets)) or 'none'}")
        cfg = deep_merge(cfg, presets[preset_id].get("tokens", {}))
    cfg = deep_merge(cfg, file_cfg)
    if args.brand:
        cfg["color"]["brand"] = args.brand
    if args.secondary:
        cfg["color"]["secondary"] = args.secondary
    if args.scheme:
        cfg["color"]["scheme"] = args.scheme
    if args.vibrance:
        cfg["color"]["vibrance"] = args.vibrance
    if args.name:
        cfg["name"] = args.name
    if args.radius:
        cfg["shape"]["radius"] = float(args.radius) if re.fullmatch(r"\d+(\.\d+)?", args.radius) else args.radius
    for flag, path in ((args.density, ("spacing", "density")), (args.scale_ratio, ("typography", "scaleRatio")),
                       (args.base_size, ("typography", "baseSize")), (args.script, ("typography", "script")),
                       (args.motion, ("motion", "style")), (args.elevation, ("elevation", "style"))):
        if flag is not None:
            cfg[path[0]][path[1]] = flag
    if args.no_fluid:
        cfg["typography"]["fluid"] = False

    formats = {f.strip() for f in args.formats.split(",") if f.strip()}
    bad = formats - {"dtcg", "css", "scss", "js", "flat"}
    if bad:
        die(f"unknown format(s): {', '.join(sorted(bad))}")

    prim, sem, themes, checks, meta = build(cfg)
    os.makedirs(args.out, exist_ok=True)
    written = []

    def w(name, content):
        path = os.path.join(args.out, name)
        if isinstance(content, str):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
        else:
            write_json(path, content)
        written.append(path)

    if "dtcg" in formats:
        w("tokens.primitives.json", prim)
        w("tokens.semantic.json", sem)
        w("tokens.theme.light.json", themes["light"])
        w("tokens.theme.dark.json", themes["dark"])
    flat_light, flat_dark = resolved_flat(prim, sem, themes["light"]), resolved_flat(prim, sem, themes["dark"])
    if "css" in formats:
        w("tokens.css", export_css(prim, sem, themes, meta))
    if "scss" in formats:
        w("_tokens.scss", export_scss(flat_light, flat_dark))
    if args.preview:
        pv = export_preview(export_css(prim, sem, themes, meta), cfg["name"], "secondary" in prim["color"])
        os.makedirs(os.path.dirname(os.path.abspath(args.preview)), exist_ok=True)
        with open(args.preview, "w", encoding="utf-8") as fh:
            fh.write(pv)
        written.append(args.preview)
    if "js" in formats:
        w("tokens.js", export_js(flat_light, flat_dark))
    if "flat" in formats:
        w("tokens.flat.json", {"light": flat_light, "dark": flat_dark})
    failed = [c for c in checks if not c["pass"] and not c.get("advisory")]
    advisories = [c for c in checks if not c["pass"] and c.get("advisory")]
    report = {"tool": "generate_tokens", "config": cfg, "meta": {k: v for k, v in meta.items() if k != "roleCss"},
              "checks": checks, "summary": {"checks": len(checks), "failed": len(failed), "advisories": len(advisories)}, "files": written}
    w("contrast-report.json", {k: v for k, v in report.items() if k != "files"})

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Generated {len(written)} files in {args.out}/ for '{cfg['name']}' "
              f"(brand {meta['brand']} anchored at brand.{meta['brandAnchorStep']}).")
        print(f"Contrast checks: {len(checks) - len(failed)}/{len(checks)} pass.")
        for c in advisories:
            print(f"  ADVISORY {c['role']}: {c['ratio']}:1 - {c['note']}")
        for c in failed:
            print(f"  FAIL {c['role']}: {c['token']} vs {c['against']} = {c['ratio']}:1 (needs {c['required']}:1)")
        if failed:
            print("Adjust the brand/status colours or canvas setting; unmet pairs must not be used for text.")
    return EXIT_FINDINGS if failed else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
