#!/usr/bin/env python3
"""WCAG 2.x contrast checking, colour-vision-deficiency (CVD) review, and contrast fixes.

Subcommands
  pair FG BG            Check one foreground/background pair.
  batch --pairs FILE    Check many pairs from a JSON file:
                          [{"name": "body", "fg": "#222", "bg": "#fff", "kind": "normal"}, ...]
                        kind is one of normal | large | ui (default normal).
  palette C1 C2 ...     Check a categorical palette (charts, tags, status colours): pairwise
                        perceptual distance in normal vision and under protanopia, deuteranopia,
                        tritanopia and achromatopsia, plus 3:1 contrast against a background
                        (WCAG SC 1.4.11 non-text contrast).
  suggest FG BG         Find the nearest foreground (OKLCH lightness change only) meeting a target.

Colours accept hex, rgb(), hsl(), oklch(), oklab() and common named colours. Translucent
foregrounds are composited over the background before measuring.

Exit codes: 0 all checks pass, 1 at least one check fails, 2 usage/input error.

Examples
  python3 scripts/check_contrast.py pair "#6b7280" "#ffffff"
  python3 scripts/check_contrast.py pair "oklch(0.62 0.19 255)" white --kind ui --level AA
  python3 scripts/check_contrast.py batch --pairs pairs.json --json
  python3 scripts/check_contrast.py palette "#1f77b4" "#ff7f0e" "#2ca02c" "#d62728" --background "#fff"
  python3 scripts/check_contrast.py suggest "#8a8a8a" "#ffffff" --target 4.5

Note: WCAG 2.x contrast is a minimum, not a readability guarantee. Thin weights, small sizes,
and busy backgrounds need visual review even when ratios pass.
"""
from __future__ import annotations

import argparse
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.colorlib import (CVD_TYPES, ColorParseError, adjust_for_contrast, composite,  # noqa: E402
                          contrast_ratio, delta_e_ok, parse_color, simulate_cvd, wcag_thresholds)
from lib.common import EXIT_FINDINGS, EXIT_OK, EXIT_USAGE, die, emit, load_json  # noqa: E402


def _color(value: str, label: str):
    try:
        return parse_color(value)
    except ColorParseError as exc:
        die(f"{label}: {exc}")


def check_pair(fg_s, bg_s, kind="normal", level="AA", cvd=False, name=None) -> dict:
    if kind not in ("normal", "large", "ui"):
        die(f"invalid kind {kind!r}; use normal, large or ui")
    fg, bg = _color(fg_s, "foreground"), _color(bg_s, "background")
    ratio = contrast_ratio(fg, bg)
    target = wcag_thresholds(kind, level)
    res = {
        "name": name, "fg": fg_s, "bg": bg_s, "kind": kind, "level": level.upper(),
        "ratio": round(ratio, 2), "required": target, "pass": ratio >= target,
        "aa_normal": ratio >= 4.5, "aa_large": ratio >= 3.0, "aaa_normal": ratio >= 7.0,
        "aaa_large": ratio >= 4.5, "ui_components": ratio >= 3.0,
    }
    if fg.a < 1:
        res["note"] = "foreground is translucent; measured after compositing over the background"
    if cvd:
        flat_fg = composite(fg, bg) if fg.a < 1 else fg
        res["cvd"] = {
            t: round(contrast_ratio(simulate_cvd(flat_fg, t), simulate_cvd(bg, t)), 2) for t in CVD_TYPES
        }
    if not res["pass"]:
        fix = adjust_for_contrast(fg, bg, target)
        res["suggestion"] = fix.to_css() if fix else None
    return res


def human_pairs(result: dict) -> str:
    lines = []
    for r in result["results"]:
        mark = "PASS" if r["pass"] else "FAIL"
        label = f"{r['name']}: " if r.get("name") else ""
        lines.append(f"[{mark}] {label}{r['fg']} on {r['bg']}  ratio {r['ratio']}:1  "
                     f"(needs {r['required']}:1 for {r['kind']} text at {r['level']})"
                     if r["kind"] != "ui" else
                     f"[{mark}] {label}{r['fg']} on {r['bg']}  ratio {r['ratio']}:1  "
                     f"(needs 3:1 for UI components/graphics)")
        if r.get("note"):
            lines.append(f"       note: {r['note']}")
        if r.get("cvd"):
            lines.append("       under CVD: " + ", ".join(f"{k} {v}:1" for k, v in r["cvd"].items()))
        if not r["pass"]:
            sug = r.get("suggestion")
            lines.append(f"       suggestion: {sug} (lightness-only adjustment)" if sug else
                         "       suggestion: no lightness-only fix found; change the background")
    s = result["summary"]
    lines.append(f"\n{s['passed']}/{s['total']} pairs pass.")
    return "\n".join(lines)


def check_palette(colors, background, min_delta, level_ui=True) -> dict:
    parsed = [(c, _color(c, "palette colour")) for c in colors]
    bg = _color(background, "background") if background else None
    if len(parsed) < 2:
        die("palette needs at least two colours")
    issues, pairs = [], []
    for (n1, c1), (n2, c2) in itertools.combinations(parsed, 2):
        entry = {"a": n1, "b": n2, "normal": round(delta_e_ok(c1, c2), 1)}
        for t in CVD_TYPES:
            entry[t] = round(delta_e_ok(simulate_cvd(c1, t), simulate_cvd(c2, t)), 1)
        pairs.append(entry)
        for vision in ("normal", "protanopia", "deuteranopia", "tritanopia"):
            if entry[vision] < min_delta:
                issues.append({"type": "indistinct", "vision": vision, "a": n1, "b": n2,
                               "delta": entry[vision], "min": min_delta})
    bg_results = []
    if bg is not None:
        for n, c in parsed:
            ratio = round(contrast_ratio(c, bg), 2)
            ok = ratio >= 3.0
            bg_results.append({"color": n, "ratio": ratio, "pass": ok})
            if not ok and level_ui:
                issues.append({"type": "low-contrast", "color": n, "ratio": ratio, "min": 3.0})
    return {
        "tool": "check_contrast", "mode": "palette", "background": background,
        "min_delta": min_delta, "pairs": pairs, "background_contrast": bg_results, "issues": issues,
        "pass": not issues,
        "advice": ("Colour alone must not carry meaning (WCAG 1.4.1). Pair categorical colours with "
                   "direct labels, shapes, patterns or position. Achromatopsia distances are reported "
                   "for information; most palettes cannot separate 6+ hues by lightness alone."),
    }


def human_palette(r: dict) -> str:
    lines = [f"Palette check (min perceptual distance {r['min_delta']}, OKLab x100)"]
    for p in r["pairs"]:
        flag = "" if min(p["normal"], p["protanopia"], p["deuteranopia"], p["tritanopia"]) >= r["min_delta"] else "  <-- too similar"
        lines.append(f"  {p['a']} vs {p['b']}: normal {p['normal']}, prot {p['protanopia']}, "
                     f"deut {p['deuteranopia']}, trit {p['tritanopia']}, achro {p['achromatopsia']}{flag}")
    for b in r["background_contrast"]:
        lines.append(f"  {b['color']} vs background: {b['ratio']}:1 {'ok' if b['pass'] else 'FAIL (<3:1)'}")
    lines.append("PASS" if r["pass"] else f"FAIL: {len(r['issues'])} issue(s)")
    lines.append(r["advice"])
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("pair", help="check one pair")
    p.add_argument("fg"); p.add_argument("bg")
    p.add_argument("--kind", default="normal", choices=["normal", "large", "ui"])
    p.add_argument("--level", default="AA", choices=["AA", "AAA", "aa", "aaa"])
    p.add_argument("--cvd", action="store_true", help="also report ratios under simulated CVD")
    p.add_argument("--json", action="store_true"); p.add_argument("--out")

    b = sub.add_parser("batch", help="check pairs from a JSON file")
    b.add_argument("--pairs", required=True)
    b.add_argument("--level", default="AA", choices=["AA", "AAA", "aa", "aaa"])
    b.add_argument("--cvd", action="store_true")
    b.add_argument("--json", action="store_true"); b.add_argument("--out")

    pl = sub.add_parser("palette", help="check a categorical palette")
    pl.add_argument("colors", nargs="+")
    pl.add_argument("--background", default=None)
    pl.add_argument("--min-delta", type=float, default=8.0,
                    help="minimum OKLab distance x100 between any two colours (default 8)")
    pl.add_argument("--json", action="store_true"); pl.add_argument("--out")

    sg = sub.add_parser("suggest", help="suggest a compliant foreground")
    sg.add_argument("fg"); sg.add_argument("bg")
    sg.add_argument("--target", type=float, default=4.5)
    sg.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)

    if args.cmd == "pair":
        r = check_pair(args.fg, args.bg, args.kind, args.level, args.cvd)
        result = {"tool": "check_contrast", "mode": "pair", "results": [r],
                  "summary": {"total": 1, "passed": int(r["pass"]), "failed": int(not r["pass"])}}
        emit(result, args.json, human_pairs, args.out)
        return EXIT_OK if r["pass"] else EXIT_FINDINGS

    if args.cmd == "batch":
        data = load_json(args.pairs)
        if isinstance(data, dict) and "pairs" in data:
            data = data["pairs"]
        if not isinstance(data, list) or not data:
            die("pairs file must be a non-empty JSON array (or an object with a 'pairs' array)")
        results = []
        for i, item in enumerate(data):
            if not isinstance(item, dict) or "fg" not in item or "bg" not in item:
                die(f"pair #{i} must be an object with 'fg' and 'bg'")
            results.append(check_pair(item["fg"], item["bg"], item.get("kind", "normal"),
                                      item.get("level", args.level), args.cvd, item.get("name")))
        passed = sum(r["pass"] for r in results)
        result = {"tool": "check_contrast", "mode": "batch", "results": results,
                  "summary": {"total": len(results), "passed": passed, "failed": len(results) - passed}}
        emit(result, args.json, human_pairs, args.out)
        return EXIT_OK if passed == len(results) else EXIT_FINDINGS

    if args.cmd == "palette":
        r = check_palette(args.colors, args.background, args.min_delta)
        emit(r, args.json, human_palette, args.out)
        return EXIT_OK if r["pass"] else EXIT_FINDINGS

    if args.cmd == "suggest":
        fg, bg = _color(args.fg, "foreground"), _color(args.bg, "background")
        before = contrast_ratio(fg, bg)
        fix = adjust_for_contrast(fg, bg, args.target)
        result = {"tool": "check_contrast", "mode": "suggest", "fg": args.fg, "bg": args.bg,
                  "target": args.target, "ratio_before": round(before, 2),
                  "suggestion": fix.to_css() if fix else None,
                  "ratio_after": round(contrast_ratio(fix, bg), 2) if fix else None}
        emit(result, args.json, lambda r: (
            f"{r['fg']} on {r['bg']}: {r['ratio_before']}:1 -> "
            + (f"{r['suggestion']} gives {r['ratio_after']}:1" if r["suggestion"] else
               "no lightness-only adjustment reaches the target; change the background")))
        return EXIT_OK if fix else EXIT_FINDINGS
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
