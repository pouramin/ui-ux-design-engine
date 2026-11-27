# Example 1 - Auditing a poorly designed page

Fixture: `tests/fixtures/poorly-designed/index.html` - a deliberately generic "AI startup"
landing page (purple gradients, glass cards, emoji icons, lorem ipsum, removed focus outlines).
Workflow: `workflows/visual-audit.md`.

## 1. Static evidence

```bash
python3 scripts/audit_design.py tests/fixtures/poorly-designed/ --json --out /tmp/audit.json
```
Abridged output:
```
Design audit: 1 files, 121 declarations, 37 literal colours, 17 font sizes, RTL project: no
MAJOR    A11Y05  Focus indicator removed [WCAG 2.4.7, 2.4.11]  x1
         - index.html:32  button:focus { outline: none }
MAJOR    A11Y07  Motion without reduced-motion support  x2
MAJOR    AG07    Placeholder content  x9          (lorem ipsum, dolor sit amet …)
MAJOR    DS01    Hard-coded colour sprawl  x37
MAJOR    DS02    Font-size sprawl  x17            (11px … 15.5px … 63px)
MINOR    A11Y11  Skipped heading level  x1        (h1 -> h3)
MINOR    AG01    Default purple/blue gradient (contextual)  x3
…
Summary: 0 critical, 5 major, 17 minor, 4 info
```
`AG*` (anti-generic) findings are *contextual*: they become problems only when the art
direction doesn't justify them. Here the brief is "B2B analytics for logistics managers" - the
purple glow aesthetic has no basis, so they stand.

## 2. Rendered checks

```bash
node scripts/capture_screenshots.js tests/fixtures/poorly-designed/index.html --viewports 375,1280 --out-dir /tmp/poor
node scripts/check_accessibility.js tests/fixtures/poorly-designed/index.html --out /tmp/a11y.json
node scripts/check_responsive.js tests/fixtures/poorly-designed/index.html --annotate --out /tmp/resp.json
```
```
MAJOR  axe:color-contrast   Elements must meet minimum color contrast ratio thresholds [WCAG 1.4.3]
MAJOR  horizontal-overflow  Horizontal overflow @ 320x568 [WCAG 1.4.10]  x4
MINOR  small-text           Text below 12px @ 320x568  x22
```
Contrast fix for the grey body text, measured:
```bash
python3 scripts/check_contrast.py suggest "#9ca3af" "#ffffff" --target 4.5
#9ca3af on #ffffff: 2.54:1 -> #6f7681 gives 4.58:1
```

## 3. Visual judgement (from the screenshots)

Written into `assessment.json` (see `assessment-example.json`), e.g.:

- **visual-hierarchy - 1**: the hero gradient, three glowing badges and the emoji row compete;
  the CTA is the fourth most prominent element at 1280 px. *Fix:* single flat background, one
  primary CTA, remove decorative badges.
- **originality - 1**: centred hero + gradient text + three identical glass feature cards is the
  template stack described in `references/anti-ai-aesthetics.md`; swap test fails.
- **typography - 1**: 17 sizes with no scale, 15.5 px body. *Fix:* 1.25 scale from 16 px, 5 roles.

## 4. Report

```bash
python3 scripts/generate_report.py --input /tmp/audit.json /tmp/a11y.json /tmp/resp.json \
    --assessment examples/assessment-example.json --out /tmp/review.md --title "Landing page audit"
```
The report lists deterministic results per tool, then the judged criteria with evidence. It
computes no overall score. Prioritised recommendations: restore focus styles and contrast
(accessibility blockers) → tokens and type scale (system) → hero and feature section
restructure (hierarchy, originality) → real content.
