# Workflow: create or extend a design system

Reference: `references/design-systems.md`, `references/color-theory.md`,
`references/typography.md`, `references/motion-design.md`.

## A. New system

1. **Inputs** - direction board (or brand guidelines), platforms (web, iOS, Android, desktop),
   locales/scripts, density needs, themes required (light, dark, high-contrast, brands).
2. **Generate a first token set**
   ```bash
   python3 scripts/generate_tokens.py --list-presets
   python3 scripts/generate_tokens.py --preset <id> --brand "#hex" --name <product> \
       --density comfortable --radius 6 --motion standard --out tokens/
   ```
   Or write a config (`--config tokens.config.json`) for neutral hue, status colours, canvas tint,
   font stacks, scale ratio, base size, script. Outputs: DTCG primitives / semantic / light / dark,
   `tokens.css`, `tokens.scss`, `tokens.js`, `tokens.flat.*.json`, `contrast-report.json`.
3. **Review** - open `contrast-report.json`: every semantic text/UI pair measured per theme.
   Any reported failure needs a decision (adjust brand step, change role mapping). Render the
   token preview: `assets/component-library/index.html` with your `tokens.css` linked, screenshot
   light/dark, inspect.
4. **Refine by hand** where the direction needs it (display font, specific radii, shadow
   character). Edit the DTCG JSON, not the generated CSS.
5. **Validate**
   ```bash
   python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json \
       tokens/tokens.theme.light.json --auto-contrast --require-aliases color.text --strict
   python3 scripts/validate_tokens.py tokens/tokens.primitives.json tokens/tokens.semantic.json \
       tokens/tokens.theme.dark.json --auto-contrast
   ```
   Fix every error; consider warnings.
6. **Export** for each platform: CSS custom properties are generated; for native platforms or
   other build pipelines feed the DTCG JSON to Style Dictionary v4+ (DTCG-aware).
7. **Components** - specify and build the core set (`component-design.md`): button, input,
   select, checkbox/radio/switch, link, card, table, dialog, menu, tabs, toast, tooltip,
   navigation. Each consumes semantic tokens only.
8. **Document** - `DESIGN.md` with principles, token tables (generated), usage do/don't with
   screenshots, contribution rules.
9. **Guard** - add `validate_tokens.py` and `audit_design.py --fail-on major` to CI; visual
   regression on a components page.

## B. Extending an existing system

1. Locate and read the system (tokens, theme, components, docs). Run
   `python3 scripts/audit_design.py src/` to see real usage and drift.
2. If tokens exist in DTCG or convertible JSON, validate them as-is to know the starting state.
3. Add new tokens in the same file/format/naming. New semantic roles alias existing primitives
   when possible. Never rename or delete tokens in use - deprecate with `$deprecated` and an
   alias.
4. New themes (e.g. dark): map existing roles to primitives; generate a reference with
   `generate_tokens.py --brand <existing accent>` to borrow measured mappings, then translate to
   the project's naming.
5. Verify contrast for every new role/theme (`--auto-contrast` or a `--pairs` file:
   `[{"fg":"color.text.primary","bg":"color.bg.canvas","min":4.5}]` - see
   `tests/fixtures/tokens/pairs.json`).
6. Screenshot affected components in all themes; compare with `visual_regression.js`.

## Exit criteria

- Validation passes (no errors), contrast pairs pass or are documented exceptions.
- Components render correctly in every theme and direction (screenshots inspected).
- No component references primitives directly; no hard-coded values added (`audit_design.py`).
- Documentation updated.
