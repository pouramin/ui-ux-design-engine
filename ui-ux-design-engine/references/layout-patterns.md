# Layout patterns and wireframing

Layouts come from content and tasks. The patterns below are starting structures with the
reasoning attached, so you can depart from them deliberately. Wireframe templates for each are
in `assets/wireframes/` and runnable HTML layout templates in `assets/layout-templates/`.

## 1. Grid systems

| Grid | Use |
|---|---|
| 12-column (desktop), 8 (tablet), 4 (mobile) | General purpose, divisible by 2/3/4/6 |
| Asymmetric (e.g. 5+7, 3+9 or 1/3 + 2/3) | Editorial, Swiss, marketing with tension |
| Modular (rows + columns) | Bento, galleries, dashboards |
| Baseline / 4 px vertical | Typographic rhythm (approximate on the web) |
| Content-out (`minmax(0, 65ch)` with breakout) | Articles, docs |
| Fixed panels + fluid main | Apps (sidebar 240-280 px, inspector 280-360 px) |

```css
/* content-out article grid with full-bleed breakouts (works in LTR and RTL) */
.article { display: grid; grid-template-columns:
  [full-start] minmax(1rem, 1fr) [content-start] minmax(0, 68ch) [content-end] minmax(1rem, 1fr) [full-end]; }
.article > * { grid-column: content; }
.article > .bleed { grid-column: full; }
```

Gutters scale with viewport (16 → 24 → 32 px). Max content width for marketing 1200-1440 px;
for reading 65-75 ch; apps usually fluid with a sensible max for forms (~640-720 px).

## 2. Process: structure before style

1. **Content priority list** per screen (from IA).
2. **Low-fidelity wireframe**: boxes and real-ish labels, no colour, greyscale only. Use the
   ASCII/Markdown or HTML wireframe kit in `assets/wireframes/` - render it and screenshot it so
   the user can react to structure first.
3. **Annotate**: hierarchy order, behaviour (sticky, collapsible), breakpoints, states, data
   source, empty/error states.
4. **High-fidelity spec**: tokens applied, real content, component variants named, spacing
   values noted. For complex projects produce an HTML hi-fi page using the project's tokens and
   screenshot it at the gate viewports.
5. Only then implement in the target stack (or implement the hi-fi directly if it *is* the
   target stack).

## 3. Patterns by product type

### Landing page / marketing
Sections derive from the visitor's questions, in order: *What is it? Is it for me? Why is it
better? Can I trust it? What does it cost? What do I do now?*
- Hero: specific headline (outcome + audience), supporting line, one primary CTA, *proof*
  (product visual, real metric, demo) - not abstract blobs.
- Then: problem → how it works (3-4 steps with real UI) → key capabilities (vary layout:
  alternating media/text, bento, comparison) → proof (named testimonials, logos with permission,
  case metrics) → pricing or next step → FAQ → final CTA → footer.
- Vary section composition; alternate density; keep one visual signature throughout.
- Avoid: centred hero + gradient + 3 identical feature cards + logo cloud + identical CTA band
  (the "template" stack).

### Corporate website
Audience routing matters (customers, investors, candidates, press): clear top nav, strong
search, about/leadership, news, contact with real addresses. Credibility via real photography,
facts, and accessibility compliance (often legally required for public bodies).

### Editorial / news
Homepage as a hierarchy of stories: lead story (large), secondary (medium), rivers/lists.
Section fronts, article template with readable measure, bylines, dates, related content,
ads/slots planned into the grid (not bolted on). Strong typographic hierarchy, rules, minimal
cards.

### Portfolio
Work first: large, well-cropped project imagery, short context, role, outcome. Case-study
template: challenge → approach → result, with process artefacts. Personal identity through type
and layout, not decoration.

### E-commerce (listing)
Header: search-first, categories, account, cart with count. Listing: filters (left rail on
desktop, sheet on mobile), sort, result count, product grid (2 columns mobile, 3-5 desktop),
consistent image ratio, price (with sale and unit price where required), rating with count,
quick add only if variants allow. Pagination or "load more" with URL state.

### Product detail page
Above the fold: gallery (zoom, consistent ratio), title, price, variant selection (visible
options, availability per option), quantity, primary "Add to cart", delivery/returns summary.
Below: description, specifications table, reviews (real, with distribution), related items.
Sticky add-to-cart on mobile once the main button scrolls out.

### Checkout
Distraction-free (minimal header/footer), guest checkout, steps: contact → delivery → payment →
review, order summary always visible (collapsible on mobile), address autocomplete,
inline validation, trust cues near payment, totals including tax/shipping before the final
button, clear error recovery.

### SaaS application
App shell: global nav (sidebar or top), page header (title, primary action, secondary actions,
tabs/filters), content (table/list/board/detail), optional inspector panel. List → detail
patterns: split view on wide screens, full-page detail on mobile. Settings in a separate area
with sub-navigation.

### Analytics dashboard
Start from decisions: what question does each panel answer, for whom, how often? Layout:
filters/time range at top (global), KPI row with comparison and sparkline (3-5 KPIs, not 12),
primary chart (largest), secondary breakdowns, detail table. Make panels link to underlying
data. Avoid equal-sized card mosaics of unrelated metrics. See `data-visualization.md`.

### Administrative panel / CMS / CRM
High-density tables with saved views, bulk actions, column chooser, inline edit where safe;
record pages with summary header (status, owner, key fields), activity timeline, related records,
and tabs for secondary information. CMS: content list + editor with preview, autosave, revision
history, publishing workflow states. CRM: pipeline board + list toggle, quick logging of calls
and notes, keyboard shortcuts.

### Mobile application
Thumb zone: primary actions at the bottom; tab bar for 3-5 top destinations; navigation stack
with back; sheets for secondary tasks; respect safe areas; large titles that collapse on scroll
(iOS) or top app bars (Material). One primary task per screen.

### Desktop application
Menu bar / command palette, multi-pane resizable layouts, keyboard-first, toolbars with
tooltips, native window controls and drag regions, high density with clear focus states;
follow the OS HIG (macOS, Windows Fluent, GNOME/KDE).

## 4. Breakpoint behaviour per pattern

Write it explicitly for each layout:

| Region | ≤ 599 px | 600-1023 px | ≥ 1024 px |
|---|---|---|---|
| Primary nav | Menu button + sheet / bottom tabs | Rail or condensed top bar | Full sidebar / top bar |
| Filters | Sheet with apply button | Collapsible panel | Persistent rail |
| Data table | Card list or priority columns + horizontal scroll | Fewer columns | Full table |
| Detail | Full screen | Full screen or split | Split view |
| Inspector | Sheet | Drawer | Persistent panel |

## 5. Anti-patterns

- Same layout template for unrelated products.
- Everything centred; no alignment axis.
- Sections that only differ in colour.
- Hero that pushes all content below the fold on laptops (check at 1280×720/1366×768).
- Dashboards built from identical "stat cards" with no hierarchy.
- Sidebars on marketing sites; mega-menus for 6 links.
