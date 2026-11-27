# Performance-aware design

Speed is a design quality. A visual improvement that makes the page slower is usually a net
loss - especially on mid-range Android phones and slow networks, where many users are.

## 1. Core Web Vitals (field metrics, 75th percentile)

| Metric | Good | Measures | Design levers |
|---|---|---|---|
| **LCP** Largest Contentful Paint | ≤ 2.5 s | Loading of main content | Small, prioritised hero image or text hero; few render-blocking fonts/CSS; server rendering |
| **INP** Interaction to Next Paint (replaced FID in March 2024) | ≤ 200 ms | Responsiveness | Lightweight interactions, avoid heavy JS on input, optimistic UI, yield long tasks |
| **CLS** Cumulative Layout Shift | ≤ 0.1 | Visual stability | Reserved space for images/ads/embeds, font metric overrides, no content injected above |

Measure with Lighthouse / PageSpeed Insights (lab), Chrome UX Report or RUM (field), the
`web-vitals` library, and DevTools Performance panel (CPU 4× slowdown, slow 4G).

## 2. Images

- Correct size via `srcset`/`sizes`; modern formats (AVIF, WebP) with fallback; compress.
- Always `width`/`height` (or `aspect-ratio`) to reserve space.
- `loading="lazy"` + `decoding="async"` below the fold; **not** on the LCP image, which gets
  `fetchpriority="high"` (and a `<link rel="preload">` if discovered late, e.g. CSS background).
- Prefer CSS/SVG for decoration; avoid huge PNG textures and background videos (if a video is
  essential: muted, `preload="none"`/poster, paused under reduced motion and Save-Data).
- `check_responsive.js` flags upscaled images; `audit_design.py` flags images without
  dimensions and large inline data URIs.

## 3. Fonts

- 1-2 families; variable fonts when using ≥ 3 weights; subset by `unicode-range` (Latin,
  Persian/Arabic subsets separately).
- WOFF2 only, self-hosted, `font-display: swap` (or `optional` for non-critical display faces).
- Preload only the critical 1-2 files (`<link rel="preload" as="font" type="font/woff2" crossorigin>`).
- Metric-compatible fallbacks (`size-adjust`, `ascent-override`…) to avoid CLS on swap.
- System font stacks cost zero bytes - valid for tools.

## 4. CSS and layout stability

- Ship critical CSS early; avoid large unused framework CSS (purge/tree-shake).
- Reserve space for async content (skeletons with final dimensions, `min-block-size` for ads/
  embeds, `aspect-ratio` for media).
- Don't insert banners above content after load (cookie banners as overlays at the bottom).
- `content-visibility: auto` with `contain-intrinsic-size` for long off-screen sections.
- Avoid `@import` chains; limit expensive selectors less than limiting DOM size (< ~1 500 nodes
  for typical pages; virtualise long lists).

## 5. Rendering and animation performance

- Animate `transform`/`opacity`; avoid animating layout properties and large `box-shadow`/
  `filter` areas; avoid many simultaneous `backdrop-filter` layers (glass) on low-end devices.
- Avoid `transition: all`; don't keep `will-change` permanently.
- Pause off-screen and background-tab animations; respect `prefers-reduced-motion`.
- Long tasks > 50 ms block input: split work, `scheduler.yield()` (where available) or
  `setTimeout` chunks, Web Workers for heavy computation.

## 6. JavaScript and dependencies

- Every dependency must earn its bytes: a date library, icon pack, animation library or UI kit
  can cost tens to hundreds of KB. Prefer platform features: `<dialog>`, Popover API,
  `<details>`, CSS scroll-snap, View Transitions, `Intl`, container queries.
- Import icons individually (tree-shaking), not whole sets or icon fonts.
- Code-split routes; lazy-load heavy widgets (charts, editors, maps) on interaction or visibility.
- Third-party scripts (chat, analytics, A/B tools) are often the largest cost - load async,
  defer, or facade (click-to-load for video embeds and chat).

## 7. Budgets (starting points for content/marketing pages on mobile)

| Resource | Budget |
|---|---|
| Total transfer (initial) | ≤ 1 MB, ideally ≤ 500 KB |
| JavaScript (compressed) | ≤ 150-200 KB initial |
| CSS (compressed) | ≤ 50-70 KB |
| Fonts | ≤ 2-4 files, ≤ 150 KB total |
| Hero image | ≤ 100-200 KB at mobile size |
| Requests before first render | Minimal; no render-blocking third parties |

Apps behind login can spend more on JS but must keep INP good and show the shell fast.

## 8. Perceived performance

Skeletons that match layout, optimistic updates, instant feedback on press, progressive
loading of images (low-quality placeholder or dominant colour), prefetching likely next routes
on hover/viewport (`<link rel="prefetch">`, Speculation Rules API in Chromium), keeping the
previous view visible during navigation.

## 9. Balancing quality and speed

When a visual idea is expensive, find the cheap equivalent: CSS gradient + SVG noise instead of
a textured JPEG; a looping 2 s WebM or CSS animation instead of a Lottie bundle; one variable
font instead of four static weights; a static chart image with a data table instead of a
charting library on a marketing page. Report performance trade-offs to the user rather than
silently making them.
