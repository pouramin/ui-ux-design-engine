# Visual styles: recipes, fit and misuse

**Contents** (find a section with `grep -n "Name" file` and read only that part):
- Minimalism (`minimal`)
- Swiss / International Typographic Style (`swiss`)
- Editorial (`editorial`)
- Brutalism and neo-brutalism (`neo-brutalist`)
- Bauhaus-inspired (`bauhaus`)
- Modern corporate (`corporate`)
- Luxury and premium (`luxury`)
- Retro and vintage (`retro-print`)
- Scandinavian (`scandinavian`)
- Bento layouts (`bento-product`)
- Material Design (`material`)
- Native platform design (`material` / system)
- Glassmorphism
- Dark interfaces (`dark-pro`)
- Data-dense professional (`data-dense`)
- Experimental and creative (`experimental`)
- Persian modern (`persian-modern`)
- Choosing quickly


Each style lists **essence**, a **recipe** (concrete values to start from), **fits**, **misfits**,
and **failure modes**. Token presets with the same ids exist in
`assets/visual-references/style-presets.json` (`generate_tokens.py --preset <id>`). Values are
starting points; the art-direction board decides.

---

## Minimalism (`minimal`)
**Essence:** reduction to what carries meaning; quality through restraint and precision.
**Recipe:** 1 typeface family (2 weights + 1 for emphasis); neutral palette + 1 accent used on
≤ 5 % of surface; radii 4-8 px; separation by space and hairlines; type scale 1.2-1.25; generous
but *proportional* section spacing; motion 120-200 ms, opacity/transform only.
**Fits:** tools with focused tasks, portfolios, premium products with strong imagery, docs.
**Misfits:** content-rich catalogues needing navigation density; brands with loud personality.
**Fails when:** it becomes empty (no hierarchy, low-contrast grey text, mystery-meat icons
instead of labels), or every page looks like every other minimal site. Minimal ≠ low contrast.

## Swiss / International Typographic Style (`swiss`)
**Essence:** objective communication through grid, type and asymmetry.
**Recipe:** neo-grotesque (Inter, Helvetica Now, Neue Haas, Suisse, Untitled Sans) flush-left,
ragged-right; strong scale jumps (ratio 1.333-1.5); 12-column grid with visible alignment;
asymmetric layouts; colour as signal (black/white + red or one primary); photography cropped
hard, often in black and white; rules (1-2 px) to divide; radius 0-2 px.
**Fits:** cultural institutions, architecture, consultancies, design tools, data publications.
**Misfits:** playful consumer products, children's apps.
**Fails when:** grid is not actually followed; Helvetica + red applied as a costume.

## Editorial (`editorial`)
**Essence:** typography and reading flow lead; hierarchy comes from type, not containers.
**Recipe:** serif display (e.g. Fraunces, Newsreader, Source Serif, Playfair for display only) +
readable text face; body 18-21 px, measure 60-75 ch, line-height 1.5-1.7; kicker/eyebrow labels
in small caps or tracked sans; rules and columns instead of cards; drop caps / pull quotes
sparingly; images with captions and credits; varied section layouts.
**Fits:** media, blogs, long-form marketing, reports, annual reviews, documentation homepages.
**Misfits:** dense transactional UIs.
**Fails when:** decorative serif used for UI labels, measure too long, no real content.

## Brutalism and neo-brutalism (`neo-brutalist`)
**Essence:** raw, honest, loud. Brutalism exposes structure (default-looking HTML, system fonts,
visible grids); neo-brutalism makes it friendly (flat saturated colour, thick black borders 2-4 px,
hard offset shadows `4px 4px 0 #000`, chunky grotesque type).
**Fits:** creative tools, developer products with attitude, indie products, events, youth brands.
**Misfits:** healthcare, finance, enterprise procurement, anything needing calm trust.
**Fails when:** contrast/readability sacrificed, controls stop looking like controls, everything
is equally loud (hierarchy still required). Check focus visibility: hard borders can hide the ring.

## Bauhaus-inspired (`bauhaus`)
**Essence:** geometry and primary colour as structure; form follows function.
**Recipe:** geometric sans (Futura-like: Jost, Outfit, League Spartan); red/yellow/blue + black on
off-white; circles, squares, triangles as layout devices, not decoration; strong figure-ground;
radius either 0 or 50 %.
**Fits:** education, cultural events, design-led consumer brands, posters and landing pages.
**Misfits:** data-heavy apps (primary colours collide with status colours).
**Fails when:** shapes are sprinkled randomly; yellow text on white (contrast).

## Modern corporate (`corporate`)
**Essence:** clarity, reliability, scale.
**Recipe:** familiar sans (Inter, IBM Plex Sans, Source Sans, system UI); blue/teal/green brand
range with strong neutrals; radius 6-8 px; clear component states; photography of real people
and product; 12-column grid; restrained motion.
**Fits:** B2B, finance, insurance, government-adjacent, enterprise SaaS.
**Misfits:** brands trying to stand out in a sea of identical corporate sites - add a signature
move (distinct type, illustration system, colour).
**Fails when:** it becomes a template (stock handshake photos, "Empower your business").

## Luxury and premium (`luxury`)
**Essence:** scarcity, craft, confidence. Fewer elements, each perfect.
**Recipe:** high-contrast serif or refined sans display, wide letter-spacing on small uppercase
labels (+0.08-0.2 em, Latin only); near-black / ivory / warm grey + one deep accent (oxblood,
forest, gold used minimally); large art-directed photography; slow motion (300-600 ms, gentle
ease); thin rules; little or no radius; no badges, no discounts screaming.
**Fits:** fashion, hospitality, jewellery, real estate, premium services.
**Misfits:** utility apps, high-SKU discount retail.
**Fails when:** small light-grey thin text becomes unreadable; gold text fails contrast.

## Retro and vintage (`retro-print`)
**Essence:** a specific era's print or screen culture (70s print, 90s web, risograph, terminal).
**Recipe:** warm paper backgrounds, ink colours, slab/rounded/display faces of the era, halftone or
grain textures (as lightweight CSS/SVG, not huge images), offset "misregistration" accents.
Define the era precisely - "retro" is not a direction, "1970s Swiss railway print" is.
**Fits:** food and drink, music, games, lifestyle, nostalgia-driven brands.
**Misfits:** products whose users need contemporary credibility (security, health).
**Fails when:** textures harm legibility or performance; pastiche overwhelms content.

## Scandinavian (`scandinavian`)
**Essence:** calm, natural, humane functionality.
**Recipe:** soft warm/cool neutrals (birch, stone, fog), one muted accent (sage, clay, dusty blue);
humanist rounded sans; radius 8-12 px; tonal surfaces; natural-light photography; comfortable
density; gentle motion.
**Fits:** home, wellness, sustainability, family, calm productivity tools.
**Misfits:** urgent, high-energy products.
**Fails when:** everything becomes beige and low-contrast; text-secondary under 4.5:1.

## Bento layouts (`bento-product`)
**Essence:** a modular mosaic of unequal tiles, each communicating one idea.
**Recipe:** CSS Grid with explicit spans (`grid-template-columns: repeat(6, 1fr)`; tiles span 2-4);
consistent gap (16-24 px) and radius (12-24 px); each tile has one headline + one real proof
(screenshot crop, number, short demo); hierarchy via tile size; collapse to 1-2 columns on mobile
with a deliberate order.
**Fits:** product feature overviews, personal homepages, release notes, portfolio summaries.
**Misfits:** linear storytelling, documentation, anything needing comparison across items.
**Fails when:** tiles hold vague icons + generic copy; all tiles equal; it is used for every section.

## Material Design (`material`)
**Essence:** Google's system: tonal colour roles, state layers, clear elevation semantics,
motion explaining spatial relationships. Material 3 (incl. the 2025 "Expressive" update) uses
dynamic colour roles (primary, on-primary, primary-container, surface-container levels).
**Recipe:** follow m3.material.io specs: 4 dp grid, component specs, state-layer opacities
(hover 8 %, focus/pressed 10 %), Roboto/Roboto Flex or brand font, shape scale.
**Fits:** Android apps, Google-ecosystem products, apps wanting a proven system quickly.
**Misfits:** iOS-native apps (use Apple HIG), brand-led marketing sites.
**Fails when:** used as a skin without its behavioural rules; mixed with iOS patterns.

## Native platform design (`material` / system)
**Essence:** look and behave like the platform: Apple Human Interface Guidelines (iOS, iPadOS,
macOS, visionOS - including the 2025 "Liquid Glass" material), Material for Android, Fluent 2
for Windows, GNOME HIG / KDE HIG for Linux.
**Recipe:** system fonts (SF Pro, Roboto, Segoe UI Variable), native controls, platform
navigation (tab bar / navigation bar / sidebar), Dynamic Type / font scaling, safe areas,
platform haptics and gestures.
**Fits:** native and cross-platform apps (Flutter, React Native, SwiftUI, Compose, MAUI).
**Fails when:** a web aesthetic is imposed on a native app (custom back buttons, non-native
pickers), or brand overrides platform affordances.

## Glassmorphism
**Essence:** translucent layers with background blur to show depth and context.
**Recipe:** use for *overlays on rich backgrounds* (toolbars over media, sheets over maps):
`background: color-mix(in oklch, var(--surface) 70%, transparent); backdrop-filter: blur(16px) saturate(1.2);`
1 px light inner border; always a solid fallback (`@supports not (backdrop-filter: blur(1px))`)
and a higher-opacity variant under `prefers-reduced-transparency: reduce` (supported in some
engines) or a user setting.
**Fits:** media apps, maps, OS-like shells, a single hero overlay.
**Misfits:** text-heavy content, forms, data tables, plain backgrounds (blur over flat colour is
pointless).
**Fails when:** everything is glass; text contrast varies with what's behind; blur on large or
many layers hurts performance on low-end devices.

## Dark interfaces (`dark-pro`)
**Essence:** reduced luminance for media, focused tools, low-light contexts, or brand.
**Recipe:** not pure black: canvas around oklch(0.16-0.2) with slight hue; elevation = lighter
surfaces; desaturate and lighten accents (saturated colours vibrate on dark); body text not
pure white (~oklch 0.92); borders at low contrast but ≥ 3:1 for meaningful control boundaries;
test images and charts separately.
**Fits:** code editors, media, trading, creative tools; as a user-selectable theme for most apps.
**Fails when:** dark is the default for content reading without reason; shadows used for
elevation (invisible); thin light text with halation.

## Data-dense professional (`data-dense`)
**Essence:** maximise useful information per screen for experts who use it all day.
**Recipe:** 13-14 px base, row heights 32-40 px (with density toggle), tabular numerals
(`font-variant-numeric: tabular-nums`), mono for IDs, right-aligned numbers, colour reserved for
status and selection, dividers instead of cards, sticky headers and first columns, keyboard
shortcuts, resizable panels.
**Fits:** admin, CRM, finance, observability, logistics, analytics.
**Fails when:** density without hierarchy (everything same weight), tiny low-contrast text,
targets under 24 px, colour used decoratively.

## Experimental and creative (`experimental`)
**Essence:** the interface itself is expressive - for portfolios, art, culture, campaigns.
**Recipe:** oversized or variable type, unusual grids, scroll-driven or cursor-reactive motion,
custom cursors, WebGL - *with* conventional, accessible controls (nav, forms, links),
`prefers-reduced-motion` alternatives, and performance budgets.
**Fits:** portfolios, studios, launches, cultural institutions' campaigns.
**Fails when:** content becomes hard to find; scroll-jacking; motion causes discomfort; it is
applied to a product where users have tasks to finish.

## Persian modern (`persian-modern`)
A starting point for Persian/Arabic-script products (see `persian-rtl.md`): Vazirmatn (or
another quality Arabic-script face) with a Latin companion, line-height 1.7-1.9 for body text,
zero letter-spacing, logical properties, mirrored layout, Persian numerals where appropriate.
Combine with any other style for colour/shape.

---

## Choosing quickly

| Product | Usually start with | Often combined with |
|---|---|---|
| B2B SaaS app | corporate or minimal | data-dense for tables, dark-pro theme |
| Developer tool | minimal, dark-pro | swiss, neo-brutalist for marketing |
| Media / publishing | editorial | swiss |
| Luxury commerce | luxury | editorial |
| Mass-market commerce | corporate / scandinavian | bento for campaigns |
| Portfolio / studio | experimental, swiss | editorial |
| Native mobile app | platform (HIG / Material) | brand colour + type within platform rules |
| Persian-language product | persian-modern + any | - |
