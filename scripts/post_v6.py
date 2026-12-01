"""
After a v6 re-render passes: point its POSTING.md calendar row at the v6 file and add a v6 entry
above the old v5 entry (2 Dec 2026). The v5 file stays, marked "kept, not posting".

    <Blender python> scripts/post_v6.py <recipe stem e.g. 035_pomegranate> <name> <date folder> "<done note>"

Run after the checklist, the halving cover and the contact sheet are made.
"""
import os
import re
import sys

R, NAME, DAY, NOTE = sys.argv[1:5]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "POSTING.md")
s = open(p).read()
L = s.split("\n")
num = R.split("_")[0]
v6 = f"output/{DAY}/{R}_1_vs_10000_cuts_v6.mp4"
hits = [k for k, l in enumerate(L) if l.startswith("| ") and f"{R}_1_vs_10000_cuts_v6.mp4" in l]
if len(hits) != 1:
    raise SystemExit(f"post_v6: expected one calendar row with {R}_..._v6.mp4, found {len(hits)}")
i = hits[0]
cells = L[i].split(" | ")
date = cells[0][2:]
old = re.search(r"`(output/[^`]*/" + R + r"_1_vs_10000_cuts\.mp4)`", L[i])
cells[1] = (f"**v6 (all three platforms): #{num} {NAME} v6** `{v6}` ({NOTE}, qc PASS, v6 checklist PASS); "
            f"cover `{R}_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving)."
            + (f" *Kept, not posting:* the 66 s v5 `{old.group(1)}`." if old else ""))
L[i] = " | ".join(cells)
s = "\n".join(L)
head = re.search(r"^## #" + num + r" [^\n]*\(v5\)[^\n]*$", s, re.M)
entry = (f"## #{num} {NAME} v6 (posts {date})\n\n- Video: `{v6}` ({NOTE}). qc PASS; v6 checklist PASS.\n\n"
         f"- **Cover: the halving** (frame 24): `{R}_1_vs_10000_cuts_v6_cover_halving.jpg`.\n\n"
         f"- Title: as the v5 entry below.\n\n- Contact sheet: `output/previews/{R}_v6/final/contact_sheet.jpg`. Not posted.\n\n")
if head:
    s = s[:head.start()] + entry + head.group(0).replace("(v5)", "(v5, kept, not posting)") + s[head.end():]
else:
    s = s + "\n" + entry
open(p, "w").write(s)
print("POSTING:", date, "->", v6)
