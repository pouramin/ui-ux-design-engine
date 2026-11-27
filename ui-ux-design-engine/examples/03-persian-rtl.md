# Example 3 - Fixing a broken Persian (RTL) page

Fixture: `tests/fixtures/rtl-broken/index.html` - Persian content "made RTL" with
`text-align: right`, physical CSS, Arabic letters, mixed digits and tracking.
Correct counterpart: `tests/fixtures/persian-rtl/index.html` and
`assets/layout-templates/checkout-fa.html`. Workflow: `workflows/rtl-localization.md`.

## Detect

```bash
node scripts/check_rtl.js tests/fixtures/rtl-broken/index.html --screenshots --out /tmp/rtl.json
```
```
CRITICAL rtl-content-ltr-doc       RTL content in an LTR document
MAJOR    physical-css              Physical (left/right) CSS rules  x6
MAJOR    arabic-letters-in-persian Arabic yeh/kaf in Persian text  x3
MAJOR    letter-spacing-arabic     Letter-spacing on Persian/Arabic text  x1
MAJOR    mixed-digit-systems       Mixed digit systems  x2
MINOR    no-persian-font           No Persian-capable font in the stack  x9
MINOR    small-persian-text        Persian text too small or too tight  x2
INFO     missing-zwnj              Space instead of ZWNJ  x1
Summary (per viewport, 375 and 1280): 2 critical, 8 major, 4 minor, 2 info
```

## Fix (before → after)

```html
<!-- before --> <html lang="en"> … <body style="text-align:right">
<!-- after  --> <html lang="fa" dir="rtl">
```
```css
/* before */
.card { margin-left: 16px; padding-right: 24px; border-left: 4px solid; text-align: right; }
.label { letter-spacing: .08em; text-transform: uppercase; }
body { font-family: Arial, sans-serif; font-size: 13px; line-height: 1.3; }

/* after */
@font-face { font-family: "Vazirmatn"; src: url("fonts/Vazirmatn-wght.woff2") format("woff2"); font-weight: 100 900; font-display: swap; }
.card { margin-inline-start: 16px; padding-inline-end: 24px; border-inline-start: 4px solid; text-align: start; }
.label { letter-spacing: 0; font-weight: 700; }             /* no tracking, no case in Persian */
body { font-family: "Vazirmatn", "Inter", system-ui, sans-serif; font-size: 16px; line-height: 1.8; }
:dir(rtl) .icon--directional { transform: scaleX(-1); }
```
Content:
```
before: "كتاب هاي جديد"     (Arabic ك/ي, space instead of ZWNJ)
after:  "کتاب‌های جدید"     (Persian ک/ی, U+200C)
before: "قیمت: 1,250,000 ریال (۲ عدد)"   (mixed digit systems)
after:  new Intl.NumberFormat('fa-IR').format(1250000) + " ریال"  → "۱٬۲۵۰٬۰۰۰ ریال"
```
Data fields: `<input type="tel" dir="ltr" inputmode="tel">` with digit normalisation on change.

## Verify

```bash
node scripts/check_rtl.js tests/fixtures/persian-rtl/index.html --compare      # the corrected fixture
# Summary: 0 critical, 0 major, 0 minor …
node scripts/capture_screenshots.js tests/fixtures/persian-rtl/index.html --color-schemes light,dark
```
Then inspect the screenshots: navigation order right-to-left, chevrons pointing the right way,
numbers and Latin brand names isolated correctly, no fallback glyphs. Tool silence does not
prove the copy reads naturally - ask a native speaker.
