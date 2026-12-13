"""
Realism still test (12 Dec 2026, chat Claude 23:20): copies recipes with a "realism" block (scripts/realism.py).

    python3 scripts/make_real.py baked:041_pizza_slice_v62 fruit:064_mango_v7_26s ...
    -> recipes/queue/<name>_real.json (and _real_bright.json when <name>_bright.json exists)

Try 3 (13 Dec 2026, chat Claude 08:35 point 2): kind:detail:name, detail = pizza | mango | citrus, adds the
per-object detail (realism.py), the try-3 lights, and recipe changes realism.py can't do from the shader:
fine even crumbs in the heap (no colour veins), a layered pizza cut face, brighter juice sacs.
"""


def try3(r, detail):
    m = r["material"]
    pl = m.setdefault("powder_look", {})
    # the 10K heap: even fine crumbs in the object's colour mix, not marble veins
    pl.update({"patch_mix": 0.25, "grain_mix": 1.0, "color_cell_mm": 0.5, "sheen": 0.15})
    if detail == "pizza":
        # the cut face reads as layers: golden bottom crust, white dough, red sauce, cheese
        m["inside"]["z_bands"] = [
            {"until_z": 0.0012, "color": [0.55, 0.27, 0.07], "roughness": 0.8, "_name": "bottom crust"},
            {"until_z": 0.0055, "color": [0.93, 0.84, 0.66], "roughness": 0.8, "_name": "white dough"},
            {"until_z": 0.0072, "color": [0.5, 0.03, 0.01], "roughness": 0.3, "_name": "sauce"},
            {"color": [0.95, 0.7, 0.22], "roughness": 0.35, "_name": "cheese"}]
        m["inside"]["spot"]["color"] = [0.93, 0.84, 0.66]
    if detail == "citrus":
        seg = m["inside"].get("segments", {})
        seg["vesicle_light"] = 0.3
        seg.setdefault("jelly", {}).update({"subsurface": 0.9, "gloss": 0.02})
        seg.setdefault("sacs", {}).update({"light": 0.45, "dark": 0.3})
        seg["membrane"] = [0.95, 0.85, 0.8]
    return r
import json
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        parts = arg.split(":")
        kind, name = parts[0], parts[-1]
        detail = parts[1] if len(parts) == 3 else None
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{name}{suf}.json")
            if not os.path.exists(src):
                continue
            r = json.load(open(src))
            r["realism"] = {"kind": kind, "_about": "photoreal pass (chat Claude 12 Dec 23:20), scripts/realism.py"}
            r["variant"] = r.get("variant", "v6") + "+real"
            tag = "_real"
            if detail:
                r = try3(r, detail)
                r["realism"].update({"try": 3, "detail": detail})
                tag = "_real3"
            json.dump(r, open(os.path.join(Q, f"{name}{tag}{suf}.json"), "w"), indent=1, ensure_ascii=False)
            print(name + suf, "->", f"{name}{tag}{suf}.json")
