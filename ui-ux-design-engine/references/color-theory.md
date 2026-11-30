# Colour theory and practice

## 1. Work in a perceptual space

Use **OKLCH** (`oklch(L C H)`, CSS Color 4, supported in all current evergreen browsers) to
design palettes: equal steps in L look like equal steps in lightness across hues, unlike HSL
where yellow at 50 % L looks far lighter than blue at 50 % L.
- **L** (0-1) controls contrast. **C** (chroma) controls vividness. **H** (0-360) is hue.
- Generate ramps by fixing H, stepping L, and tapering C at the light and dark ends (high chroma
  is only reachable in mid-lightness, and out-of-gamut values clip).
- `generate_tokens.py` builds 11-step ramps (50-950) this way and gamut-maps to sRGB; hex
  fallbacks are emitted for every value.
- `color-mix(in oklch, ...)` for tints, hover states and translucent overlays.

## 2. Palette architecture

| Layer | Contents | Notes |
|---|---|---|
| Neutrals | 11 steps, slightly tinted toward the brand hue (chroma ~0.005-0.02) | Carry 70-90 % of the UI; pure grey often looks dead |
| Brand / accent | 1 primary ramp (+ optional secondary) | Interaction, focus, selection, key emphasis |
| Status | success, warning, danger, info ramps | Meaning only; distinguishable by more than hue |
| Data viz | categorical, sequential, diverging sets | Separate from brand; see `data-visualization.md` |

Then define **semantic roles** (`text.primary`, `text.secondary`, `surface.raised`,
`border.default`, `accent.default`, `accent.on`, `danger.text`, `focus.ring` ...) that alias
primitives per theme. Components use roles only. See `design-systems.md`.

## 3. Contrast requirements (WCAG 2.2)

| Content | Minimum (AA) | SC |
|---|---|---|
| Body text | 4.5 : 1 | 1.4.3 |
| Large text (≥ 24 px regular, or ≥ 18.66 px / 14 pt bold) | 3 : 1 | 1.4.3 |
| UI component boundaries needed to identify the control, focus indicators, state indicators, meaningful graphics/chart marks | 3 : 1 against adjacent colours | 1.4.11 |
| Disabled controls, pure decoration, logos | No requirement (but keep disabled text legible) | - |
| AAA body text | 7 : 1 | 1.4.6 |

Measure, do not eyeball: `python3 scripts/check_contrast.py pair "#6b7280" "#ffffff"`;
`... suggest FG BG --target 4.5` finds the nearest passing colour keeping hue.
APCA (the candidate method for future WCAG 3) is informative and better models dark mode and
font weight; the tools report it as advisory. Conformance today is WCAG 2.x ratio.

Contrast pitfalls: text on images/gradients (measure worst case or add a scrim), placeholder text
(must meet 4.5:1 if it conveys information - better, don't rely on it), focus rings on coloured
buttons, links distinguished only by colour inside text (need 3:1 against surrounding text
*and* an underline or other cue - the underline is simpler).

## 4. Colour psychology - with caveats

Associations are cultural and contextual, not universal laws. Use them as hypotheses:

| Hue family | Common Western associations | Notes |
|---|---|---|
| Blue | Trust, calm, technology, finance | Overused in SaaS/fintech → hard to stand out |
| Green | Growth, health, money, success, sustainability | Conflicts with "success" status if brand is green |
| Red | Energy, urgency, error, appetite | Lucky/celebratory in China; danger status conflict |
| Orange / yellow | Warmth, optimism, attention, affordability | Yellow fails contrast on white as text |
| Purple / violet | Creativity, luxury, mystery | Indigo-violet gradients signal "generic AI startup" in 2023-2026 |
| Black / near-black | Luxury, authority, sophistication | |
| Earth tones | Natural, artisanal, calm | |

In Iran and much of the Middle East, green carries religious and national associations;
black is associated with mourning (Muharram) in many contexts; white with purity; avoid
assumptions and check with locals for culturally loaded campaigns.

Status colours must be **learned meanings within the product**, consistent everywhere.

## 5. Building harmony

- **Monochrome + accent** (most UIs): neutrals + one hue. Safest and most professional.
- **Analogous**: adjacent hues (teal + blue) for calm richness.
- **Complementary**: opposite hues for energy (use one as dominant, the other ≤ 10 %).
- **Split/triadic**: for illustration or brand systems, rarely for UI chrome.
- 60-30-10 is a fine heuristic for marketing compositions (dominant / secondary / accent), less so
  for apps where neutrals dominate far more.
- Match chroma across hues used together; one oversaturated colour looks like an error.
- Dark theme: lower chroma, raise lightness of accents; do not just invert.

## 6. Colour vision deficiency (CVD)

~8 % of men and ~0.5 % of women of Northern European descent have a red-green deficiency.
- Never encode meaning only by hue (WCAG 1.4.1): add icons, text, patterns, position.
- Red/green pairs for good/bad: add shape (▲▼), labels, or use blue/orange.
- Check categorical palettes: `python3 scripts/check_contrast.py palette "#hex" "#hex" ... --background "#fff"`
  simulates protanopia, deuteranopia and tritanopia (Machado 2009 matrices) and reports pairs
  that become indistinguishable (ΔE OK below threshold).
- Chromium DevTools → Rendering → "Emulate vision deficiencies" for a visual check.

## 7. Light and dark themes

- Define both from the same primitives; each theme maps roles to different steps.
- Respect `prefers-color-scheme` by default, allow a manual override persisted per user, and set
  `color-scheme: light dark` so form controls and scrollbars match.
- Dark surfaces: elevation = lighter surface. Avoid pure #000 except OLED-specific apps; avoid
  pure #fff text on dark (halation) - use ~90-94 % lightness.
- Check every semantic pair in both themes (`generate_tokens.py` writes `contrast-report.json`;
  `validate_tokens.py --auto-contrast` re-checks).
- Images, illustrations, charts and logos need dark variants or treatment (e.g. a light outline,
  reduced brightness) - screenshot both themes.

## 8. Brand-specific themes and multi-brand

Keep component and semantic layers constant, swap the brand primitive layer (or the
role→primitive mapping) per brand. Verify contrast per brand; a brand colour that fails as a
button background gets a darker `accent.default` step and the exact brand colour is used only
for large/decorative areas.

## 9. Making colour attractive (the flat-palette fix)

Contrast-safe is the floor, not the goal. A palette of neutrals plus one dark accent passes every
check and still looks dead. Spend colour deliberately:

| Layer | Share | Role |
|---|---|---|
| Dominant: tinted neutrals and brand-tinted bands (`bg.tint`, `bg.tint-strong`) | ~60 % | Mood. Alternate plain and tinted sections instead of boxing everything |
| Secondary: a second hue (`secondary.*`) | ~30 % | Second action, badges, illustration, section variety |
| Accent: `accent.default` / `accent.vivid` | ~10 % | The one thing to click; the brand at full strength |

- **Interactive vs decorative.** Buttons and links use `accent.default`/`accent.text` (contrast-chosen).
  Heroes, illustration, shapes and gradients use `accent.vivid` and `secondary.vivid`, which keep the
  brand at full strength and **never carry body text**.
- **Pick the second hue on purpose** with `generate_tokens.py --scheme`: `analogous` (+30 deg) calm and
  cohesive; `complementary` (+180) lively, high contrast (teal + coral, blue + orange); `split` (+150)
  lively but softer; `triad` (+120) playful. Or give an exact `--secondary "#hex"` (brand guide, logo,
  or a colour pulled from the hero photo).
- **Default when the brief gives no brand and the product is consumer-facing** (travel, food, local
  directories, marketplaces): start from `--preset vibrant-consumer` (teal + coral, vivid), then replace
  both hues with the product's own. Otherwise choose scheme and vibrance from the direction. Other
  starting presets from real-theme norms (`references/market-patterns.md` §4): `hospitality-warm`,
  `trade-amber`, `learning-gradient`, `care-teal`.
- **Pick vibrance from the art direction** (`--vibrance`): `muted` for editorial, luxury, data-dense;
  `balanced` for most products; `vivid` for consumer, playful, travel, food, retro, expressive work.
- **Gradients are fine when they serve the direction**: two hues within ~60 deg (or brand + secondary) in
  OKLCH, behind large shapes or hero bands, never behind body text. `color-mix(in oklch, var(--color-accent-vivid), var(--color-secondary-vivid))`.
- **Colour from the content.** If the page has a strong photo or logo, take the secondary from it.
- **Dark themes need colour too:** keep the tinted bands and vivid accents; do not drop to grey.
- **Look before you ship:** `generate_tokens.py ... --preview palette.html`, screenshot it, and compare
  two or three combinations. If the preview looks like a spreadsheet, add a second hue or raise vibrance.

## 10. Ready-made palettes

`assets/color-palettes/palettes.json` contains contrast-verified palettes (editorial ink, Swiss
signal, Nordic calm, luxury noir, clinical trust, terminal data, warm commerce, Bauhaus primary,
retro print, neo-brutal, Persian tile) each with declared minimum-contrast pairs that the test
suite verifies. Use as inspiration; derive the product's own from its brand.
