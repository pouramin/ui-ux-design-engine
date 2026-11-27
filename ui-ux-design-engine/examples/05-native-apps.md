# Example 5 - The same loop for native apps

The browser tools target web content, but the method - and `visual_regression.js`,
`check_contrast.py`, `validate_tokens.py`, `generate_report.py` - work for any platform.
Platform capture commands are listed in `references/visual-review.md` §7.

## iOS (SwiftUI) - settings screen redesign

```bash
xcrun simctl boot "iPhone 16"                      # or any installed device
xcrun simctl ui booted appearance light
xcrun simctl io booted screenshot shots/baseline/settings-light.png
xcrun simctl ui booted appearance dark
xcrun simctl io booted screenshot shots/baseline/settings-dark.png
xcrun simctl ui booted content_size accessibility-extra-extra-extra-large
xcrun simctl io booted screenshot shots/baseline/settings-axxxl.png
# … implement changes, rebuild, recapture into shots/current …
node scripts/visual_regression.js --baseline shots/baseline --current shots/current --side-by-side
```
Inspect: Dynamic Type at the largest size reflows (no truncated labels), system colours adapt in
dark mode, controls are native, 44 pt targets. Run Xcode's Accessibility Inspector audit.

## Android (Compose)

```bash
adb shell cmd uimode night no && adb exec-out screencap -p > shots/current/home-light.png
adb shell cmd uimode night yes && adb exec-out screencap -p > shots/current/home-dark.png
adb shell settings put system font_scale 1.3 && adb exec-out screencap -p > shots/current/home-font130.png
adb shell settings put system font_scale 1.0
```
For RTL: enable Developer options → "Force RTL layout direction" (or run the app in `fa`/`ar`).
Automate with Roborazzi/Paparazzi screenshot tests; scan with Accessibility Scanner.

## Flutter

```bash
flutter test --update-goldens   # golden images per widget/theme/locale (baseline)
flutter test                    # compare after changes
flutter screenshot --out shots/current/app.png
```
Test `Directionality(textDirection: TextDirection.rtl)` and `MediaQuery(textScaler: …)` variants in goldens.

## Electron

Playwright drives Electron directly; the page-level checks can run inside the window:
```js
const { _electron: electron } = require('playwright');
const app = await electron.launch({ args: ['.'] });
const win = await app.firstWindow();
await win.screenshot({ path: 'shots/current/main.png' });
```
or point the skill's tools at the renderer's dev server URL.

## Colours and tokens are shared

Tokens generated for the web feed native themes via Style Dictionary; contrast is checked once:
```bash
python3 scripts/check_contrast.py batch --pairs native-pairs.json
```
