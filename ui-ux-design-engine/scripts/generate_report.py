#!/usr/bin/env python3
"""Combine tool outputs and a subjective design assessment into one review report.

The report keeps two things strictly apart:
  1. Deterministic checks - machine results from this skill's tools (audit_design, check_contrast,
     validate_tokens, generate_tokens, check_responsive, check_accessibility, check_rtl,
     check_interactions, visual_regression, capture_screenshots). Reproducible.
  2. Subjective assessment - ratings and findings written by the agent or a human after looking
     at rendered screenshots, using assets/evaluation-rubrics/rubric.json. These are judgements,
     each tied to evidence. No overall "design score" is computed, because visual quality is not a
     single measurable number.

Usage
  python3 scripts/generate_report.py --input audit.json a11y.json responsive.json \\
      --assessment assessment.json --out report.md
  python3 scripts/generate_report.py --input results/*.json --format html --out report.html --title "Checkout redesign"
  python3 scripts/generate_report.py --validate-assessment assessment.json

Assessment file (copy assets/evaluation-rubrics/assessment.template.json):
  {"assessor": "...", "basis": "rendered-screenshots" | "code-only",
   "evidence_base": ["screenshots/home-1440-light.png", ...],
   "criteria": [{"id": "typography", "rating": 3, "evidence": "what was observed, where",
                 "findings": [{"severity": "minor", "issue": "...", "recommendation": "...",
                               "evidence": "screenshot / selector"}]}]}
Rules enforced: ratings are integers 1-4 or null (not assessed); a rating needs evidence text;
basis "rendered-screenshots" needs at least one evidence_base entry; visual criteria rated with
basis "code-only" are flagged as low-confidence.

Exit codes: 0 report written and no deterministic findings at/above --fail-on; 1 findings at/above
--fail-on; 2 usage error or invalid assessment.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.common import (EXIT_FINDINGS, EXIT_OK, EXIT_USAGE, SEVERITIES, at_or_above,  # noqa: E402
                        count_by_severity, die, load_json)

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RUBRIC = os.path.join(SKILL_ROOT, "assets", "evaluation-rubrics", "rubric.json")
AXE_IMPACT = {"critical": "critical", "serious": "major", "moderate": "minor", "minor": "info"}

MANUAL_CHECKS = [
    "Screen-reader pass (NVDA/JAWS on Windows, VoiceOver on macOS/iOS, TalkBack on Android) of key flows",
    "Keyboard-only completion of every primary task, including dialogs, menus and custom widgets",
    "Meaning of alt text, link text, headings and error messages in context",
    "200% browser zoom and 400% reflow without loss of content or function (WCAG 1.4.4, 1.4.10)",
    "Text-spacing override (WCAG 1.4.12) and Windows forced-colors / high-contrast mode",
    "Cognitive load, plain language, consistent help and redundant entry (WCAG 3.2.6, 3.3.7)",
    "Accessible authentication without cognitive tests (WCAG 3.3.8)",
    "Dragging alternatives and pointer cancellation (WCAG 2.5.7, 2.5.2)",
    "Content in images, charts and video: equivalents, captions, audio description",
    "Real-device touch testing, including one-handed reach and safe areas",
]


# ---------------------------------------------------------------------------
# normalisation of tool outputs
# ---------------------------------------------------------------------------

def normalise(data: dict, path: str) -> dict:
    tool = data.get("tool", os.path.splitext(os.path.basename(path))[0])
    sec = {"tool": tool, "source": path, "target": data.get("target") or data.get("files"), "findings": [],
           "notes": [], "screenshots": []}
    if tool == "check_contrast":
        for r in data.get("results", []):
            if not r.get("pass"):
                sec["findings"].append({"severity": "major", "title": f"Contrast {r['ratio']}:1 < {r['required']}:1",
                                        "detail": f"{r.get('name') or ''} {r['fg']} on {r['bg']} ({r['kind']})".strip(),
                                        "recommendation": f"Try {r.get('suggestion')}" if r.get("suggestion") else
                                        "Change the background or the colour pair", "wcag": "1.4.3/1.4.11"})
        for i in data.get("issues", []):
            sev = "major" if i["type"] == "low-contrast" else "minor"
            detail = (f"{i['a']} vs {i['b']} distance {i['delta']} under {i['vision']}" if i["type"] == "indistinct"
                      else f"{i['color']} {i['ratio']}:1 vs background")
            sec["findings"].append({"severity": sev, "title": f"Palette: {i['type']}", "detail": detail,
                                    "recommendation": "Adjust lightness separation; add labels/patterns"})
    elif tool == "validate_tokens":
        for f in data.get("findings", []):
            sec["findings"].append({"severity": "major" if f["severity"] == "error" else "info",
                                    "title": f"[{f['code']}] {f['path']}", "detail": f["message"],
                                    "recommendation": ""})
    elif tool == "generate_tokens":
        for c in data.get("checks", []):
            if not c["pass"]:
                sec["findings"].append({"severity": "info" if c.get("advisory") else "major",
                                        "title": f"{c['role']} {c['ratio']}:1 < {c['required']}:1",
                                        "detail": f"{c['token']} vs {c['against']}", "recommendation": c.get("note", "")})
    elif tool == "capture_screenshots":
        sec["screenshots"] = [s.get("file") for s in data.get("screenshots", []) if s.get("file")]
        for e in data.get("consoleErrors", []):
            sec["findings"].append({"severity": "major", "title": "Console error during capture",
                                    "detail": e.get("text", str(e))[:300], "recommendation": "Fix runtime errors before visual review"})
    else:
        for f in data.get("findings", []):
            sev = f.get("severity")
            if sev not in SEVERITIES:
                sev = AXE_IMPACT.get(f.get("impact", ""), "info")
            ev = f.get("evidence") or []
            if isinstance(ev, list):
                ev_txt = "; ".join(
                    (e.get("selector") or e.get("snippet") or e.get("file") or str(e)) if isinstance(e, dict) else str(e)
                    for e in ev[:4])
            else:
                ev_txt = str(ev)
            title = f.get("title") or f.get("id") or "finding"
            if f.get("viewport"):
                title += f" @ {f['viewport']}"
            sec["findings"].append({"severity": sev, "title": title, "detail": f.get("message", ""),
                                    "recommendation": f.get("recommendation", ""), "evidence": ev_txt,
                                    "wcag": f.get("wcag")})
        for s in data.get("screenshots", []) or []:
            sec["screenshots"].append(s.get("file") if isinstance(s, dict) else s)
    for key in ("note", "limitations"):
        if data.get(key):
            sec["notes"] += data[key] if isinstance(data[key], list) else [data[key]]
    if data.get("needsReview"):
        sec["notes"].append(f"{len(data['needsReview'])} axe-core result(s) need manual review (incomplete).")
    sec["summary"] = count_by_severity(sec["findings"])
    return sec


# ---------------------------------------------------------------------------
# assessment validation
# ---------------------------------------------------------------------------

def validate_assessment(a: dict, rubric: dict) -> list[str]:
    errors = []
    ids = {c["id"]: c for c in rubric.get("criteria", [])}
    if not isinstance(a, dict):
        return ["assessment must be a JSON object"]
    basis = a.get("basis")
    if basis not in ("rendered-screenshots", "code-only"):
        errors.append("basis must be 'rendered-screenshots' or 'code-only'")
    if basis == "rendered-screenshots" and not a.get("evidence_base"):
        errors.append("basis 'rendered-screenshots' requires evidence_base (the screenshots actually inspected)")
    crit = a.get("criteria")
    if not isinstance(crit, list) or not crit:
        errors.append("criteria must be a non-empty list")
        return errors
    for i, c in enumerate(crit):
        cid = c.get("id")
        if cid not in ids:
            errors.append(f"criteria[{i}]: unknown id {cid!r} (see rubric)")
            continue
        r = c.get("rating")
        if r is not None and (not isinstance(r, int) or isinstance(r, bool) or not 1 <= r <= 4):
            errors.append(f"{cid}: rating must be an integer 1-4 or null")
        if r is not None and not str(c.get("evidence", "")).strip():
            errors.append(f"{cid}: a rating requires evidence (what was observed, where)")
        for j, f in enumerate(c.get("findings", []) or []):
            if f.get("severity") not in SEVERITIES:
                errors.append(f"{cid}.findings[{j}]: severity must be one of {', '.join(SEVERITIES)}")
            if not f.get("issue"):
                errors.append(f"{cid}.findings[{j}]: issue text required")
    return errors


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def render_md(title, sections, assessment, rubric, warnings):
    out = [f"# {title}", "", f"_Generated {_dt.datetime.now().strftime('%Y-%m-%d %H:%M')} by ui-ux-design-engine._", ""]
    total = count_by_severity([f for s in sections for f in s["findings"]])
    out += ["## Summary", "",
            "| Severity | Deterministic findings |", "|---|---|"]
    out += [f"| {s} | {total[s]} |" for s in SEVERITIES]
    out += ["", "Deterministic checks are reproducible tool results. The subjective assessment below is a "
            "judgement based on the stated evidence; it is not a measurement and no overall score is computed.", ""]
    if warnings:
        out += ["> **Report warnings**"] + [f"> - {w}" for w in warnings] + [""]
    out += ["## 1. Deterministic checks", ""]
    for s in sections:
        sm = s["summary"]
        out += [f"### {s['tool']}", "", f"Source: `{s['source']}`" + (f" - target: `{s['target']}`" if s.get("target") else ""),
                "", f"Findings: {sm['critical']} critical, {sm['major']} major, {sm['minor']} minor, {sm['info']} info", ""]
        if s["findings"]:
            out += ["| Severity | Finding | Detail | Evidence | Recommendation |", "|---|---|---|---|---|"]
            for f in sorted(s["findings"], key=lambda f: SEVERITIES.index(f["severity"])):
                cell = lambda t: str(t or "").replace("|", "\\|").replace("\n", " ")[:300]  # noqa: E731
                w = f" (WCAG {f['wcag']})" if f.get("wcag") else ""
                out.append(f"| {f['severity']} | {cell(f['title'])}{w} | {cell(f['detail'])} | {cell(f.get('evidence'))} | {cell(f['recommendation'])} |")
            out.append("")
        for n in s["notes"]:
            out.append(f"- Note: {n}")
        if s["screenshots"]:
            out += ["", "Screenshots:"] + [f"- `{p}`" for p in s["screenshots"][:40]]
        out.append("")
    out += ["## 2. Subjective design assessment", ""]
    if not assessment:
        out += ["_No assessment supplied._ Visual quality (identity, hierarchy, composition, polish) has **not** "
                "been evaluated in this report. Capture screenshots and complete "
                "`assets/evaluation-rubrics/assessment.template.json`.", ""]
    else:
        ids = {c["id"]: c for c in rubric.get("criteria", [])}
        out += [f"Assessor: {assessment.get('assessor', 'unspecified')}  ", f"Basis: {assessment.get('basis')}  ",
                "Evidence inspected: " + (", ".join(f"`{e}`" for e in assessment.get("evidence_base", [])) or "none"), ""]
        out += ["| Criterion | Rating | Level meaning | Evidence |", "|---|---|---|---|"]
        for c in assessment["criteria"]:
            rc = ids.get(c["id"], {})
            r = c.get("rating")
            meaning = rc.get("levels", {}).get(str(r), "") if r else "not assessed"
            out.append(f"| {rc.get('name', c['id'])} | {r if r else '-'} / 4 | {meaning} | {str(c.get('evidence', '')).replace('|', '/')} |")
        out.append("")
        sub = [(c["id"], f) for c in assessment["criteria"] for f in (c.get("findings") or [])]
        if sub:
            out += ["### Findings from visual review", "", "| Severity | Criterion | Issue | Evidence | Recommendation |",
                    "|---|---|---|---|---|"]
            for cid, f in sorted(sub, key=lambda t: SEVERITIES.index(t[1]["severity"])):
                out.append(f"| {f['severity']} | {cid} | {f['issue']} | {f.get('evidence', '')} | {f.get('recommendation', '')} |")
            out.append("")
    out += ["## 3. Still requires manual evaluation", "",
            "Automated tools (including axe-core) detect only a subset of WCAG failures. Passing them does not mean "
            "the interface is accessible or WCAG 2.2 AA conformant.", ""]
    out += [f"- [ ] {m}" for m in MANUAL_CHECKS]
    out += ["", "Full checklist: `assets/checklists/accessibility-manual.md`.", ""]
    return "\n".join(out)


def render_html(md_title, sections, assessment, rubric, warnings, report_dir):
    def e(t):
        return html.escape(str(t or ""))
    total = count_by_severity([f for s in sections for f in s["findings"]])
    css = ("body{font:15px/1.55 system-ui,sans-serif;color:#1d1f21;max-width:72rem;margin:2rem auto;padding:0 1.25rem}"
           "h1{font-size:1.9rem;margin-block:0 .25rem}h2{margin-block-start:2.5rem;border-block-end:1px solid #d6d8da;padding-block-end:.3rem}"
           "table{border-collapse:collapse;width:100%;font-size:.88rem;margin-block:.75rem}th,td{border:1px solid #d6d8da;padding:.4rem .55rem;text-align:start;vertical-align:top}"
           "th{background:#f3f4f5}.sev{font-weight:600;text-transform:uppercase;font-size:.75rem;letter-spacing:.03em}"
           ".critical{color:#9b1c1c}.major{color:#b4380e}.minor{color:#8a5a00}.info{color:#245c8a}"
           ".shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(14rem,1fr));gap:.75rem}"
           ".shots figure{margin:0}.shots img{width:100%;height:auto;border:1px solid #d6d8da}.shots figcaption{font-size:.75rem;color:#555}"
           ".note{color:#444;font-size:.9rem}blockquote{border-inline-start:3px solid #b4380e;margin:0;padding-inline-start:1rem}")
    h = [f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
         f"<title>{e(md_title)}</title><style>{css}</style></head><body><h1>{e(md_title)}</h1>"
         f"<p class='note'>Generated {_dt.datetime.now().strftime('%Y-%m-%d %H:%M')} by ui-ux-design-engine. Deterministic "
         "results and subjective judgements are reported separately; no overall score is computed.</p>"]
    h.append("<table><tr><th>Severity</th><th>Deterministic findings</th></tr>" +
             "".join(f"<tr><td class='sev {s}'>{s}</td><td>{total[s]}</td></tr>" for s in SEVERITIES) + "</table>")
    if warnings:
        h.append("<blockquote><strong>Report warnings</strong><ul>" + "".join(f"<li>{e(w)}</li>" for w in warnings) + "</ul></blockquote>")
    h.append("<h2>1. Deterministic checks</h2>")
    for s in sections:
        h.append(f"<h3>{e(s['tool'])}</h3><p class='note'>Source: {e(s['source'])}</p>")
        if s["findings"]:
            h.append("<table><tr><th>Severity</th><th>Finding</th><th>Detail</th><th>Evidence</th><th>Recommendation</th></tr>")
            for f in sorted(s["findings"], key=lambda f: SEVERITIES.index(f["severity"])):
                w = f" (WCAG {e(f['wcag'])})" if f.get("wcag") else ""
                h.append(f"<tr><td class='sev {f['severity']}'>{f['severity']}</td><td>{e(f['title'])}{w}</td>"
                         f"<td>{e(f['detail'])}</td><td>{e(f.get('evidence'))}</td><td>{e(f['recommendation'])}</td></tr>")
            h.append("</table>")
        else:
            h.append("<p>No findings.</p>")
        for n in s["notes"]:
            h.append(f"<p class='note'>Note: {e(n)}</p>")
        if s["screenshots"]:
            h.append("<div class='shots'>")
            for p in s["screenshots"][:40]:
                try:
                    rel = os.path.relpath(p, report_dir) if os.path.isabs(p) or os.path.exists(p) else p
                except ValueError:  # Windows: different drives
                    rel = p
                h.append(f"<figure><img loading='lazy' src='{e(rel)}' alt='Screenshot {e(os.path.basename(p))}'>"
                         f"<figcaption>{e(os.path.basename(p))}</figcaption></figure>")
            h.append("</div>")
    h.append("<h2>2. Subjective design assessment</h2>")
    if not assessment:
        h.append("<p><strong>No assessment supplied.</strong> Visual quality has not been evaluated in this report.</p>")
    else:
        ids = {c["id"]: c for c in rubric.get("criteria", [])}
        h.append(f"<p>Assessor: {e(assessment.get('assessor'))}<br>Basis: {e(assessment.get('basis'))}<br>Evidence: "
                 f"{e(', '.join(assessment.get('evidence_base', [])) or 'none')}</p>")
        h.append("<table><tr><th>Criterion</th><th>Rating</th><th>Level meaning</th><th>Evidence</th></tr>")
        for c in assessment["criteria"]:
            rc = ids.get(c["id"], {})
            r = c.get("rating")
            h.append(f"<tr><td>{e(rc.get('name', c['id']))}</td><td>{r if r else '-'} / 4</td>"
                     f"<td>{e(rc.get('levels', {}).get(str(r), '') if r else 'not assessed')}</td><td>{e(c.get('evidence'))}</td></tr>")
        h.append("</table>")
        sub = [(c["id"], f) for c in assessment["criteria"] for f in (c.get("findings") or [])]
        if sub:
            h.append("<table><tr><th>Severity</th><th>Criterion</th><th>Issue</th><th>Evidence</th><th>Recommendation</th></tr>")
            for cid, f in sorted(sub, key=lambda t: SEVERITIES.index(t[1]["severity"])):
                h.append(f"<tr><td class='sev {f['severity']}'>{f['severity']}</td><td>{e(cid)}</td><td>{e(f['issue'])}</td>"
                         f"<td>{e(f.get('evidence'))}</td><td>{e(f.get('recommendation'))}</td></tr>")
            h.append("</table>")
    h.append("<h2>3. Still requires manual evaluation</h2><p>Automated tools detect only a subset of WCAG failures; "
             "passing them is not conformance.</p><ul>" + "".join(f"<li>{e(m)}</li>" for m in MANUAL_CHECKS) + "</ul>")
    h.append("</body></html>")
    return "".join(h)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", nargs="*", default=[], help="tool JSON outputs (globs allowed)")
    ap.add_argument("--assessment", help="subjective assessment JSON")
    ap.add_argument("--rubric", default=DEFAULT_RUBRIC)
    ap.add_argument("--validate-assessment", metavar="FILE", help="only validate an assessment file")
    ap.add_argument("--format", choices=["md", "html"], default=None, help="default: from --out extension, else md")
    ap.add_argument("--out", help="output file (default: print markdown to stdout)")
    ap.add_argument("--title", default="UI/UX design review")
    ap.add_argument("--fail-on", default="none", choices=["critical", "major", "minor", "info", "none"])
    args = ap.parse_args(argv)

    rubric = load_json(args.rubric) if os.path.exists(args.rubric) else {"criteria": []}
    if args.validate_assessment:
        errs = validate_assessment(load_json(args.validate_assessment), rubric)
        for x in errs:
            print(f"invalid: {x}", file=sys.stderr)
        print("assessment valid" if not errs else f"{len(errs)} problem(s)")
        return EXIT_OK if not errs else EXIT_USAGE

    files = []
    for pattern in args.input:
        matched = glob.glob(pattern)
        if not matched:
            die(f"no input matches {pattern}")
        files.extend(sorted(matched))
    if not files and not args.assessment:
        die("provide --input tool results and/or --assessment")
    sections = []
    for f in files:
        data = load_json(f)
        if not isinstance(data, dict):
            die(f"{f}: expected a JSON object produced by one of the skill's tools")
        sections.append(normalise(data, f))
    assessment, warnings = None, []
    if args.assessment:
        assessment = load_json(args.assessment)
        errs = validate_assessment(assessment, rubric)
        if errs:
            for x in errs:
                print(f"invalid assessment: {x}", file=sys.stderr)
            return EXIT_USAGE
        visual = {c["id"] for c in rubric.get("criteria", []) if c.get("requiresVisualEvidence")}
        if assessment.get("basis") == "code-only":
            rated = [c["id"] for c in assessment["criteria"] if c.get("rating") and c["id"] in visual]
            if rated:
                warnings.append("Visual criteria rated without rendered screenshots (low confidence): " + ", ".join(rated))
    if not any(s["tool"] == "capture_screenshots" or s["screenshots"] for s in sections):
        warnings.append("No screenshots included: the rendered interface was not inspected for this report.")

    fmt = args.format or ("html" if (args.out or "").endswith((".html", ".htm")) else "md")
    if fmt == "html":
        content = render_html(args.title, sections, assessment, rubric, warnings,
                              os.path.dirname(os.path.abspath(args.out)) if args.out else os.getcwd())
    else:
        content = render_md(args.title, sections, assessment, rubric, warnings)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(content)
        total = count_by_severity([f for s in sections for f in s["findings"]])
        print(f"Report written to {args.out} ({sum(total.values())} deterministic findings: "
              + ", ".join(f"{total[s]} {s}" for s in SEVERITIES) + ")")
    else:
        print(content)
    if args.fail_on != "none" and any(at_or_above(f["severity"], args.fail_on) for s in sections for f in s["findings"]):
        return EXIT_FINDINGS
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
