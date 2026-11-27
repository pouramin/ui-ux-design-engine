# Visual review: inspecting rendered interfaces

Code does not show what users see. Fonts fail to load, content overflows, z-index stacks
wrong, dark mode inverts a logo into invisibility. Visual review means **looking at pixels**.

## 1. Capture

```bash
# full pages at the gate viewports, light + dark
node scripts/capture_screenshots.js http://localhost:3000 --routes /,/pricing,/checkout \
     --color-schemes light,dark --out-dir screenshots/current --out capture.json
# a component at retina density
node scripts/capture_screenshots.js http://localhost:3000/components --selector ".pricing-table" --dsf 2
# RTL / LTR
node scripts/capture_screenshots.js http://localhost:3000/fa --directions rtl --lang fa
# viewport-only "above the fold" views
node scripts/capture_screenshots.js http://localhost:3000 --viewports 1280x720,375x667 --viewport-only
```
Files are named `<route>-<width>-<scheme>[-<dir>].png`. Console errors, page errors and failed
requests are reported as findings - treat them as bugs. Animations are frozen by default
(`--animate` to keep them; `--reduced-motion` to emulate the preference).

Start the app the way the project does (`npm run dev`, `php -S`, `wp-env start`,
`python manage.py runserver`, a static server for builds). Wait for real data; use fixtures/seed
data rather than empty databases; log in with a test account for authenticated views (use the
`--scenario` steps of `check_interactions.js` or the project's e2e auth setup).

## 2. Inspect (if you can view images)

Open the PNGs with your image-viewing capability. Review in this order - large to small:

1. **First impression (3 s)**: what is this, what is the primary action, where is my eye drawn?
   Does that match the content priority list?
2. **Direction**: does it look like the chosen art direction? Any generic defaults
   (`anti-ai-aesthetics.md`)?
3. **Composition and hierarchy**: alignment axes, grouping by proximity, one focal point per
   region, section rhythm, balance.
4. **Typography**: sizes from scale, measure, line height, rag, widows, wrapping of headings,
   truncation, fallback fonts (wrong glyphs → font not loaded), RTL shaping.
5. **Colour and contrast**: harmony, accent restraint, readable text on images, dark mode
   surfaces and borders, status colours.
6. **Spacing and consistency**: same components look the same; spacing on the scale;
   consistent radii, icon sizes and strokes.
7. **Content**: placeholder text, lorem ipsum, fake numbers, broken images, generic copy.
8. **Responsive**: each width - no awkward wraps, orphaned buttons, hidden CTAs, cramped or
   stretched layouts; nav behaves as specified.
9. **States**: hover/focus visible (capture interactive states via scenarios), empty/error/
   loading states present.
10. **Details**: optical alignment, icon/text vertical centring, image crops, borders double-
    stacking, shadows clipped by `overflow: hidden`, scrollbars appearing unexpectedly.

Write findings as: **location** (screenshot + region/selector) · **issue** · **why it matters**
(user impact, principle) · **severity** · **fix**.

Severity scale (shared with the tools):
- **critical** - blocks a task or excludes users (broken layout, unreadable, inaccessible flow).
- **major** - significant usability/brand/accessibility harm (wrong hierarchy, failing contrast, clipped CTA).
- **minor** - noticeable quality issue (inconsistent spacing, awkward wrap).
- **info** - polish idea or observation.

## 3. Deterministic checks alongside

```bash
node scripts/check_responsive.js URL --annotate --out responsive.json
node scripts/check_accessibility.js URL --out a11y.json
node scripts/check_interactions.js URL --out interactions.json
node scripts/check_rtl.js URL --compare --out rtl.json             # if RTL
python3 scripts/audit_design.py src/ --json --out audit.json
```
`--annotate` writes screenshots with offending elements outlined - inspect them.

## 4. Compare (iteration and redesign)

```bash
node scripts/visual_regression.js --baseline screenshots/baseline --current screenshots/current \
     --side-by-side --out-dir screenshots/diff --out diff.json
```
Unchanged/changed/new/missing per screenshot, changed-pixel ratio, diff images and
baseline | current | diff composites. Use it to (a) confirm the intended areas changed,
(b) catch unintended changes elsewhere, (c) show before/after to the user. Pixel diffs measure
*change*, not *quality*. After review, `--update` promotes current to baseline.

## 5. Report

Fill `assets/evaluation-rubrics/assessment.template.json` (criteria from `rubric.json`, each
with rating 1-4 or null, evidence and findings), then:
```bash
python3 scripts/generate_report.py --input responsive.json a11y.json interactions.json audit.json diff.json \
     --assessment assessment.json --out design-review.md --title "Checkout review"
```
The report keeps deterministic results separate from judgement and computes **no overall
score**. `basis: "code-only"` assessments are marked low-confidence for visual criteria.

## 6. When you cannot see images or run a browser

- No browser (Chromium missing, sandbox): tools exit with code 3 and say so. Try
  `npx playwright install chromium` or `UIUX_BROWSER_PATH=/path/to/chrome`. If still impossible,
  run static checks only (`audit_design.py`, `validate_tokens.py`, `check_contrast.py`) and
  report "rendered checks not run".
- Browser works but you cannot view images: run all deterministic tools (they measure the
  rendered DOM) and state: *"Screenshots were captured at screenshots/… but I could not view
  them; visual criteria were not assessed."* Set `basis: "code-only"` and leave visual ratings
  `null`. Ask the user to review the screenshots or share observations.
- Never write "looks great", "visually verified" or rate visual criteria without having seen
  the pixels.

## 7. Native mobile and desktop applications

The same loop applies; capture tools differ.

| Platform | Capture | Inspect / automate |
|---|---|---|
| iOS (Simulator) | `xcrun simctl io booted screenshot shot.png`; appearance: `xcrun simctl ui booted appearance dark`; text size: `xcrun simctl ui booted content_size extra-extra-large` | XCUITest / swift-snapshot-testing; Accessibility Inspector (Xcode) |
| Android (emulator/device) | `adb exec-out screencap -p > shot.png`; dark: `adb shell cmd uimode night yes`; font scale: `adb shell settings put system font_scale 1.3`; RTL: Developer options → "Force RTL layout direction" | Espresso / Compose screenshot tests (Roborazzi, Paparazzi); Accessibility Scanner; `adb shell uiautomator dump` for the view tree |
| Flutter | `flutter screenshot`; golden tests (`matchesGoldenFile`) | `flutter test` with `SemanticsTester`, `--update-goldens` |
| React Native / Expo | simulator/emulator commands above; Maestro (`maestro test flow.yaml` with `takeScreenshot`) or Detox | Jest + RNTL; platform a11y inspectors |
| Electron | Playwright `_electron.launch()` → `page.screenshot()`; the browser tools work against `BrowserWindow` content served locally | DevTools; axe via Playwright |
| Tauri / webview apps | Run the frontend in a browser for the tools; WebDriver (`tauri-driver`) for the shell | - |
| macOS app | `screencapture -x -o -l <windowid> shot.png` (window) | Accessibility Inspector; XCUITest |
| Windows app | Snipping Tool / `Win+Shift+S`; PowerShell + .NET `CopyFromScreen` in scripts; WinAppDriver / Appium for automation | Accessibility Insights for Windows |
| Linux desktop | `gnome-screenshot -w -f shot.png`, `grim` (Wayland), `import -window root` (X11) | Accerciser (AT-SPI) |

Then use `visual_regression.js` to diff native screenshots (it accepts any PNGs) and the same
rubric/report flow. Test: smallest and largest devices, both orientations, dark mode, largest
dynamic type, RTL where localised, and the platform screen reader (VoiceOver, TalkBack,
Narrator, Orca).
