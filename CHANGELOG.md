# Changelog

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
