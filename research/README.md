# research/

Tools and data behind `references/market-patterns.md`: measured design facts from public WordPress
theme demos (Persian/RTL and English). Not part of the skill (no tokens spent when the skill runs).

## What was studied

| Source | Demos measured | Notes |
|---|---|---|
| Zhaket (zhaket.com) | 11 | Persian; demo links from each theme's `/demo` page |
| rtl-theme.com | 56 | Persian; preview wrappers on `rtlr.ir` give the vendor demo URL |
| Envato Elements (elements.envato.com) | 83 | English; each item page links the vendor's live preview |

146 pages measured, of which 100 were real theme demos after dropping vendor landing pages (46) and
failed captures. ThemeForest was **not** studied: its live demos are only reachable through a path its
`robots.txt` disallows.

## Tools

```bash
node research/collect_zhaket.js 2 > research/zhaket/targets.json
node research/collect_rtltheme.js 3 2 > research/rtltheme/targets.json
node research/collect_envato.js 12 > research/envato/targets.json
node research/study_site.js research/zhaket/targets.json research/zhaket/out   # STUDY_LIGHT=1 skips extra screenshots
node research/analyze.js fa=research/rtltheme/out/results.json en=research/envato/out/results.json
```

`study_site.js` loads each demo at 1280 and 375 px and records computed-style facts (colours weighted by
area, fonts, type sizes, radius, shadows, section spacing, container width, gradients, rough contrast,
phone overflow). It records observations only: no page content, images or code are kept.

## Conduct

- One request at a time with a pause; public pages only; no login, no downloads, no CAPTCHA handling.
- Each demo host's `robots.txt` is checked and a host that disallows everything is skipped.
- Screenshots are taken for analysis and are **not** committed (they are other people's designs).

## Limits

- Home page only, one run, 2-4 demos per product type: indicative, not statistics.
- Marketplace themes are mass-market: the data shows what is common, not what is best.
- The "demo vs vendor landing page" label and the contrast share are heuristics; some captures were
  error pages and were dropped by document height.
- Contrast over images and gradients is skipped, so the contrast share is a floor.
