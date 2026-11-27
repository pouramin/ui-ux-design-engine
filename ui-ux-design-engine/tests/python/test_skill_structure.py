"""Validate the skill package against the Agent Skills specification and internal consistency."""
import json
import os
import re

import pytest
from conftest import ROOT

REQUIRED = [
    "SKILL.md", "README.md", "LICENSE", "package.json", "requirements.txt",
    *[f"references/{n}.md" for n in (
        "ux-research", "information-architecture", "interaction-design", "design-principles", "visual-styles",
        "art-direction", "design-systems", "typography", "color-theory", "layout-patterns", "component-patterns",
        "data-visualization", "responsive-design", "accessibility", "motion-design", "visual-assets", "ux-writing",
        "internationalization", "persian-rtl", "anti-ai-aesthetics", "performance", "visual-review")],
    *[f"workflows/{n}.md" for n in (
        "new-project", "existing-project", "redesign", "design-system", "component-design", "visual-audit",
        "accessibility-audit", "rtl-localization", "iterative-refinement")],
    *[f"scripts/{n}" for n in (
        "generate_tokens.py", "validate_tokens.py", "check_contrast.py", "audit_design.py", "capture_screenshots.js",
        "check_responsive.js", "check_accessibility.js", "check_rtl.js", "check_interactions.js",
        "visual_regression.js", "generate_report.py")],
]


def frontmatter():
    text = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, "SKILL.md must start with YAML frontmatter"
    fm = {}
    for line in m.group(1).splitlines():
        if re.match(r"^[a-z-]+:", line):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    return fm, m.group(2), text


@pytest.mark.parametrize("rel", REQUIRED)
def test_required_files_exist_and_are_not_empty(rel):
    p = os.path.join(ROOT, rel)
    assert os.path.isfile(p), rel
    assert os.path.getsize(p) > 200, f"{rel} looks like a stub"


def test_frontmatter_follows_spec():
    fm, body, text = frontmatter()
    name = fm["name"]
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64
    assert name == os.path.basename(ROOT) or name == "ui-ux-design-engine"
    assert 1 <= len(fm["description"]) <= 1024
    for kw in ("UI", "UX", "design system", "responsive", "accessib", "redesign", "RTL"):
        assert kw.lower() in fm["description"].lower(), kw
    if "compatibility" in fm:
        assert len(fm["compatibility"]) <= 500
    assert len(text.splitlines()) < 500, "keep SKILL.md under 500 lines"


def test_all_relative_links_resolve():
    broken = []
    for dirpath, _, files in os.walk(ROOT):
        norm = dirpath.replace(os.sep, "/")
        # workspace-only folders (repo packaging, showcase, build output) are not part of the skill
        if "node_modules" in norm or "/tests/fixtures" in norm or any(
                norm.startswith(os.path.join(ROOT, d).replace(os.sep, "/")) for d in ("dist", "dist-tools", "showcase")):
            continue
        for f in files:
            if not f.endswith(".md"):
                continue
            path = os.path.join(dirpath, f)
            text = open(path, encoding="utf-8").read()
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                if re.match(r"^[a-z]+:", target):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(dirpath, target))):
                    broken.append(f"{os.path.relpath(path, ROOT)} -> {target}")
    assert not broken, broken


def test_skill_md_references_every_reference_and_workflow():
    _, body, _ = frontmatter()
    for d in ("references", "workflows"):
        for f in os.listdir(os.path.join(ROOT, d)):
            assert f"{d}/{f}" in body, f"SKILL.md does not route to {d}/{f}"


def test_json_assets_parse():
    for dirpath, _, files in os.walk(os.path.join(ROOT, "assets")):
        for f in files:
            if f.endswith(".json"):
                with open(os.path.join(dirpath, f), encoding="utf-8") as fh:
                    json.load(fh)


def test_palette_assets_meet_declared_contrast():
    from lib.colorlib import contrast_ratio, parse_color
    data = json.load(open(os.path.join(ROOT, "assets", "color-palettes", "palettes.json"), encoding="utf-8"))
    for p in data["palettes"]:
        for pair in p["pairs"]:
            fg, bg = p["colors"][pair["fg"]], p["colors"][pair["bg"]]
            r = contrast_ratio(parse_color(fg), parse_color(bg))
            assert r >= pair["min"], f"{p['id']}: {pair} = {r:.2f}"


def test_rubric_has_required_criteria():
    rubric = json.load(open(os.path.join(ROOT, "assets", "evaluation-rubrics", "rubric.json"), encoding="utf-8"))
    ids = {c["id"] for c in rubric["criteria"]}
    for c in ("visual-identity", "originality", "typography", "color-harmony", "composition", "visual-hierarchy",
              "spacing-consistency", "component-consistency", "information-architecture", "usability",
              "interaction-quality", "responsiveness", "accessibility", "localization", "visual-assets",
              "functional-completeness", "performance", "polish"):
        assert c in ids, c
    for c in rubric["criteria"]:
        assert set(c["levels"]) == {"1", "2", "3", "4"}


def test_no_network_calls_or_telemetry_in_scripts():
    pattern = re.compile(r"(fetch\(|https?://(?!www\.designtokens\.org|127\.0\.0\.1|localhost|x\b))")
    for dirpath, _, files in os.walk(os.path.join(ROOT, "scripts")):
        for f in files:
            if f.endswith((".py", ".js")):
                text = open(os.path.join(dirpath, f), encoding="utf-8").read()
                code_lines = [l for l in text.splitlines() if not l.strip().startswith(("*", "//", "#", "'node scripts", "node scripts", "python3"))]
                hits = [l for l in code_lines if pattern.search(l) and "usage" not in l.lower() and "http://localhost" not in l]
                hits = [h for h in hits if not re.search(r"'(node|python3) scripts", h) and "^https?" not in h and "https?:" not in h]
                assert not hits, (f, hits[:3])
