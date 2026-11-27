# Workflow: RTL, Persian and localisation

Only when the product needs it (a target locale is RTL or the user asked). Reference:
`references/persian-rtl.md`, `references/internationalization.md`.

## 1. Decide scope

- [ ] Locales (`fa-IR`, `fa-AF`, `ar-*`, `he-IL`, `ur-PK`…) and whether the product is RTL-only
      or bilingual with a switcher.
- [ ] Per-locale decisions: digits (Persian vs. Latin per field type), calendar (Jalali default
      for Iran; secondary Gregorian?), currency unit (toman vs. rial), week start, typeface,
      formality of copy.
- [ ] Translation source: real translations from the user/translators; machine translation only
      as a labelled draft.

## 2. Audit readiness

```bash
python3 scripts/audit_design.py src/ --rtl --json --out rtl-audit.json   # physical CSS, letter-spacing, etc.
node scripts/check_rtl.js <url> --pseudo-localize --screenshots --out rtl-pseudo.json   # LTR product → forced RTL with Persian strings
```
List: hard-coded strings, concatenations, physical properties, direction-dependent JS
(transforms, scroll, drag), directional icons, date/number formatting not via `Intl`, fonts
without Arabic-script coverage.

## 3. Implement structure

1. `<html lang dir>` per locale from the server/router.
2. Convert physical CSS to logical properties (or framework logical utilities); remove
   `[dir=rtl]` override hacks where logical properties replace them.
3. Mirror directional icons (`directional` flag + `:dir(rtl)` flip); keep non-directional ones.
4. Fix JS direction assumptions: `translateX` signs, carousel/slider direction, swipe gestures,
   `scrollLeft` handling, keyboard arrows in tabs/sliders (←/→ swap meaning in RTL per APG).
5. Bidi isolation: `<bdi>`/`dir="auto"` for user content and interpolations; `dir="ltr"` for
   email/URL/phone/code/IBAN inputs.
6. Typography: Persian font (Vazirmatn or chosen), `:lang(fa)` font stack, line height 1.7-1.9,
   `letter-spacing: 0`, no italics. Generate RTL-aware tokens:
   `python3 scripts/generate_tokens.py --preset persian-modern --brand "#hex" --script arabic --out tokens/`
7. Formatting: `Intl.NumberFormat('fa-IR')`, `Intl.DateTimeFormat('fa-IR')` (Jalali), currency
   unit labels, input normalisation (Persian/Arabic digits → ASCII; Arabic ي/ك → Persian ی/ک).
8. Components: date picker in Jalali with Saturday week start; tables with mirrored columns and
   end-aligned numbers; charts per the agreed axis convention; forms with correct field
   direction.

## 4. Content

Real Persian copy following `references/ux-writing.md` §7 (ZWNJ, Persian punctuation, «»
quotes, consistent register). Check expansion and line breaks with real strings.

## 5. Verify (mandatory)

```bash
node scripts/check_rtl.js <url-fa> --compare --screenshots --out rtl.json
node scripts/capture_screenshots.js <url-fa> --routes <...> --color-schemes light,dark --out-dir screenshots/fa
node scripts/check_responsive.js <url-fa> --out responsive-fa.json
node scripts/check_accessibility.js <url-fa> --out a11y-fa.json
node scripts/check_interactions.js <url-fa> --out interactions-fa.json
```
Then inspect screenshots for: reading order, alignment, mirrored navigation, icon directions,
Persian shaping and font (no fallback boxes or Arabic-style glyphs), digits, mixed-text
punctuation placement, truncation, date picker correctness. Compare LTR and RTL screenshots side
by side (`visual_regression.js --side-by-side` on the two sets is a quick way to build
composites). Ask a native speaker to review copy when possible and say so if not done.

## 6. Done when

`check_rtl.js` has no major/critical findings (or each is justified), screenshots in RTL at gate
viewports were inspected, formatting uses `Intl`, inputs normalise digits/characters, and the
summary states what a native reviewer still needs to check.
