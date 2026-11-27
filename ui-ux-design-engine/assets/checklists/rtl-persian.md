# RTL and Persian checklist

## Structure
- [ ] `<html lang="fa" dir="rtl">` set server-side per locale
- [ ] Logical CSS properties only (`audit_design.py --rtl` clean)
- [ ] Layout, navigation, drawers, tabs, pagination, steps mirrored
- [ ] Directional icons flipped; play, clocks, checkmarks, logos not flipped
- [ ] JS direction assumptions fixed (transforms, sliders, swipes, scroll, arrow keys)

## Text
- [ ] Persian-capable font (e.g. Vazirmatn) self-hosted with Latin companion
- [ ] Body ≥ 15-16 px, line-height 1.7-1.9; headings ~1.45
- [ ] `letter-spacing: 0`; no italics; emphasis by weight
- [ ] Persian ی/ک (not Arabic ي/ك); ZWNJ in compounds; Persian punctuation ، ؛ ؟ «»
- [ ] Mixed content isolated (`<bdi>`, `dir="auto"`); code blocks `dir="ltr"`

## Data
- [ ] Persian digits in UI text via `Intl.NumberFormat('fa-IR')`; Latin where users copy codes
- [ ] Inputs accept Persian/Arabic digits and normalise to ASCII
- [ ] Currency unit explicit (تومان or ریال), never mixed
- [ ] Dates in Jalali via `Intl.DateTimeFormat('fa-IR')`; week starts Saturday
- [ ] Phone, email, URL, postal code, IBAN fields `dir="ltr"`

## Verification
- [ ] `check_rtl.js --compare --screenshots` without major findings
- [ ] Screenshots at gate viewports inspected in RTL, light/dark
- [ ] Native-speaker review of copy (or stated as not done)
