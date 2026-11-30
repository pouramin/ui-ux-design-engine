# Validation report

Date: 2026-11-26 · Environment: Linux, Python 3.13.18, Node.js 22.23.5, Playwright 1.65.1
(Chromium headless shell), axe-core 4.14.1.

## 1. Automated test results

| Suite | Command | Result |
|---|---|---|
| Python (tools + package structure) | `python3 -m pytest tests/python -q` | **116 passed**, 0 failed, 0 skipped |
| Browser tools (fixtures) | `node --test tests/js/browser-tools.test.js` | **31 passed**, 0 failed, 0 skipped |
| Shipped assets (regression) | `node --test tests/js/assets.test.js` | **13 passed**, 0 failed, 0 skipped |
| **Total** | `npm test` | **160 passed, 0 failed, 0 skipped** |

What the suites cover:
- **Package/spec**: every required file exists and is non-trivial; SKILL.md frontmatter follows
  the Agent Skills spec (name format/length, description ≤ 1024 chars with discovery keywords,
  compatibility ≤ 500 chars, < 500 lines); SKILL.md routes to every reference and workflow;
  all relative Markdown links resolve; all JSON assets parse; palette contrast claims hold;
  rubric has the 18 required criteria with 4 levels; no network calls or telemetry in scripts.
- **Python tools**: colour parsing/conversion (hex, rgb, hsl, oklch, oklab), WCAG ratios against
  known values, CVD simulation, contrast suggestions; token generation (all presets, Arabic
  script, contrast pass), DTCG validation of valid and deliberately invalid token files
  (broken aliases, cycles, type errors, layering, contrast); static audit detecting the planted
  defects in the poorly designed and defect fixtures and staying quiet on good fixtures;
  report generation and assessment validation (including rejection of unsupported ratings).
- **Browser tools** against 9 fixtures (marketing site, SaaS dashboard, e-commerce, admin panel,
  mobile-responsive, Persian RTL, broken RTL, poorly designed, defects): good fixtures produce
  no critical/major findings; defect fixtures produce the intended findings (overflow, clipping,
  overlap, tiny text, small targets, axe violations, missing focus styles, pointer-only controls,
  dialog focus failures, RTL structural and Persian typography errors, console errors); visual
  regression reports identical vs. changed images with diffs and composites; usage errors exit 2.
- **Assets**: component library and four layout templates have zero critical/major/minor
  findings in accessibility (light + dark), responsive (8 gate viewports) and RTL checks; the
  component behaviour scenario (dialog focus, form error summary, toast) passes.

## 2. Rendered review of shipped assets

The component library and layout templates were screenshotted (375/390, 1280/1440 px; light,
dark, RTL) and the screenshots were inspected visually during development. Problems found and
fixed are documented in `examples/04-refinement-loop.md` (11 issues on the component library:
6 found by tools, 5 only visually) plus: landing hero imbalance, unreserved placeholder
aspect ratios, dashboard chart points not matching the stated data, unstyled caption link,
stretched input in the Persian checkout, and Persian text below 14 px.

## 3. Requirements traceability (summary)

| Requirement area | Where |
|---|---|
| Core/agent-agnostic, progressive disclosure | `SKILL.md` (108 lines) → `workflows/`, `references/` loaded on demand |
| UX research & product understanding | `references/ux-research.md`, `information-architecture.md`, `interaction-design.md`, `ux-writing.md` |
| Visual design & art direction (17 styles) | `references/design-principles.md`, `visual-styles.md`, `art-direction.md`, `typography.md`, `color-theory.md`; `assets/visual-references/`, `color-palettes/`, `typography-pairings/` |
| Design system engineering + executable tools | `references/design-systems.md`, `workflows/design-system.md`, `generate_tokens.py`, `validate_tokens.py` (DTCG 2025.10, CSS/SCSS/JS/JSON) |
| Component library (33 patterns) | `references/component-patterns.md`, `assets/component-library/` |
| Layout & wireframing | `references/layout-patterns.md`, `assets/layout-templates/`, `assets/wireframes/` |
| Responsive (320-1920 px) | `references/responsive-design.md`, `check_responsive.js` |
| Motion | `references/motion-design.md` |
| Accessibility (WCAG 2.2 AA, axe-core) | `references/accessibility.md`, `workflows/accessibility-audit.md`, `check_accessibility.js`, `check_interactions.js`, `assets/checklists/accessibility-manual.md` |
| Persian/RTL | `references/persian-rtl.md`, `internationalization.md`, `workflows/rtl-localization.md`, `check_rtl.js`, Persian fixture + checkout template |
| Anti-generic AI design | `references/anti-ai-aesthetics.md`, `audit_design.py` anti-generic category |
| Visual assets | `references/visual-assets.md` |
| Mandatory visual inspection loop | `SKILL.md` rules 4 & gates, `workflows/iterative-refinement.md`, `references/visual-review.md`, `capture_screenshots.js`, `visual_regression.js` |
| Quality evaluation (no fabricated scores) | `assets/evaluation-rubrics/`, `generate_report.py` |
| Existing project & redesign | `workflows/existing-project.md`, `workflows/redesign.md` |
| Performance | `references/performance.md`, audit perf checks |
| Native mobile/desktop | `references/visual-review.md` §7, `examples/05-native-apps.md` |

## 4. Limitations and things not verified

- **Browser coverage**: rendered checks ran in Chromium only. Firefox/WebKit rendering
  differences are not tested (Playwright can run them, but the tools launch Chromium).
- **Native app workflows** (`xcrun simctl`, `adb`, Flutter, Electron) are documented, not
  executed - no simulators/devices were available in this environment.
- **Screen readers**: no assistive-technology testing of the shipped assets was possible here;
  the manual checklist applies before any accessibility claim.
- **Agent discovery**: the package follows the Agent Skills format and was validated
  structurally; automatic activation was not tested live in each agent (Claude Code, Codex,
  Cursor, Gemini CLI). Skills folder paths in `README.md` reflect current public documentation
  and may change.
- **Fonts**: templates other than the Persian checkout reference fonts by name and fall back to
  system fonts unless the project self-hosts them; screenshots were taken with fallbacks.
- **Static audit** (`audit_design.py`) is heuristic; its anti-generic findings are contextual by
  design and must be confirmed on screenshots.
- **Contrast reports** from `generate_tokens.py` cover declared role pairs only; undeclared
  pairings must be caught by rendered checks (observed and documented in example 2).

## 5. Windows re-validation (2026-11-27)

Environment: Windows 11, Python 3.11.9 (pytest 9.1.1), Node.js 26.8.2, Playwright 1.65.1
(Chromium from the Playwright cache), axe-core 4.14.x. Run from `D:\`, with the OS temp
directory on `C:\`.

| Step | Result |
|---|---|
| `pytest tests/python` as shipped (v1.0.0) | 115 passed, **1 failed** (`test_tailwind_and_jsx_sources`: `ValueError: path is on mount 'C:', start on mount 'D:'` from `os.path.relpath` in `audit_design.py`) |
| `node --test tests/js` as shipped | 43 passed, **1 failed** (`interactions: mobile-responsive keyboard walk`, tool produced no JSON; 4 isolated reruns passed - intermittent, not root-caused) |
| After fixes (cross-drive `relpath` guard in `audit_design.py` and `generate_report.py`; `npm run test:py` now uses `tests/run-pytest.js`; one retry for transient browser-launch failure) | `npm test`: **116 Python + 44 Node = 160 passed, 0 failed** |

The Linux numbers in section 1 were not re-run here. CI (`.github/workflows/ci.yml` in the
GitHub package) runs the suites on ubuntu and windows so both can be re-checked.

### v1.0.4 update
CI on a GitHub Windows runner exposed a cp1252 `UnicodeEncodeError` in the Python tools (hidden on the
author's machine). Fixed in `scripts/lib/common.py`, with a regression test (117 Python + 45 Node = 162 tests).

### v1.0.3 update
After finding that the static server could pick a Chromium-blocked port (`ERR_UNSAFE_PORT`), a retry
and `tests/js/serve.test.js` were added: 116 Python + 45 Node = **161 tests**. Three consecutive
full Node runs passed on Windows (before the fix roughly one in three runs had a failure). The
JavaScript tools also pass `tsc --checkJs` with 0 errors (`tsconfig.json`).

### v1.0.7 update
Colour features added to the token generator (second hue, vibrance, vivid and tinted roles, preview page).
136 Python + 45 Node = **181 tests**, all passing locally on Windows. A golden-file test checks that every
role value produced by the previous generator for `--preset corporate --brand "#0f766e"` is unchanged.
Whether agents now produce more colourful sites was not tested with a live agent.
