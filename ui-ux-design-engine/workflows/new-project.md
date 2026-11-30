# Workflow: new project

For a new product, site, app or major new surface with no existing design system.
Scale every step to the size of the request: a single landing page needs paragraphs, not
documents - but no step is skipped.

## 1. Understand (→ `references/ux-research.md`; multi-page products also `references/information-architecture.md` [optional])

- [ ] Write the product brief (product, users, jobs, primary task, success, constraints,
      content, risks, assumptions). Put it in `DESIGN.md` or the conversation.
- [ ] Object/task inventory; sitemap or app map; top 3-5 task flows with error branches.
- [ ] Content priority list per key screen.
- [ ] Ask the user only about decisions that change the outcome and can't be inferred (brand
      assets, real content, locales, target devices). Otherwise state assumptions and proceed.

## 2. Inspect constraints

- [ ] Stack, framework, component library, CSS approach already chosen? Use them.
- [ ] Brand assets available (logo, colours, fonts, photography)? Licences?
- [ ] Locales and directions; accessibility target (default WCAG 2.2 AA); performance budget.

## 3. Direction (→ `references/art-direction.md`; then only the chosen style from `references/visual-styles.md` [optional, grep it])

- [ ] Direction board: attributes as tensions, references, signature move, type, colour,
      shape, layout, imagery, motion, anti-goals.
- [ ] For high-stakes or ambiguous briefs: 2-3 directions rendered as a key screen each; pick or
      ask the user to pick.
- [ ] Check against `references/anti-ai-aesthetics.md` before committing.

## 4. System (→ `design-system.md`)

- [ ] Choose colour on purpose: a second hue (`--scheme analogous|complementary|split|triad`, or
      `--secondary "#hex"`) and a vibrance (`--vibrance muted|balanced|vivid`) that fit the direction;
      add `--preview palette.html`, screenshot it, compare 2-3 options; consumer products with no brand colours can start from `--preset vibrant-consumer` (`references/color-theory.md` §9).
      Check your product type's row in `references/market-patterns.md` §4 (real-theme norms: light page, strong hero, one contrasting action; presets `hospitality-warm`, `trade-amber`, `learning-gradient`, `care-teal`); dark pages are a per-product choice, not a default.
- [ ] Generate tokens from the direction:
      `python3 scripts/generate_tokens.py --preset <id> --brand "<hex>" --out <project>/tokens`
      (add `--script arabic` for Persian/Arabic, `--density`, `--radius`, `--motion`).
- [ ] Review `contrast-report.json`; fix failing roles; validate:
      `python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json tokens/tokens.theme.light.json --auto-contrast`
- [ ] Wire tokens into the stack (CSS variables / Tailwind `@theme` / theme object / `theme.json`).

## 5. Structure (→ `references/layout-patterns.md`)

- [ ] Low-fidelity wireframes for key screens using `assets/wireframes/` (render + screenshot for
      complex projects; share with the user if direction is uncertain).
- [ ] Breakpoint behaviour table per layout; navigation spec.
- [ ] Component list with variants and states (→ `component-design.md`).

## 6. Implement

- [ ] Build with semantic HTML/native components, tokens only, logical properties.
- [ ] Real content (or clearly labelled placeholders listed for the user).
- [ ] All states: empty, loading, error, success, disabled, long content, no permission.
- [ ] Accessibility built in (`references/accessibility.md`). Motion and performance only if the
      page animates or is heavy (`references/motion-design.md` [optional], `references/performance.md` [optional]).

## 7. Render, inspect, refine (→ `iterative-refinement.md`) - mandatory

Run the app and verify at the tier set in `SKILL.md` (new pages are normally Standard: 375 and
1280, responsive + accessibility checks); inspect, fix, repeat until that tier is clean.

## 8. Hand over

- [ ] `DESIGN.md`: brief, direction board, tokens, component notes, do/don't.
- [ ] Final screenshots and (optionally) `generate_report.py` review.
- [ ] Honest summary: verified by tools / by visual inspection / not verified (screen readers,
      real devices), placeholders remaining, open decisions for the user.
