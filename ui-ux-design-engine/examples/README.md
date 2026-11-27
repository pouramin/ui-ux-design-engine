# Examples

Worked examples with real commands and real (abridged) tool output from this repository's
fixtures. Run them from the skill root after `npm install`.

| Example | Shows |
|---|---|
| [01-visual-audit.md](01-visual-audit.md) | Auditing an intentionally poor interface: static audit, rendered checks, rubric assessment, report |
| [02-design-tokens.md](02-design-tokens.md) | From a brand colour to a validated light/dark token system, then wiring it into CSS, Tailwind v4 and WordPress |
| [03-persian-rtl.md](03-persian-rtl.md) | Finding and fixing structural RTL and Persian typography defects |
| [04-refinement-loop.md](04-refinement-loop.md) | The screenshot → inspect → fix → compare loop, using this skill's own component library as the case |
| [05-native-apps.md](05-native-apps.md) | Applying the same loop to iOS, Android, Flutter and Electron apps |
| `scenario-dialog-and-form.json` | An interaction scenario for `check_interactions.js --scenario` |
| `assessment-example.json` | A filled rubric assessment for `generate_report.py` |

Prompts that should activate the skill (for agents with automatic skill discovery):
- "Redesign our pricing page so it doesn't look like every other SaaS template."
- "Our admin dashboard feels cluttered - audit it and fix the worst issues."
- "Create a design system with light and dark themes from our brand colour #9a3412."
- "Add a Persian (RTL) version of the checkout."
- "Check this page for accessibility problems and fix them."
- "Make the settings screen responsive down to 320px."
