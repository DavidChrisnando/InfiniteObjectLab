"""
The halving comes back to v7 (14 Dec 2026, chat Claude's 21:00 note, point 2). Our two best posts (Dubai 81%,
pizza 78% stayed) show the colourful inside by 0.2 s; v7 showed nothing inside until about 1 s. A 1 s round of
one cut goes before the 10 round: the knife upright above the object on frame 0 (sharp), down through it on
frame 3, and the two halves tip over and settle close by, cut faces up (the v6.2 halving round's settings, from
the object's own _v62 recipe). TEST FIRST: frames at 0, 0.2, 0.5 and 1 s go to chat Claude before any roll-out.

    python3 scripts/make_halve.py <stem> [...]  -> recipes/queue/<stem>_v7_26s_hold_halve.json
"""
import copy
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")


def halving_round(stem):
    p = os.path.join(Q, f"{stem}_v62.json")
    if os.path.exists(p):
        r0 = copy.deepcopy(json.load(open(p))["rounds"][0])
        if r0.get("cuts") == 1 and r0.get("release") == "halves":
            return r0
    return {"cuts": 1, "split": [0, 0, 1], "release": "halves", "burst_delay": 0, "burst_s": 0.1,
            "look": "cubes", "friction": 4.0, "angular_damping": 0.9, "substeps": 20, "sim_cube_m": 0.25}


def convert(r, stem):
    r = copy.deepcopy(r)
    h = halving_round(stem)
    h.update({"seconds": 1.0, "collapse_s": 0.7, "hold_s": 0.0, "cut_in_frame0": True,
              "halves_travel": 0.08, "halves_settle_frames": 6})
    r["rounds"] = [h] + r["rounds"]
    if r.get("tracker") and r["tracker"][0] != "1":
        r["tracker"] = ["1"] + r["tracker"]
    r["variant"] = r["variant"] + "_halve"
    r["_about_halve"] = ("halving back (14 Dec 2026, chat Claude 21:00 point 2): a 1 s round of one cut before the "
                         "10 round, halves settle close by, cut faces up; scripts/make_halve.py")
    return r


if __name__ == "__main__":
    for stem in sys.argv[1:]:
        src = os.path.join(Q, f"{stem}_v7_26s_hold.json")
        out = convert(json.load(open(src)), stem)
        json.dump(out, open(os.path.join(Q, f"{stem}_v7_26s_hold_halve.json"), "w"), indent=1, ensure_ascii=False)
        print(stem, "->", f"{stem}_v7_26s_hold_halve.json", [x["cuts"] for x in out["rounds"]])
