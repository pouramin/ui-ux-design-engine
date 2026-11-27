# Workflow: iterative refinement (the inner loop)

Applies to **every task that produces or changes a rendered UI**. It is how you know the work is
done. Compiling, linting and unit tests are necessary but never sufficient.

```
analyse → inspect constraints → direction → system → structure → implement
   → launch → capture → inspect → evaluate → identify problems → modify → recapture → compare
   → repeat until the quality gates pass or a user decision is needed
```

## 1. Launch the real thing

- Start the project the way it runs (`npm run dev`, `vite`, `next dev`, `php -S localhost:8000`,
  `wp-env start`, `rails s`, `python -m http.server` for static builds, Storybook for
  components). For a single HTML file the tools serve it on 127.0.0.1 automatically.
- Use realistic data (seed/fixtures) and the right auth state.
- Watch the terminal and browser console: runtime errors are bugs, not noise.

## 2. Capture (iteration 0 = baseline)

```bash
node scripts/capture_screenshots.js <url> --routes <changed routes> \
     --viewports 375,768,1280,1440 --color-schemes light,dark --out-dir screenshots/iter-0
```
Public sites: include 320 and 1920. RTL products: `--directions rtl --lang fa` (or the locale
route). Components: `--selector`. During fast iterations you may use 2 viewports (375, 1440);
the final iteration covers all gate viewports.

## 3. Inspect and evaluate

Open the screenshots and review them (`references/visual-review.md` §2) against:
- the content priority list (is the hierarchy right?),
- the direction board (is it on-direction? any generic defaults?),
- the component specs and states,
- the quality gates in `SKILL.md`.

Run the deterministic checks for the changed pages:
```bash
node scripts/check_responsive.js <url> --annotate --out responsive.json
node scripts/check_accessibility.js <url> --out a11y.json
node scripts/check_interactions.js <url> --out interactions.json
node scripts/check_rtl.js <url> --compare --out rtl.json        # RTL only
```

## 4. List problems, then fix the biggest first

Write the list (location · issue · severity · fix). Order: broken/blocked → accessibility
failures → hierarchy/layout → consistency → polish. Fix several related items per iteration, not
one pixel at a time - but don't mix a large restructure with polish in the same iteration.

## 5. Recapture and compare

```bash
node scripts/capture_screenshots.js <url> ... --out-dir screenshots/iter-1
node scripts/visual_regression.js --baseline screenshots/iter-0 --current screenshots/iter-1 --side-by-side --out-dir screenshots/diff-0-1
```
Confirm the intended changes happened and nothing else moved. Look at the new screenshots
themselves - a diff only shows *where* things changed.

## 6. Stop conditions

Stop when:
- all applicable quality gates pass, and
- the latest screenshots show nothing you would flag in a professional design review, or
- the remaining issues need a user decision (brand, content, scope, trade-offs) - then ask, with
  screenshots and options.

Typical work takes 2-4 iterations. If iteration 3+ still finds structural problems, revisit the
structure step rather than polishing.

## 7. Final report (always)

- What changed, with final screenshots (and before/after composites for redesigns).
- **Verified by tools**: which tools, pages, viewports; results (counts by severity).
- **Verified visually**: which screenshots you inspected.
- **Not verified**: screen readers, real devices, browsers other than Chromium, performance in
  the field, native review of translations - as applicable.
- **Limitations**: e.g. "Chromium could not be launched; rendered checks were not run" or
  "I could not view images in this environment; screenshots are in screenshots/ for your review".
- Placeholders and open decisions.

Never state that the interface was visually inspected if it was not.
