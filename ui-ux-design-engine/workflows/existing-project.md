# Workflow: working in an existing project

For adding screens, features or components to a codebase that already has a look, a stack and
users. The prime directive: **fit in**. The best new screen is indistinguishable in system from
the rest of the product (while possibly being better designed in structure).

## 1. Inspect before touching anything

- [ ] Stack and conventions: framework, routing, styling approach (CSS modules, Tailwind
      v3/v4, CSS-in-JS, SCSS, WordPress `theme.json`/block styles, native theme files), component
      library, icon set, i18n setup, test setup.
- [ ] Find the design system: token files, theme objects, `:root` variables, Tailwind config or
      `@theme`, Storybook, `DESIGN.md`, Figma links in docs.
- [ ] Measure the current state:
      `python3 scripts/audit_design.py <src-dir> --json --out audit-baseline.json`
      (unique colours, font sizes, radii, shadows, spacing drift, a11y/RTL smells, with evidence).
- [ ] Run the app and capture baseline screenshots of related screens:
      `node scripts/capture_screenshots.js <url> --routes <related routes> --out-dir screenshots/baseline`
- [ ] Identify the closest existing screens/components to what you are building - they are your
      specification.

## 2. Understand the change

- [ ] Brief scaled to the feature: who uses it, primary task, success, edge cases, states.
- [ ] Where it lives in the IA; entry points; navigation changes (→ `references/information-architecture.md`).
- [ ] Data: entities, volume, empty/error/permission states from the API/model.

## 3. Design within the system

- [ ] Reuse existing components and tokens. Map every new visual need to an existing token; if
      none fits, add a token following the system's naming and file conventions - don't hard-code.
- [ ] New components follow the existing variant/state API and visual language.
- [ ] Improve structure and UX freely within the feature (hierarchy, copy, states), but do **not**
      restyle unrelated areas, rename tokens, swap libraries, or change the stack unless asked.
- [ ] If the existing system itself has issues (contrast failures, missing focus styles),
      fix them *in the system* when the fix is small and safe, or report them with evidence.

## 4. Implement

- [ ] Follow project patterns for files, naming, state management, testing.
- [ ] Preserve business logic and existing behaviour; add tests for new behaviour where the
      project has tests.
- [ ] Logical CSS properties if the product has (or may have) RTL locales.

## 5. Verify (→ `iterative-refinement.md`)

- [ ] Screenshots of new and adjacent screens at the viewports of the chosen tier (`SKILL.md`); themes/directions only if the project has them.
- [ ] `visual_regression.js --baseline screenshots/baseline --current screenshots/current` -
      changes only where intended.
- [ ] Deterministic checks on the new screens; project test suite passes.
- [ ] `audit_design.py` again: the change did not add token drift (compare counts).

## 6. Summarise

What was added, which tokens/components were reused or added, any system issues found but
not fixed, verification performed, limitations.
