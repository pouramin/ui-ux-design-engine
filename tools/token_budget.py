#!/usr/bin/env python3
"""Estimate how many tokens an agent loads per task type (approx. 4 characters per token).

For each workflow: SKILL.md + the workflow file + the references/*.md files it cites.
A reference immediately followed by the marker [optional] is loaded only when relevant and is
excluded from the core count (it is listed separately). The number is an upper bound for what an
agent reads, and a stable figure to compare versions with.

Usage: python token_budget.py <skill-folder> [--sections]
  --sections  count component-patterns, persian-rtl and visual-styles as one ~700-token section (estimate)
"""
import os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else "."
REF = re.compile(r"references/([a-z-]+)\.md")


BIG = {"component-patterns", "persian-rtl", "visual-styles"}  # contents list + grep: read one section
SECTION_EST = 700                                              # estimated tokens for one section


def tok(p):
    return os.path.getsize(os.path.join(root, p)) // 4


def ref_cost(x):
    """Tokens for a reference; large files are read by section (estimate, not measured)."""
    return min(SECTION_EST, tok(f"references/{x}.md")) if x in BIG and "--sections" in sys.argv else tok(f"references/{x}.md")


def split_refs(text):
    core, optional = set(), set()
    for line in text.split("\n"):
        parts = line.split("[optional]")
        for i, seg in enumerate(parts):
            found = REF.findall(seg)
            if i < len(parts) - 1 and found:   # the last path before a marker is optional
                optional.add(found[-1])
                found = found[:-1]
            core.update(found)
    return sorted(core - optional), sorted(optional - core)


skill = tok("SKILL.md")
print(f"SKILL.md alone: {skill:,} tokens (loaded whenever the skill triggers)")
print(f"{'workflow':22s} {'wf':>6s} {'core refs':>10s} {'total':>7s}  n  optional extra")
rows = []
for w in sorted(os.listdir(os.path.join(root, "workflows"))):
    text = open(os.path.join(root, "workflows", w), encoding="utf-8").read()
    core, opt = split_refs(text)
    r = sum(ref_cost(x) for x in core)
    o = sum(ref_cost(x) for x in opt)
    rows.append((w[:-3], tok(f"workflows/{w}"), r, skill + tok(f"workflows/{w}") + r, len(core), o))
for w, a, r, t, n, o in rows:
    print(f"{w:22s} {a:6,d} {r:10,d} {t:7,d} {n:2d}  +{o:,}")
print(f"\nmean total per workflow (core): {sum(r[3] for r in rows)//len(rows):,} tokens")
allrefs = sum(tok(f"references/{f}") for f in os.listdir(os.path.join(root, "references")))
print(f"all references: {allrefs:,} tokens (never loaded together)")
