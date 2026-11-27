# Persian (Farsi) and RTL interface design

**Contents** (find a section with `grep -n "Name" file` and read only that part):
- 1. Document and direction architecture
- 2. Logical CSS properties (the backbone)
- 3. Mirroring rules
- 4. Bidirectional text
- 5. Persian typography
- 6. Numerals
- 7. Currency
- 8. Dates and the Jalali (Solar Hijri) calendar
- 9. Forms
- 10. Tables and charts
- 11. Mixed Persian and English content
- 12. Readability and localisation expansion
- 13. Testing


Load this only when the product targets Persian, Arabic, Hebrew, Urdu or another RTL script.
RTL support is **structural**: direction, layout flow, bidi isolation, mirroring, typography,
numerals and calendars. `text-align: right` is not RTL support.

## 1. Document and direction architecture

```html
<html lang="fa" dir="rtl">
```
- Set `dir` on the root per locale (server-rendered, not toggled by JS after paint).
- For bilingual pages, set `dir`/`lang` on the containers whose language differs.
- Never use `direction: rtl` in CSS as the primary mechanism - `dir` carries semantics for
  bidi, screen readers and form controls.
- CSS can target direction with `:dir(rtl)` (supported in current evergreen browsers) or
  `[dir="rtl"]`.

## 2. Logical CSS properties (the backbone)

| Physical (avoid) | Logical (use) |
|---|---|
| `margin-left / right` | `margin-inline-start / end` |
| `padding-left / right` | `padding-inline-start / end`, `padding-inline` |
| `left / right` | `inset-inline-start / end` |
| `border-left` | `border-inline-start` |
| `border-top-left-radius` | `border-start-start-radius` |
| `text-align: left / right` | `text-align: start / end` |
| `float: left` | `float: inline-start` |
| `width / height` | `inline-size / block-size` (optional, for clarity) |

Flexbox and Grid already follow the inline direction - `justify-content: flex-start` and grid
column 1 are on the right in RTL. Transforms do not: `translateX(100%)` must be negated in RTL
(use a custom property `--dir: 1` / `-1` set by `:dir(rtl)`). Background positions,
`box-shadow` offsets and gradients with `to right` are physical - review them.

Tailwind CSS has logical utilities (`ms-*`, `me-*`, `ps-*`, `pe-*`, `start-*`, `end-*`,
`text-start`) and `rtl:`/`ltr:` variants. Bootstrap ships an RTL build. MUI/Chakra/Mantine
support `direction: 'rtl'` themes (with stylis RTL plugins where required).

Check automatically: `python3 scripts/audit_design.py src/ --rtl` (physical properties in
source) and `node scripts/check_rtl.js URL --compare` (rendered structure).

## 3. Mirroring rules

**Mirror:** page layout and navigation order (logo at the start = right), sidebars (start
edge), drawers (end edge = left), back/forward and next/previous arrows, chevrons in
breadcrumbs and menus, progress direction, sliders, carousels, list indentation, tabs order,
timeline order, "send" and "reply" icons, text-direction icons, step indicators, pagination.

**Don't mirror:** logos and wordmarks, media playback controls (play/fast-forward represent
tape direction - commonly not mirrored), clocks and circular refresh arrows (rotate the same),
checkmarks, slashes in icons, phone numbers, code, math, charts with numeric axes' numerals,
images of real objects/photos (unless they show reading direction), Latin brand names.

Implementation:
```css
:dir(rtl) .icon--directional { transform: scaleX(-1); }
```
Mark directional icons explicitly in the icon system (`directional: true`).

## 4. Bidirectional text

The Unicode Bidirectional Algorithm (UAX #9) orders mixed runs. Problems appear when LTR runs
(English words, numbers, URLs, code, emails, phone numbers) sit next to neutral characters
(punctuation, parentheses) in RTL text.

- Wrap user-generated or unknown-direction content in `<bdi>` or give the element
  `dir="auto"`; in CSS `unicode-bidi: isolate` (or `plaintext` for paragraphs of unknown
  direction).
- In strings built in code, use isolates: U+2068 FIRST STRONG ISOLATE … U+2069 POP
  DIRECTIONAL ISOLATE (or LRI U+2066 / RLI U+2067) around interpolated values.
- Inputs: `dir="auto"` for free-text fields with mixed content; `dir="ltr"` for email, URL,
  phone, IBAN, code fields (labels remain RTL; set `text-align: end` or `start` deliberately so
  the value aligns with the RTL layout).
- Parentheses and quotes are mirrored automatically by bidi (glyph mirroring) - write the
  logical characters, don't swap them manually.

```html
<p>سفارش <bdi>#A-1042</bdi> برای <bdi>ana@example.com</bdi> ارسال شد.</p>
<label for="email">ایمیل</label>
<input id="email" type="email" dir="ltr" autocomplete="email">
```

## 5. Persian typography

**Typefaces (open licences unless noted):**
- **Vazirmatn** (Saber Rastikerdar, SIL OFL; variable weight 100-900; includes Latin glyphs;
  excellent UI default). Self-host the WOFF2 (a copy with its licence is in
  `tests/fixtures/persian-rtl/fonts/`).
- Others: Sahel, Shabnam, Samim, Tanha (same author, OFL), Estedad (OFL), Noto Sans Arabic /
  Noto Naskh Arabic (OFL, broad coverage), IBM Plex Sans Arabic (OFL; Arabic-oriented
  letterforms - check Persian-specific glyphs like ی). Commercial: IRANSans, Yekan Bakh, Dana.
- Pair with a Latin face of similar colour and x-height (Vazirmatn's own Latin is Roboto-based;
  Inter, IBM Plex Sans, Source Sans work).

**Setting:**
- Body size: one step larger than the Latin equivalent (15-17 px for UI body, 16-18 px reading),
  because Arabic-script x-height is visually smaller.
- Line height: 1.7-1.9 for paragraphs, 1.4-1.5 for headings; dots and ascenders/descenders need
  space - don't clip with fixed heights.
- **Letter-spacing: 0. Always.** Tracking breaks cursive joins. Uppercase/small-caps labels
  have no Persian equivalent - use weight or colour.
- No italic: Persian fonts rarely have italics; browsers synthesise a bad slant. Emphasis via
  weight (600-700) or colour.
- Justification: Persian traditionally uses kashida (ـ) elongation; browser support is limited -
  prefer `text-align: start`. Do not justify narrow columns.
- `font-feature-settings` rarely needed; make sure the font has Persian digit glyphs and
  ligature support (لا).

```css
:root:lang(fa) {
  --font-sans: "Vazirmatn", "Inter", system-ui, sans-serif;
  --leading-body: 1.8;
}
:lang(fa) { letter-spacing: 0; font-style: normal; }
:lang(fa) :is(h1, h2, h3) { line-height: 1.45; }
```

**Correct characters:** Persian ی (U+06CC) and ک (U+06A9), not Arabic ي (U+064A) / ك (U+0643);
normalise input/imports (keyboard layouts and old data often contain Arabic forms). Use ZWNJ
(U+200C, نیم‌فاصله) in compounds: «می‌روم», «کتاب‌ها», «ذخیره‌شده». `check_rtl.js` flags Arabic
letters in Persian text and spaces where ZWNJ is expected.

## 6. Numerals

- Persian digits: ۰۱۲۳۴۵۶۷۸۹ (U+06F0-U+06F9, "Extended Arabic-Indic"). Arabic-Indic digits
  ٠١٢٣٤٥٦٧٨٩ (U+0660-0669) are for Arabic; don't mix them in Persian UI.
- Decimal separator ٫ (U+066B), thousands separator ٬ (U+066C): `Intl.NumberFormat('fa-IR')`
  produces both (`۱٬۲۳۴٬۵۶۷`, `۱۲٫۵`).
- Use Persian digits in running Persian text, prices, dates, counts. Keep Latin digits where
  users copy values into other systems (OTP codes, IBAN/Sheba, card numbers, tracking codes) or
  in technical/admin contexts if users expect them - decide per field and be consistent.
- Accept both digit systems in inputs; normalise to ASCII for storage and validation.
- Tables: right-align numbers? In RTL, numbers still align on their *end*: use `text-align: end`
  in numeric columns with `tabular-nums` (Vazirmatn supports it via `font-variant-numeric`).

```js
const toAsciiDigits = s => s.replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d))
                            .replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
```

## 7. Currency

Iran's official currency is the rial (IRR, ISO 4217); everyday prices are usually stated in
**toman** (1 toman = 10 rials). There is no ISO code for toman; label it explicitly:
`۱٬۵۰۰٬۰۰۰ تومان`. Decide with the client which unit is shown and never mix units on one screen.
`Intl.NumberFormat('fa-IR', {style:'currency', currency:'IRR'})` yields «‎ریال ۱٬۵۰۰٬۰۰۰» (note
the embedded U+200E mark) - many products format the number with `Intl.NumberFormat('fa-IR')`
and append the unit word themselves. Large numbers benefit from grouping and, in marketing,
words («۲ میلیون تومان»). Afghanistan (Dari) uses the afghani (AFN, ؋).

## 8. Dates and the Jalali (Solar Hijri) calendar

- Iranian users expect the **Jalali / Persian calendar**: year 1405 began on 21 March 2026
  (Nowruz). Months: فروردین، اردیبهشت، خرداد، تیر، مرداد، شهریور (31 days), مهر، آبان، آذر،
  دی، بهمن (30 days), اسفند (29, or 30 in leap years).
- `Intl.DateTimeFormat('fa-IR')` uses the Persian calendar by default
  (`resolvedOptions().calendar === "persian"`); force it elsewhere with `-u-ca-persian`
  (`'en-u-ca-persian'` → "Farvardin 1, 1405 AP").
- Week starts on **Saturday** (شنبه); weekend is Friday (Thursday is a half/off day in many
  workplaces). `new Intl.Locale('fa-IR').getWeekInfo()` → `{ firstDay: 6, weekend: [5] }`
  where supported.
- Date pickers: Jalali month grid, Saturday-first columns ordered right-to-left, Persian digits,
  today marker, option to show the Gregorian date as secondary text for business tools, and
  typed input in `۱۴۰۵/۰۱/۱۵` (year/month/day) format. Store ISO 8601 Gregorian; convert at the
  edges (libraries: `date-fns-jalali`, `dayjs` + `jalaliday`, `moment-jalaali` (legacy),
  or `Intl` for display). Validate month lengths per Jalali rules - don't reuse Gregorian ones.
- Time: 24-hour is common in formal contexts; «ق.ظ / ب.ظ» for AM/PM.
- Afghanistan also uses the Solar Hijri calendar with different (Dari) month names - check locale.

## 9. Forms

- Labels on the start (right) edge or above; required marker placed consistently.
- Field direction per data type (section 4). Placeholder examples in Persian.
- Validation messages in Persian with Persian digits; error icons on the start side.
- Phone: Iranian mobile numbers `۰۹۱۲ ۳۴۵ ۶۷۸۹` / `+98 912 345 6789` - display LTR in an
  isolate, accept both digit systems.
- National code (کد ملی, 10 digits with checksum) and postal code (10 digits) are common fields:
  numeric `inputmode`, LTR, Latin or Persian digits accepted.
- Checkboxes/radios: control on the start side, label after it (mirrored automatically with
  flex).

## 10. Tables and charts

- Column order mirrors (first column on the right). Numeric columns align end with tabular figures.
- Sticky first column = inline-start (right) edge: `position: sticky; inset-inline-start: 0`.
- Horizontal scroll in RTL starts at the right; `scrollLeft` is 0 or negative depending on the
  browser spec version - use `scrollTo({ left })` carefully or logical helpers.
- Charts: by common bidi guidance (e.g. Material), the time axis flows right-to-left in RTL;
  some finance/scientific audiences prefer the international LTR convention - decide with users
  and be consistent. Y-axis on the right in RTL. Axis numerals in Persian digits for consumer
  UIs. Legends and tooltips RTL with isolated LTR values.

## 11. Mixed Persian and English content

- Brand names and technical terms often stay Latin: isolate them (`<bdi>`/`<span lang="en"
  dir="ltr">`), use the Latin companion font via `:lang(en)`.
- Keep one primary direction per block; don't alternate alignment within lists.
- Code blocks are always LTR (`dir="ltr"`).
- Search and sorting: normalise Arabic/Persian forms, ZWNJ and digits before comparing; use
  `Intl.Collator('fa')`.

## 12. Readability and localisation expansion

Persian text is often slightly shorter than English in characters but needs more vertical
space (line height). Test with **real Persian content**, not lorem ipsum or machine-mirrored
English. `check_rtl.js --pseudo-localize` swaps Latin text for Persian strings (~20 % longer) to
expose clipping and direction bugs quickly; then validate with real translations.

Sample strings for fixtures and mockups:
- «داشبورد فروش» · «۱۲٬۴۸۰ سفارش در ۳۰ روز گذشته» · «جست‌وجو در محصولات…»
- «حساب کاربری خود را بسازید» · «رمز عبور باید حداقل ۸ نویسه باشد.»
- «پرداخت امن با کارت‌های عضو شتاب» · «ارسال رایگان برای خریدهای بالای ۵۰۰٬۰۰۰ تومان»

## 13. Testing

```bash
node scripts/check_rtl.js http://localhost:3000/fa --compare --screenshots --out rtl.json
node scripts/check_rtl.js http://localhost:3000 --pseudo-localize --screenshots      # LTR product readiness
node scripts/capture_screenshots.js http://localhost:3000/fa --directions rtl --lang fa --color-schemes light,dark
node scripts/check_accessibility.js http://localhost:3000/fa --direction rtl
```
`check_rtl.js` reports: RTL content in an LTR document, missing `lang`, horizontal overflow in
RTL, physical CSS and manual override rules, left-forced text, elements not mirrored between
LTR and RTL, unmirrored directional icons, LTR data fields without `dir`, Arabic letters in
Persian, mixed digit systems, letter-spacing on Arabic script, missing Persian font, small or
tight Persian text, spaces instead of ZWNJ, synthesised italics. Inspect the screenshots: tool
silence does not prove correct reading order, natural copy, or correct icon semantics.
Fixtures: `tests/fixtures/persian-rtl/` (correct) and `tests/fixtures/rtl-broken/` (defects).
