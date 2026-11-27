"""Color utilities shared by the ui-ux-design-engine Python tools.

Standard library only. Implements:
  * CSS color parsing (hex, rgb[a](), hsl[a](), oklch(), oklab(), a subset of named colors,
    and DTCG 2025.10 color objects)
  * sRGB <-> linear sRGB <-> OKLab <-> OKLCH conversion
  * WCAG 2.x relative luminance and contrast ratio
  * Alpha compositing
  * Color-vision-deficiency simulation (Machado, Oliveira & Fernandes 2009, severity 1.0,
    applied in linear sRGB) plus achromatopsia (luminance only)
  * Perceptual distance (Euclidean distance in OKLab, scaled x100)
  * Gamut mapping by chroma reduction in OKLCH
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

__all__ = [
    "Color", "parse_color", "ColorParseError", "contrast_ratio", "relative_luminance",
    "composite", "simulate_cvd", "delta_e_ok", "oklch_to_color", "CVD_TYPES",
    "wcag_thresholds", "adjust_for_contrast",
]


class ColorParseError(ValueError):
    """Raised when a string cannot be parsed as a supported CSS color."""


@dataclass(frozen=True)
class Color:
    """An sRGB color with channels in [0, 1] and alpha in [0, 1]."""

    r: float
    g: float
    b: float
    a: float = 1.0

    # ---- serialisation -------------------------------------------------
    def to_hex(self, include_alpha: bool | None = None) -> str:
        def c(v: float) -> str:
            return f"{round(_clamp01(v) * 255):02x}"
        out = "#" + c(self.r) + c(self.g) + c(self.b)
        if include_alpha or (include_alpha is None and self.a < 1):
            out += c(self.a)
        return out

    def to_rgb255(self) -> tuple[int, int, int]:
        return tuple(round(_clamp01(v) * 255) for v in (self.r, self.g, self.b))  # type: ignore

    def to_dtcg(self) -> dict:
        """DTCG 2025.10 color object (srgb colour space with hex fallback)."""
        obj = {
            "colorSpace": "srgb",
            "components": [round(_clamp01(v), 4) for v in (self.r, self.g, self.b)],
            "hex": self.to_hex(include_alpha=False),
        }
        if self.a < 1:
            obj["alpha"] = round(self.a, 4)
        return obj

    def to_css(self) -> str:
        if self.a >= 1:
            return self.to_hex(include_alpha=False)
        r, g, b = self.to_rgb255()
        return f"rgb({r} {g} {b} / {round(self.a, 3)})"

    # ---- colour spaces -------------------------------------------------
    def to_linear(self) -> tuple[float, float, float]:
        return (_srgb_to_linear(self.r), _srgb_to_linear(self.g), _srgb_to_linear(self.b))

    def to_oklab(self) -> tuple[float, float, float]:
        return _linear_to_oklab(*self.to_linear())

    def to_oklch(self) -> tuple[float, float, float]:
        L, a, b = self.to_oklab()
        C = math.hypot(a, b)
        H = math.degrees(math.atan2(b, a)) % 360 if C > 1e-6 else 0.0
        return (L, C, H)

    def to_hsl(self) -> tuple[float, float, float]:
        r, g, b = self.r, self.g, self.b
        mx, mn = max(r, g, b), min(r, g, b)
        l = (mx + mn) / 2
        if mx == mn:
            return (0.0, 0.0, l)
        d = mx - mn
        s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
        if mx == r:
            h = (g - b) / d + (6 if g < b else 0)
        elif mx == g:
            h = (b - r) / d + 2
        else:
            h = (r - g) / d + 4
        return (h * 60, s, l)

    def luminance(self) -> float:
        return relative_luminance(self)


# ---------------------------------------------------------------------------
# Low-level conversions
# ---------------------------------------------------------------------------

def _clamp01(v: float) -> float:
    return 0.0 if v < 0 else 1.0 if v > 1 else v


def _srgb_to_linear(c: float) -> float:
    c = _clamp01(c)
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    if c <= 0.0031308:
        return 12.92 * c
    return 1.055 * (c ** (1 / 2.4)) - 0.055 if c > 0 else 12.92 * c


def _linear_to_oklab(r: float, g: float, b: float) -> tuple[float, float, float]:
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def _oklab_to_linear(L: float, a: float, b: float) -> tuple[float, float, float]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def _in_gamut(lin: tuple[float, float, float], eps: float = 1e-5) -> bool:
    return all(-eps <= c <= 1 + eps for c in lin)


def oklch_to_color(L: float, C: float, H: float, alpha: float = 1.0, gamut_map: bool = True) -> Color:
    """Convert OKLCH to sRGB. If out of gamut, reduce chroma (binary search) keeping L and H."""
    L = max(0.0, min(1.0, L))

    def lin_for(c: float):
        hr = math.radians(H)
        return _oklab_to_linear(L, c * math.cos(hr), c * math.sin(hr))

    lin = lin_for(C)
    if gamut_map and not _in_gamut(lin):
        lo, hi = 0.0, C
        for _ in range(30):
            mid = (lo + hi) / 2
            if _in_gamut(lin_for(mid)):
                lo = mid
            else:
                hi = mid
        lin = lin_for(lo)
    r, g, b = (_clamp01(_linear_to_srgb(_clamp01(c))) for c in lin)
    return Color(r, g, b, alpha)


def _hsl_to_color(h: float, s: float, l: float, a: float = 1.0) -> Color:
    h = (h % 360) / 360
    if s == 0:
        return Color(l, l, l, a)

    def hue2rgb(p, q, t):
        t %= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return Color(hue2rgb(p, q, h + 1 / 3), hue2rgb(p, q, h), hue2rgb(p, q, h - 1 / 3), a)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

NAMED_COLORS = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
    "yellow": "#ffff00", "orange": "#ffa500", "purple": "#800080", "gray": "#808080", "grey": "#808080",
    "silver": "#c0c0c0", "maroon": "#800000", "navy": "#000080", "teal": "#008080", "olive": "#808000",
    "lime": "#00ff00", "aqua": "#00ffff", "cyan": "#00ffff", "fuchsia": "#ff00ff", "magenta": "#ff00ff",
    "pink": "#ffc0cb", "violet": "#ee82ee", "indigo": "#4b0082", "gold": "#ffd700", "crimson": "#dc143c",
    "coral": "#ff7f50", "tomato": "#ff6347", "salmon": "#fa8072", "khaki": "#f0e68c", "beige": "#f5f5dc",
    "ivory": "#fffff0", "lavender": "#e6e6fa", "plum": "#dda0dd", "orchid": "#da70d6", "tan": "#d2b48c",
    "brown": "#a52a2a", "chocolate": "#d2691e", "skyblue": "#87ceeb", "steelblue": "#4682b4",
    "royalblue": "#4169e1", "dodgerblue": "#1e90ff", "deepskyblue": "#00bfff", "slategray": "#708090",
    "slategrey": "#708090", "darkgray": "#a9a9a9", "darkgrey": "#a9a9a9", "lightgray": "#d3d3d3",
    "lightgrey": "#d3d3d3", "gainsboro": "#dcdcdc", "whitesmoke": "#f5f5f5", "dimgray": "#696969",
    "dimgrey": "#696969", "blueviolet": "#8a2be2", "mediumpurple": "#9370db", "rebeccapurple": "#663399",
    "darkviolet": "#9400d3", "darkorchid": "#9932cc", "mediumslateblue": "#7b68ee", "slateblue": "#6a5acd",
    "darkslateblue": "#483d8b", "hotpink": "#ff69b4", "deeppink": "#ff1493", "firebrick": "#b22222",
    "darkred": "#8b0000", "seagreen": "#2e8b57", "forestgreen": "#228b22", "darkgreen": "#006400",
    "limegreen": "#32cd32", "springgreen": "#00ff7f", "turquoise": "#40e0d0", "darkcyan": "#008b8b",
    "midnightblue": "#191970", "darkblue": "#00008b", "mediumblue": "#0000cd", "cornflowerblue": "#6495ed",
    "transparent": "#00000000",
}

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?"
_FUNC_RE = re.compile(r"^(rgba?|hsla?|oklch|oklab)\((.*)\)$", re.I)


def _parse_number(tok: str, pct_scale: float = 1.0) -> float:
    tok = tok.strip()
    if tok.lower() == "none":
        return 0.0
    if tok.endswith("%"):
        return float(tok[:-1]) / 100 * pct_scale
    return float(tok)


def _parse_hue(tok: str) -> float:
    tok = tok.strip().lower()
    if tok == "none":
        return 0.0
    for unit, factor in (("deg", 1.0), ("grad", 0.9), ("rad", 180 / math.pi), ("turn", 360.0)):
        if tok.endswith(unit):
            return float(tok[: -len(unit)]) * factor
    return float(tok)


def _split_args(body: str) -> tuple[list[str], str | None]:
    body = body.strip()
    alpha = None
    if "/" in body:
        body, alpha = body.split("/", 1)
        alpha = alpha.strip()
    parts = [p for p in re.split(r"[\s,]+", body.strip()) if p]
    if alpha is None and len(parts) == 4:  # legacy comma syntax with alpha
        alpha = parts.pop()
    return parts, alpha


def parse_color(value) -> Color:
    """Parse a CSS color string or a DTCG color object into a Color."""
    if isinstance(value, Color):
        return value
    if isinstance(value, dict):
        return _parse_dtcg(value)
    if not isinstance(value, str):
        raise ColorParseError(f"unsupported color value: {value!r}")
    s = value.strip().lower()
    if not s:
        raise ColorParseError("empty color")
    if s in NAMED_COLORS:
        s = NAMED_COLORS[s]
    if s.startswith("#"):
        h = s[1:]
        if not re.fullmatch(r"[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8}", h):
            raise ColorParseError(f"invalid hex color: {value!r}")
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return Color(r, g, b, a)
    m = _FUNC_RE.match(s)
    if not m:
        raise ColorParseError(f"unsupported color syntax: {value!r}")
    fn, body = m.group(1), m.group(2)
    parts, alpha_tok = _split_args(body)
    if len(parts) != 3:
        raise ColorParseError(f"expected 3 channels in {value!r}")
    try:
        a = _parse_number(alpha_tok, 1.0) if alpha_tok is not None else 1.0
        if fn.startswith("rgb"):
            ch = [(_parse_number(p, 255.0)) / 255 for p in parts]
            return Color(*(_clamp01(c) for c in ch), _clamp01(a))
        if fn.startswith("hsl"):
            h = _parse_hue(parts[0])
            sat = _parse_number(parts[1] if parts[1].endswith("%") else parts[1] + "%", 1.0)
            light = _parse_number(parts[2] if parts[2].endswith("%") else parts[2] + "%", 1.0)
            return _hsl_to_color(h, _clamp01(sat), _clamp01(light), _clamp01(a))
        if fn == "oklch":
            L = _parse_number(parts[0], 1.0)
            C = _parse_number(parts[1], 0.4)
            H = _parse_hue(parts[2])
            return oklch_to_color(L, C, H, _clamp01(a))
        if fn == "oklab":
            L = _parse_number(parts[0], 1.0)
            A = _parse_number(parts[1], 0.4)
            B = _parse_number(parts[2], 0.4)
            lin = _oklab_to_linear(L, A, B)
            return Color(*(_clamp01(_linear_to_srgb(_clamp01(c))) for c in lin), _clamp01(a))
    except ValueError as exc:
        raise ColorParseError(f"invalid number in {value!r}: {exc}") from exc
    raise ColorParseError(f"unsupported color syntax: {value!r}")


def _parse_dtcg(obj: dict) -> Color:
    space = obj.get("colorSpace")
    comps = obj.get("components")
    alpha = obj.get("alpha", 1.0)
    if alpha is None:
        alpha = 1.0
    if not isinstance(comps, list) or len(comps) != 3:
        if isinstance(obj.get("hex"), str):
            return parse_color(obj["hex"])
        raise ColorParseError("DTCG color requires 3 components")
    comps = [0.0 if c == "none" else c for c in comps]
    if space == "srgb":
        return Color(*(float(c) for c in comps), float(alpha))
    if space == "srgb-linear":
        return Color(*(_linear_to_srgb(float(c)) for c in comps), float(alpha))
    if space == "oklch":
        return oklch_to_color(float(comps[0]), float(comps[1]), float(comps[2]), float(alpha))
    if space == "oklab":
        lin = _oklab_to_linear(*(float(c) for c in comps))
        return Color(*(_clamp01(_linear_to_srgb(_clamp01(c))) for c in lin), float(alpha))
    if space == "hsl":
        return _hsl_to_color(float(comps[0]), float(comps[1]) / 100, float(comps[2]) / 100, float(alpha))
    if isinstance(obj.get("hex"), str):  # unsupported space: use the mandatory-ish fallback
        return parse_color(obj["hex"])
    raise ColorParseError(f"unsupported DTCG colorSpace {space!r} without hex fallback")


# ---------------------------------------------------------------------------
# WCAG contrast
# ---------------------------------------------------------------------------

def relative_luminance(c: Color) -> float:
    r, g, b = c.to_linear()
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def composite(fg: Color, bg: Color) -> Color:
    """Alpha-composite fg over bg (bg assumed opaque; if not, composited over white first)."""
    if bg.a < 1:
        bg = composite(bg, Color(1, 1, 1, 1))
    a = fg.a
    return Color(fg.r * a + bg.r * (1 - a), fg.g * a + bg.g * (1 - a), fg.b * a + bg.b * (1 - a), 1.0)


def contrast_ratio(fg: Color, bg: Color) -> float:
    """WCAG 2.x contrast ratio, compositing translucent foregrounds over the background."""
    if bg.a < 1:
        bg = composite(bg, Color(1, 1, 1, 1))
    if fg.a < 1:
        fg = composite(fg, bg)
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def wcag_thresholds(kind: str = "normal", level: str = "AA") -> float:
    """Minimum ratio for text size/kind at a WCAG level.

    kind: 'normal' text, 'large' text (>= 24px regular or >= 18.66px bold), or 'ui'
    (non-text UI components and graphical objects, SC 1.4.11, AA only).
    """
    level = level.upper()
    kind = kind.lower()
    if kind == "ui":
        return 3.0
    if level == "AAA":
        return 4.5 if kind == "large" else 7.0
    return 3.0 if kind == "large" else 4.5


def adjust_for_contrast(fg: Color, bg: Color, target: float, max_steps: int = 200) -> Color | None:
    """Move fg's OKLCH lightness away from bg until target contrast is met. Returns None if impossible."""
    if contrast_ratio(fg, bg) >= target:
        return fg
    L, C, H = fg.to_oklch()
    bgL = bg.to_oklch()[0]
    directions = [-1, 1] if bgL > 0.5 else [1, -1]
    best = None
    for direction in directions:
        for i in range(1, max_steps + 1):
            nl = L + direction * i * 0.005
            if nl < 0 or nl > 1:
                break
            cand = oklch_to_color(nl, C, H, fg.a)
            if contrast_ratio(cand, bg) >= target:
                dist = abs(nl - L)
                if best is None or dist < best[0]:
                    best = (dist, cand)
                break
    return best[1] if best else None


# ---------------------------------------------------------------------------
# Colour-vision deficiency simulation and perceptual distance
# ---------------------------------------------------------------------------

_MACHADO = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
CVD_TYPES = ("protanopia", "deuteranopia", "tritanopia", "achromatopsia")


def simulate_cvd(c: Color, kind: str) -> Color:
    lin = c.to_linear()
    if kind == "achromatopsia":
        y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
        v = _linear_to_srgb(y)
        return Color(v, v, v, c.a)
    if kind not in _MACHADO:
        raise ValueError(f"unknown CVD type {kind!r}; expected one of {CVD_TYPES}")
    m = _MACHADO[kind]
    out = [sum(m[i][j] * lin[j] for j in range(3)) for i in range(3)]
    return Color(*(_clamp01(_linear_to_srgb(_clamp01(v))) for v in out), c.a)


def delta_e_ok(c1: Color, c2: Color) -> float:
    """Euclidean distance in OKLab, scaled by 100 (roughly: < 2 imperceptible, > 10 clearly distinct)."""
    a, b = c1.to_oklab(), c2.to_oklab()
    return math.dist(a, b) * 100
