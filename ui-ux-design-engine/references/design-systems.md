# Design system engineering

A design system is the set of decisions (tokens), building blocks (components), rules
(guidelines) and evidence (docs, tests) that keep a product consistent as it grows.

## 1. Token architecture

Three layers; each layer may only reference the one below it.

```
primitive   color.teal.600 = oklch(0.53 0.10 190)      raw values, named by what they ARE
semantic    color.accent.default = {color.teal.600}    roles, named by what they DO (per theme)
component   button.primary.bg = {color.accent.default} optional; only for components that need overrides
```

- Components consume **semantic** tokens (or component tokens). Never primitives directly -
  otherwise theming and dark mode break.
- Name semantic tokens by role and state: `color.text.primary|secondary|disabled|inverse|link`,
  `color.bg.canvas|surface|raised|sunken|overlay`, `color.border.default|strong|focus`,
  `color.accent.default|hover|active|subtle|on`, `color.danger.text|bg|border|on`, ...
- Keep the semantic set small and complete. If a designer needs a new role, add it; do not let
  components reach for primitives.

## 2. Format: DTCG

Store tokens in the **Design Tokens Community Group Format** (stable version 2025.10,
designtokens.org): JSON objects with `$value`, `$type`, `$description`, optional
`$deprecated` and `$extensions`; aliases as `"{color.teal.600}"`. Supported types include
`color`, `dimension`, `fontFamily`, `fontWeight`, `duration`, `cubicBezier`, `number`, and
composites `typography`, `shadow`, `border`, `transition`, `gradient`, `strokeStyle`.

```json
{
  "color": {
    "$type": "color",
    "teal": { "600": { "$value": { "colorSpace": "oklch", "components": [0.53, 0.10, 190], "hex": "#0f766e" } } },
    "accent": { "default": { "$value": "{color.teal.600}", "$description": "Primary interactive colour" } }
  }
}
```

Tooling interoperability: Style Dictionary (v4+), Tokens Studio and Figma variables exports
can consume/produce DTCG. Export CSS custom properties for the web, and platform formats
(Swift, Android XML/Compose, Flutter) via Style Dictionary when native apps share the system.

Tools in this skill:
- `python3 scripts/generate_tokens.py --brand "#0f766e" --preset corporate --out tokens/`
  → primitives, semantic, light/dark themes, CSS/SCSS/JS, flat JSON, contrast report.
- `python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json tokens/tokens.theme.light.json --auto-contrast --require-aliases color.text`
  → structure, types, aliases, cycles, layering and contrast checks.

Example output for reference: `assets/design-tokens/`.

## 3. Foundations checklist

| Foundation | Decide | Typical values |
|---|---|---|
| Colour | Neutral + brand + status ramps; roles per theme | 11-step ramps 50-950 |
| Typography | Families, scale, roles (display/heading/title/body/label/caption/code), line heights | See `typography.md` |
| Spacing | Base unit and scale | 4 px base: 0, 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128 |
| Layout | Breakpoints, columns, gutters, max widths, container queries | See `layout-patterns.md` |
| Radius | Scale + rule for nesting | none, 2, 4, 6, 8, 12, 16, 24, full |
| Borders | Widths and styles | 1 px default, 2 px focus/strong |
| Elevation | 3-5 levels with meaning | 0 flat, 1 raised (cards), 2 dropdowns/popovers, 3 dialogs, 4 toasts |
| Motion | Durations, easings, roles | See `motion-design.md` |
| Iconography | Library, grid, stroke, sizes | 16/20/24 px, consistent stroke |
| Sizing | Control heights per density | 32 / 40 / 48 px (sm/md/lg); touch ≥ 44 |
| Z-index | Named layers, not arbitrary numbers | base, dropdown, sticky, overlay, modal, toast, tooltip |
| Focus | Ring width, offset, colour per theme | 2 px solid + 2 px offset, ≥ 3:1 |

## 4. Interaction states as tokens

Define states once and apply consistently:
- **Hover**: slight surface change (e.g. `color-mix(in oklch, var(--accent) 90%, black)` or a
  state layer at 8 % opacity).
- **Pressed/active**: stronger change (12 %), no layout shift.
- **Focus-visible**: ring token, never removed without replacement.
- **Selected**: accent-subtle background + accent text/indicator.
- **Disabled**: reduced contrast *and* `cursor: not-allowed` / no hover; keep label legible;
  prefer explaining why it is disabled.
- **Invalid**: danger border + message + icon (not colour alone).

## 5. Themes

- Light and dark themes map the same semantic names to different primitives.
- Additional themes (high contrast, brand B, seasonal) change only the mapping or brand layer.
- Implement with `:root[data-theme="dark"]` plus `@media (prefers-color-scheme: dark)` default;
  set `color-scheme`. Example in `assets/design-tokens/tokens.css`.
- `forced-colors: active` (Windows High Contrast): rely on system colours; ensure borders exist
  on controls (they replace backgrounds); do not hide focus with `outline: none`.

## 6. Components

A component spec includes: purpose, anatomy, variants (by intent and size, not by colour),
states, content rules (label length, truncation), behaviour (keyboard, focus, responsive),
accessibility semantics, tokens used, do/don't. See `component-patterns.md` and the
token-driven reference implementations in `assets/component-library/`.

Variant discipline: buttons need *primary, secondary, tertiary/ghost, danger* and *sm/md/lg* -
not "blue, green, purple". Every new variant needs a use case that existing ones cannot serve.

## 7. Working with an existing system

Before adding anything:
1. **Inventory**: find token files (`tokens.json`, `theme.ts`, `tailwind.config.*`,
   `@theme` blocks in Tailwind v4 CSS, `:root` custom properties, SCSS variables, MUI/Chakra/
   Mantine themes, WordPress `theme.json`, Android `themes.xml`, iOS asset catalogs, Flutter
   `ThemeData`).
2. **Measure drift**: `python3 scripts/audit_design.py src/` counts unique colours, font sizes,
   radii, shadows and off-scale spacing, with file evidence.
3. **Map** the existing values onto roles (which grey is "secondary text"?). Consolidate only if
   asked or as part of a redesign - otherwise use the closest existing token.
4. **Extend** using the system's own conventions (naming, file location, format).
5. Never silently rename tokens - other code and other repos may depend on them; deprecate with
   `$deprecated` and alias to the new token.

Framework notes:
- **Tailwind CSS v4**: tokens live in CSS via `@theme { --color-brand-600: ...; }`; utilities
  are generated from them. v3 projects use `tailwind.config.js` `theme.extend`.
- **WordPress block themes**: `theme.json` (`settings.color.palette`, `settings.typography`,
  `settings.spacing.spacingSizes`, `styles`) generates `--wp--preset--*` custom properties;
  extend it instead of hard-coding CSS.
- **CSS-in-JS / component libraries**: extend the library theme object, don't override
  components with one-off styles.

## 8. Governance

- Document in `DESIGN.md`: direction board, token tables, component usage, do/don't screenshots.
- Lint: stylelint rules (e.g. disallow raw hex outside token files), `audit_design.py --fail-on major` in CI.
- Version tokens (semver); changelog for breaking changes.
- Visual regression for core components (`visual_regression.js`) on a fixtures page.
