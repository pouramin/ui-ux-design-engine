import json
import os

import pytest
from conftest import FIXTURES, ROOT, run_json, run_tool

GOOD = ["marketing-site", "saas-dashboard", "ecommerce", "admin-panel", "mobile-responsive", "persian-rtl"]


@pytest.mark.parametrize("name", GOOD)
def test_well_designed_fixtures_have_no_major_static_findings(name):
    code, res = run_json("audit_design.py", os.path.join(FIXTURES, name))
    assert code == 0, [(f["id"], f["evidence"][:2]) for f in res["findings"] if f["severity"] in ("critical", "major")]
    assert res["summary"]["critical"] == 0 and res["summary"]["major"] == 0


def ids(res):
    return {f["id"] for f in res["findings"]}


def test_generic_ai_fixture_is_detected():
    code, res = run_json("audit_design.py", os.path.join(FIXTURES, "poorly-designed"))
    assert code == 1
    expected = {"AG01", "AG02", "AG03", "AG04", "AG05", "AG06", "AG07", "AG08", "AG09", "AG10", "AG11",
                "DS01", "DS02", "DS03", "DS04", "DS05", "DS06", "DS07", "A11Y05", "A11Y07", "P03"}
    assert expected <= ids(res), expected - ids(res)
    contextual = {f["id"] for f in res["findings"] if f["contextual"]}
    assert {"AG01", "AG02", "AG05"} <= contextual


def test_accessibility_defect_fixture_is_detected():
    code, res = run_json("audit_design.py", os.path.join(FIXTURES, "defects"))
    assert code == 1
    assert {"A11Y01", "A11Y02", "A11Y03", "A11Y04", "A11Y05", "A11Y06", "A11Y07", "A11Y08", "A11Y09",
            "A11Y10", "A11Y11", "R01"} <= ids(res)
    zoom = next(f for f in res["findings"] if f["id"] == "A11Y01")
    assert zoom["severity"] == "critical" and zoom["evidence"][0]["line"] > 0


def test_rtl_project_escalates_physical_properties():
    code, res = run_json("audit_design.py", os.path.join(FIXTURES, "rtl-broken"))
    assert code == 1 and res["metrics"]["rtl_project"]
    i18n = next(f for f in res["findings"] if f["id"] == "I18N01")
    assert i18n["severity"] == "major" and "I18N02" in ids(res)


def test_tailwind_and_jsx_sources(tmp_path):
    (tmp_path / "Hero.tsx").write_text(
        'export const Hero = () => (<section className="bg-gradient-to-r from-purple-500 to-blue-500 rounded-3xl '
        'p-[13px] ml-4 text-left backdrop-blur-xl">\n'
        '<div className="rounded-3xl backdrop-blur"><div className="rounded-2xl backdrop-blur-md rounded-3xl rounded-3xl"></div></div>\n'
        '<button onClick={go} style={{ marginLeft: 12, fontSize: 11 }}>🚀 Launch</button></section>);\n', encoding="utf-8")
    code, res = run_json("audit_design.py", tmp_path, "--fail-on", "none")
    found = ids(res)
    assert {"AG01", "AG02", "AG04", "I18N01", "DS03", "AG05", "A11Y06"} <= found, found
    assert code == 0  # --fail-on none


def test_ignore_and_fail_on(tmp_path):
    code, res = run_json("audit_design.py", os.path.join(FIXTURES, "defects"), "--ignore", "A11Y01", "--fail-on", "critical")
    assert "A11Y01" not in ids(res) and code == 0


def test_audit_usage_errors(tmp_path):
    assert run_tool("audit_design.py", tmp_path / "missing")[0] == 2
    (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    assert run_tool("audit_design.py", tmp_path)[0] == 2


# ---------------------------------------------------------------- report

def _assessment(**over):
    a = {"assessor": "test", "basis": "rendered-screenshots", "evidence_base": ["shots/home-1280-light.png"],
         "criteria": [{"id": "typography", "rating": 3, "evidence": "Clear scale; h2 and h3 too close at 1280px",
                       "findings": [{"severity": "minor", "issue": "h2/h3 sizes too close", "recommendation": "Use one more scale step",
                                     "evidence": "home-1280-light.png, pricing section"}]},
                      {"id": "originality", "rating": None, "evidence": ""}]}
    a.update(over)
    return a


def test_report_combines_tools_and_assessment(tmp_path):
    _, audit = run_json("audit_design.py", os.path.join(FIXTURES, "defects"), "--fail-on", "none")
    (tmp_path / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
    _, contrast = run_json("check_contrast.py", "pair", "#aaa", "#fff")
    (tmp_path / "contrast.json").write_text(json.dumps(contrast), encoding="utf-8")
    (tmp_path / "assess.json").write_text(json.dumps(_assessment()), encoding="utf-8")
    out = tmp_path / "report.md"
    code, stdout, err = run_tool("generate_report.py", "--input", tmp_path / "audit.json", tmp_path / "contrast.json",
                                 "--assessment", tmp_path / "assess.json", "--out", out, "--fail-on", "critical")
    assert code == 1, err  # defects fixture contains a critical finding
    md = out.read_text(encoding="utf-8")
    assert "## 1. Deterministic checks" in md and "## 2. Subjective design assessment" in md
    assert "Zoom disabled" in md and "Contrast 2.32:1" in md
    assert "h2/h3 sizes too close" in md and "not assessed" in md
    assert "overall" not in md.lower().split("no overall score")[0]  # no aggregate score is printed
    assert "Still requires manual evaluation" in md
    html_out = tmp_path / "report.html"
    code, _, _ = run_tool("generate_report.py", "--input", tmp_path / "audit.json", "--out", html_out)
    assert code == 0 and "<table>" in html_out.read_text(encoding="utf-8")


def test_report_warns_when_no_screenshots(tmp_path):
    _, audit = run_json("audit_design.py", os.path.join(FIXTURES, "marketing-site"))
    (tmp_path / "a.json").write_text(json.dumps(audit), encoding="utf-8")
    code, out, _ = run_tool("generate_report.py", "--input", tmp_path / "a.json")
    assert code == 0 and "rendered interface was not inspected" in out


@pytest.mark.parametrize("bad", [
    {"rating": 5}, {"rating": 3, "evidence": ""}, {"id": "nonsense"},
])
def test_report_rejects_unsupported_ratings(tmp_path, bad):
    a = _assessment()
    a["criteria"][0].update(bad)
    p = tmp_path / "a.json"
    p.write_text(json.dumps(a), encoding="utf-8")
    code, _, err = run_tool("generate_report.py", "--validate-assessment", p)
    assert code == 2 and "invalid" in err


def test_report_rejects_screenshot_basis_without_evidence(tmp_path):
    p = tmp_path / "a.json"
    p.write_text(json.dumps(_assessment(evidence_base=[])), encoding="utf-8")
    assert run_tool("generate_report.py", "--validate-assessment", p)[0] == 2


def test_code_only_visual_ratings_are_flagged(tmp_path):
    p = tmp_path / "a.json"
    p.write_text(json.dumps(_assessment(basis="code-only", evidence_base=[])), encoding="utf-8")
    code, out, _ = run_tool("generate_report.py", "--assessment", p)
    assert code == 0 and "low confidence" in out


def test_template_assessment_is_valid():
    code, out, err = run_tool("generate_report.py", "--validate-assessment",
                              os.path.join(ROOT, "assets", "evaluation-rubrics", "assessment.template.json"))
    assert code == 0, err


def test_tools_survive_a_legacy_windows_console_encoding(tmp_path):
    """Findings quote page text (emoji, Persian); piped output on Windows defaults to cp1252."""
    import os, subprocess, sys
    page = tmp_path / "index.html"
    page.write_text('<html lang="en"><body><h1>\U0001f680 Unlock the power of سلام</h1></body></html>', encoding="utf-8")
    env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}
    script = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts", "audit_design.py")
    r = subprocess.run([sys.executable, script, str(page), "--json"], capture_output=True, env=env)
    assert r.returncode in (0, 1), r.stderr.decode("utf-8", "replace")
    assert b"UnicodeEncodeError" not in r.stderr
