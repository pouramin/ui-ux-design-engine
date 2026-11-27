#!/usr/bin/env python3
"""Generate showcase/RESULTS.md (measured table) and showcase/index.html (visual gallery)."""
import json, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
pairs = [("01-landing", "Landing page"), ("02-dashboard", "Operations dashboard"), ("03-persian-checkout", "Persian RTL checkout")]
tools = ["audit_design", "check_responsive", "check_accessibility", "check_interactions", "check_rtl"]
SEV = ["critical", "major", "minor", "info"]


def fmt(s):
    if s is None:
        return "n/a"
    b = s["by_severity"]
    return "0" if not b else ", ".join(f"{b[k]} {k}" for k in SEV if k in b)


def load(p, side):
    f = root / p / side / "checks" / "summary.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


md = ["# Measured results", "",
      "Counts of findings by severity from the skill's own deterministic tools, run identically on both",
      "versions (`python showcase/_tools/measure.py <folder>`). Raw JSON is in each `checks/` folder.",
      "These tools test specific defects; they do **not** measure design quality - look at the screenshots.", ""]
for p, title in pairs:
    wo, w = load(p, "without-skill"), load(p, "with-skill")
    md += [f"## {title}", "", "| Tool | Without skill | With skill |", "|---|---|---|"]
    for t in tools:
        if t not in wo and t not in w:
            continue
        md.append(f"| `{t}` | {fmt(wo.get(t))} | {fmt(w.get(t))} |")
    ids = sorted({i for t in wo.values() for i in t["ids"]})
    md += ["", "Finding ids without skill: " + (", ".join(f"`{i}`" for i in ids) or "none"), ""]
(root / "RESULTS.md").write_text("\n".join(md) + "\n", encoding="utf-8")

cards = []
for p, title in pairs:
    row = []
    for side, label in (("without-skill", "Without skill"), ("with-skill", "With skill")):
        imgs = "".join(
            f'<a href="{p}/{side}/shots/index-html-{vp}-{th}.png"><img loading="lazy" src="{p}/{side}/shots/index-html-{vp}-{th}.png" alt="{title}, {label}, {vp}px {th}"></a>'
            for vp, th in (("1280", "light"), ("375", "light"), ("375", "dark")))
        row.append(f'<div class="col"><h3>{label} <a class="live" href="{p}/{side}/index.html">open page</a></h3><div class="shots">{imgs}</div></div>')
    cards.append(f'<section><h2>{title}</h2><div class="pair">{"".join(row)}</div></section>')
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ui-ux-design-engine - before / after showcase</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;margin:0;background:#faf9f7;color:#1c1b19}}main{{max-width:1400px;margin:auto;padding:24px}}
h1{{font-size:28px}}section{{margin-block:40px}}.pair{{display:grid;gap:24px;grid-template-columns:1fr 1fr}}
.shots{{display:grid;gap:12px;grid-template-columns:2fr 1fr 1fr;align-items:start}}img{{width:100%;border:1px solid #cfcac3;border-radius:6px;display:block}}
.live{{font-size:14px;font-weight:400;margin-inline-start:8px}}@media(max-width:900px){{.pair{{grid-template-columns:1fr}}}}</style></head>
<body><main><h1>Before / after: with and without the skill</h1>
<p>Same brief, same author, same viewport. Read <a href="BRIEFS.md">BRIEFS.md</a> for the briefs and the disclosure, and <a href="RESULTS.md">RESULTS.md</a> for the measured numbers. Screenshots are 1280 light, 375 light, 375 dark.</p>
{''.join(cards)}</main></body></html>"""
(root / "index.html").write_text(html, encoding="utf-8")
print("wrote RESULTS.md and index.html")
