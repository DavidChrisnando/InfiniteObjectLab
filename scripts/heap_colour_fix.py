"""Chat Claude, 9 Dec 2026 14:55: the orange and lemon heaps read beige/tan and pale. Bright,
fully saturated colours wash out towards white on screen, so the grains (and the lemon's rind)
get deeper colours that stay orange / lemon yellow, and less of the pale pith colour.
    python3 scripts/heap_colour_fix.py      -> edits the four v6.2 recipes in recipes/queue/"""
import json
import os

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
FIX = {
    # try 2 (10 Dec, after the try-1 stills: the 10K orange still read peach, the lemon pale): no
    # near-white grain at all (the pith grain is a light orange / yellow), the main grains deeper,
    # the lemon flesh a step deeper so its cubes at 250 read yellow too
    "065_orange": {"powder_colors": [[0.74, 0.16, 0.0], [0.56, 0.08, 0.0], [0.86, 0.36, 0.03]],
                   "shares": [0.72, 0.22, 0.06]},
    "067_lemon": {"powder_colors": [[0.8, 0.5, 0.0], [0.64, 0.36, 0.0], [0.88, 0.66, 0.06]],
                  "shares": [0.72, 0.22, 0.06], "rind": [0.86, 0.6, 0.0],
                  "flesh": [0.9, 0.6, 0.0]},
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
        if "flesh" in f:
            for i in (0, 2):
                m["inside"]["layers"][i]["color"] = f["flesh"]
            r.setdefault("flecks", {})["colors"] = [f["flesh"], f["flesh"]]
        m["_about_heap_colour"] = "9 Dec 2026 (chat Claude): deeper grain colours so the heap stays " + \
                                  ("orange" if "orange" in stem else "lemon yellow, and a deeper rind")
        json.dump(r, open(p, "w"), indent=1, ensure_ascii=False)
        print(p)
