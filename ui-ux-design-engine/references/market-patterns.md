# Market patterns: what real themes do

Contents: 1 Norms · 2 Colour · 3 Type · 4 By product type · 5 Persian/RTL · 6 Using this · 7 Method

Measured from the home pages of 100 live WordPress theme demos (38 Persian/RTL from Zhaket and
rtl-theme.com, 62 English from Envato Elements, 40+ product types). These are mass-market themes:
treat the numbers as **norms to start from or deliberately beat**, not as a quality benchmark, and
never copy a specific design. Medians or counts; home pages only; 2-4 demos per product type.

## 1. Norms

| | Persian | English |
|---|---|---|
| Near-white page body | 95% | 90% |
| Dark-dominant page | 11% | 26% |
| Body text | 16 px (14 px when dense) | 16 px (45% exactly 16) |
| Body line height | 1.5 (text blocks 1.6-2) | 1.4 |
| H1 | ~50 px, weight 700-900 | ~60 px, weight 500-700 |
| Section top padding | ~60 px | ~70 px |
| Container | 1100-1200 px (1140 most) | 1100-1240 px (1100 most) |
| Gradients visible | 61% | 13% |
| 2+ saturated hues on the page | 53% | 32% |
| Horizontal overflow on a phone | 5% | 5% |
| Text under 12 px | 18% | 11% |

Corner radius: 5-10 px cards and buttons are the centre; fully round (50% / pill) buttons and
avatars are the next most common; 20 px or more marks the newer, softer themes.

## 2. Colour

- **Light page, dark or photographic hero.** The page background is near-white in 9 of 10 themes,
  but the hero is often a dark photo or panel. "Dark" is a per-section choice, not a default.
- **One strong accent, often a second.** Most pages use 1-2 saturated fills. Blue is the most common
  accent (27%), then red (21%), yellow (12%), orange (11%). Primary buttons lean warm in English
  themes (red, orange, yellow: ~55%) and blue/red in Persian ones.
- **The action colour contrasts with the brand.** On dark heroes the button is amber, orange, acid
  yellow or red; on light pages it is the brand colour. A second hue for actions is the standard way
  to get colour without noise (`generate_tokens.py --secondary`, `references/color-theory.md` §9).
- **Pastel tints and gradients as surfaces** (Persian themes especially): tinted bands, soft
  gradient panels, a two-tone headline with the key word in the accent.
- **Many ship colour swatches** ("try your colours"): palette is a variable, structure stays.

## 3. Type

- Persian: IRANSans / IRANYekan (and X variants), Vazirmatn, Dana, Yekan Bakh. Heavy, large headlines.
- English: geometric or neo-grotesque sans dominate (DM Sans, Poppins, Roboto, Lato, Open Sans, Jost,
  Rubik, Outfit); a high-contrast serif (Playfair Display) is the usual editorial/luxury accent.
- Heading/body contrast comes from size and weight (700+), not from many families: one or two.

## 4. By product type (indicative; small samples, judge in context)

| Type | Pattern seen |
|---|---|
| Food, restaurant, hotel | Dark photo hero, warm red/amber/gold action, big display headline (`--preset hospitality-warm`) |
| Construction, architecture, industry | Deep green/charcoal hero, amber or orange action, sturdy sans (`--preset trade-amber`) |
| Education, courses, SaaS marketing | Indigo/blue to violet gradients, pastel panels, rounded cards (`--preset learning-gradient`) |
| Medical, dental, wellness | Light page, teal/sky, rounded, generous space (`--preset care-teal`) |
| Real estate, travel | Photo-led hero with a search panel; blue or dark with an acid action colour |
| Agency, portfolio, photography | Often dark, large type, one acid or warm accent |
| News, magazine | Dense: 12-14 px body, many small labels, red/orange/blue accent, strong grid |
| Shop | Light, product images carry the colour, one accent for price and buttons |
| Corporate, law | Light or navy, restrained, serif or sans headline, one accent |

## 5. Persian / RTL

- Use a real Persian web font (Vazirmatn is bundled); do not rely on system fallbacks.
- Body 16 px, line height 1.6-1.8 for paragraphs (the market median of 1.5 is the floor, and long
  Persian text reads better with more); headlines large and heavy; digits per `references/persian-rtl.md`.
- News and dense listing themes drop to 12-14 px: acceptable only with strong hierarchy and spacing.

## 6. Using this

1. Pick the row for the product type; take its colour structure, not its exact colours.
2. Choose the product's own brand colours; keep the structure (light page, strong hero, one contrasting action).
3. If you diverge from a norm (dark page, no accent, tiny text), have a reason tied to product and audience.
4. The market's own defects (phone overflow, text under 12 px, weak contrast on gradients) are still defects.

## 7. Method and limits

Collected with `research/` (public pages, one request at a time, `robots.txt` respected;
ThemeForest was not studied because its live demos are not crawlable). Automatic measurement of
computed styles: contrast figures and the "demo vs vendor landing page" label are heuristic, and
vendor landing pages were excluded from these numbers. One home page per demo, a single run.
