# UX writing and microcopy

Words are interface. Most "design problems" in reviews are copy problems: vague labels,
generic headlines, unhelpful errors.

## 1. Principles

- **Clear** over clever. **Specific** over general. **Short** but complete.
- Write for the user's goal, in their vocabulary, in the active voice.
- Front-load: the important word first ("Delete 3 files?" not "Are you sure you want to...").
- Consistent terminology: one word per concept across UI, docs, emails (keep a glossary).
- Sentence case for UI (headings, buttons, labels) unless the brand style says otherwise.
- Plain language: aim for roughly grade 7-9 reading level for consumer products; define jargon
  for experts only where needed.

## 2. Patterns

| Element | Guidance | Bad → Better |
|---|---|---|
| Button | Verb + object, describes the result | "Submit" → "Create account"; "OK" → "Delete project" |
| Link | Describes destination, unique on the page | "Click here" → "Read the refund policy" |
| Label | Noun, short, no colon needed | "Enter your e-mail address here:" → "Email" |
| Hint | Format or why we ask | "Used for receipts only" |
| Placeholder | Example, never the label | "e.g. ana@company.com" |
| Empty state | What this is + how to start | "No data" → "No invoices yet. Create one or import from CSV." |
| Error | What happened + how to fix, no blame | "Invalid input" → "Enter a date after 1 Jan 2026" |
| Confirmation | Name the consequence | "Delete 'Q3 report'? This can't be undone." Buttons: "Delete report" / "Keep" |
| Success | What happened, specifically | "Success!" → "Invoice #1042 sent to Ana" |
| Loading | What is happening if > 2 s | "Importing 1 240 contacts…" |
| Permission | Why and how to get it | "Only admins can change billing. Ask Sara (admin) for access." |

## 3. Marketing copy that isn't generic

Replace category clichés with specifics: who, what, measurable outcome, mechanism.

| Generic (avoid) | Specific (aim for) |
|---|---|
| "Unlock the power of your data" | "See which campaigns pay back within 30 days" |
| "Seamless, all-in-one platform" | "Invoices, payroll and expenses in one ledger - no exports" |
| "Revolutionize your workflow" | "Approve purchase orders from Slack in two clicks" |
| "Built for teams of all sizes" | "Used by 40-person clinics and 2 000-bed hospitals" (only if true) |
| "Lightning fast" | "Search 10 million records in under 200 ms" (measured) |

Banned-by-default words to challenge: *seamless, unlock, empower, revolutionize, next-gen,
cutting-edge, supercharge, elevate, effortless, game-changer, robust, world-class, leverage,
synergy, delve*. `audit_design.py` flags common ones as evidence. Never invent numbers,
testimonials, customer names or awards - ask for them or use clearly marked placeholders.

## 4. Voice and tone

Voice is constant (the brand's personality, e.g. "direct, warm, expert"); tone adapts to the
moment: celebratory on success, calm and precise in errors, serious for security and billing,
never jokey in failures or with money.

## 5. Accessibility in copy

- Link and button text meaningful out of context (screen-reader link lists).
- Accessible names match visible labels (WCAG 2.5.3).
- Don't rely on sensory characteristics: "click the green button on the right" → "select
  Continue" (WCAG 1.3.3).
- Abbreviations expanded on first use; numbers formatted per locale.
- Alt text: purpose, not appearance ("Chart: sign-ups doubled after March launch").

## 6. Localisation-ready copy

- Avoid concatenating strings ("You have " + n + " items"); use ICU MessageFormat with plural
  rules (`{count, plural, one {# item} other {# items}}`). Persian uses `one`/`other` plural
  categories in CLDR but typically keeps nouns singular after numbers ("۳ فایل").
- Leave room for expansion (+30-40 %, up to +200 % for very short strings).
- No text in images; no idioms or puns that can't translate; gender-neutral where possible.
- Dates, times, numbers, currency via `Intl` APIs, never hard-coded formats.

## 7. Persian microcopy notes

- Use a polite but not overly formal register for consumer products ("وارد شوید" rather than
  "لطفاً جهت ورود اقدام فرمایید"). Plural imperative/polite forms are standard in UI.
- Use correct Persian characters (ی U+06CC, ک U+06A9) and ZWNJ (نیم‌فاصله) in compounds:
  "می‌شود", "ذخیره‌شده", "کاربران‌" etc.
- Button examples: «ذخیرهٔ تغییرات» (Save changes), «ایجاد حساب» (Create account),
  «حذف پروژه» (Delete project), «انصراف» (Cancel), «ادامه» (Continue), «بازگشت» (Back).
- Error example: «تاریخ باید بعد از ۱ فروردین ۱۴۰۵ باشد.»
- Empty state: «هنوز فاکتوری ندارید. اولین فاکتور را بسازید یا از فایل CSV وارد کنید.»
- Persian punctuation: ، (comma U+060C), ؛ (semicolon U+061B), ؟ (question mark U+061F),
  «» guillemets for quotes.
