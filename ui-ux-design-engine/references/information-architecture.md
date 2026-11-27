# Information architecture, flows and navigation

IA decides what exists, what it is called, where it lives and how people move between it.
Get it right before choosing colours: a beautiful screen on the wrong structure is still wrong.

## 1. Inventory first

1. **Object inventory.** List the nouns the product manages (from the data model, routes, API,
   copy): `Project`, `Invoice`, `Member`, `Order`. For each: attributes users scan, actions,
   states (draft/active/archived/error), relationships, volume (5 or 50 000?).
2. **Task inventory.** List verbs per user role: create, find, compare, approve, export.
   Mark frequency (daily / weekly / rare) and criticality (blocking / nice to have).
3. **Content inventory** for content sites: page types, counts, owners, update cadence,
   taxonomies (category, tag, author, region).

The object-oriented view (OOUX) prevents the most common SaaS mistake: navigation organised
around internal teams or features ("Insights", "Hub", "Center") instead of the things users
manage.

## 2. Structure patterns

| Pattern | Use when | Watch out for |
|---|---|---|
| Hierarchy (tree) | Most sites and apps; clear parent/child | Depth > 3 levels hides content; use hubs |
| Hub and spoke | Mobile apps, task launchers | Users must return to hub to switch task |
| Flat / dashboard | Few, equally important areas | Collapses when areas grow beyond ~7 |
| Sequential | Checkout, onboarding, wizards | Must allow back without data loss |
| Faceted | Catalogues, search, data tables | Facet counts, zero-result handling, URL state |
| Matrix / cross-linked | Docs, knowledge bases | Needs strong search and breadcrumbs |

Rules of thumb:
- Primary nav: 4-7 top-level items on desktop, up to 5 in a mobile tab bar. More than that
  means grouping or a different structure, not smaller text.
- Labels are the users' words, nouns for places ("Invoices"), verbs for actions ("Create
  invoice"). Avoid clever names. Test: could a new user predict what is behind the label?
- One canonical location per object; other places link to it.
- URL reflects structure and state (filters, tabs, pagination, selected item) so views are
  shareable and back/forward works.

## 3. Navigation architecture

Layers, from global to local:
1. **Global:** product switcher / logo-home, primary sections, search, account, help.
2. **Section/local:** sidebar or sub-tabs within a section.
3. **Contextual:** inline links, related items, "next step" calls to action.
4. **Utility:** settings, language, theme, notifications.
5. **Wayfinding:** page title that matches the nav label, breadcrumbs for depth ≥ 3, active state.

Choosing the primary pattern:

| Product | Desktop | Mobile |
|---|---|---|
| Marketing / corporate site | Top bar, 4-6 items, one CTA | Disclosure menu (full-height sheet), CTA kept visible |
| Editorial / news | Top bar + section row; mega-menu only for large taxonomies | Section scroller + menu |
| SaaS / admin with many areas | Collapsible left sidebar, grouped | Bottom tabs (≤5) or drawer + top bar |
| Data tool / IDE-like | Icon rail + panel, command palette | Usually not a mobile priority; provide read-only views |
| E-commerce | Category mega-menu, prominent search, cart | Search-first header, category drill-down, sticky cart |
| Native mobile | - | Platform tab bar / navigation bar (iOS) or navigation bar/rail (Android) |

Requirements regardless of pattern: visible current location, keyboard reachable in DOM order,
`<nav aria-label>` landmarks (distinct labels when there are several), skip link to main
content, consistent position across pages (WCAG 3.2.3 Consistent Navigation), help in a
consistent place (WCAG 2.2 SC 3.2.6).

## 4. User journeys and task flows

For each critical task write a flow before screens:

```
Trigger -> Entry point -> Steps (screen / decision / system response) -> Success state -> Next action
           Failure branches: validation error, permission denied, empty data, network error, timeout
```

Check every flow for:
- **Steps that can be removed** (ask only what is needed now; infer, default, or defer the rest).
- **Decision points** with no information to decide (show price, consequences, previews).
- **Dead ends**: empty states and errors must offer a way forward.
- **Re-entry**: can a user leave and resume (draft saving, deep links, "continue where you left off")?
- **Redundant entry** (WCAG 3.3.7): do not ask for the same information twice in a process.
- **Authentication friction** (WCAG 3.3.8): allow paste and password managers; no cognitive puzzles.

## 5. Content hierarchy

Per screen, rank content into:
1. **Primary** - what the user came for (the data, the product, the article, the form).
2. **Secondary** - supports decisions (filters, metadata, related actions).
3. **Tertiary** - available on demand (help, advanced settings, history).

Then map rank to visual weight (size, position, contrast, space). Exactly one primary action
per view region. If everything is emphasised, nothing is. Write the hierarchy as an ordered
list in the wireframe annotation; review screenshots against it.

## 6. Search and findability

- Provide search when content > ~50 items or users know what they want by name.
- Show recent and suggested queries, tolerate typos, highlight matches, scope selector when
  multiple object types exist, and a useful zero-result state (suggestions, clear filters).
- Filters: show applied filters as removable chips, keep counts, never reset on navigation back.

## 7. Validating IA without users

An agent can still apply evidence:
- **Card-sort proxy:** group objects by what users do together, not by database table.
- **Tree-test proxy:** for each top task, write the path a novice would guess; if two plausible
  paths exist, add cross-links or rename.
- **Label audit:** every label unique, specific, consistent across nav, titles, buttons, URLs.
- **Depth audit:** top tasks reachable in ≤ 3 interactions from the entry point.

Record these assumptions in the brief and recommend real tree tests / card sorts to the user
for high-stakes products.

## Deliverables

- Sitemap or app map (Mermaid `graph TD` or nested list), with object and role annotations.
- Task flows for the top 3-5 tasks including error branches.
- Navigation spec: items, grouping, order, labels, behaviour at each breakpoint.
- Per-screen content priority list (feeds the wireframes in `assets/wireframes/`).
