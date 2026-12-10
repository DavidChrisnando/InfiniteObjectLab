"""
Chat Claude's 10 Dec 2026 objects (21:00 and 21:05 notes: weird objects like the TV and food with an
interesting inside like the pomegranate). The halving must show the surprise clearly; the heaps stay
saturated (no near-white grain unless the object is white); non-food insides look like the real thing.
Numbered #071 to #092 (POSTING.md). Hard ones send round-1 stills to chat Claude before the full render.

    python3 scripts/new_batch4.py 071 ...
    -> recipes/queue/<stem>_v6.json and <stem>_v6_bright.json
    then: <Blender python> scripts/make_v62.py <stem> ...
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_batch import Q, zband_list, bright  # noqa: E402
from new_batch2 import base_from, _look  # noqa: E402

ABOUT = "chat Claude 10 Dec 2026 (21:00 / 21:05 notes): built by scripts/new_batch4.py from {}"


def _base(stem, num, title, about):
    r = base_from(stem, num, title, about)
    r["_about_v6"] = ABOUT.format(stem + ".json")
    return r


def _tone(r, rgb, what):
    r["lighting"]["darken_backdrop"] = rgb
    r["lighting"]["_own"] = f"own element: {what} background tone"


# ------------------------------------------------------------------ 071 snow globe
def snow_globe():
    """A snow globe (Fri 18 Dec main): a glossy icy-blue glass dome on a dark wooden base with a gold
    rim. (The pipeline has no see-through glass, so the scene is the halving's surprise.) Inside: deep
    blue water full of white, silver and gold glitter, a snow floor, a little red house with a snowy
    roof and a lit yellow window, and a fir tree beside it. The house stands on the cut plane (x = 0),
    so the halving cuts it in two."""
    r = _base("054_christmas_pudding_v6", 71, "1 Cut vs 10,000 Cuts: Snow Globe",
              "#071 snow globe (10 Dec 2026, chat Claude: Fri 18 Dec main): a glass dome on a wooden base; "
              "the halving shows the little red house, the fir tree, the snow and the glitter in the water.")
    X, W, H = 0.07, 0.07, 0.08
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 1.0,
                   "_about": "a round dome 7 cm across and 8 cm tall on a flat bottom (the cake shape, round "
                             "top); the bottom 1.6 cm is the wooden base"}
    WOOD, GOLD, SNOW = [0.16, 0.055, 0.018], [0.72, 0.46, 0.08], [0.86, 0.9, 0.95]
    GLASS, WATER = [0.42, 0.64, 0.86], [0.03, 0.2, 0.55]
    RED, ROOF, WINDOW, TREE = [0.6, 0.03, 0.02], [0.9, 0.93, 0.97], [1.0, 0.72, 0.08], [0.02, 0.26, 0.07]
    base = [(0.016, WOOD, 0.35, "wooden base"), (0.019, GOLD, 0.25, "gold rim")]
    outer_bands = zband_list(base + [(None, GLASS, 0.03, "glass dome")])
    inner_bands = zband_list(base + [(0.026, SNOW, 0.6, "snow floor"), (None, WATER, 0.15, "water")])
    for b in outer_bands + inner_bands:
        if b.get("_name") == "gold rim":
            b["metallic"] = 0.8
    glitter = {"kind": "ellipsoid", "at": [0.0, 0.0, 0.05], "half": [0.034, 0.034, 0.028], "color": WATER,
               "soft": 0.05, "roughness": 0.15, "piece_mm": 1.1, "gap": 0.0,
               "palette": [WATER] * 9 + [[0.85, 0.88, 0.95], [0.55, 0.6, 0.68], GOLD],
               "_name": "glitter in the water (1 grain in 4 white, silver or gold)"}
    house = [
        glitter,
        {"kind": "box", "at": [0.0, 0.0, 0.034], "half": [0.012, 0.01, 0.008], "color": RED, "soft": 0.04,
         "roughness": 0.45, "_name": "red house walls"},
        {"kind": "ellipsoid", "at": [0.0, 0.0, 0.0445], "half": [0.016, 0.013, 0.0055], "color": ROOF, "soft": 0.06,
         "roughness": 0.5, "_name": "snowy roof"},
        {"kind": "box", "at": [0.0, 0.0, 0.034], "half": [0.004, 0.0105, 0.0035], "color": WINDOW, "soft": 0.1,
         "roughness": 0.3, "_name": "lit yellow window (through the house, so every cut shows it)"},
        {"kind": "ellipsoid", "at": [0.021, 0.008, 0.036], "half": [0.0075, 0.0075, 0.012], "color": TREE,
         "soft": 0.06, "roughness": 0.6, "_name": "fir tree"},
        {"kind": "ellipsoid", "at": [-0.021, -0.008, 0.033], "half": [0.006, 0.006, 0.009], "color": TREE,
         "soft": 0.06, "roughness": 0.6, "_name": "small fir tree"}]
    r["material"] = {
        "_about": "snow globe: icy blue glass dome, gold rim, dark wooden base; inside glittering deep blue "
                  "water, a snow floor, a red house with a snowy roof and lit window, fir trees",
        "outer": {"color": GLASS, "roughness": 0.03, "coat": 1.0, "coat_roughness": 0.02, "specular": 0.7,
                  "z_bands": outer_bands,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 4.0, "color_var": 0.02, "coarse_var": 0.03, "bump": 0.0,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.15}},
        "inside": {"layers": [{"color": WATER}], "roughness": 0.15, "specular": 0.6, "z_bands": inner_bands,
                   "spot": house},
        **_look([WATER, [0.1, 0.42, 0.85], RED, WOOD, TREE], [0.5, 0.2, 0.12, 0.1, 0.08])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the glass and base colours"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [WATER, [0.85, 0.88, 0.95], GOLD], "juice": [0.2, 0.45, 0.85],
                   "_about": "water drops and glitter"}
    r["sound_profile"] = "hard"
    r["camera"].update({"aim_z_cm": 3.6})
    _tone(r, [0.03, 0.05, 0.12], "midnight blue (a winter night)")
    return r


# ------------------------------------------------------------------ fruit from older recipes
def _fruit(num, title, about, old_stem):
    """The v4 fruit's shape and material on the pomegranate's v6 rounds (like the orange, #065)."""
    from new_batch import load
    r = _base("035_pomegranate_v6", num, title, about)
    r.pop("frame0_rest", None)
    old = load(old_stem)
    r["object"] = json.loads(json.dumps(old["object"]))
    r["material"] = json.loads(json.dumps(old["material"]))
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the skin's colour"}
    r["particles"] = "juice"
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": round(r["object"]["size"][2] * 100 * 0.55, 1)})
    return r


def watermelon():
    """Watermelon v6.2 (Tue 29 Dec main): the v4 watermelon (#012): dark green striped rind, a pale
    green band, deep red flesh with black seeds. The heap's pale rind grain is a light green, not white."""
    r = _fruit(74, "1 Cut vs 10,000 Cuts: Watermelon",
               "#074 watermelon v6.2 (10 Dec 2026, chat Claude: Tue 29 Dec main): striped green rind, a pale band, "
               "deep red flesh with black seeds; every cut shows the red wedge and the green rim.", "012_watermelon")
    RED, LIGHT, RIND = [0.72, 0.045, 0.04], [0.42, 0.62, 0.2], [0.02, 0.08, 0.012]
    r["material"].update(_look([RED, LIGHT, RIND], [0.8, 0.12, 0.08]))
    r["flecks"] = {"colors": [RED, RED], "juice": [0.8, 0.08, 0.08], "_about": "red flesh flecks and juice"}
    _tone(r, [0.02, 0.07, 0.05], "deep green")
    return r


def red_dragon_fruit():
    """Red dragon fruit (Sat 2 Jan main): the v4 dragon fruit (#022, white flesh) with deep magenta flesh,
    so every cut is magenta with black seeds."""
    r = _fruit(78, "1 Cut vs 10,000 Cuts: Red Dragon Fruit",
               "#078 red dragon fruit (10 Dec 2026, chat Claude: Sat 2 Jan main): pink skin with green-tipped "
               "scales; inside deep magenta flesh full of tiny black seeds.", "022_dragonfruit")
    m = r["material"]
    MAG, SEED, SKIN = [0.55, 0.0, 0.26], [0.02, 0.02, 0.02], [0.85, 0.02, 0.32]
    m["inside"]["layers"][1]["color"] = MAG
    m["inside"]["segments"]["membrane"] = MAG
    m.update(_look([MAG, SEED, SKIN], [0.8, 0.12, 0.08]))
    r["flecks"] = {"colors": [MAG, MAG], "juice": [0.6, 0.02, 0.3], "_about": "magenta flesh flecks and juice"}
    _tone(r, [0.02, 0.07, 0.04], "deep green (magenta's opposite)")
    return r


def blood_orange():
    """Blood orange (Wed 23 Dec 6pm): the orange (#065, with its 10 Dec heap colours) with deep crimson
    segments, a red-blushed peel and a pinkish pith."""
    from new_batch3 import orange
    r = orange()
    r["test_number"] = 82
    r["title"] = "1 Cut vs 10,000 Cuts: Blood Orange"
    r["_about"] = ("#082 blood orange (10 Dec 2026, chat Claude: Wed 23 Dec 6pm): an orange-red peel with a red "
                   "blush; inside deep crimson segments with thin pink-white membranes.")
    r["_about_v6"] = ABOUT.format("new_batch3.orange")
    m = r["material"]
    PEEL, PITH, FLESH = [0.62, 0.09, 0.02], [0.88, 0.66, 0.58], [0.42, 0.0, 0.03]
    m["outer"]["color"] = PEEL
    L = m["inside"]["layers"]
    L[0]["color"], L[1]["color"], L[2]["color"] = PEEL, PITH, FLESH
    if "segments" in m["inside"]:
        m["inside"]["segments"]["membrane"] = PITH
    m.update(_look([FLESH, PEEL, [0.62, 0.12, 0.1]], [0.75, 0.17, 0.08]))
    r["flecks"] = {"colors": [FLESH, FLESH], "juice": [0.5, 0.02, 0.05], "_about": "crimson flesh flecks and juice"}
    _tone(r, [0.02, 0.06, 0.13], "deep blue")
    return r


def passion_fruit():
    """Passion fruit (Mon 21 Dec 6pm): the watermelon's one-segment seeded inside, re-made: a round,
    deep purple, softly dimpled shell; a white pith ring; golden-orange jelly pulp packed with black
    seeds. A little smaller than an orange."""
    r = _fruit(80, "1 Cut vs 10,000 Cuts: Passion Fruit",
               "#080 passion fruit (10 Dec 2026, chat Claude: Mon 21 Dec 6pm): a deep purple shell; inside a "
               "white pith ring and golden jelly pulp full of black seeds.", "012_watermelon")
    r["object"].update({"size": [0.066, 0.062, 0.06],
                        "_about": "a round passion fruit, 6.6 cm long (a real one is 5 to 7 cm)"})
    SHELL, PITH, PULP, SEED = [0.2, 0.02, 0.12], [0.9, 0.84, 0.7], [0.88, 0.48, 0.0], [0.015, 0.01, 0.005]
    m = r["material"]
    o = m["outer"]
    o.pop("stripes", None)
    o.update({"color": SHELL, "roughness": 0.32, "coat": 0.35, "coat_roughness": 0.25})
    o["mottle"] = {"scale_mm": 6.0, "amount": 0.18, "detail": 3.0}
    o["spot"] = [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.0], "half": [1.0, 1.0, 1.0], "color": SHELL, "soft": 0.0,
                  "palette": [SHELL] * 6 + [[0.35, 0.06, 0.2], [0.5, 0.25, 0.32]], "piece_mm": 1.2, "gap": 0.0,
                  "_name": "fine pale freckles on the purple shell"}]
    i = m["inside"]
    i["layers"] = [{"color": SHELL, "until": 0.975}, {"color": PITH, "until": 0.84}, {"color": PULP}]
    seg = i["segments"]
    seg.update({"membrane": PULP, "until": 0.84})
    seg["jelly"] = {"subsurface": 0.5, "gloss": 0.25}
    seg["seeds"] = {"mm": 2.4, "size": 0.38, "share": 0.75, "color": SEED, "from": 0.0, "to": 0.95}
    m.update(_look([PULP, SEED, SHELL], [0.68, 0.2, 0.12]))
    r["flecks"] = {"colors": [PULP, PULP], "juice": [0.9, 0.55, 0.02], "_about": "golden pulp flecks and juice"}
    _tone(r, [0.03, 0.03, 0.1], "deep indigo")
    return r


BUILD = {"071": ("071_snow_globe", snow_globe), "074": ("074_watermelon", watermelon), "080": ("080_passion_fruit", passion_fruit),
         "078": ("078_red_dragon_fruit", red_dragon_fruit), "082": ("082_blood_orange", blood_orange)}

if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json", "and", stem + "_v6_bright.json")
