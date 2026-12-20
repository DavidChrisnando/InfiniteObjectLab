"""
v6.2 34 s with the new look (15 Dec 2026, chat Claude 21:12, David's decision): the v6.2 34 s format
(rounds 1 / 10 / 50 / 250 / 10K, same cutting as 068 ice cream sandwich v6.2) is the default again; v7 is
cancelled. Keep the newest look of each object.

    python3 scripts/make_v62s.py 060_papaya 048_present_cake ...
    -> recipes/queue/<stem>_v62s.json (dark only, 13 Dec: dark only from Tue 15)

Built from <stem>_v7_26s_hold.json (newest materials: heap colour mix, passion fruit skin, scans block)
when there is one, else <stem>_v62.json. Rounds, tracker, frame-0 knife rest and cameras come from
<stem>_v62.json (the v6.2 timing). freeze_s (a v7 thing) is dropped. The "scans" block (scanned board,
brushed steel, studio HDRI) is added when missing.
"""
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
V62_KEYS = ("rounds", "tracker", "frame0_rest", "camera", "finale_camera", "variant")


def load(name):
    p = os.path.join(Q, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


for stem in sys.argv[1:]:
    v62 = load(stem + "_v62")
    if v62 is None:
        print(f"{stem}: no {stem}_v62.json, skipped")
        continue
    base = load(stem + "_v7_26s_hold") or v62
    out = dict(base)
    for k in V62_KEYS:
        if k in v62:
            out[k] = v62[k]
        else:
            out.pop(k, None)
    for k in ("freeze_s", "_about_hold", "_about_open", "_about_v7_26s"):
        out.pop(k, None)
    out.setdefault("scans", {"hdri_light": 0.1, "hdri_reflect": 0.5,
                             "_about": "14 Dec 2026 (chat Claude 11:20): new look: scanned wood board, "
                                       "brushed steel knife, studio HDRI (scans.py)"})
    # 20 Dec 2026: one powder share per powder colour (powder.powder_material asserts it; Gummy Bear 2 try1 stopped on
    # a 3-share list copied from the 3-colour original), shares summing to exactly 1
    m = out.get("material", {})
    look = m.get("powder_look")
    if look is not None and m.get("powder_colors") and len(look.get("shares") or []) not in (0, len(m["powder_colors"])):
        n = len(m["powder_colors"])
        sh = [round(1 / n, 4)] * (n - 1)
        look["shares"] = sh + [round(1 - sum(sh), 6)]
    # 20 Dec 2026 (chat Claude 01:35): the NEXT follow card on every new render; chat Claude sets next_object
    out["end_card"] = "next"
    out.setdefault("next_object", "")       # teaser rule (21 Dec): generic until the teased video has passed
    out["_about_v62s"] = ("v6.2 34 s + new look (15 Dec 2026, chat Claude 21:12): scripts/make_v62s.py; "
                          f"look from {stem}_{'v7_26s_hold' if base is not v62 else 'v62'}, "
                          f"rounds/camera from {stem}_v62")
    dst = os.path.join(Q, stem + "_v62s.json")
    json.dump(out, open(dst, "w"), indent=1)
    print(f"{stem}: -> {os.path.relpath(dst)} (tracker {out.get('tracker')})")
