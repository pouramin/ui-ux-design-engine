# Measured results

Counts of findings by severity from the skill's own deterministic tools, run identically on both
versions (`python showcase/_tools/measure.py <folder>`). Raw JSON is in each `checks/` folder.
These tools test specific defects; they do **not** measure design quality - look at the screenshots.

## Landing page

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 4 minor, 2 info | 0 |
| `check_responsive` | 6 major | 0 |
| `check_accessibility` | 1 major | 0 |
| `check_interactions` | 1 info | 1 info |

Finding ids without skill: `AG01`, `AG06`, `AG11`, `DS01`, `DS02`, `R03`, `axe:color-contrast`, `horizontal-overflow`, `no-hover-feedback`, `offscreen-control`

## Operations dashboard

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 4 minor, 3 info | 0 |
| `check_responsive` | 4 major | 3 info |
| `check_accessibility` | 1 major | 0 |
| `check_interactions` | 1 info | 1 info |

Finding ids without skill: `A11Y11`, `AG01`, `AG05`, `DS01`, `I18N01`, `R02`, `R03`, `axe:color-contrast`, `horizontal-overflow`, `no-hover-feedback`

## Persian RTL checkout

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 2 major, 1 minor, 1 info | 0 |
| `check_responsive` | 1 major, 8 minor, 3 info | 2 info |
| `check_accessibility` | 1 critical, 1 major | 0 |
| `check_interactions` | 1 info | 1 info |
| `check_rtl` | 2 major, 2 minor | 0 |

Finding ids without skill: `A11Y04`, `A11Y06`, `I18N01`, `R03`, `axe:color-contrast`, `axe:select-name`, `horizontal-overflow`, `no-hover-feedback`, `physical-css`, `small-persian-text`, `small-text`, `touch-target-advisory`

