# Responsive and adaptive design

## 1. Strategy

- **Mobile-first** (base styles for small screens, `min-width` queries add layout) when traffic
  is mobile-heavy or content is linear (marketing, e-commerce, content).
- **Desktop-first** is legitimate for professional tools used mainly on large screens - but
  still provide a usable narrow layout (WCAG 1.4.10 Reflow: content usable at 320 CSS px wide
  without two-dimensional scrolling, except for content that requires it, such as data tables,
  maps, and toolbars).
- **Adaptive** (different components per context) where interaction differs: sidebar ↔ bottom
  tabs, table ↔ card list, popover ↔ bottom sheet.

Breakpoints come from content: resize the page and add a breakpoint where the layout breaks,
not at device widths. Common landmarks: 600, 900/1024, 1280, 1536 px. Name them in tokens.

## 2. Layout tools

- **Flexbox** for one-dimensional groups (toolbars, button groups, nav). Use `gap`, `flex-wrap`,
  `min-width: 0` on children that contain text to allow shrinking.
- **CSS Grid** for two-dimensional layout: `grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr))`
  gives intrinsic responsive grids without media queries (the `min()` prevents overflow at 320 px).
- **Container queries** for components that live in different widths (cards in a sidebar vs.
  main column):
  ```css
  .card-list { container-type: inline-size; }
  @container (min-width: 36rem) { .card { grid-template-columns: 12rem 1fr; } }
  ```
  Container query units (`cqi`) for component-relative sizing.
- **Logical properties** everywhere (`margin-inline-start`, `padding-block`, `inset-inline-end`,
  `border-start-start-radius`) so RTL works automatically.
- `aspect-ratio` for media boxes; `object-fit: cover` with deliberate `object-position`.

## 3. Fluid type and spacing

```css
:root {
  --step-0: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
  --step-4: clamp(2rem, 1.4rem + 3vw, 3.5rem);
  --space-section: clamp(3rem, 2rem + 5vw, 8rem);
}
```
Keep a `rem` component in every `clamp()` so zoom works. Fluid display type, near-fixed body
type. `generate_tokens.py` emits fluid display steps unless `--no-fluid`.

## 4. Viewport units, safe areas, orientation

- `100vh` is wrong on mobile browsers with dynamic toolbars; use `100dvh` (dynamic), `100svh`
  (small) or `100lvh` (large) as appropriate; better, avoid full-height requirements.
- Notches and home indicators: `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`
  and `padding: env(safe-area-inset-top) env(safe-area-inset-right) ...` (or logical
  equivalents) on fixed bars.
- Never `user-scalable=no` or `maximum-scale=1` (blocks zoom; WCAG 1.4.4).
- Support both orientations (WCAG 1.3.4) unless essential; test landscape phones (short height:
  sticky headers + keyboards can consume the whole screen).
- Virtual keyboard: inputs must not be covered; `interactive-widget=resizes-content` in the
  viewport meta or the VirtualKeyboard API where available.

## 5. Navigation, tables and media

- Navigation: see `layout-patterns.md` §4 for behaviour per range.
- Tables: horizontal scroll container (focusable, labelled) with sticky first column; or column
  priority; or stacked cards (only for simple, non-comparative data).
- Responsive images:
  ```html
  <img src="hero-800.avif" srcset="hero-480.avif 480w, hero-800.avif 800w, hero-1600.avif 1600w"
       sizes="(min-width: 1024px) 50vw, 100vw" width="1600" height="900" alt="..." loading="lazy" decoding="async">
  ```
  `<picture>` for art direction (different crops per breakpoint) and format fallbacks
  (AVIF → WebP → JPEG). Hero/LCP images: no `loading="lazy"`, add `fetchpriority="high"`.

## 6. Touch-friendly interaction

- Targets: WCAG 2.5.8 (AA) requires ≥ 24×24 CSS px or sufficient spacing; aim for 44×44
  (Apple HIG 44 pt, Material 48 dp) for primary touch targets.
- Spacing between adjacent targets ≥ 8 px.
- No hover-dependent functionality; `@media (hover: hover) and (pointer: fine)` for hover
  enhancements.
- Thumb reach: primary actions in the lower half on phones.
- Gestures always have button alternatives.

## 7. Content reflow and long content

Design for: long names and translations (+30-40 % text expansion for German/Finnish, more for
short strings), large numbers, missing images, 1 item vs. 1 000 items, user font scaling 200 %.
Use `overflow-wrap: anywhere` for user content like URLs/emails, `text-overflow: ellipsis` only
with access to full text, `min-width: 0` on flex/grid children.

## 8. Small and very large displays

- 320 px: still usable - single column, no horizontal scroll, controls not clipped.
- 1920 px+ / ultrawide: cap line length, use additional columns or side panels, don't stretch
  forms or text across the screen, scale up display type modestly; consider `max-inline-size`
  on the app shell content.

## 9. Testing (mandatory)

Gate viewports: **320, 375, 390, 768, 1024, 1280, 1440, 1920** px.

```bash
node scripts/check_responsive.js http://localhost:3000 --annotate --out responsive.json
node scripts/capture_screenshots.js http://localhost:3000 --routes /,/pricing,/app --color-schemes light,dark
```

`check_responsive.js` detects document-level horizontal overflow (and the elements causing it),
overflow masked by `overflow-x: hidden`, clipped and truncated text, overlapping content, text
smaller than 12 px, overlong lines, targets under 24×24 px (SC 2.5.8, with spacing exception)
plus a 44 px touch advisory, focusable controls positioned off-screen, upscaled (blurry) images,
and a missing viewport meta tag. It cannot judge whether
the layout is *good* at each width - inspect the screenshots too. Also check: landscape phone
(e.g. 844×390), 200 % zoom (1280 px window ≈ 640 px CSS), and real devices when available.
