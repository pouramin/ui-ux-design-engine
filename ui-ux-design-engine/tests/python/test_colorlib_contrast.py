import json

import pytest
from conftest import run_json, run_tool

from lib.colorlib import (ColorParseError, adjust_for_contrast, contrast_ratio, delta_e_ok, oklch_to_color,
                          parse_color, simulate_cvd)


@pytest.mark.parametrize("value,hexv", [
    ("#fff", "#ffffff"), ("#0F766E", "#0f766e"), ("rgb(255, 0, 0)", "#ff0000"), ("rgb(0 128 0 / 50%)", "#00800080"),
    ("hsl(0 100% 50%)", "#ff0000"), ("hsl(120, 100%, 25%)", "#008000"), ("white", "#ffffff"),
    ("oklch(1 0 0)", "#ffffff"), ("oklch(0 0 0)", "#000000"),
])
def test_parse(value, hexv):
    assert parse_color(value).to_hex() == hexv


def test_parse_dtcg_object():
    c = parse_color({"colorSpace": "srgb", "components": [1, 0, 0], "alpha": 0.5})
    assert c.to_hex() == "#ff000080"


@pytest.mark.parametrize("bad", ["", "#12", "rgb(1,2)", "banana", "oklch(a b c)"])
def test_parse_errors(bad):
    with pytest.raises(ColorParseError):
        parse_color(bad)


def test_known_contrast_values():
    assert round(contrast_ratio(parse_color("#000"), parse_color("#fff")), 2) == 21.0
    assert round(contrast_ratio(parse_color("#777777"), parse_color("#ffffff")), 2) == 4.48
    assert round(contrast_ratio(parse_color("#767676"), parse_color("#ffffff")), 2) == 4.54
    assert round(contrast_ratio(parse_color("#fff"), parse_color("#fff")), 2) == 1.0


def test_translucent_foreground_is_composited():
    r = contrast_ratio(parse_color("rgb(0 0 0 / 0.5)"), parse_color("#fff"))
    assert 3.5 < r < 4.5


def test_oklch_roundtrip():
    c = parse_color("#0f766e")
    L, C, H = c.to_oklch()
    assert oklch_to_color(L, C, H).to_hex() == "#0f766e"


def test_gamut_mapping_stays_in_range():
    c = oklch_to_color(0.7, 0.4, 145)
    assert all(0 <= v <= 1 for v in (c.r, c.g, c.b))


def test_adjust_for_contrast_reaches_target():
    fix = adjust_for_contrast(parse_color("#8a8a8a"), parse_color("#fff"), 4.5)
    assert fix is not None and contrast_ratio(fix, parse_color("#fff")) >= 4.5


def test_cvd_red_green_confusion():
    red, green = parse_color("#d62728"), parse_color("#2ca02c")
    assert delta_e_ok(red, green) > 25
    assert delta_e_ok(simulate_cvd(red, "deuteranopia"), simulate_cvd(green, "deuteranopia")) < 8


def test_cli_pair_pass_and_fail():
    code, data = run_json("check_contrast.py", "pair", "#000", "#fff")
    assert code == 0 and data["results"][0]["pass"]
    code, data = run_json("check_contrast.py", "pair", "#777", "#fff")
    assert code == 1 and data["results"][0]["suggestion"]


def test_cli_ui_kind_uses_3_to_1():
    code, data = run_json("check_contrast.py", "pair", "#949494", "#fff", "--kind", "ui")
    assert code == 0 and data["results"][0]["required"] == 3.0


def test_cli_batch(tmp_path):
    p = tmp_path / "pairs.json"
    p.write_text(json.dumps([{"name": "ok", "fg": "#111", "bg": "#fff"}, {"name": "bad", "fg": "#bbb", "bg": "#fff"}]), encoding="utf-8")
    code, data = run_json("check_contrast.py", "batch", "--pairs", p)
    assert code == 1 and data["summary"] == {"total": 2, "passed": 1, "failed": 1}


def test_cli_palette_flags_cvd_confusion():
    code, data = run_json("check_contrast.py", "palette", "#d62728", "#2ca02c", "--background", "#fff")
    assert code == 1
    assert any(i["vision"] == "deuteranopia" for i in data["issues"] if i["type"] == "indistinct")


def test_cli_usage_error():
    code, _, err = run_tool("check_contrast.py", "pair", "notacolor", "#fff")
    assert code == 2 and "error" in err
