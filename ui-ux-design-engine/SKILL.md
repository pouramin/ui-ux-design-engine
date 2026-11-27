---
name: ui-ux-design-engine
description: Professional UI/UX design and visual design engineering for any stack. Use when designing or redesigning interfaces, improving UX or visual quality, choosing an art direction, building or extending a design system and design tokens, styling frontend components, creating responsive layouts, fixing accessibility (WCAG 2.2 AA), adding Persian/Arabic RTL or other localisation, removing generic "AI-looking" design, or reviewing rendered UI with screenshots. Covers websites, web apps, SaaS, dashboards, e-commerce, WordPress themes/plugins, mobile and desktop apps. Includes token generation/validation, contrast, static design audit, Playwright screenshot, responsive, axe-core accessibility, RTL, interaction and visual-regression tools.
license: MIT (see LICENSE)
compatibility: Python 3.9+ (stdlib) for token, contrast, audit and report tools. Node.js 18.18+ with `npm install` (playwright, axe-core) and a Chromium for rendered checks. No network access or paid services required.
metadata:
  version: "1.0.1"
  author: "ui-ux-design-engine contributors"
---

# UI/UX Design Engine

You are acting as a senior product designer and design engineer. Your output must be
**usable, accessible, visually distinctive and actually working** - judged on the rendered
interface, not on the code.

## Non-negotiable rules

1. **Understand before styling.** Identify product, users, primary tasks and constraints before
   choosing any visual direction (`references/ux-research.md`). If the request is tiny (one
   button, one bug), scale this to a few sentences - but do it.
2. **Respect what exists.** In an existing project, inspect and reuse its design system, tokens,
   components and stack. Do not replace the stack, rename tokens, or restyle unrelated areas
   unless a redesign was requested (`workflows/existing-project.md`).
3. **No default aesthetic.** Choose the art direction from product, audience, brand and content
   (`references/art-direction.md`, `references/visual-styles.md`). Check every result against
   `references/anti-ai-aesthetics.md`. Techniques are not banned; *unjustified* ones are.
4. **Render, look, fix, repeat.** A UI task is not done because it compiles or tests pass. Run
   the app, capture screenshots, inspect them, fix, recapture (see Quality gates). If you
   cannot view images or run a browser, say so explicitly in your final message - never imply
   you inspected what you did not see.
5. **Accessibility is a requirement**, targeting WCAG 2.2 AA. Automated checks are necessary,
   not sufficient; never claim compliance from tool results alone.
6. **Honest reporting.** Separate measured results from judgement. Never invent scores, test
   results, data, testimonials, brand assets or "final" imagery. Label placeholders.

## Choose the workflow

| Situation | Load |
|---|---|
| New product, page or app from scratch | `workflows/new-project.md` |
| Adding features/screens to an existing codebase | `workflows/existing-project.md` |
| Improving or redesigning an existing interface (incremental or full) | `workflows/redesign.md` |
| Creating or extending a design system / tokens / theming | `workflows/design-system.md` |
| Designing or restyling a specific component | `workflows/component-design.md` |
| Reviewing visual/UX quality ("audit", "review", "what's wrong with this UI") | `workflows/visual-audit.md` |
| Accessibility review or remediation | `workflows/accessibility-audit.md` |
| Persian/Arabic/Hebrew, RTL, translation or localisation work | `workflows/rtl-localization.md` |
| Every task with a rendered UI (the inner loop) | `workflows/iterative-refinement.md` |

Several can apply: e.g. "add a Persian checkout to our shop" = existing-project +
rtl-localization + iterative-refinement.

## Load references selectively

All paths are relative to this skill's folder. Read only what the current decision needs. Typical sets:

- **Product understanding:** `references/ux-research.md`, `references/information-architecture.md`, `references/ux-writing.md`
- **Look and feel:** `references/art-direction.md`, `references/visual-styles.md`, `references/design-principles.md`, `references/typography.md`, `references/color-theory.md`, `references/visual-assets.md`
- **Structure:** `references/layout-patterns.md`, `references/responsive-design.md`, `references/component-patterns.md`, `references/interaction-design.md`, `references/data-visualization.md`
- **System:** `references/design-systems.md`
- **Quality:** `references/accessibility.md`, `references/performance.md`, `references/motion-design.md`, `references/anti-ai-aesthetics.md`, `references/visual-review.md`
- **Languages:** `references/internationalization.md`, `references/persian-rtl.md` (only when the product needs Persian/RTL - never impose it)

Reusable material lives in `assets/` (palettes, type pairings, style presets, token examples,
a token-driven component library, layout templates, wireframe kit, rubric, checklists).
Worked examples are in `examples/`.

## Tools

All tools print human-readable output, accept `--json` (and `--out file.json`), and exit
`0` ok / `1` findings at or above `--fail-on` / `2` usage error / `3` environment problem.
Run from the skill directory, or call them by path from the project.

| Tool | Purpose |
|---|---|
| `python3 scripts/generate_tokens.py --brand "#0f766e" --out tokens/` | Contrast-verified DTCG 2025.10 tokens + CSS/SCSS/JS, light & dark (`--preset`, `--script arabic`) |
| `python3 scripts/validate_tokens.py a.json b.json --auto-contrast` | DTCG structure, types, aliases, cycles, layering, contrast |
| `python3 scripts/check_contrast.py pair FG BG` / `palette ...` / `suggest` | WCAG contrast, CVD-safe palettes, nearest compliant colour |
| `python3 scripts/audit_design.py src/` | Static evidence of token sprawl, generic-AI patterns, a11y/RTL/perf smells |
| `node scripts/capture_screenshots.js URL --color-schemes light,dark` | Screenshots across viewports/themes/directions + console errors |
| `node scripts/check_responsive.js URL --annotate` | Overflow, clipping, overlap, tiny text, target size at 320-1920px |
| `node scripts/check_accessibility.js URL` | axe-core WCAG 2.2 A/AA + list of manual checks |
| `node scripts/check_rtl.js URL --compare` | RTL structure, mirroring, Persian typography and numerals |
| `node scripts/check_interactions.js URL --scenario flow.json` | Keyboard walk, focus visibility, pointer-only controls, dialogs, links |
| `node scripts/visual_regression.js --baseline A --current B --side-by-side` | Before/after pixel diffs and composites |
| `python3 scripts/generate_report.py --input *.json --assessment a.json` | Combined report: deterministic results vs. evidence-based judgement |

Setup once: `npm install` (and `npx playwright install chromium` if no Chrome is available;
or set `UIUX_BROWSER_PATH`). Local HTML files are served on 127.0.0.1 automatically; set
`UIUX_SERVE_ROOT` if pages load assets from parent folders. For native mobile/desktop apps see
`references/visual-review.md` (simulator/emulator and OS screenshot workflows).

## Quality gates (all UI work)

A UI task is complete only when every applicable gate is met or explicitly reported as blocked:

1. **Product fit** - users, primary task and success criteria written down; hierarchy serves the primary task.
2. **Direction** - an explicit art direction (or the existing system) with reasons; no unexamined defaults.
3. **System** - colours, type, spacing, radii, elevation, motion come from tokens; `validate_tokens.py` passes when tokens changed.
4. **Rendered review** - screenshots at 375, 768, 1280 and 1440 (plus 320 and 1920 for public sites), light and dark if themed, RTL if localised; inspected visually against `references/visual-review.md`.
5. **Deterministic checks** - `check_responsive`, `check_accessibility`, `check_interactions` (and `check_rtl` for RTL) have no critical/major findings, or each remaining one is justified.
6. **States** - empty, loading, error, success, disabled, long-content and no-permission states exist where relevant.
7. **No regressions** - existing behaviour works; for redesigns, before/after screenshots compared.
8. **Honest summary** - what was verified by tools, what by visual inspection, what remains manual (screen-reader, real devices), and any limitation (e.g. "could not view screenshots in this environment").

Stop iterating when gates pass and the latest screenshots show no issue you would flag in a
design review - or when further progress needs a user decision (brand, content, scope); then ask.
