# ui-ux-design-engine

[![ci](https://github.com/pouramin/ui-ux-design-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/pouramin/ui-ux-design-engine/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-agentskills.io-6b4fbb.svg)](https://agentskills.io)

**An Agent Skill that makes a coding agent design and build UI like a senior product designer and
design engineer, then check the result in a real browser.** It works with Claude Code, Codex, Cursor,
Gemini CLI, GitHub Copilot and other agents that read `SKILL.md` skills. No network calls, no
telemetry, no paid services.

[What it does](#what-it-does) · [Quick start](#quick-start) · [Does it help?](#does-it-help-a-small-honest-comparison) ·
[Verification tiers](#verification-tiers) · [Token cost](#token-cost) · [Layout](#repository-layout) ·
[Limitations](#limitations) · [Contributing](#contributing)

## What it does

- **Designs on purpose.** Product brief, art direction (17 style recipes, 20 token presets, norms measured from 100 real theme demos), anti-"generic AI look"
  checks, 33 component patterns, layout and responsive guidance.
- **Builds a system.** Contrast-verified design tokens (DTCG JSON, CSS, SCSS, JS; light and dark) from
  one brand colour, plus a validator.
- **Uses colour, not just contrast.** A second hue (`--scheme` / `--secondary`), vibrance levels,
  vivid decorative colours, tinted section backgrounds and a `--preview` page to compare palettes
  (see [`showcase/colour/`](showcase/colour/)). Contrast is still measured for every text pair.
- **Handles accessibility and RTL.** WCAG 2.2 AA guidance, axe-core checks, and first-class
  Persian/Arabic RTL (structure, bidi, typography, digits) with a bundled OFL font.
- **Looks at the result.** Playwright screenshots, responsive, accessibility, keyboard/interaction and
  RTL checks, and before/after visual diffs.
- **Reports honestly.** It separates what tools measured from what it saw, never invents scores or
  data, and says so when it could not render something.
- **Stays cheap.** About 2,000 tokens when triggered; references load only when a decision needs
  them; three verification tiers so a small edit does not pay for a full audit.

## Quick start

```bash
git clone https://github.com/pouramin/ui-ux-design-engine.git
cp -r ui-ux-design-engine/ui-ux-design-engine ~/.claude/skills/      # or your agent's skills folder
cd ~/.claude/skills/ui-ux-design-engine && npm install && npx playwright install chromium
```

Or download `ui-ux-design-engine.zip` from the [latest release](https://github.com/pouramin/ui-ux-design-engine/releases/latest)
and unzip it into the skills folder. Folder locations per agent, and every tool command, are in
[`ui-ux-design-engine/README.md`](ui-ux-design-engine/README.md).

- Requirements: Python 3.9+ (standard library only), Node.js 18.18+ and Chromium for the rendered
  checks. The guidance itself works without any of them (Lite tier).
- On Windows write `python` or `py -3` where the docs say `python3`.

Then just ask your agent for UI work:

> Redesign the pricing page; it looks like a generic template.
> Generate a design system with light and dark themes from brand colour `#9a3412`.
> Audit the admin dashboard and fix the worst usability issues.
> Add Persian (RTL) support to the checkout.

Tools also run on their own, for example:

```bash
python scripts/generate_tokens.py --preset editorial --brand "#9a3412" --out tokens/
python scripts/check_contrast.py pair "#6b7280" "#ffffff"
node scripts/check_responsive.js http://localhost:3000
node scripts/check_accessibility.js http://localhost:3000
```

## Does it help? A small, honest comparison

Same brief, built twice: a fresh agent session with only the brief (no skill, one pass, nothing
rendered) and a run that follows the skill. Both measured by the skill's own tools. Full numbers:
[`showcase/RESULTS.md`](showcase/RESULTS.md); open [`showcase/index.html`](showcase/index.html)
for the gallery.

| | Without skill | With skill |
|---|---|---|
| Landing page | <img src="showcase/01-landing/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/01-landing/with-skill/shots/index-html-1280-light.png" width="300"> |
| Dashboard | <img src="showcase/02-dashboard/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/02-dashboard/with-skill/shots/index-html-1280-light.png" width="300"> |
| Persian RTL checkout | <img src="showcase/03-persian-checkout/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/03-persian-checkout/with-skill/shots/index-html-1280-light.png" width="300"> |

Critical + major findings from the responsive, accessibility and RTL tools (counted per viewport
or per check; the full table is in `RESULTS.md`):

| Page | Without skill | With skill |
|---|---|---|
| Landing | 9 major (off-screen controls, contrast, small text) | 0 |
| Dashboard | 5 major (horizontal overflow on phones, contrast, truncated text) | 0 |
| Persian checkout | 6 major (letter-spacing on Persian text, physical left/right CSS, contrast, small Persian text) | 0 |

**What this does and does not show.**
- The clean one-shot pages are strong: richer content, more interaction and dark mode than the
  with-skill pages, which are plainer. The skill's measurable edge here is **fewer defects**
  (phones, contrast, RTL correctness), not a richer or prettier design. Whether the plainer,
  checked result is better for you is a judgement call - look at the screenshots.
- I wrote the with-skill side and tuned it to pass the same tools that score it; three briefs and
  one run per side is illustrative, not statistics. Two real defects in the with-skill pages (a
  wrapped CTA, a swatch invisible in dark mode) passed every tool and were found only by looking.
- An earlier version of this table used weaker baselines I wrote myself; see `showcase/BRIEFS.md`.

## Colour

The token generator no longer stops at one brand colour. Same brand, old versus new:

| One colour (before) | Teal + coral, vivid (`--preset vibrant-consumer`) |
|---|---|
| <img src="showcase/colour/shots/one-colour-old-behaviour-html-1500-light.png" width="420"> | <img src="showcase/colour/shots/vibrant-consumer-teal-coral-html-1500-light.png" width="420"> |

```bash
python scripts/generate_tokens.py --brand "#2a9d8f" --secondary "#f4845f" --vibrance vivid --out tokens/ --preview palette.html
python scripts/generate_tokens.py --brand "#f97316" --scheme complementary --out tokens/    # derive the second hue
```

New roles: `secondary.*`, `accent.vivid` / `secondary.vivid` (decorative, never body text) and
`bg.tint`, `bg.tint-strong`, `bg.tint-secondary` (tinted bands). Existing roles keep their values.
More combinations: [`showcase/colour/`](showcase/colour/).

### Learned from real themes

`references/market-patterns.md` records what 100 live WordPress theme demos do (38 Persian/RTL, 62
English; [`research/`](research/)): a near-white page in 9 of 10, a dark or photographic hero, one strong
accent often paired with a contrasting action colour, 16 px body text, and a row per product type. Four
presets come from it (`hospitality-warm`, `trade-amber`, `learning-gradient`, `care-teal`). It is a norm to
start from or beat, not a quality benchmark; sample sizes per product type are small (2-4).

## Verification tiers

The skill scales its checking to the task, so small edits stay cheap:

| Tier | For | What the agent does |
|---|---|---|
| **Lite** (default) | Small edits, bug fixes, no browser available | Follows the design rules, runs the static audit and contrast check. No screenshots. |
| **Standard** | A new page, screen or component | Responsive + accessibility checks, looks at screenshots at 375 and 1280 px. |
| **Full** | Redesigns, public sites, design systems, RTL, final delivery | All viewports and themes, interaction and RTL checks, before/after comparison. |

## Token cost

Measured with [`tools/token_budget.py`](tools/token_budget.py) (about 4 characters per token):

| | Tokens |
|---|---|
| `SKILL.md`, loaded when the skill triggers | ~2,000 |
| Mean per workflow (SKILL.md + workflow + cited references) | ~9,100 |
| All 23 references together (never loaded at once) | ~43,800 |

The saving from the Lite and Standard tiers (fewer screenshots and tool runs) is an estimate, not a
measurement; see [`AUDIT.md`](AUDIT.md).

## Repository layout

```
ui-ux-design-engine/   the skill: SKILL.md, workflows/, references/, scripts/, assets/, examples/, tests/
showcase/              before/after pages with and without the skill, briefs, measured results
research/              tools and aggregated data behind references/market-patterns.md (no screenshots)
tools/                 token_budget.py, make_zip.py (builds the release zip)
AUDIT.md               strengths and weaknesses with evidence, and what was not tested
CHANGELOG.md           release history
.github/               CI (Linux + Windows), release automation, issue and PR templates
```

## Limitations

- Automatic activation was not verified in every agent; use the
  [activation report](https://github.com/pouramin/ui-ux-design-engine/issues/new?template=activation_report.md)
  template if it does not trigger as expected.
- Rendered checks use Chromium only; screen readers, real devices and other browsers are manual.
- The tools measure specific defects, not taste. Several real layout issues in the showcase passed
  every tool and were found only by looking at screenshots.
- Fonts other than the bundled Vazirmatn fall back to system fonts unless you self-host them.

## Roadmap

- Report back from live-agent testing (activation, tier choice, token use).
- Per-page market data (shop, blog, checkout), not just home pages; a larger sample per product type.
- ThemeForest and other sources, if their previews can be studied within their rules.
- `--brief` output mode for the tools.
- More showcase briefs with clean baselines.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run `npm test` (and `npm run typecheck` for JavaScript) in
`ui-ux-design-engine/` before opening a pull request. Security notes: [SECURITY.md](SECURITY.md).

## Licence

MIT, see [LICENSE](LICENSE). The bundled Vazirmatn font is under the SIL OFL 1.1 (licence file
included). Built with [Playwright](https://playwright.dev) (Apache-2.0) and
[axe-core](https://github.com/dequelabs/axe-core) (MPL-2.0).
