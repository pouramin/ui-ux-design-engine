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
