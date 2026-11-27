# Visual assets and imagery

Assets carry meaning and identity. Irrelevant or inconsistent assets are the fastest way to
make an interface look generic.

## 1. Icons

- One library per product (e.g. Lucide, Phosphor, Heroicons, Tabler, Material Symbols, Remix,
  IBM Carbon icons, SF Symbols on Apple platforms, Fluent icons on Windows). Check licences
  (most are MIT/ISC/Apache-2.0; SF Symbols only on Apple platforms).
- Consistent grid (24 px), stroke width (1.5 or 2 px), corner style, fill style; sizes 16/20/24.
- Icons support labels; they rarely replace them. Icon-only only for universally understood
  actions (close, search, menu, play) and always with an accessible name + tooltip.
- Use `currentColor`; decorative icons `aria-hidden="true"`.
- **No emoji as UI icons** in professional products: rendering varies by platform, they don't
  match type, and screen readers read their names. Emoji in user content is fine.
- Directional icons mirror in RTL (back/forward, next/previous, reply, undo/redo in some
  products, list indent, send). Don't mirror: media play/pause, clocks, checkmarks, logos,
  physical objects, numbers. See `persian-rtl.md`.
- Inline SVG sprite or component library; avoid icon fonts (accessibility and rendering issues).

## 2. Illustration

Use when it explains (onboarding, empty states, concepts) or is the brand's signature. Define a
system: line weight, palette (from tokens), perspective, level of detail, character
representation (diverse, not tokenistic). Avoid generic "corporate Memphis" figures unless the
brand owns that style deliberately. Provide dark-theme variants or use `currentColor`/CSS vars
in SVG.

## 3. Photography and product imagery

- **Real over stock**: real product, team, customers, places. If stock is necessary, choose
  specific, natural, unstaged images; art-direct a consistent treatment (crop, colour grade,
  duotone, black-and-white) so they feel like one set.
- Product imagery: consistent background, lighting, angle, ratio (1:1 or 4:5 typical for
  commerce), multiple angles, scale reference, zoom.
- Aspect ratios: choose a small set per context and enforce with `aspect-ratio` + `object-fit`.
- Text over images: scrim/gradient overlay or a solid panel; measure contrast against the
  worst area; prefer text beside images on mobile.
- Formats: AVIF/WebP with JPEG fallback; SVG for logos and illustrations; PNG only for
  screenshots needing lossless. Serve 1×/2× via `srcset`; compress (quality 60-80 for AVIF/WebP).

## 4. Backgrounds, textures, decorative graphics

Decoration must reinforce the direction (grid lines for Swiss, paper grain for retro, geometric
shapes for Bauhaus). Implement in CSS/SVG where possible (gradients, `repeating-linear-gradient`,
SVG `feTurbulence` noise at low opacity) to keep weight low. Decorative graphics are
`aria-hidden`/CSS backgrounds. Avoid: floating blurred blobs, random 3D shapes, glowing orbs,
generic abstract waves - unless the art direction defines them.

## 5. Brand assets

Use the client's real logo, colours, fonts and photography. **Never fabricate brand assets**
(fake logos for real companies, invented customer logos, fake awards, fake testimonials,
fake press quotes). For customer logo strips, use only logos the client provides with
permission. Logo usage: clear space, minimum size, light/dark versions, don't recolour or
distort.

## 6. SVG graphics

Optimise (SVGO), remove editor metadata, set `viewBox`, avoid fixed width/height inside, use
`currentColor`/CSS variables for theming, `role="img"` + `<title>` for meaningful SVGs,
`aria-hidden="true"` for decorative ones. Inline small, critical SVGs; reference larger ones as files.

## 7. Data visualisation assets

Chart colours from the data palette tokens; consistent mark styles; export static charts as
SVG; keep a text/table alternative. See `data-visualization.md`.

## 8. When generation tools are unavailable

Be honest and practical:
- Use **clearly labelled placeholders**: neutral boxes with the intended content and ratio
  ("Photo: customer using the app in a warehouse, 4:5"), not random stock that looks final.
- Build **CSS/SVG compositions** from real content: product UI screenshots, typographic
  compositions, data-driven graphics, simple geometric illustrations within the direction.
- Use **real product screenshots** - capture them with `capture_screenshots.js --selector`.
- Recommend sources: client's photographer, licensed libraries (Unsplash/Pexels licences allow
  free use but check model releases for commercial contexts), open illustration sets (unDraw,
  Open Peeps - check licences), icon libraries above.
- In the final summary, list every placeholder and what it should become. Never describe a
  placeholder as a finished asset.

## 9. Licensing and provenance checklist

- Record source, licence and attribution requirement for every third-party asset (e.g. in
  `ASSETS.md` or `assets/LICENSES`).
- Fonts: confirm web embedding is allowed.
- AI-generated images: confirm the user accepts them, check the tool's terms, avoid real
  people's likeness and trademarks, and label them internally.

## 10. Consistency checklist

Same icon set and stroke · same image ratios per context · same treatment/grade · same corner
radius on media as on cards (or deliberately none) · consistent illustration style · dark-mode
variants · no mixed emoji/icons · all assets sized and compressed.
