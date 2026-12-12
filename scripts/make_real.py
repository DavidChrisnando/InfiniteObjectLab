"""
Realism still test (12 Dec 2026, chat Claude 23:20): copies recipes with a "realism" block (scripts/realism.py).

    python3 scripts/make_real.py baked:041_pizza_slice_v62 fruit:064_mango_v7_26s ...
    -> recipes/queue/<name>_real.json (and _real_bright.json when <name>_bright.json exists)
"""
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        kind, name = arg.split(":", 1)
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{name}{suf}.json")
            if not os.path.exists(src):
                continue
            r = json.load(open(src))
            r["realism"] = {"kind": kind, "_about": "photoreal pass (chat Claude 12 Dec 23:20), scripts/realism.py"}
            r["variant"] = r.get("variant", "v6") + "+real"
            json.dump(r, open(os.path.join(Q, f"{name}_real{suf}.json"), "w"), indent=1, ensure_ascii=False)
            print(name + suf, "->", f"{name}_real{suf}.json")
