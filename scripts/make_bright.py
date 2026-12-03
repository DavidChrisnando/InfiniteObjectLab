"""
TikTok-only bright versions of v6 recipes (2 Dec 2026, chat Claude's TikTok test: the bright avocado
re-cut got 212 views, the last 8 dark posts 1 to 47). Same recipe, same cuts, timing and sound; only
the standard spotlight ("lighting") and the darker board ("board") are removed, so the template's
bright room and light wood board show, as in the v4 re-cuts (013_green_apple_vs_1000_cuts_recut).
    python3 scripts/make_bright.py 031_rainbow_cake 035_pomegranate ...
Writes recipes/queue/<base>_v6_bright.json.
"""
import json, os, sys
Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
for base in sys.argv[1:]:
    r = json.load(open(os.path.join(Q, f"{base}_v6.json")))
    gone = [k for k in ("lighting", "board") if r.pop(k, None) is not None]
    r["overlay_light_bg"] = True       # dark-grey tag and tracker, deep-teal labels on the light wall (2 and 3 Dec 2026)
    r["_about_bright"] = ("TikTok-only bright version (2 Dec 2026): made from " + base + "_v6.json by "
                          "scripts/make_bright.py, removed: " + ", ".join(gone) + ". Same animation, timing and audio.")
    json.dump(r, open(os.path.join(Q, f"{base}_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
    print(base, "removed", gone)
