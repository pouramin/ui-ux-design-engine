# Example 2 - From a brand colour to a validated token system

Brief: a regional insurer, brand teal `#0f766e`, modern corporate direction, light and dark.

## Generate

```bash
python3 scripts/generate_tokens.py --preset corporate --brand "#0f766e" --name example --out assets/design-tokens
```
```
Generated 9 files in assets/design-tokens/ for 'example' (brand #0f766e anchored at brand.600).
Contrast checks: 74/74 pass.
```
The result is committed in `assets/design-tokens/` as a reference:

| File | Purpose |
|---|---|
| `tokens.primitives.json` | OKLCH ramps (neutral, brand, status), type scale, spacing, radii, durations, easings… |
| `tokens.semantic.json` | Theme-independent roles: `type.*`, `layout.*`, `control.*`, `motion.*` |
| `tokens.theme.light.json` / `.dark.json` | Colour roles + elevation per theme (aliases only) |
| `tokens.css` | Custom properties; `[data-theme]` and `prefers-color-scheme` switching; reduced-motion overrides |
| `_tokens.scss`, `tokens.js`, `tokens.flat.json` | Other consumers |
| `contrast-report.json` | Every semantic text/UI pair, measured per theme |

## Validate

```bash
python3 scripts/validate_tokens.py assets/design-tokens/tokens.primitives.json \
  assets/design-tokens/tokens.semantic.json assets/design-tokens/tokens.theme.light.json \
  --auto-contrast --require-aliases color.text --strict
```
```
Validated 238 tokens from 3 file(s).
Contrast pairs: 9/9 pass.
Result: VALID (0 errors, 0 warnings)
```

## A lesson from rendering

The generator guarantees `text.secondary` on `bg.canvas` and `bg.surface`. When the component
library put secondary text on `bg.subtle` (table headers, sidebar), axe reported 4.21:1. Token
contrast reports only cover the pairs they define - **render real components and run
`check_accessibility.js`** to catch pairings nobody declared. The fix was to use the surface
background for those regions, not to weaken the check.

## Wire into a stack

Plain CSS:
```html
<link rel="stylesheet" href="/tokens/tokens.css">
<button style="background: var(--color-accent-default); color: var(--color-text-on-accent)">Save</button>
```

Tailwind CSS v4 (CSS-first config) - map roles, not ramps:
```css
@import "tailwindcss";
@import "./tokens/tokens.css";
@theme inline {
  --color-canvas: var(--color-bg-canvas);
  --color-surface: var(--color-bg-surface);
  --color-fg: var(--color-text-primary);
  --color-fg-muted: var(--color-text-secondary);
  --color-accent: var(--color-accent-default);
  --color-on-accent: var(--color-text-on-accent);
  --radius-control: var(--radius-md);
}
```
(`inline` makes utilities reference the variables, so theme switching keeps working.)

WordPress block theme - expose the roles as presets in `theme.json`:
```json
{ "version": 3, "settings": { "color": { "palette": [
  { "slug": "canvas", "name": "Canvas", "color": "var(--color-bg-canvas)" },
  { "slug": "text", "name": "Text", "color": "var(--color-text-primary)" },
  { "slug": "accent", "name": "Accent", "color": "var(--color-accent-default)" } ] } } }
```
and enqueue `tokens.css` in `functions.php` with `wp_enqueue_style`.

Native apps: feed the DTCG JSON to Style Dictionary v4 (DTCG-aware) with iOS/Android/Compose
/Flutter formats.
