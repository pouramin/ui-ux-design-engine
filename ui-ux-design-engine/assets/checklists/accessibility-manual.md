# Manual accessibility checks (WCAG 2.2 AA)

Automated tools cannot confirm these. Record pass / fail / N/A with notes per page or flow.

## Keyboard (2.1.1, 2.1.2, 2.4.3, 2.4.7, 2.4.11)
- [ ] Every interactive element reachable and operable with Tab / Shift+Tab / Enter / Space / arrows / Esc
- [ ] Order follows reading order; no traps; skip link works
- [ ] Focus always visible and never hidden behind sticky headers, banners, chat widgets
- [ ] Dialogs: focus moves in, is contained, Esc closes, focus returns to trigger
- [ ] Composite widgets (tabs, menus, grids, date pickers) follow APG keyboard models

## Screen reader (1.1.1, 1.3.1, 2.4.6, 4.1.2, 4.1.3)
Tested with: [ ] NVDA+Firefox/Chrome [ ] VoiceOver+Safari [ ] TalkBack+Chrome [ ] JAWS
- [ ] Page title, landmarks and heading outline make sense
- [ ] Controls announce correct name, role, state; names contain visible labels (2.5.3)
- [ ] Images have meaningful (or empty, if decorative) alternatives
- [ ] Form errors, status messages, toasts and loading states are announced
- [ ] Reading order matches visual order (including RTL pages)

## Visual (1.4.1, 1.4.3, 1.4.4, 1.4.10, 1.4.11, 1.4.12, 1.4.13)
- [ ] Information not conveyed by colour alone
- [ ] Text over images/gradients readable in worst case
- [ ] 200 % zoom: no loss of content or function
- [ ] 320 CSS px reflow without 2-D scrolling (except tables/maps)
- [ ] Text-spacing override (line 1.5, paragraph 2, letter 0.12em, word 0.16em) causes no clipping
- [ ] Hover/focus content dismissible (Esc), hoverable, persistent
- [ ] Forced colours / high-contrast mode keeps controls and focus visible

## Input (2.5.1, 2.5.2, 2.5.7, 2.5.8)
- [ ] Gestures and drag have single-pointer alternatives
- [ ] Targets ≥ 24×24 CSS px or adequately spaced
- [ ] Actions fire on up-event / can be cancelled

## Content and forms (3.1.x, 3.2.x, 3.3.x)
- [ ] `lang` correct; language changes marked
- [ ] No unexpected context change on focus or input
- [ ] Help in a consistent location (3.2.6)
- [ ] Errors identified in text with suggestions; legal/financial submissions reversible or confirmed
- [ ] No re-entry of already provided information (3.3.7)
- [ ] Authentication without cognitive tests; paste and password managers allowed (3.3.8)

## Time and motion (2.2.1, 2.2.2, 2.3.1)
- [ ] Time limits adjustable; moving content pausable
- [ ] Nothing flashes more than 3 times per second
- [ ] `prefers-reduced-motion` honoured
