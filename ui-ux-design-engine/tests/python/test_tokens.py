import json
import os

import pytest
from conftest import FIXTURES, run_json, run_tool

BRANDS = ["#0f766e", "#2f5d8a", "#7c3aed", "#facc15", "#dc2626", "oklch(0.55 0.2 30)", "#111111"]


@pytest.mark.parametrize("brand", BRANDS)
def test_generate_then_validate_both_themes(tmp_path, brand):
    out = tmp_path / "t"
    code, report = run_json("generate_tokens.py", "--brand", brand, "--out", out)
    assert code == 0, [c for c in report["checks"] if not c["pass"] and not c.get("advisory")]
    for f in ("tokens.primitives.json", "tokens.semantic.json", "tokens.theme.light.json", "tokens.theme.dark.json",
              "tokens.css", "_tokens.scss", "tokens.js", "tokens.flat.json", "contrast-report.json"):
        assert (out / f).exists(), f
    for theme in ("light", "dark"):
        code, res = run_json("validate_tokens.py", out / "tokens.primitives.json", out / "tokens.semantic.json",
                             out / f"tokens.theme.{theme}.json", "--auto-contrast",
                             "--require-aliases", "color.text", "--require-aliases", "color.bg")
        assert code == 0, res["findings"]
        assert res["summary"]["errors"] == 0 and res["summary"]["warnings"] == 0
        assert res["contrast"] and all(c["pass"] for c in res["contrast"])


def test_exact_brand_colour_is_preserved(tmp_path):
    run_json("generate_tokens.py", "--brand", "#0f766e", "--out", tmp_path)
    prim = json.loads((tmp_path / "tokens.primitives.json").read_text(encoding="utf-8"))
    hexes = [t["$value"]["hex"] for t in prim["color"]["brand"].values() if isinstance(t, dict) and "$value" in t]
    assert "#0f766e" in hexes


def test_css_output_has_themes_and_reduced_motion(tmp_path):
    run_json("generate_tokens.py", "--brand", "#2f5d8a", "--out", tmp_path)
    css = (tmp_path / "tokens.css").read_text(encoding="utf-8")
    assert '[data-theme="dark"]' in css and "prefers-color-scheme: dark" in css
    assert "prefers-reduced-motion: reduce" in css
    assert "--color-text-primary: var(--color-neutral-" in css
    assert "clamp(" in css


def test_arabic_script_zero_tracking_and_taller_leading(tmp_path):
    run_json("generate_tokens.py", "--brand", "#7a3412", "--script", "arabic", "--out", tmp_path)
    sem = json.loads((tmp_path / "tokens.semantic.json").read_text(encoding="utf-8"))
    for role, tok in sem["typography"].items():
        if role.startswith("$"):
            continue
        assert tok["$extensions"]["com.ui-ux-design-engine"]["letterSpacingEm"] == 0
    assert sem["typography"]["body"]["$value"]["lineHeight"] >= 1.7


def test_presets_load_and_generate(tmp_path):
    code, out, _ = run_tool("generate_tokens.py", "--list-presets")
    assert code == 0
    ids = [line.split()[0] for line in out.strip().splitlines()]
    assert len(ids) >= 8
    for pid in ids:
        code, rep = run_json("generate_tokens.py", "--preset", pid, "--out", tmp_path / pid)
        assert code == 0, (pid, [c for c in rep["checks"] if not c["pass"] and not c.get("advisory")])


def test_generator_rejects_bad_input(tmp_path):
    code, _, err = run_tool("generate_tokens.py", "--brand", "nope", "--out", tmp_path)
    assert code == 2 and "brand" in err
    code, _, _ = run_tool("generate_tokens.py", "--preset", "missing", "--out", tmp_path)
    assert code == 2


def test_validator_detects_errors():
    code, res = run_json("validate_tokens.py", os.path.join(FIXTURES, "tokens", "invalid.tokens.json"))
    assert code == 1
    codes = {f["code"] for f in res["findings"]}
    for expected in ("circular-alias", "broken-alias", "invalid-name", "token-with-children", "invalid-value",
                     "no-type", "legacy-format", "type-mismatch", "group-reference"):
        assert expected in codes, expected


def test_validator_accepts_valid_fixture_with_pointer_ref():
    code, res = run_json("validate_tokens.py", os.path.join(FIXTURES, "tokens", "valid.tokens.json"),
                         "--pairs", os.path.join(FIXTURES, "tokens", "pairs.json"))
    assert code == 0, res["findings"]
    assert len(res["contrast"]) == 2


def test_validator_contrast_failure(tmp_path):
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"color": {"$type": "color",
        "text": {"primary": {"$value": "#bbbbbb"}}, "bg": {"canvas": {"$value": "#ffffff"}}}}), encoding="utf-8")
    code, res = run_json("validate_tokens.py", p, "--auto-contrast")
    assert code == 1 and any(f["code"] == "contrast" for f in res["findings"])


def test_validator_strict_mode_fails_on_warnings(tmp_path):
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"space": {"$type": "dimension", "s": {"$value": "16px"}}}), encoding="utf-8")
    assert run_json("validate_tokens.py", p)[0] == 0
    assert run_json("validate_tokens.py", p, "--strict")[0] == 1


# ---------------------------------------------------------------------------
# secondary colour, colour schemes, vibrance, tinted backgrounds
# ---------------------------------------------------------------------------
import math

SCHEME_OFFSETS = {"analogous": 30, "split": 150, "triad": 120, "complementary": 180}


def _oklch_hue(hexstr):
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
    from lib.colorlib import parse_color
    return parse_color(hexstr).to_oklch()


def _flat(out):
    return json.loads((out / "tokens.flat.json").read_text(encoding="utf-8"))


def _gen(tmp_path, name, *args):
    out = tmp_path / name
    code, report = run_json("generate_tokens.py", *args, "--out", out)
    assert code == 0, [c for c in report["checks"] if not c["pass"] and not c.get("advisory")]
    return out, report


@pytest.mark.parametrize("scheme", sorted(SCHEME_OFFSETS))
@pytest.mark.parametrize("brand", ["#0f766e", "#f97316", "#7c3aed"])
def test_scheme_derives_secondary_with_expected_hue_and_passing_contrast(tmp_path, scheme, brand):
    out, report = _gen(tmp_path, "t", "--brand", brand, "--scheme", scheme)
    flat = _flat(out)
    for theme in ("light", "dark"):
        for role in ("default", "hover", "active", "on", "text", "subtle", "subtle-fg", "vivid"):
            assert f"color.secondary.{role}" in flat[theme], role
        assert "color.bg.tint-secondary" in flat[theme]
    assert all(c["pass"] for c in report["checks"] if not c.get("advisory"))
    # hue offset between the brand and the derived secondary anchor (exact colours are kept in the ramps)
    prim = json.loads((out / "tokens.primitives.json").read_text(encoding="utf-8"))
    bh = _oklch_hue(brand)[2]
    sec_hues = [_oklch_hue(t["$value"]["hex"]) for t in prim["color"]["secondary"].values()
                if isinstance(t, dict) and "$value" in t]
    want = (bh + SCHEME_OFFSETS[scheme]) % 360
    best = min(abs((h - want + 180) % 360 - 180) for _, c, h in sec_hues if c > 0.03)
    assert best < 4.0, (scheme, brand, best)


def test_explicit_secondary_is_preserved_and_validates(tmp_path):
    out, report = _gen(tmp_path, "t", "--brand", "#2a9d8f", "--secondary", "#f4845f", "--vibrance", "vivid")
    prim = json.loads((out / "tokens.primitives.json").read_text(encoding="utf-8"))
    hexes = [t["$value"]["hex"].lower() for t in prim["color"]["secondary"].values() if isinstance(t, dict) and "$value" in t]
    assert "#f4845f" in hexes
    for theme in ("light", "dark"):
        code, res = run_json("validate_tokens.py", out / "tokens.primitives.json", out / "tokens.semantic.json",
                             out / f"tokens.theme.{theme}.json", "--auto-contrast")
        assert code == 0 and res["summary"]["errors"] == 0, res["findings"]
        assert res["contrast"] and all(c["pass"] for c in res["contrast"])


def test_dark_text_is_chosen_when_white_fails_on_secondary(tmp_path):
    out, _ = _gen(tmp_path, "t", "--brand", "#0f766e", "--secondary", "#facc15")
    flat = _flat(out)
    assert flat["light"]["color.secondary.on"] != "#ffffff"   # yellow fill gets dark text


def test_vibrance_orders_ramp_chroma_and_balanced_is_default(tmp_path):
    chroma = {}
    for v in ("muted", "balanced", "vivid"):
        out, _ = _gen(tmp_path, v, "--brand", "#5b7f8c", "--vibrance", v)
        prim = json.loads((out / "tokens.primitives.json").read_text(encoding="utf-8"))
        chroma[v] = sum(_oklch_hue(t["$value"]["hex"])[1] for t in prim["color"]["brand"].values()
                        if isinstance(t, dict) and "$value" in t)
    assert chroma["muted"] < chroma["balanced"] < chroma["vivid"], chroma
    out_default, _ = _gen(tmp_path, "d", "--brand", "#5b7f8c")
    assert _flat(out_default) == _flat(tmp_path / "balanced")


def test_default_output_keeps_every_existing_role_value():
    """Adding secondary/tint/vivid roles must not change any value an existing project already uses."""
    import subprocess, sys, tempfile
    golden = json.load(open(os.path.join(FIXTURES, "tokens", "golden-corporate-0f766e.flat.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        code, _out, _err = run_tool("generate_tokens.py", "--preset", "corporate", "--brand", "#0f766e", "--out", d)
        assert code == 0
        new = json.load(open(os.path.join(d, "tokens.flat.json"), encoding="utf-8"))
    for theme in ("light", "dark"):
        changed = [k for k in golden[theme] if golden[theme][k] != new[theme].get(k)]
        assert not changed, changed


def test_tinted_backgrounds_keep_text_legible_across_brands(tmp_path):
    for i, brand in enumerate(["#0f766e", "#facc15", "#ec4899", "#06b6d4", "#111111", "#7c3aed"]):
        _, report = _gen(tmp_path, f"b{i}", "--brand", brand, "--scheme", "complementary", "--vibrance", "vivid")
        tint = [c for c in report["checks"] if str(c["against"]).startswith("bg.tint")]
        assert tint and all(c["pass"] for c in tint), (brand, [c for c in tint if not c["pass"]])


def test_output_is_deterministic(tmp_path):
    a, _ = _gen(tmp_path, "a", "--brand", "#db2777", "--scheme", "triad", "--vibrance", "vivid")
    b, _ = _gen(tmp_path, "b", "--brand", "#db2777", "--scheme", "triad", "--vibrance", "vivid")
    assert _flat(a) == _flat(b)


def test_preview_page_is_written_and_rejects_bad_scheme(tmp_path):
    page = tmp_path / "p.html"
    _gen(tmp_path, "t", "--brand", "#0f766e", "--scheme", "analogous", "--preview", page)
    html = page.read_text(encoding="utf-8")
    assert "data-theme=\"light\"" in html and "data-theme=\"dark\"" in html and "--color-secondary-default" in html
    code, _out, _err = run_tool("generate_tokens.py", "--brand", "#0f766e", "--scheme", "nonsense", "--out", tmp_path / "x")
    assert code == 2
