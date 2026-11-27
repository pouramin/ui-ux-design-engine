# Typography

Type is most of the interface. Choosing and setting it well is the single largest lever on
perceived quality.

## 1. Choosing typefaces

Decide by **role**, then by personality:

| Role | Requirements |
|---|---|
| Text (body, UI) | High x-height, open apertures, distinct `Il1` and `O0`, multiple weights, good hinting at 13-16 px, tabular figures, full language coverage |
| Display (headlines) | Personality matching the direction; can be less robust; used ≥ 24 px |
| Mono (code, IDs, data) | Clear distinctions, matching x-height with text face |
| Script coverage | Every locale shipped (Latin Extended, Cyrillic, Greek, Arabic/Persian, Hebrew, CJK, Devanagari...) |

Rules:
- 1-2 families is the default; a third only for mono/code. A variable font can cover many
  weights in one file.
- System UI stack (`system-ui, -apple-system, "Segoe UI", Roboto, ...`) is a valid, fast choice
  for tools and native-feeling apps - but it is a choice, not a default to leave unexamined.
- Licensing: use open-licensed fonts (SIL OFL: Google Fonts, Fontsource; Vazirmatn is OFL) or
  fonts the client licenses. Self-host for privacy and performance (no third-party requests).
- Avoid choosing *only* by popularity: Inter everywhere is part of the "generic" look. It is an
  excellent UI face; pair it with a distinctive display face or choose an alternative when brand
  distinctiveness matters.

Curated pairings with rationale and fallbacks: `assets/typography-pairings/pairings.json`.

## 2. Pairing principles

- **Contrast with a shared structure:** serif display + sans text with similar proportions /
  x-height (e.g. Fraunces + Inter, Newsreader + Source Sans 3, Playfair Display (display only) +
  Lato).
- **Superfamilies** are the safest pairing: IBM Plex Sans/Serif/Mono, Source Sans/Serif/Code,
  Noto, Roboto/Roboto Serif/Roboto Mono.
- **Same classification, different personality** rarely works (two geometric sans).
- For bilingual products, pair scripts by **colour** (stroke weight and density on the page) and
  x-height/body-size, not by style name: e.g. Vazirmatn + Inter, Noto Naskh Arabic + Noto Serif.

## 3. Type scale

Use a modular scale from a base size, then round to whole pixels (or use rem).

| Context | Base | Ratio | Notes |
|---|---|---|---|
| Dense tool | 13-14 px | 1.125-1.2 | 5-6 steps enough |
| App UI | 14-16 px | 1.2-1.25 | |
| Content / marketing | 16-18 px (body 18-20 for reading) | 1.25-1.333 | Display steps fluid |
| Expressive marketing | 16-18 px | 1.414-1.618 | Only for display steps |

`generate_tokens.py` produces a scale (`--base-size`, `--scale-ratio`) with fluid `clamp()`
values for display steps. Limit a single screen to ~4-6 visible sizes.

Fluid type: `font-size: clamp(2rem, 1.2rem + 3vw, 3.5rem);` - always combine `vw` with a `rem`
term so browser zoom and user font-size settings still scale text (WCAG 1.4.4).

## 4. Setting text

| Property | Guidance |
|---|---|
| Line length (measure) | 45-75 characters for body; `max-inline-size: 65ch`; shorter for large text |
| Line height | Body 1.4-1.6 (Latin), 1.7-1.9 (Arabic/Persian), 1.6-1.8 (CJK, Devanagari); headings 1.05-1.25; reduce as size grows |
| Letter-spacing | 0 for body; slightly negative (−0.01 to −0.03 em) for large Latin display; +0.04-0.12 em for small uppercase labels. **Never** on Arabic/Persian script |
| Weight | Body 400 (or 450 on dark/low-DPI); emphasis 600; avoid 300 and below for UI text |
| Paragraph spacing | ~0.75-1 em between paragraphs; no first-line indent in UI |
| Alignment | Start-aligned (left in LTR, right in RTL) for body; centre only for short display text; avoid justified text on the web unless hyphenation and good word-spacing are available |
| Wrapping | `text-wrap: balance` for headings, `text-wrap: pretty` for paragraphs (progressive enhancement); `hyphens: auto` with a correct `lang` |
| Numbers | `font-variant-numeric: tabular-nums` in tables, prices, timers; `lining-nums` in UI; oldstyle only in editorial body |
| Case | Sentence case for UI labels and headings in most products; uppercase only for short labels with tracking |

Text spacing must survive user overrides (WCAG 1.4.12): line-height 1.5, paragraph spacing 2×,
letter-spacing 0.12 em, word-spacing 0.16 em without clipping - avoid fixed heights on text
containers.

## 5. Hierarchy with type

- Use **size + weight + colour (value)** together but sparingly: e.g. title 24/600/primary,
  label 13/500/secondary, body 15/400/primary.
- Do not create hierarchy with more than 2 weights per family on a screen in most UIs.
- Secondary text colour must still meet 4.5:1 (it is a common failure).
- Headings must be semantically ordered (h1 → h2 → h3) regardless of visual size; style with
  classes, not by choosing heading levels for size.

## 6. Web font loading

- Self-host WOFF2; subset to the needed scripts (`unicode-range`); prefer variable fonts when
  ≥ 3 weights are used.
- `font-display: swap` for text (or `optional` for non-critical display faces); preload only the
  1-2 files used above the fold.
- Reduce layout shift with metric-compatible fallbacks: `size-adjust`, `ascent-override`,
  `descent-override` on a local fallback `@font-face`.
- Budget: typically ≤ 2-4 font files on first load. See `performance.md`.

```css
@font-face {
  font-family: "Brand Sans";
  src: url("/fonts/brand-sans-var.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+2000-206F, U+20AC, U+2122;
}
@font-face { /* metric-matched fallback to limit CLS */
  font-family: "Brand Sans Fallback";
  src: local("Arial");
  size-adjust: 107%; ascent-override: 92%; descent-override: 24%; line-gap-override: 0%;
}
:root { --font-sans: "Brand Sans", "Brand Sans Fallback", system-ui, sans-serif; }
```
(The override percentages must be measured for your font pair - tools like Fontaine or
Capsize compute them.)

## 7. Native apps

Use platform text styles and support dynamic sizing: iOS Dynamic Type (`UIFont.preferredFont`
/ SwiftUI `.font(.body)`), Android `sp` units and Material type roles, Windows text scaling.
Test at the largest accessibility sizes: layouts must reflow, not truncate critical text.

## 8. Common typography mistakes

- Body text < 14 px on mobile web or < 16 px for reading content.
- Light grey, light weight text on white (fails contrast and legibility).
- Too many sizes; sizes not from a scale.
- Centred multi-line paragraphs; long measure on wide screens.
- All-caps paragraphs; tracking on lowercase body text.
- Display faces used for small UI labels.
- Missing glyphs for a locale → fallback font mix on one line ("ransom note").
- Fake bold/italic (synthesised) because the weight/style was not loaded; Persian/Arabic has no
  true italic - never synthesise oblique for it.
