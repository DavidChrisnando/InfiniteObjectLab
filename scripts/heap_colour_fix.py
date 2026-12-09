"""Chat Claude, 9 Dec 2026 14:55: the orange and lemon heaps read beige/tan and pale. Bright,
fully saturated colours wash out towards white on screen, so the grains (and the lemon's rind)
get deeper colours that stay orange / lemon yellow, and less of the pale pith colour.
    python3 scripts/heap_colour_fix.py      -> edits the four v6.2 recipes in recipes/queue/"""
import json
import os

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
FIX = {
    "065_orange": {"powder_colors": [[0.82, 0.24, 0.0], [0.66, 0.14, 0.0], [0.88, 0.62, 0.3]],
                   "shares": [0.72, 0.22, 0.06]},
    "067_lemon": {"powder_colors": [[0.84, 0.58, 0.0], [0.74, 0.47, 0.0], [0.92, 0.86, 0.58]],
                  "shares": [0.72, 0.22, 0.06], "rind": [0.86, 0.6, 0.0]},
}
for stem, f in FIX.items():
    for suf in ("_v62", "_v62_bright"):
        p = os.path.join(Q, f"{stem}{suf}.json")
        r = json.load(open(p))
        m = r["material"]
        m["powder_colors"] = f["powder_colors"]
        m["powder_look"]["shares"] = f["shares"]
        if "rind" in f:
            m["outer"]["color"] = f["rind"]
        m["_about_heap_colour"] = "9 Dec 2026 (chat Claude): deeper grain colours so the heap stays " + \
                                  ("orange" if "orange" in stem else "lemon yellow, and a deeper rind")
        json.dump(r, open(p, "w"), indent=1, ensure_ascii=False)
        print(p)
