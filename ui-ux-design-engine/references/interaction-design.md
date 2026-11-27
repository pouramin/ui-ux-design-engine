# Interaction design, heuristics and cognitive load

## 1. Usability heuristics (Nielsen's 10, applied)

| Heuristic | What to check in the UI |
|---|---|
| Visibility of system status | Every action gets feedback within ~100 ms (pressed state), progress for > 1 s, completion confirmation, saved/unsaved indicator |
| Match with the real world | Users' vocabulary, natural order (address formats, dates, currency per locale), familiar metaphors |
| User control and freedom | Undo over "Are you sure?", cancel in every flow, back never loses entered data, easy exit from modals |
| Consistency and standards | Same action = same label, icon, position; follow platform conventions (links look like links) |
| Error prevention | Constrained inputs, sensible defaults, confirmation only for destructive + irreversible actions, disable impossible options with a reason |
| Recognition over recall | Visible options, recent items, examples in empty fields, labels never replaced by placeholders |
| Flexibility and efficiency | Shortcuts, bulk actions, command palette, saved views for experts; never at the cost of novices |
| Aesthetic and minimalist design | Remove what does not serve the task; not "remove everything" |
| Recover from errors | Plain-language message, what happened, how to fix, keep input, focus the problem |
| Help and documentation | Contextual help at the point of need, searchable docs, consistent help location |

Use these as audit categories; cite the heuristic in findings.

## 2. Laws that predict behaviour

- **Fitts's law** - time to hit a target grows with distance and shrinks with size. Put frequent
  actions close to the pointer/thumb; make primary targets large; screen edges are fast on desktop.
- **Hick-Hyman law** - decision time grows with the number of equally weighted choices. Group,
  highlight a default, progressively disclose.
- **Miller / working memory** - do not rely on users remembering anything across screens;
  show it. (The "7±2" number is not a rule for nav length.)
- **Jakob's law** - users expect your product to work like the others they use. Innovate in
  value and identity, not in where the cart or the close button is.
- **Doherty threshold** - keep response under ~400 ms or show progress; use optimistic UI for
  safe actions.
- **Peak-end** - make the end of a flow (success state, receipt) and the worst moment (errors)
  excellent.
- **Goal-gradient** - progress indicators that show closeness to completion increase completion.

## 3. Cognitive load management

- **Intrinsic load** (the task's real complexity) - cannot be removed; split into steps, give
  examples and defaults.
- **Extraneous load** (caused by the UI) - remove: inconsistent layouts, decoration competing
  with content, unclear labels, jargon, needless choices, motion that draws the eye.
- **Germane load** (learning the model) - support with consistent patterns, previews, and
  explicit system models ("Members can see projects they're added to").

Practical techniques: chunk long forms into labelled groups; align labels and values for
scanning; use tabular numbers in tables; keep one column for forms; show formats ("DD/MM/YYYY")
next to fields; summarise before commit (review step).

## 4. Progressive disclosure

Show what most users need for the current step; reveal the rest on demand.
- **Staged**: wizards for long, linear tasks (with a review step and saved drafts).
- **Contextual**: "Advanced options" disclosure, inline expansion, drawers for detail.
- **Adaptive**: features appear once prerequisites exist (no "Reports" empty shell on day one -
  or an empty state explaining how reports appear).
Do not hide things users need frequently; do not bury destructive consequences.

## 5. Onboarding

Best onboarding is a product that needs little. In order of preference:
1. **Good defaults and sample/empty states** that teach (an empty project list with "Create
   your first project" + what a project is).
2. **Contextual tips** triggered by the first encounter with a feature, dismissible, never
   blocking.
3. **Checklists** for setup tasks with real value (connect data, invite team) - show progress,
   allow skipping.
4. **Tours** only for genuinely novel interfaces; ≤ 4 steps; can be replayed from help.
Measure "time to first value", not tour completion. Never gate the product behind a carousel.

## 6. Feedback and state model

Every interactive element needs a defined state set: default, hover (pointer only), focus-visible,
active/pressed, selected/checked, disabled (with a reason when possible), loading, error,
read-only. Every data view needs: loading (skeleton matching the layout), empty (first use vs.
no results vs. cleared), partial, error (retry), success, offline/stale, no permission.

Timing guide:

| Latency | Feedback |
|---|---|
| < 100 ms | Immediate state change only |
| 100 ms - 1 s | Pressed/busy state on the control; avoid spinners that flash |
| 1 - 10 s | Skeleton or progress indicator; keep the rest of UI usable |
| > 10 s | Determinate progress, background the task, notify on completion |

## 7. Friction: remove the bad kind, keep the good kind

Remove: unnecessary fields, forced account creation before value, captchas without
alternatives, re-typing, unclear errors, surprise costs, modals interrupting tasks.
Keep or add deliberate friction for: irreversible deletion (type-to-confirm for high impact),
payments (review step), permission changes, sending to many recipients.

## 8. Conversion optimisation (without dark patterns)

- Clarity of value proposition above the fold for marketing pages: what it is, who it is for,
  why it is better, what to do next - in concrete terms.
- Reduce perceived risk: transparent pricing, real social proof (named, verifiable - never
  invented), guarantees, security cues near payment.
- One primary CTA per section; secondary actions visibly secondary.
- Speed is conversion: see `performance.md`.
- **Never** use dark patterns: confirmshaming, pre-checked upsells, hidden costs, fake
  scarcity/timers, roach-motel cancellation, disguised ads, nagging. They are also legally risky
  (e.g. EU DSA Art. 25, FTC enforcement on negative-option and "click to cancel" practices).

## 9. Gestures, pointer, keyboard

- Every gesture has a visible alternative (swipe-to-delete also has a menu item). Dragging
  needs a single-pointer alternative (WCAG 2.2 SC 2.5.7).
- Hover is an enhancement: never the only way to reveal actions or information on touch.
- Keyboard: Tab moves between controls, arrows within composite widgets (tabs, menus, grids,
  radio groups), Enter/Space activate, Escape closes. Follow the WAI-ARIA Authoring Practices
  patterns (see `component-patterns.md`).
- Shortcuts: discoverable (tooltip/command palette), not hijacking browser/AT shortcuts,
  single-character shortcuts can be turned off or remapped (WCAG 2.1.4).
