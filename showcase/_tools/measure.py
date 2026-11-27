#!/usr/bin/env python3
"""Run the skill's deterministic tools on one page folder and print counts by severity.

Usage: python showcase/_tools/measure.py showcase/01-landing/with-skill [--rtl]
Writes <folder>/checks/*.json and <folder>/checks/summary.json.
"""
import json, os, pathlib, subprocess, sys, collections

here = pathlib.Path(__file__).resolve()
root = here.parents[2]
if not (root / "scripts" / "audit_design.py").exists():  # GitHub layout: skill lives in ./ui-ux-design-engine
    root = root / "ui-ux-design-engine"
folder_arg = sys.argv[1]
folder = pathlib.Path(folder_arg).resolve()
rtl = "--rtl" in sys.argv
page = str(folder / "index.html")
out = folder / "checks"
out.mkdir(exist_ok=True)
tools = [
    ("audit_design", [sys.executable, "scripts/audit_design.py", page] + (["--rtl"] if rtl else [])),
    ("check_responsive", ["node", "scripts/check_responsive.js", page]),
    ("check_accessibility", ["node", "scripts/check_accessibility.js", page, "--color-schemes", "light,dark"]),
    ("check_interactions", ["node", "scripts/check_interactions.js", page]),
]
if rtl:
    tools.append(("check_rtl", ["node", "scripts/check_rtl.js", page]))
summary = {}
failed = []
for name, cmd in tools:
    r = subprocess.run(cmd + ["--json"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(r.stdout)
    except Exception:
        print(name, "FAILED", r.stderr[:300]); failed.append(name); continue
    text = json.dumps(data, indent=1, ensure_ascii=False)
    for base in (str(folder.parents[1]), str(folder.parents[1]).replace("\\", "/")):  # keep paths portable
        text = text.replace((base + os.sep).replace("\\", "\\\\"), "").replace(base + "/", "")
    (out / f"{name}.json").write_text(text, encoding="utf-8")
    c = collections.Counter(f.get("severity", "?") for f in data.get("findings", []))
    ids = collections.Counter(f.get("id") for f in data.get("findings", []))
    summary[name] = {"by_severity": dict(c), "total": sum(c.values()), "ids": dict(ids)}
    print(f"{name:20s} total={sum(c.values()):3d}  " + "  ".join(f"{k}={v}" for k, v in sorted(c.items())))
(out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
if failed:
    print("tools failed to produce JSON:", ", ".join(failed))
    sys.exit(1)
