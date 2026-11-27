# Workflow: design or restyle a component

Reference: `references/component-patterns.md` (anatomy, behaviour, keyboard, mistakes per
component), `references/accessibility.md`, `references/motion-design.md`.
Reference implementations: `assets/component-library/`.

## 1. Define

- [ ] Purpose: what job, in which contexts, how often. Is an existing component (in the project
      or the platform - `<dialog>`, `<details>`, `<select>`, Popover API) enough?
- [ ] Content: realistic shortest/longest labels, translations, numbers, missing data.
- [ ] Find the matching APG pattern and native element.

## 2. Specify

Write a short spec (in the PR, `DESIGN.md` or component docs):

```
Name / purpose
Anatomy:     parts and their tokens
Variants:    by intent (primary/secondary/danger…) and size - each with a use case
States:      default, hover, focus-visible, active, selected, disabled, loading, error, read-only
Content:     label rules, truncation, wrapping, icon usage
Behaviour:   mouse, touch, keyboard map, focus management, animation (tokens), reduced motion
Responsive:  container-query or breakpoint behaviour
A11y:        element/role, name, description, states (aria-*), live announcements
RTL:         mirroring, logical properties, icon direction
Do / Don't:  2-3 each
```

## 3. Build

- [ ] Semantic element first; ARIA only as needed; keyboard handling per APG.
- [ ] Tokens only (semantic/component tokens); logical properties; `:focus-visible` ring token.
- [ ] States implemented without layout shift; loading keeps dimensions.
- [ ] Works in light/dark/forced-colors; touch targets ≥ 24 px (≥ 44 px primary touch).

## 4. Test in isolation

Make a fixture page (or Storybook story) showing every variant × state × size, in LTR and RTL,
with long content. Then:

```bash
node scripts/capture_screenshots.js fixture.html --selector ".component-demo" --color-schemes light,dark --directions ltr,rtl --dsf 2
node scripts/check_accessibility.js fixture.html --color-schemes light,dark
node scripts/check_interactions.js fixture.html --scenario component-flow.json
```
A scenario exercises behaviour, e.g. for a dialog:
```json
[{"action":"checkDialog","selector":"#open"},
 {"action":"click","selector":"#open"},{"action":"expectVisible","selector":"dialog[open]"},
 {"action":"expectFocusInside","selector":"dialog[open]"},{"action":"screenshot","name":"open"},
 {"action":"press","key":"Escape"},{"action":"expectHidden","selector":"dialog[open]"}]
```
`checkDialog` clicks the trigger itself, then verifies a visible dialog appears, focus moves
into it and stays trapped, it has modal semantics and a name, Escape closes it and focus returns
to the trigger. Other actions: `goto`, `fill`, `hover`, `wait`, `waitFor`, `expectText`.

## 5. Test in context

Place it in real screens; screenshot at the tier's viewports (Standard: 375 and 1280); check it composes with neighbours (spacing,
alignment, hierarchy). Visual regression for other components using it.

## 6. Done when

All states exist and are visible in screenshots; keyboard map matches APG; automated checks
clean; spec/documentation written; no hard-coded values.
