# Contributing

- The skill lives in `ui-ux-design-engine/`. Keep `SKILL.md` under 500 lines and its
  `description` under 1024 characters; `tests/python/test_skill_structure.py` enforces this.
- Run the full suite before opening a pull request:
  ```bash
  cd ui-ux-design-engine
  npm install
  npx playwright install chromium
  pip install pytest
  npm test
  npm install --no-save typescript@5 @types/node@22 && npm run typecheck
  ```
- Tool changes need a test in `tests/`. Do not add network calls or telemetry.
- Visual claims need screenshots you have actually looked at. Never invent scores or data.
- `showcase/` pages are regenerated with `showcase/_tools/build.py`, `measure.py` and
  `report.py`; keep the briefs in `showcase/BRIEFS.md` unchanged when re-running a comparison.
