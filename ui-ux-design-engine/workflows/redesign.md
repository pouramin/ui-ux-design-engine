# Workflow: redesign an existing interface

Two modes - confirm which one the user wants if unclear (it changes scope dramatically):
- **Incremental improvement**: keep the system, fix hierarchy, consistency, accessibility,
  responsiveness, copy and states. Most requests ("make it look better", "polish this").
- **Full visual redesign**: new direction and tokens, same functionality and stack unless a
  change is justified and agreed.

In both modes: **preserve business logic and working features; don't replace the stack without
justification; prove no regressions.**

## 1. Baseline

- [ ] Inventory functionality: routes, flows, forms, integrations. Run the existing tests and
      note results (so you can show you didn't break them).
- [ ] Baseline screenshots of every affected screen at gate viewports, light/dark, LTR/RTL as
      applicable:
      `node scripts/capture_screenshots.js <url> --routes <...> --color-schemes light,dark --out-dir screenshots/baseline`
- [ ] Baseline deterministic results:
      `audit_design.py`, `check_responsive.js`, `check_accessibility.js`, `check_interactions.js`
      (`--out baseline-*.json`).
- [ ] Identify the current design system (`existing-project.md` §1).

## 2. Diagnose

- [ ] Visual review of the baseline screenshots (`references/visual-review.md`), heuristic
      review (`references/interaction-design.md`), anti-generic review
      (`references/anti-ai-aesthetics.md`).
- [ ] Write a prioritised findings list: location · issue · impact · severity · fix. Separate
      tool findings (evidence: JSON) from judgement (evidence: screenshot regions).
- [ ] Optional: baseline report
      `python3 scripts/generate_report.py --input baseline-*.json --assessment baseline-assessment.json --out baseline-review.md`
- [ ] Agree the plan with the user for full redesigns (direction options) - for incremental work,
      proceed with the highest-impact, lowest-risk fixes first.

## 3. Plan the change

Incremental: list targeted changes (e.g. "consolidate 23 greys to 9 tokens", "rebuild pricing
hierarchy", "fix 320 px overflow in header", "add empty/error states") and the files they touch.

Full redesign: direction board (`references/art-direction.md`), new tokens
(`design-system.md`), mapping old tokens → new roles (keep old names as deprecated aliases if
other code depends on them), component restyle order (foundations → primitives → composites →
pages).

## 4. Implement in safe steps

- [ ] Change tokens/foundations first, then components, then page layouts.
- [ ] Keep markup/logic changes minimal and purposeful; don't refactor unrelated code.
- [ ] After each step: screenshots + tests (fast loop, see `iterative-refinement.md`).

## 5. Compare and verify

- [ ] `node scripts/visual_regression.js --baseline screenshots/baseline --current screenshots/current --side-by-side --out diff.json`
      - every changed screen was meant to change; unchanged screens didn't.
- [ ] Re-run deterministic checks; compare counts against baseline JSON (findings should go
      down, none new at major/critical).
- [ ] Existing test suite passes; key flows manually exercised (or via
      `check_interactions.js --scenario`).
- [ ] Present before/after composites (from `screenshots/diff/*compare*`) to the user.

## 6. Report

Before/after summary with evidence, improvements by category, what was intentionally not
changed, remaining issues, verification scope and limitations.
