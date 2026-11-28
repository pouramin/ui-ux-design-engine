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

- **Without-skill pages (current, since v1.0.5)** were written by three fresh agent sessions that
  each received only the brief above, wrote one file in a single pass, and did not render, run or
  read anything else (each made exactly one tool call: writing the file). They had no access to
  the skill by design. They are the model's default one-shot output, and they are good: more
  sections, more interaction, dark mode, richer content than the with-skill pages.
- The first version of this showcase used baselines I wrote myself after reading the skill. Those
  were weaker than a clean run, so they overstated the skill's effect and were replaced.
- **With-skill pages** were written by me, following the skill's workflow, with several fix
  iterations driven by its tools and by looking at screenshots.
- Both sides are measured with the skill's own tools, which the with-skill side was tuned to
  pass. The tools check specific defects (contrast, overflow, axe rules, RTL structure); they say
  nothing about taste, richness or fit. Judge the screenshots yourself.
- Three briefs, one run per side: illustrative, not statistics.
