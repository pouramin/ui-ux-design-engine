# Assets

Reusable material. Load only what the task needs.

| Folder | Contents |
|---|---|
| `color-palettes/palettes.json` | 11 contrast-verified palettes with declared minimum-contrast pairs (verified by the test suite) |
| `typography-pairings/pairings.json` | 14 open-licence pairings with stacks, fit/avoid guidance, settings; includes Persian/Arabic |
| `visual-references/style-presets.json` | 20 style presets (token inputs + composition rules) used by `generate_tokens.py --preset` |
| `design-tokens/` | Example output of `generate_tokens.py --preset corporate --brand "#0f766e"`: DTCG 2025.10 JSON layers, CSS/SCSS/JS, contrast report |
| `component-library/` | Token-driven reference components (HTML/CSS/JS, APG keyboard models, LTR/RTL, light/dark) |
| `layout-templates/` | Landing page, analytics dashboard, editorial article, Persian RTL checkout |
| `wireframes/` | Low-fi wireframe kit, annotated example, text wireframe templates |
| `evaluation-rubrics/` | 18-criterion rubric and assessment template for `generate_report.py` |
| `checklists/` | Pre-delivery, design review, manual accessibility, RTL/Persian |

The component library and layout templates load `design-tokens/tokens.css`. To preview with
the tools, serve from this folder so relative paths resolve:

```bash
UIUX_SERVE_ROOT=assets node scripts/capture_screenshots.js assets/layout-templates/dashboard.html
```

All of them were rendered and checked with this skill's tools (axe-core, responsive, interaction
and RTL checks: no critical/major/minor findings at release; see `VALIDATION_REPORT.md`). They show structure and
behaviour - restyle them to the product's direction rather than shipping their look.

Licences: code and content MIT (see `LICENSE`); Vazirmatn font SIL OFL 1.1
(`layout-templates/fonts/Vazirmatn-OFL.txt`).
