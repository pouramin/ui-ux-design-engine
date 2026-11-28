#!/usr/bin/env python3
"""Build a release zip of the skill folder (top-level folder inside the zip: ui-ux-design-engine/).

Usage: python tools/make_zip.py [output.zip]
Excludes node_modules, caches and generated screenshots.
"""
import pathlib, sys, zipfile

root = pathlib.Path(__file__).resolve().parents[1]
skill = root / "ui-ux-design-engine"
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root / "ui-ux-design-engine.zip")
SKIP = {"node_modules", "__pycache__", ".pytest_cache", "screenshots"}

if not (skill / "SKILL.md").exists():
    sys.exit(f"SKILL.md not found in {skill}")
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(skill.rglob("*")):
        if p.is_file() and not (SKIP & set(p.relative_to(skill).parts)) and p.suffix != ".pyc":
            z.write(p, pathlib.PurePosixPath("ui-ux-design-engine") / p.relative_to(skill).as_posix())
            n += 1
print(f"{out} ({out.stat().st_size / 1024:.0f} KB, {n} files)")
