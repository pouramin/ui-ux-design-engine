# Visual design principles

These are the mechanics underneath every style. A style choice changes the *values*; these
principles decide whether the values work.

## 1. Visual hierarchy

The eye ranks elements by, roughly in order of strength: **size, contrast (value), colour
saturation, position (top-left in LTR / top-right in RTL), isolation (space around), weight,
and motion.** Build hierarchy with as few of these as possible - usually size + value + space.

Procedure:
1. Take the content priority list from the IA step.
2. Assign the strongest treatment to item 1 only. Item 2 gets a clearly weaker one. Everything
   else recedes (smaller, lower contrast, grouped).
3. Squint test / blur test: blur the screenshot (or view at 25%); the primary element and the
   primary action must still be identifiable. If several blobs compete, reduce, don't add.

Common failure: emphasising by adding (borders, badges, colours, icons) instead of
de-emphasising the rest.

## 2. Gestalt grouping

- **Proximity** is the strongest grouping tool. Space inside a group < space between groups;
  aim for a clear ratio (e.g. 8 px inside, 24 px between). Many "add a card" impulses are fixed
  by proximity alone.
- **Similarity** - same function, same look; different function, visibly different.
- **Common region** - a container groups strongly; use it when proximity is not enough, and do
  not nest regions more than once.
- **Continuity and alignment** - elements on a shared edge read as related.
- **Figure/ground** - the interactive or important layer must separate clearly from the
  background (contrast, elevation, or colour).

## 3. Alignment and grids

- Every element aligns to something: a column, a baseline, another element's edge. Count the
  distinct left edges on a screen; fewer is calmer.
- Optical alignment beats mathematical: round shapes and icons overshoot slightly; text with
  large leading needs vertical optical centring in buttons.
- Use a column grid for page structure (see `layout-patterns.md`) and a spacing scale for
  everything inside it (see `design-systems.md`).

## 4. Spacing, rhythm and negative space

- Use a scale (4/8-based, or a modular scale) - never arbitrary values. Consistency is felt even
  when not noticed.
- **Vertical rhythm:** consistent spacing between repeated elements; section spacing clearly
  larger than component spacing (e.g. 64-128 px vs. 16-32 px on desktop).
- **Negative space is active**: it groups, isolates the important, and signals quality. It is not
  a fixed amount to apply everywhere. Dense tools need *less* space but *more consistent* space.
- "Artificially large whitespace" (huge paddings around little content) is a smell: space must
  correspond to hierarchy, not fill the viewport.

## 5. Contrast (beyond colour)

Contrast creates interest and meaning: large/small, heavy/light, dense/airy, dark/light,
serif/sans, still/moving, filled/outlined. A design with no contrasts is bland; a design with
contrast in every dimension is chaotic. Pick 1-2 dominant contrasts as part of the art direction
(e.g. editorial: big serif headline vs. small dense metadata).

## 6. Proportion and scale

- Use a ratio for type (1.125-1.333 for UI, up to 1.5-1.618 for expressive marketing) and
  derived sizes for space. Ratios make sizes feel related.
- Image aspect ratios from a small set (1:1, 4:3, 3:2, 16:9, 4:5 for portrait/social) used
  consistently per context.
- Scale contrast: a page needs a clear largest thing. If the H1 and the card titles look
  similar, the page has no entry point.

## 7. Balance and composition

- **Symmetrical** balance: stable, formal, institutional; risks being static.
- **Asymmetrical** balance: dynamic, modern, editorial; requires a strong grid.
- **Focal point**: one per view; lead the eye from focal point to action (reading direction,
  pointing imagery, alignment lines).
- **Tension and release**: alternate dense and open sections down a long page; vary section
  layouts deliberately instead of repeating identical blocks.
- Respect reading patterns: F-pattern for text-heavy pages, Z-pattern for sparse marketing,
  mirrored for RTL.

## 8. Colour in composition

Detailed theory is in `color-theory.md`. Compositionally:
- Neutrals carry the layout (≈ 70-90 % of the surface), one accent marks interaction and focus,
  status colours mean status only.
- Colour amount is hierarchy: a small saturated area attracts more than a large one.
- Do not use colour as the only carrier of meaning (WCAG 1.4.1).

## 9. Depth, surfaces, borders and shadows

Choose **one primary separation method** per product and use the others sparingly:

| Method | Character | Good for |
|---|---|---|
| Space only | Calm, editorial, premium | Content sites, marketing |
| Hairline borders / dividers | Precise, technical, dense | Tables, tools, Swiss styles |
| Tonal surfaces (slightly different backgrounds) | Soft, modern, works in dark mode | Apps, Material, dashboards |
| Shadows / elevation | Physical, layered | Overlays (menus, dialogs, popovers), draggable items |
| Thick borders + hard shadows | Loud, playful | Neo-brutalism |

Rules: elevation must mean something (higher = on top / temporary / interactive). Shadows
grow softer and larger with elevation; in dark mode use lighter surfaces rather than darker
shadows. One shadow recipe per elevation level - do not hand-write shadows per component.
Radii form a system: nested radius = outer radius − padding (so inner corners look concentric).

## 10. Consistency vs. variety

Consistency in *behaviour and system values*; variety in *composition and content*. Repeating
the same card grid section after section is not consistency, it is monotony. Repeating the same
button style everywhere is consistency.

## Quick self-check

- Can I name the single most important element on this screen? Is it the most prominent?
- How many font sizes, colours, radii, shadow styles are visible? (Fewer than you think you need.)
- Do groups read as groups without boxes?
- Does every border, shadow, colour and icon carry information?
- Would this look intentional in greyscale?
