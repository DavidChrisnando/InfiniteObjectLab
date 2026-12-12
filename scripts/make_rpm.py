"""
RPM mechanic (12 Dec 2026, chat Claude's 10:40 note, point 4; from Cut Count's "Lime vs 100,000 RPM blade"):
"Pomegranate vs 100,000 RPM Blade", 9am Tue 22 Dec, variant `rpm`.

A deli-slicer style machine (rounds._circular_blade: a big circular blade with its motor housing, in place of
the hand knife) slices the whole pomegranate. Four rounds by blade speed, 100 · 1,000 · 10,000 · 100,000
RPM: the slow rounds cut a few thick slices, the fast ones many paper-thin slices that fan out onto a pile
(cross cuts only, "split" [0, 0, 1], the slices falling behind the blade as it frees them), with seeds and
juice. Top counter RPM, bottom counter SLICES. 26 to 30 s with the 3 s freeze. Our board and look (dark
spotlight and bright).

    <Blender python> scripts/make_rpm.py
    -> recipes/queue/035_pomegranate_rpm.json and _rpm_bright.json, from 035_pomegranate_v6(.json|_bright.json)
"""
import copy
import json
import os

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
FREEZE_S = 3.0
# (RPM, slices, seconds): thick slices dragged off slowly, then faster and thinner
ROUNDS = [(100, 6, 4.5), (1000, 13, 5.5), (10000, 31, 6.5), (100000, 91, 7.5 + FREEZE_S)]


def convert(r):
    r = copy.deepcopy(r)
    base = r["rounds"][1]                       # the v6 10-cut round's physics settings
    rounds = []
    for rpm, slices, secs in ROUNDS:
        x = {k: base[k] for k in ("friction", "sim_cube_m", "angular_damping", "substeps") if k in base}
        x.update({"cuts": slices - 1, "split": [0, 0, slices - 1], "seconds": secs, "collapse_s": 0.6, "hold_s": 0.2,
                  "look": "cubes", "release": "rows", "tip": "gentle", "rpm": rpm,
                  "_about": f"{rpm:,} RPM: {slices} slices"})
        rounds.append(x)
    rounds[0]["cut_in_frame0"] = False
    rounds[-1]["hold_s"] = FREEZE_S
    r["rounds"] = rounds
    r["blade"] = "circular"
    # stills 2 (12 Dec): a smaller motor block on the far side, lifted, and the blade parked just above the
    # fruit at frame 0, so the pomegranate shows whole (stills 1: the housing hid it)
    r["frame0_rest"] = {"z": 1.25, "_about": "frame 0: the blade's lowest point just above the fruit"}
    r["blade_spec"] = {"radius": 0.065, "housing_side": 1, "housing_scale": 0.55, "housing_lift": 0.35,
                       "_about": "a 13 cm circular blade with a cream motor housing beside it (rounds._circular_blade)"}
    r["counter_labels"] = ["RPM", "SLICES"]
    r["tracker"] = ["100", "1K", "10K", "100K"]
    r["variant"] = "rpm"
    r["freeze_s"] = FREEZE_S
    r["title"] = "Pomegranate vs 100,000 RPM Blade 💎"
    r["_about_rpm"] = ("RPM mechanic (12 Dec 2026, chat Claude 10:40 point 4): a circular slicer blade; rounds by blade "
                       "speed 100 / 1,000 / 10,000 / 100,000 RPM with 6 / 13 / 31 / 91 slices; 3 s freeze")
    return r


if __name__ == "__main__":
    for suf in ("", "_bright"):
        src = os.path.join(Q, f"035_pomegranate_v6{suf}.json")
        out = convert(json.load(open(src)))
        json.dump(out, open(os.path.join(Q, f"035_pomegranate_rpm{suf}.json"), "w"), indent=1, ensure_ascii=False)
        print("->", f"035_pomegranate_rpm{suf}.json")
