#!/usr/bin/env python3
"""Inline tokens/tokens.css (and optional font) into index.src.html -> index.html.

Usage: python showcase/_tools/build.py showcase/01-landing/with-skill
The showcase pages must be single self-contained files, so the generated tokens are inlined.
"""
import base64, pathlib, sys

d = pathlib.Path(sys.argv[1])
src = (d / "index.src.html").read_text(encoding="utf-8")
tokens = (d / "tokens" / "tokens.css").read_text(encoding="utf-8")
src = src.replace("/*@@TOKENS@@*/", tokens)


def berths():
    """Sample berth chart markup (static HTML, no JS)."""
    data = {
        "A": [("A1", "occ", "Kestrel", "paid"), ("A2", "occ", "Marlin", "paid"), ("A3", "arr", "Wren", "arrives 14:10"),
              ("A4", "occ", "Osprey", "paid"), ("A5", "due", "Dunlin", "14 days late"), ("A6", "free", "", "free")],
        "B": [("B1", "occ", "Heron", "paid"), ("B2", "free", "", "free"), ("B3", "occ", "Skua", "paid"),
              ("B4", "dep", "Petrel", "leaves 10:30"), ("B5", "occ", "Tern", "paid"), ("B6", "occ", "Gannet", "paid")],
        "C": [("C1", "free", "", "free"), ("C2", "occ", "Cormorant", "paid"), ("C3", "occ", "Shearwater", "paid"),
              ("C4", "due", "Plover", "6 days late"), ("C5", "occ", "Kittiwake", "paid"), ("C6", "arr", "Eider", "arrives 16:45")],
    }
    out = []
    for pier, slips in data.items():
        out.append(f'<div class="pier"><p class="pier-name">Pier {pier}</p><ul class="slips">')
        for sid, st, boat, note in slips:
            label = f"{sid}, {boat + ', ' if boat else ''}{note}"
            out.append(f'<li class="slip slip--{st}" aria-label="{label}"><span class="slip-id">{sid}</span>'
                       f'<span class="slip-boat">{boat or "&nbsp;"}</span><span class="slip-note">{note}</span></li>')
        out.append("</ul></div>")
    return "\n".join(out)


src = src.replace("<!--@@BERTHS@@-->", berths())
font = d / "fonts" / "Vazirmatn-wght.woff2"
if font.exists():
    b64 = base64.b64encode(font.read_bytes()).decode("ascii")
    src = src.replace("@@VAZIRMATN@@", "data:font/woff2;base64," + b64)
(d / "index.html").write_text(src, encoding="utf-8", newline="\n")
print(f"built {d/'index.html'} ({(d/'index.html').stat().st_size/1024:.0f} KB)")
