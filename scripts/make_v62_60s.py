"""
The 60 s test (8 Dec 2026, chat Claude's 20:15 note, point 5): the v6.2 look (camera, dust, knife smear)
with six rounds, 1 · 10 · 50 · 250 · 1,000 · 10,000, paced to 55 to 60 s. The 10K round stays the fast
cross-led smear; the final hold is 1.5 s. Variant name `v62_60s`.

    python3 scripts/make_v62_60s.py 063_croissant 062_caramel_bar ...
    -> recipes/queue/<stem>_v62_60s.json and <stem>_v62_60s_bright.json, from <stem>_v62(.json|_bright.json)

The new 1,000 round is a powder round (sand) between the 250 cube round and the 10K finale, like the
old v4 videos' coarse-sand round: the slabs crumble in place as the knife frees them. Its cut lines and
dust come from the same code as the 10K round.
"""
import copy
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")

# seconds per round (v6.2: 1.5, 5.5, 8.5, 11.0, 6.0 = about 34 s). The 10K round keeps its 6 s smear.
PACE = {0: 2.0, 1: 7.5, 2: 11.0, 3: 14.0}
THOUSAND = {"cuts": 1000, "seconds": 15.0, "collapse_s": 0.6, "hold_s": 0.4, "look": "powder",
            "follow": True, "order": "cross_led", "stroke_frames": 2, "smear": 1,
            "finale": "drop", "heap": "footprint", "burst_s": 0.5, "burst_delay": 9,
            "_about": "60 s test: the 1,000 round, the 10K's powder drop (each slab falls as grains the moment "
                      "the knife frees it, into a low footprint heap) with slower strokes (one every 2 frames, "
                      "a light smear), so it reads as a step between the 250 cubes and the 10K dust. 9 Dec "
                      "review: without the drop the footprint heap was a thin sprinkle, and the plain ridge "
                      "popped into a tall cone at the end"}


def convert(r, stem):
    r = copy.deepcopy(r)
    rd = r["rounds"]
    assert len(rd) == 5 and rd[4]["cuts"] == 10000, f"{stem}: expected the five v6.2 rounds"
    for i, s in PACE.items():
        rd[i]["seconds"] = s
    k = copy.deepcopy(THOUSAND)
    rd.insert(4, k)
    rd[5]["hold_s"] = 1.5
    r["tracker"] = ["1", "10", "50", "250", "1K", "10K"]
    r["variant"] = "v62_60s"
    total = sum(x["seconds"] + x.get("hold_s", 0) for x in rd)
    r["_about_v62_60s"] = (f"60 s test (8 Dec 2026, chat Claude): made from {stem}_v62 by scripts/make_v62_60s.py; six "
                           f"rounds, about {total:.0f} s of rounds plus the loop; the 10K round unchanged, 1.5 s final hold")
    return r


if __name__ == "__main__":
    for stem in sys.argv[1:]:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{stem}_v62{suf}.json")
            out = convert(json.load(open(src)), stem)
            json.dump(out, open(os.path.join(Q, f"{stem}_v62_60s{suf}.json"), "w"), indent=1, ensure_ascii=False)
        print(stem, "->", f"{stem}_v62_60s(.json|_bright.json);", out["_about_v62_60s"].split("; ")[1])
