# Workflow: visual and UX audit

For "review this UI", "what's wrong with this design", "audit our app". Output is a findings
report the team can act on - not a redesign (unless asked).

## 1. Scope

- [ ] Screens/routes, user roles, key flows, viewports, themes, locales in scope.
- [ ] Context: product, users, primary tasks (brief, even if short - an audit without knowing
      the users' goals is only a style critique).
- [ ] Access: URL or local build, test account, seed data.

## 2. Collect evidence

```bash
mkdir -p review && cd review
node scripts/capture_screenshots.js <url> --routes <...> --color-schemes light,dark --out-dir shots --out capture.json
node scripts/check_responsive.js <url> --annotate --out-dir shots/responsive --out responsive.json
node scripts/check_accessibility.js <url> --color-schemes light,dark --out a11y.json
node scripts/check_interactions.js <url> --check-links --out interactions.json
node scripts/check_rtl.js <url> --compare --out rtl.json                       # if RTL/localised
python3 scripts/audit_design.py <src-dir> --json --out audit.json                # if source available
```
Run the browser tools per route that matters (each takes one URL). Paths are relative to the
skill directory - adapt to where you run them.

## 3. Review

Using the screenshots (`references/visual-review.md` order) and the rubric
(`assets/evaluation-rubrics/rubric.json`), assess each criterion:
visual identity · originality · typography · colour harmony · composition · visual hierarchy ·
spacing consistency · component consistency · information architecture · usability ·
interaction quality · responsiveness · accessibility · localisation · visual assets ·
functional completeness · performance · polish.

Also apply: Nielsen heuristics (`references/interaction-design.md`), anti-generic review
(`references/anti-ai-aesthetics.md`), content/copy review (`references/ux-writing.md`).

Rules:
- Each finding: location (screenshot file + region/selector), issue, user impact, severity,
  recommendation, and evidence type (tool / visual / heuristic).
- Rate a criterion only with evidence; use `null` when not assessed.
- Tool findings are confirmed on screenshots before being called problems where the tool is
  heuristic (audit_design anti-generic signals are context-dependent).
- Prioritise: impact on users × frequency × effort. Lead with the top 5.

## 4. Report

```bash
cp assets/evaluation-rubrics/assessment.template.json assessment.json   # fill it in
python3 scripts/generate_report.py --validate-assessment assessment.json
python3 scripts/generate_report.py --input *.json --assessment assessment.json \
       --out design-review.md --title "<Product> UI audit"
```
(Use `--format html` for a shareable page.) The report separates deterministic results from
judgement and computes no overall score - don't add one.

Deliver: summary (top issues, strengths), findings by severity, quick wins vs. structural
work, what was not reviewed (screen readers, real devices, unauthenticated/authenticated
areas), and screenshots referenced.

If you cannot view images: say so, set `basis: "code-only"`, and rate only non-visual criteria.
