# Recognising and avoiding the generic "AI-generated" look

Generated interfaces converge on the statistical average of the web: the same gradient, the
same hero, the same cards. The result reads as *undesigned* - nobody made decisions. This file
lists the symptoms, why they happen, and what a designer would do instead.

**These are contextual guidelines, not bans.** Any technique is fine when the art direction
justifies it and it is executed well. The test is always: *was this chosen for this product,
or did it appear by default?*

## 1. Symptom → why it's weak → what to do instead

| Symptom | Why it reads as generic | Instead | Justified when |
|---|---|---|---|
| Indigo/violet/blue gradients (esp. `from-indigo-500 to-purple-600`), gradient text headlines | Framework defaults and 2023-25 AI-startup cliché; carries no brand | Derive accent from the brand; flat colour with one deliberate gradient use, or none | Brand genuinely owns those colours; a gradient expresses a real concept (spectrum, sunrise) |
| Neon glows, glowing borders, "aurora" blobs | Decoration with no meaning; low contrast; dates quickly | Contrast and type for emphasis; texture from the direction | Gaming, nightlife, music, sci-fi brands - with readable text |
| Glassmorphism everywhere | Blur on flat backgrounds is invisible; varying contrast; GPU cost | Solid tonal surfaces; glass only for overlays on rich media | Media/map overlays, OS-like shells |
| Huge radii on everything (24-32 px cards, pill everything) | Toy-like, removes structure, nested radii mismatch | Radius scale with meaning; concentric nested radii | Friendly consumer brands, playful direction - consistently |
| Cards inside cards, every section boxed | Containers replacing hierarchy; visual noise | Space and type for grouping; one container level | Real distinct objects (products, files) |
| Generic SaaS dashboard (4 stat cards + line chart + table, all same size) | No decision hierarchy; looks like a template | Start from questions; one primary view; comparisons; drill-downs | Rarely - only if those are truly the 4 questions |
| Repetitive hero: centred H1 + subtitle + 2 buttons + gradient + "Trusted by" logos | Template; says nothing specific | Content-derived hero: real product, specific claim, asymmetric composition, one CTA | Simple products where it truly fits - still with specific copy and real visuals |
| Meaningless decoration (floating shapes, random dots grids, abstract 3D) | Signals filler; distracts | Decoration derived from the direction's signature move, or none | Brand system defines it |
| Badges and pills everywhere ("New", "AI", "Beta", "✨") | Dilutes emphasis; noise | Badges only for status that changes behaviour | Real status (beta feature, new since last visit) |
| Artificially large whitespace (giant paddings around tiny content) | Fake luxury; forces scrolling; poor density | Space proportional to hierarchy; content-led density | Premium editorial pages with strong content |
| Generic marketing copy ("Unlock the power of…", "Seamless", "Revolutionize") | Content-free; interchangeable | Specific outcomes, mechanisms, numbers (real) - see `ux-writing.md` | Never as-is |
| Icons on every heading, list item, button | Decorative icons add no information; visual stutter | Icons only where they aid recognition or scanning | Feature grids where icons are custom and meaningful |
| Emoji as interface icons (🚀 ✨ 💡 in nav/buttons) | Unprofessional, inconsistent rendering, SR verbosity | Proper icon set with consistent stroke | Casual consumer/community products, deliberately, in copy |
| Inconsistent typography (5+ sizes, random weights, default font with no scale) | Shows no system | Type scale, 2 weights, purposeful display face | - |
| Arbitrary spacing (13px, 22px, 37px) | Feels "off" even if unnoticed | 4/8-based scale tokens | - |
| Excessive shadows (shadow-xl on every card, coloured shadows) | Muddy, heavy, dated | One elevation system, shadows mean "above" | Overlays, draggables |
| Visual clutter (everything emphasised) | No hierarchy | De-emphasise; one primary per region | - |
| Poor information density (3 rows of data per screen in an admin tool) | Ignores expert users | Compact density, tables, density toggle | Consumer onboarding |
| Fake/meaningless charts and numbers ("+127 % growth" sparkline with no axis) | Dishonest; destroys trust | Real data or labelled sample data; or an empty state | Clearly labelled mockups for review only |
| Generic stock imagery (diverse team high-fiving at laptop, handshake) | Instantly recognisable as filler | Real product, real people, illustration system, typographic compositions | Never as-is; carefully art-directed stock can work |
| Decoration over function (pretty but key task hard) | Fails the product | Task first; then expression | - |
| Everything centred | No alignment axis; hard to scan | Start-aligned text, grid with clear axes | Short hero statements, empty states |
| Same section layout repeated down the page | Monotony | Vary composition per section's content | - |
| Tailwind/shadcn/Bootstrap defaults unmodified (slate-on-white, default radius, default ring) | The look of a starter kit | Keep the components, change the tokens to the direction | Internal tools where speed > identity (say so) |

**The cure for generic colour is a specific palette, not a beige one.** Removing gradients and glows
should leave a deliberate scheme (a chosen second hue, tinted sections, one vivid accent), not neutrals
plus a dull accent. See `references/color-theory.md` section 9.

## 2. What deliberate design looks like

- **A point of view**: a named direction with one signature move (`art-direction.md`).
- **Distinctive typography**: a chosen display face, a real scale, confident size contrast.
- **Strong composition**: clear axes, asymmetry where it helps, varied section rhythm,
  intentional cropping.
- **Meaningful imagery**: real product and people; consistent treatment.
- **Appropriate density**: dense for experts, generous for first-time visitors.
- **Coherent identity**: colour, type, shape, motion and copy all say the same thing.
- **Specific content**: copy and data that could only belong to this product.
- **Details**: optical alignment, consistent icon stroke, tabular numbers, hanging punctuation in
  editorial, proper quotes (" " « »), non-breaking spaces between numbers and units.

## 3. Review procedure

1. Screenshot the key screens (`capture_screenshots.js`).
2. Logo test: hide the logo - is it still recognisably *this* product?
3. Swap test: could this hero/dashboard belong to a competitor unchanged? If yes, it's generic.
4. Count: accent hues, font sizes, radii, shadow styles, icons per screen, badges per screen.
5. Run `python3 scripts/audit_design.py src/` - the `anti-generic` category gives evidence
   (gradient defaults, glass/neon counts, radius values, emoji icons, generic phrases, nested
   cards, badge counts, gradient text, heavy shadows, placeholder text/images).
6. For each finding decide: **justified by direction** (document why) or **default** (fix).
7. Re-screenshot and compare.

## 4. Language for findings

Describe the effect and the fix, not a taste judgement: "Six identical feature cards with
generic icons give the section no entry point and say nothing specific; replace with three
capabilities shown through real UI crops at different sizes, leading with the one that
answers the hero's claim." Not: "looks AI-generated".
