# Component patterns

**Contents** (find a section with `grep -n "Name" file` and read only that part):
- Actions: Buttons, Command palette, Dropdown menus (menu button)
- Inputs: Inputs and forms, Select menus, Search interfaces, Date pickers and calendars, File upload, Multi-step forms
- Navigation: Navigation bars (top), Sidebars, Breadcrumbs, Tabs, Pagination
- Containers and content: Cards, Tables, Data grids, Charts and data visualisation, Modals and dialogs, Drawers, Tooltips, Notifications and toasts
- Commerce: Product listings, Shopping cart, Checkout interfaces, Pricing sections
- Account and settings: Authentication screens, Settings pages
- Feedback states: Loading indicators, Skeleton screens, Empty states, Error states, Success states


Each entry: **Anatomy · Hierarchy · Use · Variants · Behaviour · Responsive · A11y & keyboard ·
Mistakes**. Keyboard models follow the WAI-ARIA Authoring Practices Guide (APG,
w3.org/WAI/ARIA/apg). Prefer native HTML elements - they come with semantics and keyboard
support; reach for ARIA only when no element exists.

Reference implementations (token-driven HTML/CSS/JS, themeable, LTR+RTL):
`assets/component-library/` - open `index.html`, change tokens, screenshot. They show
structure and behaviour; restyle them to the product's direction - do not ship their look as-is.

General rules for every component: all states designed (default, hover, focus-visible, active,
disabled, loading, error, selected), tokens only, logical properties, works at 200 % zoom and
320 px width, touch targets ≥ 24×24 CSS px (WCAG 2.5.8) and ≥ 44×44 for primary touch controls.

---

## Actions

### Buttons
- **Anatomy:** container, label, optional leading/trailing icon, optional spinner.
- **Hierarchy:** one primary per region; secondary (outline/tonal); tertiary/ghost; danger. Size sm 32 / md 40 / lg 48 px.
- **Use:** actions. Navigation uses links (`<a href>`), even if styled as buttons.
- **Behaviour:** pressed feedback < 100 ms; loading keeps width (no layout shift), sets `aria-busy` / disables repeat submit; label states result ("Save changes", not "Submit").
- **Responsive:** full-width primary in narrow forms/sheets; keep text, don't collapse to icon unless space-critical and labelled.
- **A11y:** `<button type="button|submit">`; icon-only needs `aria-label` (and a tooltip); visible focus ring; Enter/Space activate; toggle buttons use `aria-pressed`.
- **Mistakes:** many primaries; `<div onclick>`; disabled buttons with no explanation; ambiguous "OK"; ghost buttons that look like text.

### Command palette
- **Anatomy:** trigger (⌘K / Ctrl+K, visible hint), modal search field, grouped results (actions, pages, records), shortcut hints, empty state.
- **Use:** power-user navigation/actions in apps; complement, never replace, visible navigation.
- **Behaviour:** fuzzy match, recent items first, Enter runs, results update live; actions confirm when destructive.
- **A11y:** dialog containing a combobox (`role="combobox"`, `aria-expanded`, `aria-controls`, `aria-activedescendant`) + listbox; ↑↓ move, Enter select, Esc close and return focus; announce result count via a polite live region.
- **Mistakes:** shortcut conflicts with browser/screen reader; no mouse entry point; hiding features only there.

### Dropdown menus (menu button)
- **Anatomy:** trigger button with chevron, popup list of actions, separators, optional icons/shortcuts, submenus (avoid if possible).
- **Use:** a set of *actions*. For choosing a value, use a select/listbox; for navigation links, use a disclosure with links.
- **A11y:** APG Menu Button: trigger `aria-haspopup="menu"` `aria-expanded`; `role="menu"` / `menuitem`; ↓/Enter/Space open and focus first item, ↑↓ move, Home/End, typeahead, Esc closes and returns focus, Tab closes.
- **Responsive:** becomes a bottom sheet on small touch screens.
- **Mistakes:** using `role="menu"` for site navigation; hover-only open; menus clipped by `overflow: hidden` parents (use the Popover API / top layer or a portal).

## Inputs

### Inputs and forms
- **Anatomy:** visible label, optional hint, input, optional prefix/suffix, inline error message, optional counter.
- **Hierarchy:** single column; group related fields with `<fieldset>`/`<legend>`; primary submit at the end, aligned with fields.
- **Behaviour:** validate on blur / submit (not on every keystroke while typing the first time); keep input on error; error summary at top for long forms with links to fields; mark optional (or required) consistently.
- **Responsive:** inputs full width up to a sensible max; correct `type`/`inputmode` (`email`, `tel`, `numeric`, `decimal`) and `autocomplete` tokens (WCAG 1.3.5) to trigger the right keyboard and autofill.
- **A11y:** `<label for>`; hint and error linked with `aria-describedby`; `aria-invalid="true"` on error; errors in text with icon (not colour only, SC 1.4.1, 3.3.1, 3.3.3); never placeholder-as-label; allow paste; don't disable submit as the only error signal.
- **Mistakes:** floating labels that shrink below legibility; multi-column forms; asking for unnecessary data; resetting the form on error; cryptic regex errors.

### Select menus
- **Native `<select>`** first: accessible, mobile-optimised. Style the closed control; recent Chromium supports customisable selects (`appearance: base-select`) as progressive enhancement.
- **Custom listbox/combobox** only for rich options, search, or multi-select. APG Combobox/Listbox patterns: ↑↓, Home/End, typeahead, Enter selects, Esc closes; multi-select shows chips with remove buttons.
- **Mistakes:** custom selects that break on mobile/keyboard; > 15 options without search; using select for 2-4 options (use radio/segmented control).

### Search interfaces
- **Anatomy:** labelled field (`role="search"` landmark or `<search>` element), submit, clear button, suggestions (recent, popular, entity matches), results page with count, filters, sort, highlighted matches.
- **Behaviour:** debounce suggestions (~150-250 ms), keep query in URL, tolerate typos, scoped search when multiple object types, explicit zero-result recovery.
- **A11y:** combobox pattern for suggestions; announce result counts politely.
- **Mistakes:** search icon without field on desktop; clearing query on back navigation.

### Date pickers and calendars
- **Anatomy:** text input with format hint + calendar button; popup grid (month/year navigation, weekday headers, days, today marker, selected/range states, disabled days with reason).
- **Behaviour:** typing must always work (picker is an aid); for birthdates prefer three fields or a text input - not a calendar; ranges show both ends and duration; respect locale week start (Saturday in Iran, Monday in most of Europe, Sunday in US) and calendar system (Jalali for Persian users - see `persian-rtl.md`).
- **A11y:** APG Date Picker Dialog: grid with arrow keys (day), PageUp/PageDown (month), Shift+PageUp/Down (year), Home/End (week), Enter selects, Esc closes; each day has a full accessible name ("Tuesday, 3 March 2026").
- **Calendar (scheduling) views:** month/week/day/agenda; events with time and colour + text; agenda list fallback on mobile; drag-to-reschedule with a menu alternative (SC 2.5.7).
- **Mistakes:** picker-only input; ambiguous numeric formats (03/04); tiny day cells on mobile.

### File upload
- **Anatomy:** drop zone with a real `<input type="file">` button, accepted types and size limits stated up front, file list with name/size/progress/remove/retry, preview for images.
- **Behaviour:** validate type/size client-side before upload, show per-file progress and errors, allow cancel, keep other files on single failure.
- **A11y:** the button is the primary control (drag-and-drop is an enhancement); progress via `<progress>` with label; status announced.
- **Mistakes:** drag-only zones; generic "Upload failed"; losing files on validation error elsewhere in the form.

### Multi-step forms
- **Anatomy:** step indicator (labelled steps, current, completed), step content, Back / Continue, save-and-exit, review step.
- **Behaviour:** validate per step; Back keeps data; allow jumping back to completed steps; persist drafts; show progress (goal-gradient); confirmation page with reference number.
- **A11y:** step indicator as an ordered list with `aria-current="step"`; move focus to the step heading on change; don't repeat entered info (SC 3.3.7).
- **Mistakes:** too many tiny steps; progress bars without labels; losing data on refresh.

## Navigation

### Navigation bars (top)
- **Anatomy:** logo/home, primary links, search, utility (account, cart, language), primary CTA.
- **Behaviour:** current page indicated (`aria-current="page"` + visual); sticky only if it earns the space (condense on scroll); dropdowns open on click (hover can enhance on desktop with delay).
- **Responsive:** collapse to menu button at the width where items would wrap - measure, don't assume 768 px; keep the primary CTA and cart visible.
- **A11y:** `<nav aria-label="Main">`; menu button with `aria-expanded`/`aria-controls`; mobile menu traps focus only if modal; skip link before it.
- **Mistakes:** hamburger on desktop with plenty of space; nav items as icons without labels; mega-menus that close when the pointer crosses a gap.

### Sidebars
- **Anatomy:** product/workspace switcher, grouped nav sections with headings, items (icon + label + count), collapse control, account/footer area.
- **Behaviour:** collapsible to icon rail with tooltips; remembers state; scrolls independently; active item visible.
- **Responsive:** becomes drawer (modal) below ~1024 px, or bottom tabs for top destinations.
- **A11y:** `<nav>` with list structure; group headings; collapse button `aria-expanded`; when collapsed, labels remain accessible names.
- **Mistakes:** 30 ungrouped items; icons with no labels and no tooltips; nested accordions three levels deep.

### Breadcrumbs
- **Anatomy:** ordered list of ancestor links, separators (CSS, decorative), current page (not a link).
- **A11y:** `<nav aria-label="Breadcrumb"><ol>`; last item `aria-current="page"`; separators hidden from AT; mirror separators in RTL.
- **Responsive:** collapse middle items into "…" menu, or show only parent link ("← Projects") on mobile.

### Tabs
- **Use:** switching between peer views of the same object. Not for steps, not for navigation between pages (use links styled as tabs with `aria-current`).
- **A11y:** APG Tabs: `role="tablist"`/`tab`/`tabpanel`, `aria-selected`, `aria-controls`; ←→ move between tabs (mirrored in RTL), Home/End; Tab moves into the panel; automatic activation if panels are fast, manual otherwise.
- **Responsive:** scrollable tablist with visible overflow cue, or a select on very narrow screens.
- **Mistakes:** tabs that hide critical information; > 7 tabs; tabs that look like buttons/toggles.

### Pagination
- **Anatomy:** previous/next, page numbers with current, truncation, optional page size and total count ("1-25 of 1 240").
- **Behaviour:** URL reflects page; keeps filters; scroll to results top and move focus to results heading.
- **A11y:** `<nav aria-label="Pagination">`; current `aria-current="page"`; descriptive names ("Page 3"); arrows mirrored in RTL.
- **Alternatives:** "Load more" for browsing feeds (keeps position); infinite scroll only for feeds without a footer users need, with restore-on-back.

## Containers and content

### Cards
- **Anatomy:** media (optional), title, metadata, body, actions.
- **Use:** collections of heterogeneous items that are browsed, each a unit (products, projects, articles). Not as a default wrapper for every section.
- **Behaviour:** whole-card click via one real link (stretched `::after` on the title link) - other actions remain separately focusable.
- **A11y:** heading inside the card; one link name per card (avoid "Read more" repeated - or give it context with visually hidden text).
- **Mistakes:** cards in cards; cards for single items of content; uniform cards for items of different importance; heavy shadow + border + radius on every card.

### Tables
- **Use:** comparing items across attributes. Real `<table>` with `<caption>`, `<th scope>`.
- **Behaviour:** sortable headers (`aria-sort`), sticky header, right-aligned numbers with tabular numerals, consistent decimal places, truncation with full value on focus/hover, row hover, zebra optional.
- **Responsive:** (1) horizontal scroll inside a focusable, labelled region (`tabindex="0"`, `role="region"`, `aria-label`) with sticky first column; (2) priority columns hidden behind "columns" control; (3) stacked cards for simple tables on mobile. Avoid shrinking text.
- **Mistakes:** divs as tables; centred numbers; no empty state; actions only on hover.

### Data grids
- **Use:** interactive, editable, keyboard-navigable spreadsheets of records (admin, finance).
- **Behaviour:** virtualisation for large data (keep row count announced), column resize/reorder/pin, multi-select with Shift, bulk action bar, inline edit with Enter/Escape, saved views.
- **A11y:** APG Grid pattern: `role="grid"`, arrow keys move between cells, Enter/F2 edit, Escape cancel, Tab leaves grid; `aria-rowcount`/`aria-rowindex` with virtualisation. Use only when interaction justifies it - a static table is better otherwise.
- **Mistakes:** grid semantics on read-only tables; losing selection on sort; no density control.

### Charts and data visualisation
See `data-visualization.md`.

### Modals and dialogs
- **Use:** short, focused tasks or critical confirmations that need the user's decision before continuing. Not for long forms, not for content that could be a page.
- **Anatomy:** title, body, actions (primary at end), close button, overlay.
- **Behaviour:** native `<dialog>` with `showModal()` (top layer, inert background, Esc); focus first meaningful control (or the dialog title for long content); return focus to the trigger on close; don't close on overlay click when data could be lost.
- **Responsive:** full-screen or bottom sheet on small screens; content scrolls, header/actions stay visible.
- **A11y:** `aria-labelledby` title, `aria-describedby` body when short; alert dialogs (`role="alertdialog"`) for destructive confirmations; focus trap and Esc handled natively by `<dialog>`.
- **Mistakes:** modal on page load; stacked modals; confirmation for non-destructive actions; "Are you sure?" with "OK/Cancel" instead of "Delete project / Keep project".

### Drawers
- **Use:** secondary content or editing without losing context (filters, record preview, settings).
- **Behaviour:** slides from the inline-end edge (mirrors in RTL); modal drawers trap focus like dialogs; non-modal drawers push content and don't trap.
- **Responsive:** become bottom sheets on mobile with drag handle *and* close button.

### Tooltips
- **Use:** short supplementary labels for icon buttons or truncated text. Never essential info, never interactive content (use a popover/toggletip instead).
- **Behaviour:** appear on hover *and* keyboard focus after ~300-500 ms, dismissible with Esc without moving focus/pointer, stay while hovered (WCAG 1.4.13).
- **A11y:** `role="tooltip"` referenced via `aria-describedby` (or as the name for icon buttons); touch devices: no hover → provide labels or a toggletip.

### Notifications and toasts
- **Notification centre:** persistent list (read/unread, grouping, actions, settings for channels).
- **Toasts:** transient confirmation of an action ("Project archived · Undo"). 1 line, optional single action, stack at a consistent edge, pause on hover/focus, ≥ 5 s plus reading time, or persistent if containing an action (WCAG 2.2.1).
- **Inline alerts/banners:** for page- or form-level status that must persist.
- **A11y:** toasts in a live region (`role="status"` polite; `role="alert"` only for urgent errors); never move focus to a toast; actions also reachable elsewhere.
- **Mistakes:** errors in toasts that disappear; toasts covering primary buttons on mobile; success toasts for every trivial action.

## Commerce

### Product listings
Consistent image ratio and background, name, key variant info (colours as swatches with names), price (sale with original, unit price where legally required), rating + count, stock/delivery cues, wishlist. Grid density control. Lazy-load below the fold with width/height set. Filters as described in search.

### Shopping cart
Line items (image, name, variant, unit price, quantity stepper, line total, remove/save for later), subtotal, shipping estimate, discount entry (collapsed by default), taxes note, primary "Checkout", express pay options, trust/returns info. Quantity changes update totals with a polite live announcement. Mini-cart drawer for add-to-cart feedback; avoid redirecting to cart on every add.

### Checkout interfaces
See layout patterns. Components: address form (country first, then locale-appropriate fields), delivery options as radio cards with price and date, payment method selector, order summary, review step, place-order button stating amount ("Pay €84.20"). Errors from payment providers translated into human, actionable messages.

### Pricing sections
2-4 plans, recommended plan highlighted *by explanation* (not just a badge), monthly/annual toggle (clearly labelled discount, prices update), feature comparison table with real features grouped, limits stated numerically, FAQ, enterprise contact. Taxes/currency clarity. Avoid decoy plans and hidden fees.

## Account and settings

### Authentication screens
Minimal fields, email first (identifier-first enables SSO routing), password with show/hide toggle, `autocomplete="username" / "current-password" / "new-password"`, passkeys/WebAuthn where possible, magic link/OTP with `autocomplete="one-time-code"`, clear error messages that don't leak account existence when security requires, link to reset. No captchas without accessible alternatives; no cognitive tests (WCAG 3.3.8). Brand presence is fine; avoid giant split-screen stock imagery that pushes the form down on mobile.

### Settings pages
Grouped sections with sub-navigation (sidebar on desktop, list → detail on mobile); each setting has label, description, control; save model explicit and consistent (auto-save with confirmation *or* a sticky save bar - not mixed); destructive settings in a separated "Danger zone" with confirmation; search for large settings sets.

## Feedback states

### Loading indicators
Inline spinner in the triggering control for short actions; determinate progress for known durations; skeletons for content loading; top-of-page progress for route changes. Delay showing spinners ~300 ms to avoid flashes. `aria-busy="true"` on the region; announce completion politely. Respect reduced motion (spinners can continue but reduce intensity).

### Skeleton screens
Mirror the final layout (same sizes → no layout shift), neutral low-contrast blocks, subtle shimmer or none (static under reduced motion), never for > ~10 s - switch to explicit progress/error.

### Empty states
Three kinds: **first use** (explain value + primary action + optional sample data), **no results** (state the query/filters, offer to clear or broaden), **cleared/done** ("All caught up"). Illustration optional and relevant; copy specific.

### Error states
Say what happened, why (if known), what to do; keep user data; offer retry/alternative; include reference code for support; inline for field errors, banner for form/page, full-page for route failures (404/500 with navigation back). Never blame the user; avoid technical jargon unless the audience is technical.

### Success states
Confirm what happened with specifics ("Invoice #1042 sent to Ana"), next logical action, undo when possible. Major completions (purchase, signup) get a dedicated confirmation page with reference details.
