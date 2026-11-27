# ui-ux-design-engine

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

Same brief, built twice: once as a quick one-shot, once following the skill. Both measured by
the skill's own tools. Full numbers: [`showcase/RESULTS.md`](showcase/RESULTS.md); open
[`showcase/index.html`](showcase/index.html) for the gallery.

| | Without skill | With skill |
|---|---|---|
| Landing page | <img src="showcase/01-landing/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/01-landing/with-skill/shots/index-html-1280-light.png" width="300"> |
| Dashboard | <img src="showcase/02-dashboard/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/02-dashboard/with-skill/shots/index-html-1280-light.png" width="300"> |
| Persian RTL checkout | <img src="showcase/03-persian-checkout/without-skill/shots/index-html-1280-light.png" width="300"> | <img src="showcase/03-persian-checkout/with-skill/shots/index-html-1280-light.png" width="300"> |

Findings from the deterministic tools (critical + major, summed over responsive, accessibility
and RTL checks; the full per-severity table is in `RESULTS.md`):

| Page | Without skill | With skill |
|---|---|---|
| Landing | 7 major, counted per viewport (672 px overflow on a 375 px phone, off-screen buttons, 2.5:1 contrast) | 0 |
| Dashboard | 5 major, counted per viewport (overflow on mobile, contrast) | 0 |
| Persian checkout | 1 critical, 4 major, counted per viewport (unlabeled select, physical CSS in RTL, overflow, contrast) | 0 |

**Read this before quoting the table.** The same agent wrote both sides and had already read the
skill, so the baselines are not a clean "never saw the skill" run; the tools are the skill's own,
and the with-skill pages were tuned to pass them; the with-skill side took several times more steps.
Tools measure specific defects, not taste - judge the screenshots yourself. Several real defects in
the with-skill pages (a gap under form legends, a wrapped CTA, a swatch invisible in dark mode)
passed every tool and were found only by looking, which is the skill's own point.

## Install

```bash
git clone https://github.com/YOUR-USERNAME/ui-ux-design-engine.git
cp -r ui-ux-design-engine/ui-ux-design-engine ~/.claude/skills/     # or your agent's skills folder
cd ~/.claude/skills/ui-ux-design-engine && npm install && npx playwright install chromium
```

Per-agent folders, usage examples and the tool list are in
[`ui-ux-design-engine/README.md`](ui-ux-design-engine/README.md). On Windows write `python` or
`py -3` where the docs say `python3`.

## Status

v1.0.2. 160 tests (116 Python + 44 Node) pass on Windows, and from a fresh unzip of the release
zip. A Linux+Windows CI workflow is included but has **not been run yet**; the first push may need
fixes (the Linux runner has different fallback fonts than the machine the showcase was built on).
Not tested: automatic activation in each agent, screen readers, real devices, non-Chromium
browsers. See [`AUDIT.md`](AUDIT.md).

## Licence

MIT. Bundled Vazirmatn font: SIL OFL 1.1 (see its licence file).
