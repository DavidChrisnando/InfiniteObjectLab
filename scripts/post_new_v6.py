"""
A new v6 object (no v5 before it) has passed: point its POSTING.md calendar row at the file and add
its entry (video, cover, title, caption) at the end (2 Dec 2026).

    <Blender python> scripts/post_new_v6.py <recipe stem> <date folder> "<Name>" "<emoji>" "<hashtag>" "<note>" "<cover note>"
"""
import os
import re
import sys

R, DAY, NAME, EMO, TAG, NOTE, COVER = sys.argv[1:8]
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "POSTING.md")
s = open(p).read()
num = R.split("_")[0]
v6 = f"output/{DAY}/{R}_1_vs_10000_cuts_v6.mp4"
L = s.split("\n")
hits = [k for k, l in enumerate(L) if l.startswith("| ") and f"**#{num} " in l]
if len(hits) != 1:
    raise SystemExit(f"post_new_v6: expected one calendar row for #{num}, found {len(hits)}")
cells = L[hits[0]].split(" | ")
date = cells[0][2:]
cells[1] = (f"**v6 (all three platforms): #{num} {NAME} v6** `{v6}` ({NOTE}, qc PASS, v6 checklist PASS); "
            f"cover `{R}_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving).")
L[hits[0]] = " | ".join(cells)
s = "\n".join(L)
s = re.sub(r"\n## #" + num + r" [^\n]*\n.*?(?=\n## |\Z)", "", s, flags=re.S)   # a rerun replaces the old entry
low = NAME.lower()
s = s.rstrip("\n") + f"""

## #{num} {NAME} v6 (posts {date})

- Video: `{v6}` ({NOTE}). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/{DAY}/{R}_1_vs_10000_cuts_v6_cover_halving.jpg` ({COVER}). Frame-0 cover: `{R}_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/{R}_v6/v6stills/`. Contact sheet of the finished video: `output/previews/{R}_v6/final/contact_sheet.jpg`.
- Scheduled: {date}, all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: {NAME} {EMO}
```

**Caption (TikTok and Instagram)**

```
1 {low} vs 10,000 cuts {EMO}🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #{TAG} #satisfyingvideos
```
"""
open(p, "w").write(s)
print("POSTING:", date, "->", v6)
