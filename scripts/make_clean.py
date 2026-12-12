"""
"+clean" test (12 Dec 2026, chat Claude's 19:25 note, from CrispCut: no text on screen, ASMR-style titles).
Same video with no CUTS / CUBES counters and no round tracker, only the small @infiniteobjectlab tag (and
the follow line in the final freeze). 3 posts, on v7 objects; chat Claude writes the titles.

    python3 scripts/make_clean.py 080_passion_fruit_v7_26s ...
    -> recipes/queue/<name>_clean.json and <name>_clean_bright.json
"""
import copy
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")

if __name__ == "__main__":
    for name in sys.argv[1:]:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{name}{suf}.json")
            if not os.path.exists(src):
                continue
            r = copy.deepcopy(json.load(open(src)))
            r["clean"] = True
            r["variant"] = r.get("variant", "v6") + "+clean"
            r["_about_clean"] = (f"+clean test (12 Dec 2026, chat Claude 19:25): made from {name} by scripts/make_clean.py; "
                                 "no CUTS / CUBES counters and no round tracker, only the small tag")
            json.dump(r, open(os.path.join(Q, f"{name}_clean{suf}.json"), "w"), indent=1, ensure_ascii=False)
            print(name + suf, "->", f"{name}_clean{suf}.json")
