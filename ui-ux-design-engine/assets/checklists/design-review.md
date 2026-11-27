# Visual design review checklist

Use while inspecting screenshots (`references/visual-review.md`). Each "no" becomes a finding
with location, impact, severity and fix.

## Hierarchy and composition
- [ ] One obvious entry point per screen; primary action unmistakable
- [ ] Squint/blur test keeps the intended order
- [ ] Clear alignment axes; few distinct left (start) edges
- [ ] Grouping by proximity works without extra boxes; at most one level of container nesting
- [ ] Section layouts vary with their content (no repeated identical blocks)

## Typography
- [ ] Sizes from the scale; ≤ 4-6 sizes visible; ≤ 2 weights per family typical
- [ ] Measure 45-75 ch for reading text; headings balanced; no orphans in headlines
- [ ] Tabular numbers in tables and prices
- [ ] No fallback-font glyphs, faux bold/italic, or clipped descenders

## Colour and surfaces
- [ ] Accent used sparingly and consistently for interaction/emphasis
- [ ] Status colours only mean status
- [ ] One separation method dominates (space / lines / tone / shadow)
- [ ] Dark theme: surfaces step lighter with elevation; images/logos legible

## Consistency
- [ ] Same component = same look and behaviour everywhere
- [ ] Spacing on the scale; radii consistent (and concentric when nested)
- [ ] One icon set, one stroke weight, consistent sizes

## Content and assets
- [ ] No lorem ipsum, fake data, fabricated testimonials/logos, or unlabelled placeholders
- [ ] Imagery relevant, consistent ratio and treatment
- [ ] Copy specific and consistent in terminology

## Identity
- [ ] Recognisable without the logo (logo test)
- [ ] Would not fit a competitor unchanged (swap test)
- [ ] Generic AI patterns absent or deliberately justified
