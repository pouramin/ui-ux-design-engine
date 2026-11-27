# Data visualisation

Charts exist to answer questions. Start from the question, not the chart type.

## 1. Question → form

| Question | Form | Avoid |
|---|---|---|
| How does X change over time? | Line (continuous), column (discrete periods), area for cumulative | Pie, 3D |
| How do categories compare? | Horizontal bar (sorted), dot plot | Pie with > 3 slices, radar |
| What is the part-to-whole? | Stacked bar (100 %), single bar, treemap; pie/donut only for 2-3 parts | Many-slice pies |
| What is the distribution? | Histogram, box plot, strip/beeswarm | Bar of averages alone |
| Is there a relationship? | Scatter (with trend line if justified), bubble sparingly | Dual-axis lines (misleading) |
| How is it geographic? | Choropleth (normalised rates), symbol map for counts | Choropleth of raw counts |
| What is the single number? | KPI tile: value, unit, comparison (Δ vs. period), sparkline | Gauges |
| Where are the outliers/exceptions? | Table with conditional formatting, highlighted marks | Decoration |
| What is the flow/sequence? | Funnel (bar form), Sankey for complex flows | |

## 2. Honesty

- Bar/column axes start at zero. Line charts may zoom the y-axis, labelled clearly.
- Consistent scales across small multiples; same colours for same series across charts.
- Show uncertainty (ranges, confidence bands) where it exists; show n.
- Normalise when comparing populations (per capita, rates).
- **Never fabricate or decorate with fake data.** Placeholder charts in designs must be labelled
  "sample data" and replaced before release. A dashboard without real data should show a
  well-designed empty state, not invented trends.

## 3. Visual encoding and design

- Encode the most important comparison with position/length (most accurate), then
  angle/area, then colour intensity.
- Direct labelling over legends where possible; label the last point of lines.
- Remove chart junk: heavy gridlines, borders, 3D, shadows, gradients on bars. Gridlines light
  (but meaningful lines ≥ 3:1 per SC 1.4.11 if needed to read values).
- Titles that state the insight ("Sign-ups doubled after the March launch") with a subtitle
  stating the metric and period.
- Typography: tabular numerals, consistent formatting (thousand separators per locale, units,
  abbreviations like 1.2 k / 3.4 M consistently).
- Annotate events (launches, incidents) on time series.

## 4. Colour for data

- **Categorical**: ≤ 6-8 distinguishable hues; beyond that, group "Other" or use small multiples.
  Check with `python3 scripts/check_contrast.py palette ... --background <surface>` (CVD
  distance + 3:1 against the background for marks).
- **Sequential**: one hue (or perceptually uniform multi-hue like viridis), light = low.
- **Diverging**: two hues around a meaningful midpoint (zero, target, average).
- **Highlight**: grey everything, colour the one series that matters.
- Status colours (red/green) only for status; never as categorical colours.
- Design dark-theme chart palettes separately (raise lightness, lower chroma).

## 5. Interaction

- Tooltips on hover *and* focus/tap; crosshair for time series; tooltips show exact values with
  units and dates.
- Filtering, brushing, zoom with clear reset.
- Click-through to the underlying records.
- Responsive: fewer ticks, abbreviated labels, horizontal bars instead of columns, small
  multiples stacked; don't just shrink.

## 6. Accessible charts

Automated tools cannot judge chart accessibility; do the following and verify manually:
- Text alternative: a concise summary of the insight (`<figure>` + `<figcaption>`, or
  `aria-describedby` to a summary) **and** access to the data (a table, toggle, or download).
- SVG charts: `role="img"` + `<title>`/`aria-label` for simple charts; for interactive charts,
  make data points focusable with names ("March 2026: 1 240 sign-ups"), arrow-key navigation.
- Do not rely on colour: patterns, markers, direct labels, dashed vs. solid lines.
- Non-text contrast 3:1 for marks and meaningful lines against the background and neighbours
  where needed to distinguish.
- Respect reduced motion: no animated entrances, or minimal.
- RTL: mirror the time axis direction and axis position per bidi conventions where appropriate,
  but keep numerals and units in their natural order; test with real content (see `persian-rtl.md`).

## 7. Dashboards

- Each panel answers a named question; group by decision, not by data source.
- Hierarchy: 3-5 KPIs, one primary chart, supporting breakdowns, a detail table.
- Comparisons always (vs. previous period, target, benchmark) - a lone number is not insight.
- Consistent time range control at the top; show data freshness ("Updated 5 min ago").
- States: loading skeletons per panel, partial data, error per panel with retry, no-data.

## 8. Implementation notes

Library-agnostic: SVG (D3, Observable Plot, Vega-Lite, Recharts, Chart.js with
accessibility plugins, ECharts with `aria` option), Canvas/WebGL for > ~10 k marks (provide a
table alternative). Server-render static charts when interaction is not needed. Set explicit
dimensions or aspect-ratio to avoid layout shift.
