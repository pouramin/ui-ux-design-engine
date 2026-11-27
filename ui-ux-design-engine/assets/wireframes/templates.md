# Text wireframe templates

Copy, replace the bracketed content with real content, number priorities, annotate. Use them
in chat or in `DESIGN.md` to agree on structure before visual work.

## Marketing landing page

```
┌───────────────────────────────────────────────────────────────┐
│ Logo   Product  Pricing  Customers  Docs          [Sign in] [CTA] │
├───────────────────────────────────────────────────────────────┤
│ (1) [Specific outcome headline for <audience>]   │ (2) Real product │
│     [One sentence: what it is + how it differs]  │     visual / demo │
│     [Primary CTA]  [secondary text link]         │                   │
├───────────────────────────────────────────────────────────────┤
│ (3) How it works: 01 ─ 02 ─ 03  (each with real UI crop)          │
├───────────────────────────────────────────────────────────────┤
│ (4) Capability A  text | evidence      (alternate sides)          │
│     Capability B  evidence | text                                  │
├───────────────────────────────────────────────────────────────┤
│ (5) Proof: named quote / case metric / permitted logos             │
│ (6) Pricing (2-4 plans, recommended explained)  (7) FAQ  (8) CTA   │
└───────────────────────────────────────────────────────────────┘
Mobile: hero visual below CTA; nav → menu sheet; CTA stays in header.
```

## SaaS list → detail

```
┌ Sidebar ─┬ Page header: (1) Title · count · [Primary action] [⋯] ──────┐
│ Section  │ (2) Filters/search · saved views              [Columns]     │
│ Section  ├──────────────────────────────────────────────────────────────┤
│  • Item  │ (3) Table: ☐ | Name | Owner | Status | Updated | Amount(end) │
│  • Item  │     row → opens detail (split view ≥1280, page <1280)        │
│          │ Bulk bar on selection · Pagination "1-25 of 1 240"          │
└──────────┴──────────────────────────────────────────────────────────────┘
States: loading skeleton rows · empty (first use / no results) · error + retry · no permission
```

## Analytics dashboard

```
Title · data freshness · [Time range ▾] [Compare to ▾]
(1) KPI  KPI  KPI        ← each: value · Δ vs comparison · target
(2) Primary chart answering the main question (title = insight)
(3) Breakdown A   (3) Breakdown B        ← what explains the change?
(4) Detail table (links to records)
```

## Product detail page (e-commerce)

```
Breadcrumbs
(1) Gallery (zoom, thumbnails)   │ (2) Title · rating(count) · price (unit price)
                                 │ (3) Variant selectors (visible options, stock per option)
                                 │ (4) Qty · [Add to cart] · delivery/returns summary
(5) Description · Specifications table · Reviews (distribution) · Related
Mobile: gallery swipe + dots; sticky "Add to cart" after main button scrolls away.
```

## Checkout

```
Minimal header (logo, secure)                     Steps: Contact › Delivery › Payment › Review
(1) Form (single column, grouped fieldsets)  │ (2) Order summary (sticky; collapsible on mobile)
    guest checkout, autocomplete, inline     │     items, subtotal, shipping, tax, total
    validation, error summary                │     [Pay €84.20]  trust/returns note
```

## Settings

```
Settings nav (Profile, Notifications, Billing, Security, Danger zone)
Section: heading · description
  Label ─ description ─────────────────────── control
Save model: autosave with toast OR sticky save bar (pick one)
Danger zone separated; destructive actions confirmed with consequences named.
```

## Mobile app screen

```
┌ Status bar / safe area ┐
│ Large title      [+]   │
│ Search                 │
│ (1) List of items      │
│     ...                │
│ (primary action in     │
│  thumb zone if FAB)    │
├ Tab bar (3-5)  ─────────┤
└ Home indicator / safe ─┘
```

## RTL note

Mirror every diagram horizontally for RTL locales: sidebar on the right, primary title at the
right, "next" arrows pointing left. Numbers, codes and Latin brand names keep LTR order.
