# Motion design and microinteractions

Motion must do a job: **give feedback, show relationships (where did this come from / go to),
direct attention, communicate state, or express brand** - in that priority order. If it does
none, remove it.

## 1. Motion tokens

| Token | Value | Use |
|---|---|---|
| `duration.instant` | 0-50 ms | Colour/opacity on press |
| `duration.fast` | 100-150 ms | Hover, focus, small toggles |
| `duration.base` | 200-250 ms | Menus, tooltips, small expansions |
| `duration.slow` | 300-400 ms | Dialogs, drawers, page-level transitions |
| `duration.deliberate` | 500-700 ms | Rare: onboarding, brand moments (luxury, expressive) |
| `ease.standard` | `cubic-bezier(0.2, 0, 0, 1)` | Most on-screen movement |
| `ease.enter` (decelerate) | `cubic-bezier(0, 0, 0, 1)` | Elements entering |
| `ease.exit` (accelerate) | `cubic-bezier(0.3, 0, 1, 1)` | Elements leaving (exit ~ 20-30 % faster than enter) |
| `ease.emphasized` | `cubic-bezier(0.2, 0, 0, 1)` with longer duration, or spring | Hero transitions |
| `ease.linear` | `linear` | Progress, spinners, colour fades |

`generate_tokens.py --motion minimal|standard|expressive` produces these. Distance and size
increase duration (a full-screen sheet is slower than a tooltip). Mobile slightly shorter than
desktop for small elements.

## 2. Motion hierarchy

Only one thing should move prominently at a time. Primary element moves most; supporting
elements follow with small staggers (20-40 ms, max ~5 items, total < 300 ms). Background and
chrome stay still.

## 3. Patterns

- **Hover/focus feedback**: colour, background, underline offset, slight elevation; 100-150 ms;
  no layout shift; focus appears instantly (no transition on focus outline delay).
- **Press**: immediate darken/scale(0.98) - subtle.
- **Component transitions**: menus/popovers fade + 4-8 px translate from their anchor; dialogs
  fade + scale from 0.96; drawers slide from their edge (inline-end, mirrored in RTL); accordions
  animate height via `grid-template-rows: 0fr → 1fr` or `interpolate-size: allow-keywords`
  (progressive) - or not at all.
- **Page transitions**: View Transitions API (`document.startViewTransition()` for SPAs; same-
  document support is broad in current browsers, cross-document `@view-transition { navigation: auto; }`
  in Chromium and Safari) for shared-element continuity; always progressive enhancement.
- **Loading**: skeleton shimmer (slow, low contrast, ≥ 1.5 s cycle), spinners only in-place,
  progress bars that move steadily; optimistic UI for safe actions.
- **Gesture feedback**: elements follow the finger 1:1, then settle with a spring; rubber-band at
  limits; haptics on native (sparingly).
- **Scroll-based**: reveal-on-scroll subtle and once (or not at all for content users need);
  scroll-driven animations (`animation-timeline: view()` / `scroll()`) for progress indicators or
  parallax-lite with reduced-motion fallback; **never** scroll-jacking.
- **Microinteractions** (trigger → rules → feedback → loops/modes): toggles, like/save, copy-to-
  clipboard ("Copied" state 1.5-2 s), inline validation tick, counters. Each communicates a
  state change.
- **Number changes**: animate counters only if the change itself is information.

## 4. Performance

Animate only `transform` and `opacity` (and `filter` cautiously) - they run on the compositor.
Avoid animating `width/height/top/left/margin/box-shadow` on large elements (layout/paint each
frame). `will-change` only temporarily on elements about to animate. Avoid `transition: all`.
Pause off-screen animations (IntersectionObserver). Target 60 fps on mid-range Android; check
the Performance panel for long tasks. Large Lottie/video backgrounds have real costs.

## 5. Reduced motion (required)

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important; animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important; scroll-behavior: auto !important;
  }
}
```
This blanket rule is a safety net; better is designing a reduced alternative per animation
(cross-fade instead of slide, static instead of parallax). Do not remove *feedback* - keep
colour/opacity changes. Autoplaying carousels/videos: off under reduced motion and always
pausable (WCAG 2.2.2). JS animations check `matchMedia('(prefers-reduced-motion: reduce)')`.
Vestibular triggers: parallax, zoom, spinning, large-area movement.

## 6. Personality by direction

| Direction | Motion |
|---|---|
| Minimal / corporate / data-dense | Fast (100-200 ms), standard easing, almost no choreography |
| Luxury | Slower (300-600 ms), gentle ease, fades over movement |
| Playful / neo-brutal | Snappy springs, slight overshoot, hard cuts |
| Material | Container transforms, shared axis, fade-through |
| Native iOS | Springs, interruptible gestures, platform transitions |
| Experimental | Expressive, but with a reduced alternative and no blocking of content |

## 7. Testing

- `capture_screenshots.js` freezes animations by default for stable screenshots; use
  `--animate` and `--reduced-motion` to inspect both modes.
- `audit_design.py` flags animations without a reduced-motion query, `transition: all`, and
  animated layout properties.
- Manually: record a screen capture or step through with DevTools Animations panel; check that
  nothing animates for > 400 ms on routine actions.
