# Example 4 - The refinement loop on a real page

Case: this skill's own `assets/component-library/index.html`. It was written carefully, compiled
fine and "looked right" in code. The loop from `workflows/iterative-refinement.md` still found
eleven problems. This is a record of what happened, not an idealised story.

## Iteration 0 - first render and checks

```bash
UIUX_SERVE_ROOT=assets node scripts/capture_screenshots.js assets/component-library/index.html \
   --viewports 375,1280 --color-schemes light,dark --out-dir shots/iter-0
UIUX_SERVE_ROOT=assets node scripts/check_accessibility.js assets/component-library/index.html --color-schemes light,dark
UIUX_SERVE_ROOT=assets node scripts/check_responsive.js assets/component-library/index.html
UIUX_SERVE_ROOT=assets node scripts/check_interactions.js assets/component-library/index.html --scenario examples/scenario-dialog-and-form.json
UIUX_SERVE_ROOT=assets node scripts/check_rtl.js assets/component-library/index.html --force-rtl --compare
```

Found by tools:
| Tool | Finding | Cause | Fix |
|---|---|---|---|
| axe | colour-contrast 3.56:1 on card media labels | secondary text on `bg.muted` (pair not covered by token report) | primary text on media placeholders |
| axe | 4.21:1 table headers, sidebar headings | secondary text on `bg.subtle` | surface background for those regions |
| responsive | 22× text below 12 px | `font-size-xs` = 10.24 px from a 1.25 scale | minimum role `font-size-sm` |
| responsive | horizontal overflow at 320 px, menu button off-screen | demo toggles + search in the navbar | moved demo controls into the page; search flexes |
| interactions | card links: no visible focus change | focus ring drawn on the card ancestor only | underline on the link as well |
| rtl | "previous" chevron not mirrored | double-flip hack | dedicated start-chevron icon, single directional rule |

Found only by looking at the screenshots:
| Screenshot | Problem | Fix |
|---|---|---|
| 1280 light | card titles at h3 size dominate the page | `card__title` at body-lg / 600 |
| 1280 light | card media overflowing card edge; uneven media heights | removed negative-margin technique; padding on children |
| 1280 light | page header actions stacked vertically | grid rule accidentally applied to both header children |
| form-errors (scenario) | huge gaps between label, hint and input | default `<p>` margins inside the field grid |
| form-errors (scenario) | error summary half hidden under sticky header after focus | `scroll-padding-block-start` (WCAG 2.4.11) |

## Iteration 1 - recapture, recheck

All five tools: 0 critical / 0 major / 0 minor (only informational touch-target advisories and
hover-sampling notes). Screenshots re-inspected at 375/1280, light/dark, RTL: no issue left that
would be raised in a design review of a *reference* page.

## Takeaways

- Six of eleven problems were invisible to the tools; four of the tool findings would have been
  easy to miss visually. Both halves are required.
- A token contrast report covers declared pairs only. Rendering finds the undeclared ones.
- Scenario screenshots (`"action": "screenshot"`) are how you see states (errors, dialogs,
  toasts) that a page-load screenshot never shows.
