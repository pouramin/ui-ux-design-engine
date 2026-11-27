# Tidewatch landing page - design notes

## Brief (understand)
- **Product:** berth-booking and billing software for small marinas (20-150 berths).
- **Users who read this page:** harbour masters / marina owners (buyers, 40-65, practical,
  time-poor, currently on paper charts + spreadsheets + a card reader). Secondary: the boater
  who will use the booking page (not the audience of this page).
- **Primary task:** understand in 10 seconds *what it does for my berth chart*, then book a
  walkthrough. Success = click on the single CTA.
- **Constraints:** one self-contained HTML file, no webfont downloads, WCAG 2.2 AA target,
  light + dark, 320-1920 px.
- **Content honesty:** no customer logos, user counts, testimonials or prices were supplied, so
  none are invented. The berth chart is labelled sample data. Copy is draft product copy.

## Direction board - "Harbour master's log"
- **Attributes (tensions):** precise but warm, practical but not corporate.
- **Reference & what to take:** printed tide tables (ruled columns, tabular figures, small
  annotations) and Admiralty chart legends (a key explaining symbols).
- **Signature move:** the berth chart itself is the hero; hairline-ruled sections with
  monospace margin annotations ("§ 02 / Billing") echo a log book.
- **Type:** serif display (Newsreader -> Georgia fallback), Public Sans -> system-ui text,
  monospace for berth ids. Scale from generated tokens (editorial preset, 1.25 ratio).
- **Colour:** neutral-first; one brand (harbour teal #0b5f7a, anchored at brand.700); the
  warning amber is the only signal colour and appears only where money is overdue.
- **Shape:** 2-4 px radii, hairlines, no shadows (tonal surfaces).
- **Anti-goals:** no centred gradient hero, no icon-card grid, no "trusted by" row, no
  emoji icons, no invented numbers.

## System
Tokens: `python scripts/generate_tokens.py --preset editorial --brand "#0b5f7a" --name tidewatch`
(62/62 contrast checks pass, light and dark). All colour/space/type in `index.src.html` comes
from those tokens; `index.html` is built by inlining them (`showcase/_tools/build.py`).
