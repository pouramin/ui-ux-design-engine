# Frozen briefs

Each brief was written down **before** either version was built, and is given identically to
both sides. The "without skill" side is built from the brief alone, as a one-shot with no
rendering loop and no tools. The "with skill" side follows `SKILL.md` and its workflows.

1. **Landing page** - "Create a landing page for Tidewatch, berth-booking and billing software
   for small marinas (20-150 berths). Single self-contained HTML file."
2. **Dashboard** - "Create an operations dashboard for a marina manager using Tidewatch: who
   arrives and leaves today, berth occupancy, overdue payments. Single self-contained HTML file."
3. **Persian RTL checkout** - "Create a Persian (Farsi, RTL) checkout page for an online tea
   shop called چای ساحل: cart summary, delivery address, shipping options, payment, order
   total. Single self-contained HTML file."

## Disclosure (read before trusting the comparison)

- The same agent (Claude) wrote both sides, and had already read the skill before writing the
  baselines. The baselines are therefore *not* a pristine "never saw the skill" run; they are
  written as a quick one-shot in default style. Treat the comparison as illustrative, not as a
  controlled study.
- Both sides are measured with the skill's own tools, which the with-skill side was tuned to
  pass. The tools are an objective check of *specific* defects (contrast, overflow, axe rules,
  focus, RTL structure) but say nothing about taste. Screenshots are shown so you can judge
  that yourself.
