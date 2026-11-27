# Changelog

## 1.0.4 - 2026-11-27

- **Fixed: every Python tool crashed on Windows with piped output** when a finding quoted a
  non-cp1252 character (emoji, Persian): `UnicodeEncodeError: 'charmap' codec can't encode...`.
  Found by CI on a GitHub Windows runner, not by local runs, because this machine's locale hid
  it. `scripts/lib/common.py` now forces UTF-8 on stdout/stderr; the tests use explicit UTF-8 file
  IO and decode tool output as UTF-8 (`tests/python/conftest.py`); `test_tools_survive_a_legacy_windows_console_encoding` fails without the fix.
- CI posts the end of a failing `npm test` log as an annotation, since logs need a sign-in to read.

## 1.0.3 - 2026-11-27

- Added type checking of the JavaScript tools with `tsc --checkJs` (`tsconfig.json`,
  `types/globals.d.ts`, JSDoc annotations); no build step, runtime unchanged, TypeScript is not a
  dependency (CI installs it with `--no-save`). 8 lines carry `// @ts-ignore` for DOM narrowing
  inside `page.evaluate`. The check found one harmless extra argument in `check_responsive.js`
  (removed).
- Author and licence holder set to `pouramin`.
- **Fixed an intermittent failure of every rendered tool.** The built-in static server listened
  on an OS-assigned random port, which could land on a port Chromium blocks
  (`net::ERR_UNSAFE_PORT`, e.g. 5060/5061, 6000, 6665-6669). The server now retries until the port
  is allowed (`scripts/lib/browser.js`); `tests/js/serve.test.js` covers it. This was the cause of
  the intermittent test failures seen in v1.0.0 and v1.0.2 runs (confirmed for one failure with the
  captured error; the other earlier failure matched the same symptom but its error was not captured).

## 1.0.2 - 2026-11-27

Token-cost work (see `AUDIT.md` weakness 1).

- Added verification tiers to `SKILL.md`: **Lite** (default, no browser needed), **Standard**
  (375 + 1280, responsive + accessibility checks) and **Full** (all viewports, themes, RTL,
  interactions, before/after). Previously every UI task implied the Full loop.
- `SKILL.md` description shortened and scoped ("not for backend or logic-only changes").
- Large references (`component-patterns`, `persian-rtl`, `visual-styles`) now start with a
  contents list; agents read one section instead of the whole file.
- `workflows/iterative-refinement.md` rewritten more densely; `new-project.md` marks rarely
  needed references `[optional]`.
- Assets: `SKILL.md` tells agents to copy them, not read them.
- Added `tools/token_budget.py` (repository only) to measure tokens loaded per workflow.

## 1.0.1 - 2026-11-27

Fixes found by running the v1.0.0 suites on Windows (see `AUDIT.md`).

- Fixed: `audit_design.py` and `generate_report.py` crashed with `ValueError` when the scanned
  path and the current directory are on different drives (Windows).
- Fixed: `npm run test:py` hard-coded `python3`; it now uses `tests/run-pytest.js`, which picks
  `python3`, `python` or `py -3`, whichever has pytest.
- Changed: browser-tool tests retry once when the browser fails to launch (exit 3). Added after
  one intermittent failure in a full Windows run whose exit code was not captured, so it may not
  cover that exact failure. `UIUX_TEST_DEBUG=1` prints stderr when a tool
  produces no JSON.
- Docs: README notes Windows interpreter names; `VALIDATION_REPORT.md` has a Windows section.
- Added (repository only, not part of the skill): `AUDIT.md`, `showcase/` before/after pages
  with measured results, CI on Linux and Windows.

## 1.0.0

Initial release.
