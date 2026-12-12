"""
The 26 s test (11 Dec 2026, chat Claude's 10:40 note, point 3; Cut Count went from 73 s "1000 cuts" to
26 s "10,000 cuts" on 25 Nov and their views went up). Same v6.2 look and camera, four rounds
10 · 100 · 1,000 · 10,000 paced about 3 / 6 / 7 / 8 s, then the 3 s final freeze (point 2), 26 to 28 s in
all. Variant `v7_26s`, for the 6pm objects from Mon 21 Dec (dark and bright), at least 6 posts.

    python3 scripts/make_v7_26s.py 080_passion_fruit 081_cassette_tape ...
    -> recipes/queue/<stem>_v7_26s.json and <stem>_v7_26s_bright.json, from <stem>_v62(.json|_bright.json)

Rounds: the v6.2 10-cut round (3 s), a 100-cut cube round made from the v6.2 250 round (shown on a
60-cut grid of cubes, like the 250 round's 80), the 60 s test's 1,000 powder round (7 s) and the v6.2 10K
round (8 s, its loop replaced by the 3 s freeze). Add "+hold" with scripts/make_hold.py.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_v62_60s import THOUSAND  # noqa: E402

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")
FREEZE_S = 3.0


def convert(r, stem):
    r = copy.deepcopy(r)
    rd = r["rounds"]
    assert len(rd) == 5 and rd[1]["cuts"] == 10 and rd[3]["cuts"] == 250 and rd[4]["cuts"] == 10000, \
        f"{stem}: expected the five v6.2 rounds"
    ten = rd[1]
    ten.update({"seconds": 3.5, "hold_s": 0.2, "lengthwise_s": 0.6,
                # 12 Dec 2026: frame 0 like v6.2's: the knife already coming down into the first cut (waiting
                # upright above the object it read as a thin bar across the top of the frame)
                "cut_in_frame0": True})
    hundred = copy.deepcopy(rd[3])
    hundred.update({"cuts": 100, "seconds": 6.5, "hold_s": 0.2, "visual_cuts": 60, "lengthwise_s": 0.8})
    thousand = copy.deepcopy(THOUSAND)
    thousand.update({"seconds": 7.0, "hold_s": 0.2})
    tenk = rd[4]
    tenk.update({"seconds": 8.5, "hold_s": FREEZE_S})
    tenk.pop("loop_s", None)
    r["rounds"] = [ten, hundred, thousand, tenk]
    r["tracker"] = ["10", "100", "1K", "10K"]
    r["variant"] = "v7_26s"
    r["freeze_s"] = FREEZE_S
    total = sum(x["seconds"] + x.get("hold_s", 0) for x in r["rounds"])
    r["_about_v7_26s"] = (f"26 s test (11 Dec 2026, chat Claude 10:40, point 3): made from {stem}_v62 by "
                          f"scripts/make_v7_26s.py; four rounds 10 · 100 · 1,000 · 10,000, about {total:.0f} s "
                          f"with the {FREEZE_S:.0f} s final freeze, no loop")
    return r


if __name__ == "__main__":
    for stem in sys.argv[1:]:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{stem}_v62{suf}.json")
            if not os.path.exists(src):
                print(stem, "SKIP: no", src)
                continue
            out = convert(json.load(open(src)), stem)
            json.dump(out, open(os.path.join(Q, f"{stem}_v7_26s{suf}.json"), "w"), indent=1, ensure_ascii=False)
        print(stem, "->", f"{stem}_v7_26s(.json|_bright.json);", out["_about_v7_26s"].split("; ")[1])
