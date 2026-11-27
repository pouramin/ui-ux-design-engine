# Internationalisation and localisation

Internationalisation (i18n) makes a product *able* to be localised; localisation (l10n) adapts
it for a specific locale. Design for i18n from the start even if only one language ships -
retrofitting is expensive. Do not add languages the product does not need.

## 1. Locale model

A locale is more than a language: `fa-IR`, `ar-EG`, `en-GB`, `de-CH`, `zh-Hant-TW`. It drives
language, script, direction, number system, calendar, date/time formats, currency, first day of
week, measurement units, collation (sorting), plural rules, name and address formats.

- Set `<html lang="…" dir="…">` per page from the locale. Mark inline language changes
  (`<span lang="en">`).
- Let users choose language explicitly (don't rely only on IP/Accept-Language); show language
  names in their own language ("فارسی", "Deutsch"), not flags (flags are countries).
- Keep locale in the URL (`/fa/…`, subdomain or `?lang=`) for shareability and SEO
  (`hreflang`).

## 2. Formatting with `Intl` (no hand-rolled formats)

```js
new Intl.NumberFormat('de-DE', { style: 'currency', currency: 'EUR' }).format(1234.5); // "1.234,50 €"
new Intl.NumberFormat('fa-IR').format(1234567);                                     // "۱٬۲۳۴٬۵۶۷"
new Intl.DateTimeFormat('fa-IR', { dateStyle: 'long' }).format(new Date());        // Jalali (Persian) calendar by default
new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short' }).format(d);
new Intl.RelativeTimeFormat('fa', { numeric: 'auto' }).format(-1, 'day');           // "دیروز"
new Intl.PluralRules('ar').select(3);                                               // "few"
new Intl.ListFormat('en', { type: 'conjunction' }).format(['A', 'B', 'C']);         // "A, B, and C"
new Intl.Collator('fa').compare(a, b);                                              // locale-correct sorting
new Intl.Locale('ar-EG').getTextInfo?.().direction;                                 // "rtl" (where supported)
```
Server-side and native platforms have equivalents (ICU, Foundation formatters, `java.text`/
`android.icu`). Store data in neutral forms (ISO 8601 dates in UTC, minor-unit integers for
money with ISO 4217 currency codes) and format at display time.

## 3. Text and layout

- **Expansion**: German, Finnish, Russian often +30-40 %; short labels can double. Avoid fixed
  widths on buttons, tabs, nav; let them wrap or grow; test with pseudo-localisation
  (`check_rtl.js --pseudo-localize` produces ~20 % longer Persian strings).
- **Contraction**: CJK is shorter but taller glyphs; don't let layouts look empty.
- **Line height** by script (see `typography.md`).
- **Fonts**: verify glyph coverage for every locale; use `:lang()` selectors to switch font
  stacks; avoid faux bold/italic.
- **Line breaking**: CJK and Thai have no spaces - use `word-break: normal` with
  `line-break: strict` where available; avoid `word-break: break-all` globally.
- **Capitalisation**: not all scripts have case; `text-transform: uppercase` can be wrong
  (Turkish dotted İ) - set `lang` correctly.
- **Truncation**: never truncate translated labels in critical UI; design for wrapping.

## 4. Strings

- Externalise all strings; use ICU MessageFormat (plurals, select, gender, nested arguments).
- Never concatenate sentences; give translators full sentences with placeholders and context
  notes ("Button: confirms deletion of a project").
- Keep numbers, dates and names as arguments, formatted by the locale.
- Pseudo-localise in development to find hard-coded strings and truncation.

## 5. Bidirectional (RTL) support

Arabic, Persian, Hebrew, Urdu and others are RTL. The full method is in `persian-rtl.md`. The
core: `dir="rtl"` on the root, logical CSS properties, mirrored layout and directional icons,
isolated LTR runs (`<bdi>`, `dir="auto"`, `unicode-bidi: isolate`).

## 6. Forms, names, addresses, phones

- Names: one "Full name" field where possible; don't assume first/last order or that everyone
  has a surname.
- Addresses: country first, then a country-specific form (libraries like Google's
  libaddressinput data, or the platform's address APIs).
- Phone numbers: country selector + national number, validate with libphonenumber; display in
  LTR even in RTL UIs.
- Postal codes optional for countries without them.
- Accept local digit input (Persian/Arabic-Indic digits) and normalise to ASCII digits for
  storage.

## 7. Culture

Colours, imagery, gestures, icons (mailbox, piggy bank) and humour differ. Review images for
cultural appropriateness, dress norms and holidays; avoid hand-gesture icons. Use local payment
methods and trust signals in commerce.

## 8. Checklist

- [ ] `lang` and `dir` per locale; language switcher by language name
- [ ] All formats via `Intl`/ICU; data stored in neutral forms
- [ ] No concatenated strings; plurals via ICU
- [ ] Layouts survive +40 % text and pseudo-localisation
- [ ] Fonts cover all scripts; script-specific line heights
- [ ] RTL structurally correct where applicable (`workflows/rtl-localization.md`)
- [ ] Screenshots captured for each shipped locale at gate viewports
