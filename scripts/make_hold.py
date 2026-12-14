"""
"+hold" (11 Dec 2026, chat Claude's 10:40 note, points 1 and 2, from studying Cut Count and Infinite Slice):

  1. Hold, then collapse. In every round from 50 cuts up the knife keeps passing and leaves cut lines, but
     the object stays whole and CUBES stays 0 for the first 58% of the round's cuts. Then it gives way in
     one wave from the knife's side over 1.2 s (real rigid-body physics for the cube rounds, the slabs
     letting go in turn for the powder rounds) and CUBES races up to the round's total. The 1 and 10 cut
     rounds stay as they are (round 1 keeps the real rigid-body fall).
  2. A 3 s final freeze: the video ends on the collapsed object with the final CUTS and CUBES held still,
     the follow line small at the bottom during the freeze (finish.FREEZE_CARD). No loop afterwards.

    <Blender python> scripts/make_hold.py 064_mango_v62 080_passion_fruit_v7_26s ...
    -> recipes/queue/<name>_hold.json and <name>_hold_bright.json (from <name>.json and <name>_bright.json)
"""
import copy
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
SHARE, FREEZE_S = 0.55, 3.0
# try 2 (12 Dec 2026, chat Claude 11 Dec 20:15): seconds per round by cut count, the 10K round the longest
# (about 7 s of cutting: 4 s hold, 3 s collapse) with the time taken from the dead stretches of the 50 and
# 250 rounds. A round's "seconds" includes its collapse and hold, so the 10K's also holds the 3 s freeze.
PACE = {"v6": {10: 5.5, 50: 6.8, 250: 8.6, 10000: 7.0 + 0.6 + FREEZE_S},
        "v62_60s": {10: 7.5, 50: 9.5, 250: 11.0, 1000: 11.5, 10000: 10.0 + 0.6 + FREEZE_S},
        "v7_26s": {10: 3.6, 100: 5.4, 1000: 6.0, 10000: 7.0 + 0.6 + FREEZE_S}}


def convert(r, name):
    r = copy.deepcopy(r)
    rd = r["rounds"]
    pace = PACE.get(r.get("variant", "v6"), PACE["v6"])
    for x in rd:
        if x["cuts"] in pace:
            x["seconds"] = pace[x["cuts"]]
        if x["cuts"] >= 50:
            x["hold_share"] = SHARE
            x.pop("wave_s", None)
            if x.get("look", "cubes") in ("cubes", "small_cubes"):
                x["release"] = "burst"
                x["burst_push"] = 0.6          # a slump: the cubes slide off under their own weight
    last = rd[-1]
    last.pop("loop_s", None)
    last["hold_s"] = FREEZE_S
    r["freeze_s"] = FREEZE_S
    r["variant"] = r.get("variant", "v6") + "+hold"
    r["_about_hold"] = (f"+hold (11 Dec 2026, chat Claude 10:40): made from {name} by scripts/make_hold.py; rounds "
                        f"from 50 cuts hold whole (CUBES 0) for the first {SHARE:.0%} of their time at a steady "
                        f"rhythm, then collapse from the knife's side until the last cut, CUBES climbing all the way "
                        f"(try 2, 12 Dec); a {FREEZE_S:.0f} s final freeze with the follow line at the bottom, no loop")
    return r



def no_flat_knife(r):
    """13 Dec 2026 (chat Claude 08:35 point 1): +hold rounds play the flat (horizontal) pass at normal speed, so
    the knife lay flat across the object for ~20 cuts. Cube rounds with +hold are "cross_led" instead: the knife
    only makes upright cross strokes (the lengthwise and flat cuts are counted along with them, as in the 1K and
    10K rounds). Same CUBES total. Needs Blender's python (rounds_plan) to pick the stroke spacing."""
    import rounds_plan
    for i, x in enumerate(r["rounds"]):
        if not x.get("hold_share") or x.get("look", "cubes") not in ("cubes", "small_cubes") or x.get("order"):
            continue
        before = rounds_plan.plan(copy.deepcopy(r))[i]["cubes_final"]
        for sf in (3, 4, 5, 6, 8):
            x.update({"order": "cross_led", "stroke_frames": sf,
                      "_about_cross_led": "13 Dec 2026 (chat Claude 08:35 point 1): cross strokes only, the knife never lies flat"})
            try:
                after = rounds_plan.plan(copy.deepcopy(r))[i]["cubes_final"]
            except SystemExit:
                continue
            assert after == before
            break
        else:
            raise SystemExit(f"round {i + 1}: no stroke spacing gives one cross cut per stroke; fix by hand")
    return r


if __name__ == "__main__":
    for name in sys.argv[1:]:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{name}{suf}.json")
            if not os.path.exists(src):
                continue
            out = no_flat_knife(convert(json.load(open(src)), name))
            out.setdefault("scans", {"hdri_light": 0.1, "hdri_reflect": 0.5})   # new look (14 Dec 2026)
            import make_open; make_open.fix(out)                           # opening fix (14 Dec 2026, 21:00 note)
            json.dump(out, open(os.path.join(Q, f"{name}_hold{suf}.json"), "w"), indent=1, ensure_ascii=False)
            print(name + suf, "->", f"{name}_hold{suf}.json")
