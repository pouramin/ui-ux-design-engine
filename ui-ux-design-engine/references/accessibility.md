# Accessibility and inclusive design (WCAG 2.2, target AA)

WCAG 2.2 (W3C Recommendation, October 2023; also ISO/IEC 40500:2025) is the baseline. Legal
contexts commonly reference it or its predecessors: the European Accessibility Act (applies
from 28 June 2025) via EN 301 549, the US ADA Title II rule (WCAG 2.1 AA), Section 508 (WCAG 2.0
AA via the refresh). Requirements vary by jurisdiction; do not give legal advice - state what the
interface meets and what remains untested.

## 1. Principles in practice (POUR)

### Perceivable
- Text alternatives (1.1.1): informative images get concise `alt`; decorative get `alt=""`;
  complex images (charts) get a summary + data. Icon buttons get accessible names.
- Captions and transcripts for media (1.2.x).
- Semantic structure (1.3.1): headings in order, lists as lists, tables with headers, form
  labels, landmarks (`header`, `nav`, `main`, `aside`, `footer`), one `h1` per page as a norm.
- Meaningful sequence (1.3.2): DOM order = visual order (watch CSS `order`, grid placement,
  `flex-direction: row-reverse`).
- Input purpose (1.3.5): `autocomplete` tokens on personal-data fields.
- Colour not the only means (1.4.1); contrast 4.5:1 / 3:1 (1.4.3); non-text 3:1 (1.4.11).
- Resize text to 200 % (1.4.4), reflow at 320 px (1.4.10), text spacing overrides (1.4.12).
- Content on hover/focus dismissible, hoverable, persistent (1.4.13).

### Operable
- Everything works with the keyboard (2.1.1), no traps (2.1.2), character shortcuts adjustable (2.1.4).
- Time limits adjustable (2.2.1); moving/auto-updating content can be paused (2.2.2).
- No flashing > 3 per second (2.3.1).
- Skip link / bypass blocks (2.4.1), page titles (2.4.2), logical focus order (2.4.3), link purpose (2.4.4), multiple ways (2.4.5), headings and labels descriptive (2.4.6).
- **Focus visible (2.4.7)** and **Focus Not Obscured (Minimum) (2.4.11, new in 2.2)**: the focused element must not be entirely hidden by sticky headers, cookie banners, chat widgets. Use `scroll-padding-block-start` equal to sticky header height.
- Pointer gestures have single-pointer alternatives (2.5.1); pointer cancellation (2.5.2); label in name (2.5.3: visible label text is contained in the accessible name); motion actuation alternatives (2.5.4).
- **Dragging Movements (2.5.7, new)**: any drag operation has a single-pointer alternative (buttons, menus).
- **Target Size (Minimum) (2.5.8, new)**: ≥ 24×24 CSS px, or spacing so a 24 px circle around each target doesn't overlap another; exceptions for inline links in text, equivalent controls, essential.

### Understandable
- Page language (3.1.1) and changes of language (3.1.2: `lang="en"` on English phrases inside Persian content).
- No unexpected context changes on focus/input (3.2.1, 3.2.2); consistent navigation and identification (3.2.3, 3.2.4).
- **Consistent Help (3.2.6, new)**: help mechanisms in the same relative order across pages.
- Error identification (3.3.1), labels or instructions (3.3.2), error suggestion (3.3.3), error prevention for legal/financial/data (3.3.4: reversible, checked, or confirmed).
- **Redundant Entry (3.3.7, new)**: don't ask again for info already given in the same process (auto-fill or allow selection).
- **Accessible Authentication (Minimum) (3.3.8, new)**: no cognitive function tests (remembering, transcribing, puzzles) unless an alternative exists; allow paste and password managers; object-recognition CAPTCHAs are allowed at AA but poor practice.

### Robust
- Name, role, value (4.1.2): custom widgets expose correct roles/states; status messages via live regions (4.1.3). (4.1.1 Parsing was removed in 2.2.)

## 2. Keyboard and focus management

- Focus indicator: `:focus-visible { outline: 2px solid var(--color-focus-ring); outline-offset: 2px; }`
  with ≥ 3:1 contrast against adjacent colours; never `outline: none` without replacement.
  WCAG 2.4.13 Focus Appearance (AAA) is a good target: ≥ 2 px perimeter, 3:1 change.
- Tab order follows reading order; avoid positive `tabindex`; `tabindex="-1"` for programmatic
  focus targets (headings after route changes).
- SPA route change: move focus to the new page `h1` (or a wrapper) and update `document.title`;
  announce via a polite live region if focus isn't moved.
- Dialogs: native `<dialog>` + `showModal()`; return focus to the trigger on close.
- Composite widgets (tabs, menus, listboxes, grids, radio groups, toolbars): one Tab stop, arrow
  keys inside (roving tabindex or `aria-activedescendant`). Patterns: WAI-ARIA APG.
- `inert` attribute to disable background content for custom overlays.

## 3. Screen readers and ARIA

- First rule of ARIA: use native HTML if possible. Bad ARIA is worse than none.
- Accessible names: visible label > `aria-labelledby` > `aria-label`; keep names short and
  starting with the visible text.
- Descriptions: `aria-describedby` for hints and errors.
- States: `aria-expanded`, `aria-pressed`, `aria-selected`, `aria-checked`, `aria-current`,
  `aria-invalid`, `aria-busy`, `aria-disabled` (keeps focusable, unlike `disabled`).
- Live regions: create them in the DOM before content changes; `role="status"` (polite) for
  confirmations and counts, `role="alert"` (assertive) only for urgent errors.
- Hide decorative things: `aria-hidden="true"` on decorative SVG/icons; never on focusable elements.
- Visually-hidden utility for screen-reader-only text:
  `.sr-only{position:absolute;inline-size:1px;block-size:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}`.

## 4. Forms

Visible labels; instructions before the form; required indication in text; errors linked to
fields, described in text, with suggestions; error summary for long forms (focus it on submit,
link to fields); don't rely on placeholder; group radios/checkboxes in fieldsets; timeouts
warned. See component patterns.

## 5. Motion, colour vision, text scaling

- `@media (prefers-reduced-motion: reduce)` - remove parallax, large movement, auto-playing
  video/carousels; keep essential feedback via opacity/colour. See `motion-design.md`.
- Colour vision deficiencies: test palettes (`check_contrast.py palette`), add non-colour cues.
- Text scaling: test at 200 % browser zoom and with large default font size; native apps at
  largest Dynamic Type / font scale.
- `forced-colors: active`: ensure controls keep visible boundaries, icons use `currentColor`,
  and custom focus styles still show (`outline` survives forced colours; `box-shadow` does not).

## 6. Accessible dialogs, charts and media

- Dialogs: label, focus handling, Esc, inert background, return focus.
- Charts: see `data-visualization.md` §6.
- Video: captions, no autoplay with sound, controls, pause for any moving content > 5 s.

## 7. Testing: automated vs. manual

**Automated** (deterministic, catches roughly a third of issues by count):
```bash
node scripts/check_accessibility.js http://localhost:3000 --viewports 375,1280 --color-schemes light,dark --out a11y.json
node scripts/check_interactions.js http://localhost:3000 --out interactions.json   # focus walk, focus visibility, pointer-only controls
python3 scripts/audit_design.py src/                                               # source-level smells
```
`check_accessibility.js` runs axe-core with WCAG 2.0/2.1/2.2 A/AA tags, maps impacts to
severities, lists "incomplete" results needing review, and always outputs a **manual-check
list**. axe is designed for zero false positives - its violations are real, but its silence is
not a pass.

**Manual** (always required before claiming anything about conformance):
- Keyboard-only walkthrough of every flow (including dialogs, menus, date pickers).
- Screen reader smoke test: NVDA + Firefox/Chrome (Windows), VoiceOver + Safari (macOS/iOS),
  TalkBack + Chrome (Android). Check names, roles, reading order, announcements.
- 200 % zoom and 320 px reflow review; text-spacing bookmarklet.
- Meaningfulness of alt text, link text, headings, error messages.
- Cognitive review: plain language, consistent patterns, timeouts.
- Media captions accuracy; motion sensitivity.

**Reporting language:** "Automated checks (axe-core 4.x, WCAG 2.2 A/AA rules) found 0
violations on 4 pages at 2 viewports; manual keyboard review done; screen-reader testing not
performed." Never "the site is WCAG compliant".
