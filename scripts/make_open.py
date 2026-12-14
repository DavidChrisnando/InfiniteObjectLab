"""
The v7 opening fix (14 Dec 2026, chat Claude's 21:00 note, point 1). On today's v7 renders the knife lay flat
and motion-blurred across the object on frame 0, and a grey sideways smear (the squeezed flat pass) showed at
about 0.3 s. Now the 10 round opens with the knife parked upright about 6 cm above the object, sharp and still
for 5 frames, then it comes straight down. The round makes cross strokes only ("cross_led" with one stroke
per cross cut, "x_strokes"), each also making its share of the lengthwise and flat cuts, so the flat knife
never appears. Tested on the bauble (output/previews/for_chat_claude/opening_fix_14dec/).

    python3 scripts/make_open.py [recipe.json ...]     (no arguments: every queued *_v7_26s_hold*.json)
make_hold.py calls fix() on every new +hold recipe.
"""
import glob
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
PARK_M = 0.058          # the knife's edge this far above the object's top on frame 0


def fix(r):
    r0 = r["rounds"][0]
    if r0.get("cuts") != 10:
        return False
    r0.pop("lengthwise_s", None)
    r0.update({"order": "cross_led", "x_strokes": True, "cut_in_frame0": True, "lead_frames": 10, "park_frames": 5})
    H = r["object"]["size"][2]
    z = round(1 + PARK_M / H, 2)
    old = (r.get("frame0_rest") or {}).get("z", 0)
    r["frame0_rest"] = {"z": max(z, old), "_about": "frame 0: the knife parked upright about 6 cm above the object "
                        "(14 Dec 2026, chat Claude 21:00 point 1, scripts/make_open.py)"}
    r["_about_open"] = ("opening fix (14 Dec 2026, chat Claude 21:00 point 1): knife parked upright and sharp on "
                        "frame 0, the 10 round in cross strokes only, no flat-knife smear")
    return True


if __name__ == "__main__":
    paths = sys.argv[1:] or [p for p in sorted(glob.glob(os.path.join(Q, "*_v7_26s_hold*.json"))) if "opentest" not in p]
    for p in paths:
        r = json.load(open(p))
        ok = fix(r)
        if ok:
            json.dump(r, open(p, "w"), indent=1, ensure_ascii=False)
        print(os.path.basename(p), "fixed, park z", r["frame0_rest"]["z"] if ok else "SKIP (round 1 is not 10 cuts)")
