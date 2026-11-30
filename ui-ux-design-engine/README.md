# ui-ux-design-engine

An [Agent Skill](https://agentskills.io) that makes a coding agent work like a senior product
designer and design engineer: understand the product, choose an art direction on purpose, build
a token-based design system, design components and layouts, and **verify the rendered result
with screenshots and real checks** before calling the work done.

Framework-agnostic (plain HTML/CSS, React, Vue, Svelte, Angular, WordPress, native apps), no
paid services, no network calls, no telemetry.

## What's inside

| Part | Contents |
|---|---|
| `SKILL.md` | Activation, rules, verification tiers (Lite / Standard / Full), workflow selection, tool table (≈100 lines; loads the rest on demand) |
| `workflows/` (9) | new project, existing project, redesign, design system, component design, visual audit, accessibility audit, RTL/localisation, iterative refinement |
| `references/` (22) | UX research, IA, interaction design, design principles, 17 visual styles, art direction, design systems, typography, colour, layouts, 33 component patterns, data viz, responsive, WCAG 2.2, motion, assets, UX writing, i18n, Persian/RTL, anti-generic-AI aesthetics, performance, visual review (incl. native apps) |
| `scripts/` (11 tools) | token generation & validation (DTCG 2025.10), contrast & CVD, static design audit, Playwright screenshots, responsive, axe-core accessibility, RTL, interactions, visual regression, report generator |
| `assets/` | palettes, type pairings, 16 style presets, example tokens, token-driven component library, 4 layout templates (incl. Persian checkout), wireframe kit, rubric, checklists |
| `examples/` | 5 worked examples with real tool output, a scenario file, a filled assessment |
| `tests/` | pytest + node:test suites with 9 HTML fixtures (marketing, SaaS dashboard, e-commerce, admin, mobile, Persian RTL, broken RTL, poorly designed, defects) |

## Requirements

- **Python 3.9+** (standard library only) - token, contrast, audit and report tools.
- **Node.js 18.18+** and `npm install` (installs `playwright` and `axe-core`) - rendered checks.
- **A Chromium browser**: `npx playwright install chromium`, or point `UIUX_BROWSER_PATH`
  at an existing Chrome/Chromium/Edge executable.
- Tests only: `pip install pytest`.
- **Windows:** the docs write `python3`; on Windows use `python` or `py -3` instead (`npm run test:py`
  picks a working interpreter for you).

## Install

Copy (or clone) the `ui-ux-design-engine/` folder into the skills directory of your agent, then
run `npm install` inside it once.

| Agent | Project-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/ui-ux-design-engine/` | `~/.claude/skills/ui-ux-design-engine/` |
| OpenAI Codex | `.agents/skills/ui-ux-design-engine/` | `~/.agents/skills/` (older builds: `~/.codex/skills/`) |
| Cursor | `.cursor/skills/ui-ux-design-engine/` | `~/.cursor/skills/` |
| Gemini CLI | `.gemini/skills/ui-ux-design-engine/` | `~/.gemini/skills/` |
| GitHub Copilot / VS Code | `.github/skills/ui-ux-design-engine/` | `~/.copilot/skills/` |
| Others supporting Agent Skills | the agent's skills folder (many also scan `.agents/skills/`) | |

Skill folder locations change between agent versions - check your agent's documentation if the
skill is not discovered. Claude.ai / Claude apps: upload `ui-ux-design-engine.zip` as a custom
skill (browser tools then need a code-execution environment with Node and Chromium).

```bash
unzip ui-ux-design-engine.zip -d ~/.claude/skills/
cd ~/.claude/skills/ui-ux-design-engine
npm install
npx playwright install chromium        # skip if UIUX_BROWSER_PATH points at a local Chrome
python3 -m pytest tests/python -q      # optional self-check
```

Agents without skill support: reference `SKILL.md` from your `AGENTS.md`/rules file and tell
the agent to follow it for UI work.

## Usage

The skill activates for UI/UX requests (design, redesign, design systems, responsive,
accessibility, RTL, visual review). Examples:

- "Redesign the pricing page; it looks like a generic template."
- "Audit the admin dashboard and fix the worst usability issues."
- "Generate a design system with light/dark themes from brand colour #9a3412."
- "Add Persian (RTL) support to the checkout."

Tools can also be used directly:

```bash
python3 scripts/generate_tokens.py --preset editorial --brand "#9a3412" --out tokens/
python3 scripts/generate_tokens.py --preset vibrant-consumer --out tokens/ --preview palette.html   # second hue, vivid, tinted bands
python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json tokens/tokens.theme.light.json --auto-contrast
python3 scripts/check_contrast.py pair "#6b7280" "#ffffff"
python3 scripts/audit_design.py src/
node scripts/capture_screenshots.js http://localhost:3000 --routes /,/pricing --color-schemes light,dark
node scripts/check_responsive.js http://localhost:3000 --annotate
node scripts/check_accessibility.js http://localhost:3000
node scripts/check_rtl.js http://localhost:3000/fa --compare
node scripts/check_interactions.js http://localhost:3000 --scenario flow.json
node scripts/visual_regression.js --baseline shots/before --current shots/after --side-by-side
python3 scripts/generate_report.py --input *.json --assessment assessment.json --out review.md
```
Every tool has `--help`, `--json`/`--out`, and exit codes `0` ok · `1` findings at/above
`--fail-on` · `2` usage error · `3` environment problem (e.g. no browser). Local `.html` files are
served on 127.0.0.1 automatically; set `UIUX_SERVE_ROOT` when a page loads files from parent
folders.

## Dependencies

| Dependency | Licence | Used by |
|---|---|---|
| [playwright](https://playwright.dev) ^1.49 | Apache-2.0 | all browser tools |
| [axe-core](https://github.com/dequelabs/axe-core) ^4.10 | MPL-2.0 | `check_accessibility.js` |
| Chromium (via Playwright or system) | BSD-style | rendering |
| pytest ≥ 7 (tests only) | MIT | Python tests |
| Vazirmatn (bundled font) | SIL OFL 1.1 | Persian fixtures and template |

## Honesty by design

- Visual quality is never scored by code. `generate_report.py` separates deterministic results
  from evidence-based judgement and computes no overall score.
- Automated accessibility results are reported as such - never as WCAG conformance.
- If the agent cannot run a browser or view images, the skill requires it to say so.

## Testing

```bash
npm test            # python + node suites
npm run test:py     # pytest
npm run test:js     # node --test (needs Chromium)
```
Latest results: `VALIDATION_REPORT.md`.

## Licence

MIT - see `LICENSE`. Third-party components keep their own licences (above).
