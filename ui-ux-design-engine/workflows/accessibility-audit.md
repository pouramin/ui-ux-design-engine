# Workflow: accessibility audit and remediation

Target: WCAG 2.2 Level AA unless the user specifies otherwise. Reference:
`references/accessibility.md`.

## 1. Scope and sample

- [ ] Representative pages/screens: home, key templates, every form, auth, checkout/critical
      flow, a content page, error pages, any custom widgets (menus, dialogs, date pickers, data
      grids, carousels, charts).
- [ ] States: logged out/in, error states, dark mode, RTL locales, mobile and desktop.

## 2. Automated pass

```bash
node scripts/check_accessibility.js <url> --viewports 375,1280 --color-schemes light,dark --best-practice --out a11y.json
node scripts/check_interactions.js <url> --out interactions.json           # keyboard focus walk, focus visibility, pointer-only controls, links
node scripts/check_responsive.js <url> --viewports 320,1280 --out reflow.json # reflow (1.4.10) and target size (2.5.8)
python3 scripts/audit_design.py <src> --json --out audit.json               # zoom disabled, missing alt/labels/lang, outline removal, motion…
python3 scripts/check_contrast.py batch --pairs pairs.json                   # design-token or brand colour pairs
```
Use `--include`/`--exclude` to scope axe to your code (e.g. exclude third-party widgets, but
report them separately). Review axe "incomplete" items manually.

## 3. Manual pass (required)

- [ ] **Keyboard**: complete every flow with keyboard only; visible focus everywhere; logical
      order; no traps; Escape closes overlays; focus returns; skip link works; focus not hidden
      behind sticky elements (2.4.11).
- [ ] **Screen reader** smoke test (at least one of NVDA/Firefox, VoiceOver/Safari, TalkBack):
      landmarks, headings, names/roles/states of controls, form errors announced, live updates,
      dialog announcement, image alt quality.
- [ ] **Zoom and reflow**: 200 % text zoom; 400 % / 320 px width; text-spacing override.
- [ ] **Colour**: information not by colour alone; contrast of text on images; focus indicator
      contrast; CVD simulation (DevTools Rendering).
- [ ] **Motion**: reduced-motion respected; nothing flashes; carousels/videos pausable.
- [ ] **Forms**: labels, instructions, error identification and suggestions, redundant entry
      (3.3.7), accessible authentication (3.3.8), timeouts.
- [ ] **Content**: link text, headings, page titles, language attributes, plain language.
- [ ] **Targets**: 24×24 minimum or spacing (2.5.8); drag alternatives (2.5.7).
- [ ] **Consistent help** location (3.2.6).

## 4. Findings

For each: success criterion (number + name), location, observed behaviour, expected behaviour,
user impact (who is affected and how), severity (critical: blocks a task for some users;
major: serious difficulty; minor: inconvenience), fix with code where possible, and whether it
was found by tool or manual test.

## 5. Remediate (if asked)

Fix in priority order: blockers in critical flows → systemic issues in shared components/tokens
(one fix, many pages) → page-specific issues. Prefer native elements over ARIA patches. After
fixes, re-run automated tools and the relevant manual checks; capture screenshots of focus
states and error states as evidence.

## 6. Report honestly

State the standard and level, the sample, tools and versions, manual methods (and which
assistive technologies were *not* used), results, and open issues. Use: "No automated
violations were detected and the manual checks listed passed for the sampled pages" - never
"fully accessible" or "WCAG compliant". Conformance claims require full manual evaluation of
complete pages and processes; recommend expert review and testing with disabled users for
high-stakes products.
