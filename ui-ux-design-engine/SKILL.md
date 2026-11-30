---
name: ui-ux-design-engine
description: UI/UX and visual design engineering for any stack - new UI, redesigns, art direction, design systems and tokens, components, responsive layouts, WCAG 2.2 AA accessibility, Persian/Arabic RTL localisation, removing generic AI-looking design, and screenshot-based review. Use for design-quality work on websites, web apps, dashboards, e-commerce, WordPress and native apps; not for backend or logic-only changes. Includes token, contrast, audit, responsive, axe-core, RTL and visual-regression tools.
license: MIT (see LICENSE)
compatibility: Python 3.9+ (stdlib) for token, contrast, audit and report tools. Node.js 18.18+ with `npm install` (playwright, axe-core) and a Chromium for rendered checks. No network access or paid services required. The guidance works without them; only rendered checks need the browser.
metadata:
  version: "1.0.8"
  author: "pouramin"
---

# UI/UX Design Engine

Act as a senior product designer and design engineer. Output must be **usable, accessible,
distinctive and working**, judged on the rendered interface, not on the code.

## Rules

1. **Understand first.** Product, users, primary task, constraints (`references/ux-research.md`). Tiny request = a few sentences, not skipped.
2. **Respect what exists.** Reuse the project's stack, tokens and components; restyle unrelated areas only if a redesign was asked for (`workflows/existing-project.md`).
3. **No default aesthetic.** Pick the direction from product, audience and content (`references/art-direction.md`, `references/visual-styles.md`); check it against `references/anti-ai-aesthetics.md`. Techniques are fine when justified, not when they appear by default.
4. **Look at the result.** Compiling is not done. Render and view it at the depth the tier below calls for. If you cannot run a browser or view images, say so; never imply you inspected what you did not see.
5. **Accessibility is a requirement** (WCAG 2.2 AA). Tools are necessary, not sufficient; never claim compliance from tool output alone.
6. **Report honestly.** Separate measured from judged. Never invent scores, data, testimonials or brand assets; label placeholders.

## Pick a verification tier (cost scales with the task)

| Tier | Use for | Do |
|---|---|---|
| **Lite** (default) | Small edits, bug fixes, existing-project changes, no browser available | Follow the design rules; run `audit_design.py` on the changed files and `check_contrast.py` on new colour pairs. No screenshots needed. State what was not rendered. |
| **Standard** | New page, screen or component | If a browser is available: `check_responsive.js` + `check_accessibility.js` on the page, and look at screenshots at **375 and 1280** only. Fix, re-run once. |
| **Full** | Redesign, public site, design system, RTL/localised UI, final delivery | All gate viewports (375, 768, 1280, 1440; plus 320 and 1920 for public sites), light and dark if themed, `check_interactions.js`, `check_rtl.js` for RTL, before/after comparison, states checklist. |

Rendered tools are optional for a user's setup; Lite always works. Choose the lowest tier that
fits and say which you used.

## Choose the workflow

| Situation | Load |
|---|---|
| New product, page or app | `workflows/new-project.md` |
| Add to an existing codebase | `workflows/existing-project.md` |
| Improve or redesign an interface | `workflows/redesign.md` |
| Design system, tokens, theming | `workflows/design-system.md` |
| One component | `workflows/component-design.md` |
| Review ("what's wrong with this UI") | `workflows/visual-audit.md` |
| Accessibility review or fix | `workflows/accessibility-audit.md` |
| Persian/Arabic/Hebrew, RTL, localisation | `workflows/rtl-localization.md` |
| Any rendered UI (the inner loop) | `workflows/iterative-refinement.md` |

Combine as needed (e.g. a Persian checkout in a shop = existing-project + rtl-localization).

## References (load only what the decision needs)

All under `references/`; read the workflow's own list first.
- Product: `references/ux-research.md`, `references/information-architecture.md`, `references/ux-writing.md`
- Look and feel: `references/art-direction.md`, `references/visual-styles.md`, `references/design-principles.md`, `references/typography.md`, `references/color-theory.md`, `references/market-patterns.md` (what real themes do, by product type), `references/visual-assets.md`
- Structure: `references/layout-patterns.md`, `references/responsive-design.md`, `references/component-patterns.md`, `references/interaction-design.md`, `references/data-visualization.md`
- System: `references/design-systems.md`
- Quality: `references/accessibility.md`, `references/performance.md`, `references/motion-design.md`, `references/anti-ai-aesthetics.md`, `references/visual-review.md`
- Languages: `references/internationalization.md`, `references/persian-rtl.md` (only when the product needs RTL; never impose it)

**Large files** (`component-patterns`, `persian-rtl`, `visual-styles`) start with a contents
list: find the section with `grep -n "Name" file` and read only that part.

## Assets (copy, do not open)

`assets/` holds ready-made files; copy them with a shell command and open only what you must
edit: `component-library/` (token-driven CSS/JS + demo), `layout-templates/` (landing,
dashboard, article, Persian checkout), `design-tokens/` (example output), `color-palettes/`,
`typography-pairings/`, `visual-references/` (style presets), `wireframes/`, `checklists/`,
`evaluation-rubrics/`. Worked examples: `examples/`.

## Tools

Run from the skill folder (`python` or `python3`; on Windows also `py -3`). Human-readable output,
`--json`/`--out`, exit `0` ok / `1` findings / `2` usage / `3` environment. Setup once for
rendered tools: `npm install` and `npx playwright install chromium` (or set `UIUX_BROWSER_PATH`).
Local HTML is served on 127.0.0.1 automatically (`UIUX_SERVE_ROOT` for parent-folder assets).

| Tool | Purpose |
|---|---|
| `scripts/generate_tokens.py --brand "#0f766e" --out tokens/` | Contrast-checked DTCG tokens + CSS/SCSS/JS, light and dark (`--preset`, `--script arabic`, `--scheme`/`--secondary` second hue, `--vibrance`, `--preview palette.html`) |
| `scripts/validate_tokens.py a.json b.json --auto-contrast` | Token structure, aliases, layering, contrast |
| `scripts/check_contrast.py pair FG BG` (`palette`, `suggest`) | WCAG contrast, colour-blind-safe palettes, nearest compliant colour |
| `scripts/audit_design.py src/` | Static token-sprawl, generic-AI, a11y, RTL and performance smells |
| `scripts/capture_screenshots.js URL` | Screenshots by viewport/theme/direction + console errors |
| `scripts/check_responsive.js URL` | Overflow, clipping, overlap, tiny text, targets, 320-1920 px |
| `scripts/check_accessibility.js URL` | axe-core WCAG 2.2 A/AA + manual-check list |
| `scripts/check_rtl.js URL --compare` | RTL structure, mirroring, Persian typography |
| `scripts/check_interactions.js URL` | Keyboard walk, focus, dialogs, links (`--scenario flow.json`) |
| `scripts/visual_regression.js --baseline A --current B` | Before/after pixel diffs and composites |
| `scripts/generate_report.py --input *.json` | Combined report: measured results vs. judgement |

Native mobile/desktop apps: `references/visual-review.md`.

## Done means

Product fit and direction stated; colours, type, spacing, motion from tokens (`validate_tokens.py`
passes if tokens changed); states present where relevant (empty, loading, error, success,
disabled, long content); checks of the chosen tier clean or each remaining finding justified; no
regressions; and an honest summary of what tools verified, what you saw, what is still manual
(screen readers, real devices) and any limitation. Stop when that holds and the latest screenshots
show nothing you would flag in a design review, or when a user decision is needed (brand,
content, scope); then ask.
