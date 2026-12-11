"""
"+hold" (11 Dec 2026, chat Claude's 10:40 note, points 1 and 2, from studying Cut Count and Infinite Slice):

  1. Hold, then collapse. In every round from 50 cuts up the knife keeps passing and leaves cut lines, but
     the object stays whole and CUBES stays 0 for the first 58% of the round's cuts. Then it gives way in
     one wave from the knife's side over 1.2 s (real rigid-body physics for the cube rounds, the slabs
     letting go in turn for the powder rounds) and CUBES races up to the round's total. The 1 and 10 cut
     rounds stay as they are (round 1 keeps the real rigid-body fall).
  2. A 3 s final freeze: the video ends on the collapsed object with the final CUTS and CUBES held still,
     the follow line small at the bottom during the freeze (finish.FREEZE_CARD). No loop afterwards.

    python3 scripts/make_hold.py 064_mango_v62 080_passion_fruit_v7_26s ...
    -> recipes/queue/<name>_hold.json and <name>_hold_bright.json (from <name>.json and <name>_bright.json)
"""
import copy
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
SHARE, WAVE_S, FREEZE_S = 0.58, 1.2, 3.0


def convert(r, name):
    r = copy.deepcopy(r)
    rd = r["rounds"]
    for x in rd:
        if x["cuts"] >= 50:
            x["hold_share"] = SHARE
            x["wave_s"] = WAVE_S
            if x.get("look", "cubes") in ("cubes", "small_cubes"):
                x["release"] = "burst"
                x["burst_push"] = 0.6          # a slump: the cubes slide off under their own weight
    last = rd[-1]
    last.pop("loop_s", None)
    last["hold_s"] = FREEZE_S
    r["freeze_s"] = FREEZE_S
    r["variant"] = r.get("variant", "v62") + "+hold"
    r["_about_hold"] = (f"+hold (11 Dec 2026, chat Claude 10:40): made from {name} by scripts/make_hold.py; rounds "
                        f"from 50 cuts hold whole (CUBES 0) for {SHARE:.0%} of their cuts, then collapse in one "
                        f"{WAVE_S} s wave from the knife's side; a {FREEZE_S:.0f} s final freeze with the follow line "
                        f"at the bottom, no loop")
    return r


if __name__ == "__main__":
    for name in sys.argv[1:]:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{name}{suf}.json")
            if not os.path.exists(src):
                continue
            out = convert(json.load(open(src)), name)
            json.dump(out, open(os.path.join(Q, f"{name}_hold{suf}.json"), "w"), indent=1, ensure_ascii=False)
            print(name + suf, "->", f"{name}_hold{suf}.json")
