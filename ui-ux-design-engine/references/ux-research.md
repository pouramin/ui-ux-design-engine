# UX research and product understanding

Design decisions are only as good as the understanding behind them. An agent usually cannot
run interviews, so it must extract, infer and *state* assumptions, then design so the
assumptions are visible and testable.

## 1. The product brief (always produce this, even if short)

Write it into the conversation or a `DESIGN_BRIEF.md` before visual work:

```
Product:        what it is in one sentence (no adjectives)
Users:          primary segment(s), context of use, expertise, devices
Jobs:           top 3 jobs-to-be-done ("When <situation>, I want to <motivation>, so I can <outcome>")
Primary task:   the one action each key screen must make easy
Success:        observable signals (task completion, time, conversion, error rate, retention)
Constraints:    brand assets, stack, existing design system, legal/regulatory, locales, a11y level
Content:        real content available? volume, lengths, languages, imagery
Risks:          what would make this fail (trust, complexity, performance, data density)
Assumptions:    explicit list - flag them to the user if they drive major decisions
```

Sources, in order of reliability: user-provided docs and data > the existing codebase (routes,
models, copy, analytics events, support/FAQ text) > the live product > competitor products >
general domain knowledge. Read the code's data model: it tells you what entities and states
the UI must show.

## 2. Audience and context

Capture for each primary segment:

| Dimension | Why it matters for design |
|---|---|
| Expertise (novice / occasional / expert) | Progressive disclosure vs. density and shortcuts |
| Frequency (once / weekly / all day) | Learnability vs. efficiency; onboarding depth |
| Environment (desk, field, store, car, bright sun, gloves) | Contrast, target size, offline states, one-handed reach |
| Device mix | Mobile-first or desktop-first; touch vs. pointer vs. keyboard |
| Emotional state (anxious, rushed, curious) | Tone, reassurance, error forgiveness |
| Accessibility needs | Low vision, motor, cognitive, screen reader, older users |
| Language and culture | Script, direction, numerals, dates, names, colour meanings |
| Trust threshold | Money, health and identity products need visible credibility cues |

### Personas without fiction

Use *proto-personas* built from evidence and labelled as such. Keep them behavioural (goals,
frustrations, context, skills), not demographic decoration. Do not invent names, photos or
quotes and present them as research. Two or three personas are enough; one primary per screen.

## 3. Competitor and reference analysis

Purpose: learn conventions users already know and find room to differ - not to copy.

1. List 3-6 direct competitors and 2-3 *analogous* products from other domains solving a
   similar interaction problem (e.g. a logistics dashboard can learn from flight-status boards).
2. For each, note: information architecture, primary flow steps, density, navigation model,
   visual direction, what feels trustworthy, what feels generic, obvious friction.
3. Summarise as: **conventions to keep** (users expect them), **opportunities** (common
   weaknesses), **differentiators** (where our design should be recognisably different).

If you cannot browse, say so and rely on general category knowledge, marked as such.

## 4. Task analysis

For each primary task: trigger -> steps -> decisions -> information needed at each step ->
possible errors -> completion signal. This produces the content inventory for each screen and
exposes unnecessary steps. Count clicks/fields only as a proxy; *decisions* are the real cost.

## 5. Usability heuristics (Nielsen's 10) as a design checklist

1. Visibility of system status - every action gets feedback within ~100 ms; long tasks show progress.
2. Match with the real world - user vocabulary, natural order, familiar formats (dates, currency).
3. User control and freedom - undo, cancel, back, escape; avoid irreversible single clicks.
4. Consistency and standards - same thing, same name, same place, same look; follow platform conventions.
5. Error prevention - constraints, sensible defaults, confirmation only for destructive actions.
6. Recognition rather than recall - show options, recent items, inline help; don't make users remember codes.
7. Flexibility and efficiency - shortcuts, bulk actions, saved views for experts without burdening novices.
8. Aesthetic and minimalist design - every element competes for attention; remove what doesn't serve the task.
9. Help users recognise, diagnose and recover from errors - plain language, cause, and a fix.
10. Help and documentation - contextual, searchable, task-oriented.

## 6. Cognitive load management

- **Chunk** information into groups of related items (proximity, headings, steps).
- **Limit simultaneous choices**: one primary action per view; secondary actions visually quieter.
- **Progressive disclosure**: show what 80% of users need; reveal advanced options on demand.
- **Defaults and smart prefill** reduce decisions; never pre-select consent or upsells.
- **Consistency** reduces learning; novelty should appear in identity, not in basic controls.
- **Hick's law**: more options -> slower decisions; group, filter, or recommend.
- **Fitts's law**: important targets large and close to where the pointer/thumb already is.
- **Miller's 7±2** is about working memory, not a menu limit; the fix is recognition, not truncation.

## 7. Conversion and friction

Friction checklist for any funnel (sign-up, checkout, booking, lead form):

- Is the value proposition concrete and visible before asking for anything?
- Are required fields truly required? Can account creation wait until after value?
- Are costs, delivery dates and commitments shown before the final step?
- Are trust signals specific (real policies, real security facts, real reviews only)?
- Is the primary CTA the most prominent element and worded as the outcome ("Pay €48.00")?
- Do errors keep user input and point to the exact field?
- Is there a guest path, autofill support (`autocomplete` attributes) and a mobile keyboard per field type?

Never use dark patterns: fake urgency, confirmshaming, hidden costs, pre-ticked add-ons,
roach-motel cancellation, disguised ads. They are unethical and often illegal (e.g. EU DSA/UCPD).

## 8. Onboarding

- Prefer *learning by doing* over tours: empty states that teach, sample data, inline hints.
- Ask only what personalises the first experience; defer the rest.
- Show progress for multi-step setup and let users skip and return.
- Measure time-to-first-value; design to shorten it.

## 9. Validating with limited means

When no users are available: heuristic review (above), cognitive walkthrough of each primary
task ("Will the user know what to do? See how? Understand the feedback?"), accessibility and
responsive checks with this skill's tools, and a "five-second test" on your own screenshots:
what is this, who is it for, what do I do first? Write down what you'd test with real users.
