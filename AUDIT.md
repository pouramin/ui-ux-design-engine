# Audit: ui-ux-design-engine v1.0.0

Audited 2026-11-27 (v1.0.0), token work applied in v1.0.2, on Windows 11 (Python 3.11 / 3.14, Node 26, Playwright 1.65, axe-core 4.14).
Everything below was observed by reading the skill and running it; where something is a
judgement or could not be tested, it says so.

## Verdict

A well-built, unusually honest skill whose **tools are its strongest part** and whose
**process rules were its biggest cost** (reduced in v1.0.2 with verification tiers). In the three
before/after pairs (`showcase/`) the with-skill version had no critical/major findings from the
tools, while clean one-shot versions written by fresh agent sessions without the skill had 9, 5
and 6 (off-screen controls, contrast, phone overflow, Persian letter-spacing and physical CSS).
Those one-shot pages were richer and more polished-looking than my with-skill pages, so the skill's
demonstrated edge is **correctness**, not visual richness. It also took several times more steps.
Use it for real UI work; do not expect it to help (or stay out of the way) on a one-line CSS fix
unless you pick the Lite tier.

## Strengths

1. **Progressive disclosure done right.** `SKILL.md` is ~100 lines (~1,950 tokens in v1.0.2; ~2,150 in
   v1.0.0); the 22 references (~42k tokens in total) and 9 workflows are loaded only when a decision needs them.
2. **The tools find real defects and are deterministic.** On the three clean one-shot pages
   (written without the skill) they found: off-screen controls, horizontal overflow on phones,
   insufficient text contrast, small text, letter-spacing on Persian text and physical `left/right`
   CSS in an RTL page. The findings I checked against screenshots were real; false-positive
   rate was not measured systematically.
3. **Honesty rules are enforced, not decorative.** No invented scores, no "WCAG compliant"
   from axe, placeholders must be labelled, "I could not view screenshots" is mandatory.
   `generate_report.py` refuses to compute an overall design score. Followed here: sample data
   and placeholder brand were labelled on all pages.
4. **Persian/RTL is first class** and structural (`dir`, logical properties, bidi isolation,
   digits, typography), with a bundled OFL font, a broken-RTL fixture and a rendered RTL check.
   This is the clearest advantage over a generic UI prompt.
5. **Anti-"AI look" guidance is specific and non-dogmatic** ("justified by direction or default?")
   and is backed by a static detector (`AG*` rules) rather than only prose.
6. **Token generator is contrast-measured.** Colour roles are chosen by measurement, in
   light and dark, with a report; 62/62 pairs passed for every preset tried in v1.0.0 (64/64 after the v1.0.5 bg.subtle fix).
7. **No network, no telemetry, stdlib-only Python**, MIT, tests for everything shipped
   (181 tests, all green locally on Windows after the fixes below; CI on GitHub's Windows runner found the encoding bug listed below that local runs missed).
8. **Workflow fits a real agent loop**: brief -> direction board -> tokens -> build -> render ->
   look -> measure -> fix. Every with-skill page here went through at least two fix iterations
   driven by it.

## Weaknesses

Severity is my estimate of the cost to a user, not a tool-reported value.

| # | Weakness | Evidence | Severity |
|---|---|---|---|
| 1 | **Gates were heavier than the "scale to the request" wording** (v1.0.0: every rendered-UI task needed 4-6 viewports, light+dark, 3-4 tools). | **Addressed in v1.0.2** with Lite / Standard / Full tiers; Lite needs no browser. Not yet re-tested with a live agent, so whether agents pick the right tier is unverified. | Was High; mitigated |
| 2 | **Possible over-triggering.** The description lists "styling frontend components" among ~15 trigger phrases. | `description` (738 chars). Not tested live: activation was not verified in any agent. | Medium |
| 3 | **Heavy runtime dependency.** Rendered checks need Node + `npm install` + Chromium. | README / compatibility. In claude.ai without code execution the core promise (render, look, fix) cannot be kept. | Medium |
| 4 | **Token scale emits sub-legible sizes.** `--font-size-xs` is 9 px (editorial/swiss), 10-11 px (others). | `generate_tokens.py --preset X`; all five presets tried produce `xs` < 12 px. The tools would flag text set at those sizes as `small-text` (inferred; no page here used the `xs` token). | Medium |
| 5 | **Declared contrast pairs do not cover real layering.** `text.secondary` passes on canvas/surface but fails (4.2-4.22:1) on `bg.subtle`. | Hit twice in this audit (table header, chart slip note); caught by axe, not by the generator. `VALIDATION_REPORT` already admits "undeclared pairings". | Medium |
| 6 | **Redundant / degenerate tokens.** `text.tertiary` equals `text.secondary`; editorial `elevation-1..4` are identical (`0 0 0 0`). | `tokens.css` of the editorial preset. | Low |
| 7 | **Tools cannot see taste or layout feel.** Several visible defects passed all tools and were found only by looking: big gap under fieldset legends, a 3-line wrapped CTA on mobile, an invisible black swatch in dark mode, an orphaned 6th grid cell. | Fixed here after reading screenshots. Confirms the skill's own rule 4, and means the loop depends on the agent really viewing images. | Low (by design) |
| 8 | **Windows portability bugs in v1.0.0.** (a) `audit_design.py` and `generate_report.py` crashed with `ValueError` when file and cwd are on different drives; (b) every Python tool crashed on Windows with piped output when a finding contained an emoji or Persian text (cp1252 `UnicodeEncodeError`; only visible on a machine with the legacy code page, found by CI); (c) `npm run test:py` hard-coded `python3`, which on many Windows machines is absent or a different interpreter without pytest; (d) docs only show `python3`. | Reproduced: 1 pytest failure. Fixed in this package (see changelog). | Was High on Windows, now fixed |
| 9 | **Intermittent browser-tool failures** (~1 in 3 full runs here; different tests each time, always within ~1.5 s). Root cause found in v1.0.3: the static server's random port could be one Chromium blocks (`ERR_UNSAFE_PORT`, port 5061 captured). Fixed with a port retry and a test. | Captured error in the test log; the first failure's error was not captured, so attributing it to the same cause is likely but unproven. | Was Medium for users; fixed |
| 10 | **Claims not reproducible from the repo.** `VALIDATION_REPORT` describes a Linux run with specific versions; nothing in the repo lets a reader confirm it, and CI did not exist. | Added a Windows section and a Linux+Windows CI workflow. | Low |
| 11 | **Non-ASCII/Latin-first defaults.** Presets and docs default to Latin type stacks and `python3 scripts/...` examples; fonts in non-Persian templates fall back to system fonts unless self-hosted (acknowledged in the report). | Landing page here rendered Georgia, not Newsreader. | Low |
| 12 | **Opinionated style catalogue can itself become a template.** 16 presets / 17 styles are starting points, but a model that picks the first matching preset repeatedly will converge. | Judgement, not measured. | Low |
| 14 | **Flat, one-accent palettes.** Every shipped palette was neutrals plus one dark muted accent, and the generator took one brand colour, so sites looked dull while passing every check. Reported by a user. | Rendered all 11 palettes; the generator itself kept vivid brand colours intact. **Addressed in v1.0.7** (second hue, vibrance, vivid decorative roles, tinted bands, preview, guidance). Whether agents now choose richer colour was not tested with a live agent. | Was Medium; mitigated |
| 15 | **No evidence base for design norms.** Presets and style guidance came from general knowledge; nothing recorded what real products in a market do (and nothing for the Persian market). | **Addressed in v1.0.8** with `references/market-patterns.md`, measured from 100 theme demos (38 Persian, 62 English) and four new presets. Limits: home pages only, 2-4 demos per product type, automated measurement with heuristic labels, mass-market themes (norms, not quality), ThemeForest not studied. Whether agents use it well is not tested with a live agent. | Was Medium; mitigated |
| 13 | **Placeholder author/licence holder** ("ui-ux-design-engine contributors"). | Set to the repository owner (pouramin) in v1.0.2. | Resolved |

## What was not tested

- Activation inside Claude Code / Codex / Cursor / Gemini (no live discovery test).
- Screen readers and real devices; browsers other than Chromium.
- Native mobile/desktop workflows (documented only).
- A controlled study: baselines are now clean (fresh sessions, brief only), but I wrote the
  with-skill pages, there are three briefs and one run per side, and the tools are the skill's own.
  See `showcase/BRIEFS.md`.

## Token cost (measured with `tools/token_budget.py`, 4 characters per token)

| | v1.0.0 | v1.0.2 |
|---|---|---|
| `SKILL.md` (loaded on trigger) | 2,151 | 1,944 |
| Mean tokens per workflow (SKILL.md + workflow + cited references) | 9,260 | 8,606 (-7%) |
| Same, if the three large references are read by section (700-token estimate) | 9,260 | 7,548 (-18%) |
| `new-project` (largest) | 19,187 | 12,409 with section reading (-35%) |

The file-size saving is modest, because the references were already loaded on demand and carry
real content. The bigger saving is behavioural and **estimated, not measured**: the old gates implied
about 8 screenshots plus 4 tool runs per UI task (roughly 15k tokens, assuming ~1.5k per image);
Standard is about 2 images plus 2 tool runs (~4-5k) and Lite is one audit run (~1k). Agents were
not run before and after, so treat these as expectations.
