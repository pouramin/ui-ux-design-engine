# Workflow: iterative refinement (the inner loop)

Applies to every task that produces or changes a rendered UI. Compiling and unit tests are
necessary, never sufficient. Depth depends on the tier in `SKILL.md` (Lite / Standard / Full).

```
implement → launch → capture → look → measure → list problems → fix → recapture → stop
```

## 1. Launch
Start the app the way it runs (`npm run dev`, `php -S localhost:8000`, `python -m http.server`,
Storybook). A single HTML file is served on 127.0.0.1 by the tools. Use realistic data. Browser
console errors are bugs.

## 2. Capture
```bash
node scripts/capture_screenshots.js <url> --routes <changed routes> \
     --viewports 375,1280 --out-dir screenshots/iter-0
```
- **Standard:** 375 and 1280.
- **Full:** 375, 768, 1280, 1440 (+320, 1920 for public sites), `--color-schemes light,dark`,
  `--directions rtl --lang fa` for RTL, `--selector` for one component.
- Capturing is not reviewing: open the images.

## 3. Look, then measure
Review the screenshots against the content priorities, the direction and the states
(`references/visual-review.md` §2). Then run the tier's tools on the changed page:
```bash
node scripts/check_responsive.js <url> --out responsive.json        # Standard + Full
node scripts/check_accessibility.js <url> --out a11y.json           # Standard + Full
node scripts/check_interactions.js <url> --out interactions.json    # Full
node scripts/check_rtl.js <url> --compare --out rtl.json            # RTL only
```
Tools miss layout feel (gaps, wrapped buttons, dark-mode invisibility); looking is not optional.

## 4. Fix the biggest first
List location · issue · severity · fix. Order: broken → accessibility → hierarchy/layout →
consistency → polish. Batch related fixes; do not mix a restructure with polish.

## 5. Recapture and compare
Re-run the same capture into `iter-1`; confirm the intended change happened and nothing else
moved. For redesigns add `node scripts/visual_regression.js --baseline screenshots/iter-0
--current screenshots/iter-1 --side-by-side`. A diff shows *where*, not whether it is good.

## 6. Stop when
Every gate of the tier passes and the latest screenshots show nothing you would flag in a design
review, or a user decision is needed (brand, content, scope). Usually 2-4 iterations; if
iteration 3 still finds structural problems, revisit structure instead of polishing.

## 7. Final report
What changed (with before/after for redesigns). **Verified by tools** (which, where, counts by
severity). **Verified visually** (which screenshots). **Not verified** (screen readers, real
devices, other browsers, field performance, translation review). **Limitations** ("no browser
available", "could not view images"). Placeholders and open decisions. Never claim inspection
that did not happen.
