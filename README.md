# ui-ux-design-engine

[![ci](https://github.com/pouramin/ui-ux-design-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/pouramin/ui-ux-design-engine/actions/workflows/ci.yml)

An [Agent Skill](https://agentskills.io) that makes a coding agent work like a senior product
designer and design engineer: understand the product, choose an art direction on purpose, build
a token-based design system, then **render the result, look at it, and measure it** before
calling the work done. Framework-agnostic, no network calls, no telemetry, MIT.

```
ui-ux-design-engine/   the skill (copy this folder into your agent's skills directory)
tools/                 token_budget.py: tokens loaded per workflow
showcase/              before/after pages built with and without the skill, with measured results
AUDIT.md               strengths and weaknesses, with evidence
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

## Install

```bash
git clone https://github.com/pouramin/ui-ux-design-engine.git
cp -r ui-ux-design-engine/ui-ux-design-engine ~/.claude/skills/     # or your agent's skills folder
cd ~/.claude/skills/ui-ux-design-engine && npm install && npx playwright install chromium
```

Per-agent folders, usage examples and the tool list are in
[`ui-ux-design-engine/README.md`](ui-ux-design-engine/README.md). On Windows write `python` or
`py -3` where the docs say `python3`.

## Status

v1.0.5. 162 tests (117 Python + 45 Node) pass locally on Windows. CI (Linux + Windows,
`.github/workflows/ci.yml`) was green at v1.0.4; its first Windows runs found a real encoding bug
that is fixed there. Check the Actions tab for the current result. Not tested: automatic activation in each
agent, screen readers, real devices, non-Chromium browsers. See [`AUDIT.md`](AUDIT.md).

## Licence

MIT. Bundled Vazirmatn font: SIL OFL 1.1 (see its licence file).
