# Measured results

Counts of findings by severity from the skill's own deterministic tools, run identically on both
versions (`python showcase/_tools/measure.py <folder>`). Raw JSON is in each `checks/` folder.
These tools test specific defects; they do **not** measure design quality - look at the screenshots.

## Landing page

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 2 major, 3 minor, 1 info | 0 |
| `check_responsive` | 8 major, 8 minor, 3 info | 0 |
| `check_accessibility` | 1 major | 0 |
| `check_interactions` | 1 info | 1 info |

Finding ids without skill: `A11Y05`, `A11Y06`, `A11Y11`, `DS02`, `DS04`, `I18N01`, `axe:color-contrast`, `no-hover-feedback`, `offscreen-control`, `small-text`, `touch-target-advisory`

## Operations dashboard

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 3 minor, 1 info | 0 |
| `check_responsive` | 3 major, 8 minor, 8 info | 3 info |
| `check_accessibility` | 2 major | 0 |
| `check_interactions` | 1 info | 1 info |

Finding ids without skill: `A11Y06`, `I18N01`, `P04`, `R01`, `axe:color-contrast`, `axe:label-content-name-mismatch`, `horizontal-overflow`, `no-hover-feedback`, `small-text`, `touch-target-advisory`, `truncated-text`

## Persian RTL checkout

| Tool | Without skill | With skill |
|---|---|---|
| `audit_design` | 3 major, 2 minor | 0 |
| `check_responsive` | 3 info | 2 info |
| `check_accessibility` | 2 major | 0 |
| `check_interactions` | 1 info | 1 info |
| `check_rtl` | 4 major, 2 minor | 0 |

Finding ids without skill: `AG04`, `DS02`, `I18N01`, `I18N02`, `P04`, `axe:color-contrast`, `axe:label-content-name-mismatch`, `letter-spacing-arabic`, `no-hover-feedback`, `physical-css`, `small-persian-text`, `touch-target-advisory`

