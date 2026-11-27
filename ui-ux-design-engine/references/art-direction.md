# Art direction: choosing a visual direction on purpose

Art direction turns the brief into a coherent visual language. Its job is to make the product
recognisable and appropriate - not to make it "modern" or "clean", which are not directions.

## 1. Inputs

From the brief: product type, audience and their expectations, brand assets (logo, colours,
fonts, photography, tone of voice), content type and density, competitive landscape, platform
conventions, locales/scripts, accessibility and performance constraints.

If the project already has a brand or design system, **the direction is an interpretation of
it**, not a replacement. Extract the brand's attributes from its assets first.

## 2. Derive attributes, then translate them

1. Pick 3 brand/product attributes as **tensions**, not synonyms: e.g. *precise but warm*,
   *premium but approachable*, *dense but calm*, *playful but trustworthy*.
2. Translate each attribute into concrete decisions:

| Attribute | Typography | Colour | Shape / surface | Layout | Motion | Imagery |
|---|---|---|---|---|---|---|
| Precise | Grotesque, tabular figures, tight scale | Neutral + 1 signal colour | Small radii, hairlines | Strict grid | Short, linear-ish | Diagrams, product UI |
| Warm | Humanist sans or soft serif | Warm neutrals, earthy accent | Medium radii, tonal surfaces | Generous rhythm | Gentle ease-out | People, natural light |
| Premium | High-contrast serif, wide tracking on small caps | Near-black, ivory, one metal/deep accent | Minimal borders, few elements | Asymmetric, lots of space | Slow, subtle | Art-directed photography, cropped detail |
| Playful | Rounded or quirky display, chunky weights | Saturated complementary pairs | Large radii or hard offset shadows | Broken grid, overlaps | Springy | Illustration, stickers |
| Trustworthy | Familiar sans, sturdy weights | Blue/teal/green families, high contrast | Clear borders, consistent components | Predictable | Minimal | Real people, real product |
| Dense / expert | Compact sans, mono for data | Low-chroma neutrals; colour = status | Dividers, flat | Multi-panel | Near-instant | Charts, data |

3. Pick **one signature move** - the thing someone would remember: an unusual type pairing,
   a distinctive colour, a recurring graphic device (rules, a grid motif, a cut corner), a
   photographic treatment, a layout rhythm. One is enough; three is noise.

## 3. Direction board (write this down)

```
Direction name:  e.g. "Lab notebook" (a metaphor, not "modern minimal")
Attributes:      precise / warm / candid
References:      2-4 real-world references and WHAT to take from each (not "like Stripe")
Signature move:  ruled-paper hairlines + monospace annotations in margins
Type:            display / text / mono choices + scale ratio
Colour:          neutral family, accent, status; light/dark plan; % of surface for accent
Shape/surface:   radius scale, separation method, elevation use
Layout:          grid, density, rhythm between sections
Imagery/icons:   style, source, treatment, aspect ratios
Motion:          personality, duration range, what moves and what never moves
Anti-goals:      what this must NOT look like (e.g. "not a generic SaaS gradient page")
```

Map it to a starting preset: `python3 scripts/generate_tokens.py --list-presets` and
`assets/visual-references/style-presets.json`, then adjust. Presets are a starting point - the
direction board is the authority.

## 4. Choosing among directions

Generate 2-3 candidate directions for new products when stakes are high, each with a one-line
rationale and a rendered sample (hero or key screen) - then pick or let the user pick. For a
small feature in an existing product, there is one direction: the existing one.

Selection criteria (score each candidate briefly):
- Fits audience expectations and context of use?
- Supports the content (dense data, long text, products, imagery)?
- Distinct from the 3 closest competitors?
- Feasible with available assets (no photography budget → don't choose a photo-led direction)?
- Accessible in both themes, all target scripts?
- Performance-feasible (heavy effects, video, many fonts)?

## 5. Combining directions

Combinations are fine when roles are clear: e.g. *editorial* marketing site + *data-dense*
app; *Swiss* grid with *Scandinavian* palette; *luxury* type with *bento* product tiles. Rules:
- One direction owns typography; one owns colour; do not mix two display typefaces from two
  styles.
- Shared tokens (spacing, radii, motion) stay consistent across the combined surfaces.
- Marketing and app can differ in expression but must share brand colour, type family, and
  iconography so the transition does not feel like a different company.

## 6. Avoiding the generic default

Before finalising, compare against `anti-ai-aesthetics.md`. Specifically:
- Is the accent colour chosen for this brand, or is it indigo/violet by default?
- Is the type chosen for this content, or is it the framework default with no scale?
- Is the hero layout derived from the content (what are we showing?) or a template (centred
  headline + gradient + two buttons + logo row)?
- Would the screenshot be recognisable with the logo removed?

## 7. Documenting the direction

Put the direction board in `DESIGN.md` (or the project's docs) together with tokens and
do/don't examples. Future work - by you or another agent - must be able to stay on-direction
without re-deriving it.
