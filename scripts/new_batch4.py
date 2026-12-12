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
    # 12 Dec 2026: base_from drops the parent's score_open, so each object starts with the usual one
    # (checklist 3c); an object that wants another sets its own
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the outside colour"}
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
    # try 2 (11 Dec 05:50 review): from outside it read as a plain pale blue ball (the base hid under the
    # curve), the window was a yellow band right across the house (red and yellow stripes), the glitter
    # hid the scene and the trees stood off the cut plane. Now flatter sides so the base shows, a faint
    # snow band and house seen "through" the front glass, a small window, sparser glitter, the trees on
    # the cut plane either side of the house
    # try 4 (12 Dec, chat Claude 11 Dec 20:15): try 3's top half was solid blue with white flecks (a speckled
    # ball on a jar) and the base a thin line. Now a chunky glossy deep-red base with a gold band (a quarter of
    # the height, straight sides: the cone family's "dome" form) under a round, clear glass dome: dark (the
    # room behind it) with a faint blue tint and a few hundred sparse snowflakes; the house, three snowy pines
    # and the snow ground show through, a little right of the knife's line so frame 0's knife never hides them
    X, W, H = 0.07, 0.07, 0.08
    BASE_H = 0.02
    zn = lambda z: round(-1 + 2 * z / H, 4)
    DOME = {"t": 0.0, "dome": 0.9, "dome_cut": 0.35, "from": zn(BASE_H) + 0.0002, "pot_top": zn(BASE_H),
            "pot_w": 1.0, "trunk_w": 1.0}
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.12,
                   "taper_z": DOME,
                   "_about": "a snow globe 8 cm tall: a straight-sided base 7 cm across and 2 cm tall, a round glass "
                             "dome 6.3 cm across on top"}
    BASE, GOLD, SNOW = [0.3, 0.015, 0.02], [0.8, 0.52, 0.1], [0.9, 0.93, 0.97]
    CLEAR, WATER = [0.02, 0.035, 0.06], [0.03, 0.2, 0.55]
    RED, ROOF, WINDOW, TREE = [0.6, 0.03, 0.02], [0.9, 0.93, 0.97], [1.0, 0.72, 0.08], [0.02, 0.26, 0.07]
    base = [(BASE_H - 0.0028, BASE, 0.12, "glossy deep red base"), (BASE_H - 0.0008, GOLD, 0.2, "gold band"),
            (BASE_H, BASE, 0.12, "base rim")]
    outer_bands = zband_list(base + [(BASE_H + 0.0065, SNOW, 0.4, "snow ground seen through the glass"),
                                     (None, CLEAR, 0.02, "clear water (the dark room behind it, faint blue)")])
    inner_bands = zband_list(base + [(BASE_H + 0.006, SNOW, 0.6, "snow floor"), (None, WATER, 0.15, "water")])
    for b in outer_bands + inner_bands:
        if b.get("_name") == "gold band":
            b["metallic"] = 0.85
        if b.get("_name", "").endswith("base") or b.get("_name") == "base rim":
            b["coat"] = 1.0
    glitter = {"kind": "ellipsoid", "at": [0.0, 0.0, 0.05], "half": [0.034, 0.034, 0.028], "color": WATER,
               "soft": 0.05, "roughness": 0.15, "piece_mm": 1.3, "gap": 0.0,
               "palette": [WATER] * 22 + [[0.9, 0.92, 0.97], [0.9, 0.92, 0.97], GOLD],
               "_name": "snow and glitter in the water"}
    house = [
        glitter,
        {"kind": "box", "at": [0.0, 0.0, 0.0335], "half": [0.011, 0.011, 0.0075], "color": RED, "soft": 0.04,
         "roughness": 0.45, "_name": "red house walls"},
        {"kind": "ellipsoid", "at": [0.0, 0.0, 0.0435], "half": [0.015, 0.0145, 0.0055], "color": ROOF, "soft": 0.06,
         "roughness": 0.5, "_name": "snowy roof"},
        {"kind": "box", "at": [0.0, 0.0, 0.034], "half": [0.0035, 0.0035, 0.0032], "color": WINDOW, "soft": 0.1,
         "roughness": 0.3, "_name": "lit yellow window"},
        {"kind": "ellipsoid", "at": [0.0, 0.021, 0.036], "half": [0.0055, 0.006, 0.011], "color": TREE,
         "soft": 0.06, "roughness": 0.6, "_name": "fir tree"},
        {"kind": "ellipsoid", "at": [0.0, -0.021, 0.033], "half": [0.0045, 0.005, 0.0085], "color": TREE,
         "soft": 0.06, "roughness": 0.6, "_name": "small fir tree"}]
    D = 0.05                  # painted slabs run front to back through the dome
    XS = 0.007                # the scene sits a little right of the knife's line (x = 0) on the outside
    PINE, PSNOW = [0.02, 0.3, 0.09], [0.93, 0.95, 1.0]
    seen = [
        {"kind": "ellipsoid", "at": [0.0, 0.0, 0.05], "half": [0.034, D, 0.032], "color": CLEAR, "soft": 0.02,
         "roughness": 0.02, "piece_mm": 1.7, "gap": 0.0,
         "palette": [CLEAR] * 13 + [[0.95, 0.97, 1.0]],
         "_name": "a few hundred sparse snowflakes in clear water"},
        {"kind": "box", "at": [XS, 0.0, 0.0335], "half": [0.0105, D, 0.0072], "color": [0.78, 0.05, 0.03],
         "soft": 0.03, "roughness": 0.03, "_name": "the red house through the glass"},
        {"kind": "ellipsoid", "at": [XS, 0.0, 0.0435], "half": [0.0155, D, 0.0055], "color": [0.97, 0.98, 1.0],
         "soft": 0.05, "roughness": 0.03, "_name": "its snowy roof"},
        {"kind": "box", "at": [XS, 0.0, 0.0335], "half": [0.0032, D, 0.0032], "color": [1.0, 0.78, 0.15],
         "soft": 0.08, "roughness": 0.03, "_name": "the lit window"}]
    for x, z, h, w in ((XS + 0.021, 0.035, 0.012, 0.0062), (XS - 0.02, 0.032, 0.0095, 0.005), (XS + 0.012, 0.03, 0.007, 0.004)):
        seen += [{"kind": "ellipsoid", "at": [x, 0.0, z], "half": [w, D, h], "color": PINE, "soft": 0.05,
                  "roughness": 0.03, "_name": "snowy pine"},
                 {"kind": "ellipsoid", "at": [x, 0.0, z + h * 0.55], "half": [w * 0.55, D, h * 0.35], "color": PSNOW,
                  "soft": 0.1, "roughness": 0.03, "_name": "snow on the pine's top"}]
    r["material"] = {
        "_about": "snow globe try 4: clear glass dome over a dark room, sparse snowflakes, the house, three snowy pines "
                  "and snow ground showing through; chunky glossy deep-red base with a gold band; inside glittering "
                  "blue water, a snow floor, the red house cut open, fir trees",
        "outer": {"color": CLEAR, "roughness": 0.02, "coat": 1.0, "coat_roughness": 0.01, "specular": 0.9,
                  "z_bands": outer_bands,
                  "spot": seen,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 4.0, "color_var": 0.02, "coarse_var": 0.03, "bump": 0.0,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.15}},
        "inside": {"layers": [{"color": WATER}], "roughness": 0.15, "specular": 0.6, "z_bands": inner_bands,
                   "spot": house, "taper_z": DOME},
        **_look([WATER, [0.1, 0.42, 0.85], RED, BASE, TREE], [0.5, 0.2, 0.12, 0.1, 0.08])}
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
    # try 2 (11 Dec 08:00 review: no seeds showed; the old 0.26 mm seeds vanish at this camera distance):
    # bigger, a little sparser black seeds, like the kiwano's that read well
    m["inside"]["segments"]["seeds"].update({"mm": 1.9, "size": 0.34, "share": 0.55})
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


def _rings(dark, light, n, core, outer_until=0.975):
    """Onion-style rings, skin first: n pairs of a thick dark band and a thinner light band, then the core."""
    L, step = [], (outer_until - 0.1) / n
    u = outer_until
    for _ in range(n):
        L.append({"color": dark, "until": round(u - step * 0.55, 3)})
        L.append({"color": light, "until": round(u - step, 3)})
        u -= step
    L.append({"color": core})
    return L


def red_cabbage():
    """Red cabbage (Thu 24 Dec 6pm): the onion's round rings made into wavy purple and white leaf
    swirls (the geode's ring_wobble), under a waxy purple outer leaf."""
    r = _fruit(83, "1 Cut vs 10,000 Cuts: Red Cabbage",
               "#083 red cabbage (10 Dec 2026, chat Claude: Thu 24 Dec 6pm): a waxy purple head; every cut shows "
               "wavy purple and white leaf swirls.", "005_onion")
    r["object"].update({"size": [0.074, 0.072, 0.068], "neck_mm": 0.0,
                        "_about": "a round cabbage head, 7.4 cm across (no neck)"})
    PURPLE, WHITE, LEAF, LILAC = [0.26, 0.015, 0.2], [0.86, 0.8, 0.9], [0.22, 0.06, 0.26], [0.55, 0.3, 0.62]
    m = r["material"]
    m["outer"].update({"color": LEAF, "roughness": 0.3, "coat": 0.4, "coat_roughness": 0.3})
    m["outer"]["mottle"] = {"scale_mm": 12.0, "amount": 0.2, "detail": 3.0}
    m["inside"]["layers"] = [{"color": LEAF, "until": 0.985}] + _rings(PURPLE, WHITE, 11, WHITE, 0.975)
    m["inside"]["ring_wobble"] = [{"scale_mm": 16.0, "amount": 0.07}, {"scale_mm": 5.0, "amount": 0.025}]
    m.update(_look([PURPLE, LILAC, LEAF], [0.6, 0.3, 0.1]))
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [PURPLE, WHITE], "juice": None, "_about": "purple and white leaf bits"}
    _tone(r, [0.02, 0.07, 0.05], "deep green")
    return r


def candy_beetroot():
    """Candy-stripe beetroot (Tue 29 Dec 6pm): the onion's rings as Chioggia beetroot: hot pink and
    white target rings under an earthy red-purple skin, with a short root nub."""
    r = _fruit(87, "1 Cut vs 10,000 Cuts: Candy Stripe Beetroot",
               "#087 candy-stripe beetroot (10 Dec 2026, chat Claude: Tue 29 Dec 6pm): an earthy red skin; every "
               "cut shows hot pink and white target rings.", "005_onion")
    r["object"].update({"size": [0.066, 0.066, 0.062], "neck_mm": 4.0,
                        "_about": "a round beetroot, 6.6 cm, a short neck"})
    PINK, WHITE, SKIN, ROSE = [0.72, 0.03, 0.26], [0.9, 0.82, 0.84], [0.3, 0.03, 0.08], [0.85, 0.35, 0.5]
    m = r["material"]
    m["outer"].update({"color": SKIN, "roughness": 0.55, "coat": 0.1})
    m["outer"]["mottle"] = {"scale_mm": 8.0, "amount": 0.18, "detail": 3.0}
    m["inside"]["layers"] = [{"color": SKIN, "until": 0.985}] + _rings(PINK, WHITE, 7, PINK, 0.975)
    m["inside"]["ring_wobble"] = [{"scale_mm": 20.0, "amount": 0.025}]
    m.update(_look([PINK, ROSE, SKIN], [0.62, 0.28, 0.1]))
    r["flecks"] = {"colors": [PINK, PINK], "juice": [0.6, 0.02, 0.2], "_about": "pink flecks and beet juice"}
    _tone(r, [0.02, 0.07, 0.05], "deep green")
    return r


def fig():
    """Fig (Mon 28 Dec 6pm): the orange's wedge segments made into a fig's starburst: a deep purple
    skin, a thin cream rim, then fine pink-red strands radiating to the middle with tiny golden seeds."""
    from new_batch3 import orange
    r = orange()
    r["test_number"] = 86
    r["title"] = "1 Cut vs 10,000 Cuts: Fig"
    r["_about"] = ("#086 fig (10 Dec 2026, chat Claude: Mon 28 Dec 6pm): a deep purple skin; every cut shows a pink "
                   "starburst of fine strands with tiny golden seeds inside a cream rim.")
    r["_about_v6"] = ABOUT.format("new_batch3.orange")
    r["object"]["size"] = [0.062, 0.058, 0.058]
    # try 2 (11 Dec 01:00 review: try 1 read as a grapefruit: thick white rim, citrus segment lines): a thin
    # pink-cream rim, deep crimson flesh, no pale membrane lines, many more golden seeds
    SKIN, RIM, FLESH, SEED = [0.17, 0.03, 0.12], [0.88, 0.62, 0.5], [0.55, 0.02, 0.07], [0.8, 0.55, 0.1]
    m = r["material"]
    m["outer"]["color"] = SKIN
    m["outer"]["mottle"] = {"scale_mm": 7.0, "amount": 0.2, "detail": 3.0}
    L = m["inside"]["layers"]
    L[0]["color"], L[1]["color"], L[2]["color"] = SKIN, RIM, FLESH
    L[1]["until"] = 0.89
    seg = m["inside"]["segments"]
    seg.update({"count": 28, "membrane": [0.7, 0.12, 0.16], "membrane_w": 0.006, "core": 0.1, "until": 0.89})
    seg["seeds"] = {"mm": 1.1, "size": 0.3, "share": 0.7, "color": SEED, "from": 0.12, "to": 0.85}
    seg.pop("sacs", None)
    m.update(_look([FLESH, [0.8, 0.2, 0.3], SKIN], [0.62, 0.22, 0.16]))
    r["flecks"] = {"colors": [FLESH, FLESH], "juice": [0.7, 0.1, 0.15], "_about": "pink flesh flecks"}
    _tone(r, [0.02, 0.07, 0.05], "deep green")
    return r


def _box_dessert(num, title, about, size):
    """A box-shaped dessert on the tiramisu's rounds (rounded box). Its halves lean back 25 degrees
    (like the tiramisu, 10 Dec) so the cut face shows."""
    r = _base("040_dubai_chocolate_v6", num, title, about)
    r["object"] = {"shape": "rounded_box", "size": size, "roundness": 0.08}
    r["rounds"][0].update({"halves_flat": False, "halves_lean_deg": 25})
    r["particles"] = "crumbs"
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": round(size[2] * 100 * 0.5, 1)})
    return r


def battenberg():
    """Battenberg cake (Thu 31 Dec main): four long sponge bars, pink and yellow in a checkerboard,
    stuck with apricot jam and wrapped in yellow marzipan. The bars run along X (the knife's path), so
    every cut shows the four squares."""
    S = [0.085, 0.05, 0.05]
    r = _box_dessert(76, "1 Cut vs 10,000 Cuts: Battenberg Cake",
                     "#076 Battenberg cake (10 Dec 2026, chat Claude: Thu 31 Dec main): a marzipan-wrapped block; "
                     "every cut shows the pink and yellow checkerboard.", S)
    r["object"]["_about"] = "an 8.5 cm Battenberg, 5 x 5 cm across"
    MARZ, JAM, PINK, YEL = [0.9, 0.74, 0.32], [0.62, 0.22, 0.02], [0.85, 0.22, 0.38], [0.95, 0.72, 0.1]
    q, t = 0.0112, 0.0026          # half a square; marzipan thickness
    bars = []
    for iy, sy in enumerate((-1, 1)):
        for iz, sz in enumerate((-1, 1)):
            bars.append({"kind": "box", "at": [0.0, sy * (q + 0.0006), S[2] / 2 + sz * (q + 0.0006)],
                         "half": [0.2, q, q], "color": PINK if (iy + iz) % 2 == 0 else YEL, "soft": 0.03,
                         "roughness": 0.75, "_name": "sponge bar"})
    r["material"] = {
        "_about": "Battenberg: yellow marzipan outside, a thin apricot jam glue, four sponge bars in a checkerboard",
        "outer": {"color": MARZ, "roughness": 0.55, "coat": 0.1, "specular": 0.3,
                  "grain": {"scale_mm": 0.3, "coarse_mm": 1.2, "color_var": 0.03, "coarse_var": 0.03, "bump": 0.12,
                            "pits": 0.05, "pit_depth": 0.2, "sparkle": 0.0}},
        "inside": {"layers": [{"color": MARZ, "until": 0.9}, {"color": JAM}], "roughness": 0.6, "ring_power": 6,
                   "spot": bars,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.04, "coarse_var": 0.04, "bump": 0.15,
                             "pits": 0.06, "pit_depth": 0.2}},
        **_look([PINK, YEL, MARZ], [0.4, 0.4, 0.2])}
    r["flecks"] = {"colors": [PINK, YEL, MARZ], "juice": None, "_about": "pink and yellow sponge crumbs"}
    _tone(r, [0.03, 0.06, 0.1], "deep blue")
    return r


def mooncake():
    """Mooncake (Wed 30 Dec 6pm): a round golden-brown baked mooncake; inside smooth lotus seed paste
    and a whole salted egg yolk, bright orange, in the middle (the cut goes through it)."""
    r = _base("054_christmas_pudding_v6", 88, "1 Cut vs 10,000 Cuts: Mooncake",
              "#088 mooncake (10 Dec 2026, chat Claude: Wed 30 Dec 6pm): a golden baked mooncake; the halving shows "
              "the smooth lotus paste and the bright orange salted egg yolk.")
    X, W, H = 0.07, 0.07, 0.04
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.25,
                   "_about": "a round mooncake 7 cm across, 4 cm tall, softly rounded edges"}
    # try 2 (11 Dec 01:00 review: the yolk hardly showed against a tan paste): a dark lotus paste, a deep
    # orange-red yolk, a little bigger
    # try 3 (12 Dec, chat Claude 16:55 breakout rules): a golden glossy crust with a pressed pattern on top
    # (a scalloped flower rim, petals and a round centre motif, the low parts darker), and a bright orange
    # salted-egg-yolk centre with a gloss in the dark paste
    CRUST, PASTE, YOLK, TOP = [0.6, 0.27, 0.035], [0.16, 0.06, 0.015], [0.95, 0.28, 0.0], [0.5, 0.21, 0.025]   # try 2: golden, a deeper yolk
    DEEP, HI = [0.22, 0.07, 0.01], [0.78, 0.42, 0.06]
    import math
    pat = [{"at": [0.0, 0.0, H], "half": [0.0105, 0.0105, 0.004], "color": DEEP, "soft": 0.08, "roughness": 0.3,
            "_name": "pressed centre ring"},
           {"at": [0.0, 0.0, H], "half": [0.0078, 0.0078, 0.0045], "color": HI, "soft": 0.1, "roughness": 0.2,
            "_name": "raised centre motif"}]
    for k in range(8):                       # eight petals round the centre
        a = 2 * math.pi * k / 8
        pat.append({"at": [round(0.0175 * math.cos(a), 5), round(0.0175 * math.sin(a), 5), H],
                    "half": [0.0048, 0.0048, 0.004], "color": HI, "soft": 0.12, "roughness": 0.2,
                    "_name": "raised petal"})
    for k in range(20):                      # the scalloped rim: dark pressed dents all round the top edge
        a = 2 * math.pi * (k + 0.5) / 20
        pat.append({"at": [round(0.0285 * math.cos(a), 5), round(0.0285 * math.sin(a), 5), H],
                    "half": [0.0025, 0.0025, 0.0045], "color": DEEP, "soft": 0.2, "roughness": 0.35,
                    "_name": "scallop dent"})
    r["material"] = {
        "_about": "mooncake: glossy golden crust with a pressed flower pattern, lotus seed paste, a bright salted egg yolk",
        "outer": {"color": CRUST, "roughness": 0.22, "coat": 0.6, "coat_roughness": 0.15, "specular": 0.5,
                  "spot": pat,
                  "z_bands": zband_list([(0.034, CRUST, 0.25, "crust side"), (None, TOP, 0.2, "glazed top")]),
                  "grain": {"scale_mm": 0.4, "coarse_mm": 3.0, "color_var": 0.05, "coarse_var": 0.08, "bump": 0.2,
                            "pits": 0.1, "pit_depth": 0.2, "sparkle": 0.0}},
        "inside": {"layers": [{"color": CRUST, "until": 0.94}, {"color": PASTE}], "roughness": 0.45,
                   "spot": [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.019], "half": [0.0155, 0.0155, 0.012],
                             "color": YOLK, "soft": 0.03, "roughness": 0.45, "_name": "salted egg yolk"}],
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.03, "coarse_var": 0.03, "bump": 0.1,
                             "pits": 0.03, "pit_depth": 0.2}},
        **_look([PASTE, YOLK, CRUST], [0.55, 0.25, 0.2])}
    r.pop("strands", None)
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the golden crust"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [PASTE, CRUST, YOLK], "juice": None, "_about": "paste and crust crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 2.0})
    _tone(r, [0.1, 0.02, 0.03], "deep red (lantern)")
    return r


def crayon_bundle():
    """Crayon bundle (Sat 2 Jan 6pm): twelve crayons in a 4 x 3 bundle, lying along X, each in its own
    colour, wrapped in paper of the same colour. Every cut shows twelve coloured circles."""
    S = [0.09, 0.044, 0.033]
    r = _box_dessert(91, "1 Cut vs 10,000 Cuts: Crayon Bundle",
                     "#091 crayon bundle (10 Dec 2026, chat Claude: Sat 2 Jan 6pm): twelve crayons in every colour; "
                     "each cut shows twelve coloured circles.", S)
    r["object"].update({"roundness": 0.3, "_about": "a 9 cm bundle of 12 crayons, 4 wide and 3 high"})
    COLS = [[0.75, 0.02, 0.02], [0.95, 0.3, 0.0], [0.95, 0.75, 0.02], [0.2, 0.6, 0.05], [0.0, 0.35, 0.12],
            [0.0, 0.5, 0.75], [0.02, 0.12, 0.65], [0.3, 0.05, 0.55], [0.85, 0.15, 0.45], [0.35, 0.15, 0.03],
            [0.05, 0.05, 0.05], [0.6, 0.6, 0.6]]
    # try 2 (11 Dec 05:40 review: the outside was mostly black, only the outer crayons' edges showed, and
    # the 10K dust turned all green, the nearest powder colour to the black gaps): the outside is
    # tiled with each crayon's colour cell, the crayons are fatter (less gap), all 12 colours are powder
    # (try 2b, 11 Dec 08:00: half 0.0053 stopped 0.2 mm inside the outer surface, so the outside stayed
    # black; 0.0062 reaches past it, neighbours overlap by under a millimetre)
    rr = 0.0054
    cells = []
    crayons = []
    k = 0
    for iz in range(3):
        for iy in range(4):
            crayons.append({"kind": "ellipsoid", "at": [0.0, (iy - 1.5) * 0.011, 0.0055 + iz * 0.011],
                            "half": [1.0, rr, rr], "color": COLS[k], "soft": 0.05, "roughness": 0.5,
                            "_name": "crayon"})
            cells.append({"kind": "box", "at": [0.0, (iy - 1.5) * 0.011, 0.0055 + iz * 0.011],
                           "half": [1.0, 0.0062, 0.0062], "color": COLS[k], "soft": 0.02, "roughness": 0.5,
                           "_name": "crayon's paper seen from outside"})
            k += 1
    r["material"] = {
        "_about": "crayon bundle: twelve wax crayons in coloured paper; the gaps between them are dark",
        "outer": {"color": [0.08, 0.08, 0.08], "roughness": 0.6, "specular": 0.3, "spot": cells,
                  "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.02, "coarse_var": 0.02, "bump": 0.05,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": [0.06, 0.06, 0.06]}], "roughness": 0.55, "spot": crayons},
        **_look(COLS, [round(1 / 12, 4)] * 11 + [round(1 - 11 * round(1 / 12, 4), 4)])}
    r["flecks"] = {"colors": COLS[:6], "juice": None, "_about": "wax crumbs"}
    _tone(r, [0.06, 0.06, 0.08], "graphite")
    return r


def _ball(num, title, about, d):
    """A ball (sphere) on the golf ball's v6 rounds, d metres across."""
    r = _base("037_golf_ball_v6", num, title, about)
    r["object"] = {"shape": "sphere", "size": [d, d, d], "roundness": 1.0}
    r["camera"].update({"aim_z_cm": round(d * 100 * 0.5, 1)})
    r["particles"] = "crumbs"
    r["sound_profile"] = "hard"
    return r


def baseball():
    """Baseball (Sun 3 Jan main): white leather with a red stitched seam; inside a thin leather shell,
    thick wool windings (cream, grey and white yarn bands), a red rubber layer and a cork core."""
    r = _ball(79, "1 Cut vs 10,000 Cuts: Baseball",
              "#079 baseball (10 Dec 2026, chat Claude: Sun 3 Jan main): white leather and red stitches; the "
              "halving shows the wool windings, the red rubber and the cork core.", 0.062)
    LEATHER, RED, CREAM, GREY, RUBBER, CORK = ([0.86, 0.84, 0.78], [0.72, 0.03, 0.03], [0.78, 0.72, 0.58],
                                               [0.42, 0.42, 0.45], [0.55, 0.04, 0.03], [0.5, 0.3, 0.12])
    seam = [{"kind": "ring", "at": [0.0, s * 0.017, 0.031], "R": 0.026, "half": [0.0022, 0.0022, 0.0],
             "color": RED, "soft": 0.1, "roughness": 0.5, "palette": [RED, RED, LEATHER], "piece_mm": 1.4,
             "gap": 0.15, "_name": "red stitched seam"} for s in (-1, 1)]
    wool = []
    u = 0.955
    for k in range(7):
        wool.append({"color": [CREAM, GREY, [0.7, 0.7, 0.68]][k % 3], "until": round(u - 0.06, 3)})
        u -= 0.06
    r["material"] = {
        "_about": "baseball: white leather, red stitches; leather shell, wool windings, red rubber, cork core",
        "outer": {"color": LEATHER, "roughness": 0.45, "coat": 0.2, "specular": 0.35, "spot": seam,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.03, "coarse_var": 0.04, "bump": 0.2,
                            "pits": 0.15, "pit_depth": 0.15, "sparkle": 0.0}},
        "inside": {"layers": [{"color": LEATHER, "until": 0.955}] + wool +
                             [{"color": RUBBER, "until": 0.36}, {"color": CORK}],
                   "roughness": 0.7, "ring_power": 2, "ring_wobble": [{"scale_mm": 1.5, "amount": 0.012}],
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.3,
                             "pits": 0.2, "pit_depth": 0.3}},
        **_look([CREAM, GREY, RED, CORK], [0.45, 0.3, 0.12, 0.13])}
    r["flecks"] = {"colors": [CREAM, GREY, CORK], "juice": None, "_about": "yarn fluff and cork crumbs"}
    _tone(r, [0.02, 0.05, 0.12], "navy")
    return r


def disco_ball():
    """Disco ball (Fri 1 Jan main): mirror tiles with dark seams all over; inside a thin glue layer and a
    foam core. The tiles are metallic, so they flash in the light."""
    r = _ball(77, "1 Cut vs 10,000 Cuts: Disco Ball",
              "#077 disco ball (10 Dec 2026, chat Claude: Fri 1 Jan main, for New Year): mirror tiles all over; "
              "inside a grey glue layer and a pale blue foam core.", 0.066)
    # try 2 (11 Dec 05:40 review: the tiles never showed, the ball read as black chrome reflecting the dark
    # room): rougher tiles (0.28) so each catches the spotlight, tinted, with wider dark seams; a
    # polystyrene foam core with a bead texture
    SILVER, SEAM, GLUE, FOAM = [0.85, 0.86, 0.9], [0.03, 0.03, 0.035], [0.3, 0.3, 0.33], [0.72, 0.78, 0.88]
    tiles = [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.033], "half": [1.0, 1.0, 1.0], "color": SEAM, "soft": 0.0,
              "metallic": 1.0, "roughness": 0.28, "palette": [SILVER, [0.6, 0.65, 0.8], [0.97, 0.97, 0.99],
                                                              [0.85, 0.7, 0.9], [0.7, 0.85, 0.95]],
              "piece_mm": 3.6, "gap": 0.16, "_name": "mirror tiles with dark seams"}]
    r["material"] = {
        "_about": "disco ball: mirror tiles (metallic) with dark seams; grey glue; pale blue foam core",
        "outer": {"color": SILVER, "roughness": 0.28, "metallic": 1.0, "coat": 0.5, "specular": 0.8, "spot": tiles,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.0, "coarse_var": 0.0, "bump": 0.0,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": SILVER, "until": 0.97}, {"color": GLUE, "until": 0.94}, {"color": FOAM}],
                   "roughness": 0.8, "ring_power": 2,
                   "grain": {"scale_mm": 1.2, "coarse_mm": 3.0, "color_var": 0.08, "coarse_var": 0.05, "bump": 0.6,
                             "pits": 0.5, "pit_depth": 0.4}},
        **_look([FOAM, [0.4, 0.5, 0.75], [0.7, 0.5, 0.85]], [0.6, 0.25, 0.15])}
    r["flecks"] = {"colors": [SILVER, FOAM], "juice": None, "_about": "tile glints and foam crumbs"}
    _tone(r, [0.06, 0.02, 0.1], "deep purple (party)")
    return r


def kiwano():
    """Horned melon / kiwano (Wed 30 Dec main): the passion fruit's seeded inside made into a kiwano: an
    oval, spotted bright orange skin; inside bright green jelly packed with pale seeds. (The horns are
    painted as pale spots for now: the pipeline has no spiky skin; chat Claude to judge on stills.)"""
    r = passion_fruit()
    r["test_number"] = 75
    r["title"] = "1 Cut vs 10,000 Cuts: Horned Melon"
    r["_about"] = ("#075 horned melon / kiwano (10 Dec 2026, chat Claude: Wed 30 Dec main): a spotted orange skin; "
                   "every cut shows bright green jelly packed with pale seeds.")
    r["object"].update({"size": [0.09, 0.062, 0.06], "_about": "an oval kiwano, 9 cm long"})
    SKIN, RIND, JELLY, SEED = [0.95, 0.4, 0.0], [0.55, 0.65, 0.2], [0.18, 0.62, 0.04], [0.85, 0.85, 0.65]
    m = r["material"]
    m["outer"].update({"color": SKIN, "roughness": 0.3})
    m["outer"]["spot"] = [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.0], "half": [1.0, 1.0, 1.0], "color": SKIN,
                           "soft": 0.0, "palette": [SKIN] * 5 + [[0.98, 0.85, 0.45], [0.75, 0.25, 0.0]],
                           "piece_mm": 4.0, "gap": 0.0, "_name": "pale horn bases on the orange skin"}]
    m["outer"]["mottle"] = {"scale_mm": 10.0, "amount": 0.15, "detail": 3.0}
    i = m["inside"]
    i["layers"] = [{"color": SKIN, "until": 0.975}, {"color": RIND, "until": 0.9}, {"color": JELLY}]
    i["segments"].update({"membrane": JELLY, "until": 0.9})
    i["segments"]["seeds"].update({"color": SEED, "mm": 2.8, "size": 0.36, "share": 0.6})
    m.update(_look([JELLY, [0.1, 0.4, 0.02], SKIN], [0.7, 0.15, 0.15]))
    r["flecks"] = {"colors": [JELLY, JELLY], "juice": [0.3, 0.7, 0.05], "_about": "green jelly flecks"}
    _tone(r, [0.02, 0.04, 0.12], "deep blue")
    return r


def bowling_ball():
    """Bowling ball (Sun 27 Dec 6pm): a glossy purple and blue marbled ball with three finger holes;
    inside a coloured coverstock shell, grey filler and an odd-shaped bright yellow weight block (a
    bulb with a flat cap) that the halving cuts through."""
    r = _ball(85, "1 Cut vs 10,000 Cuts: Bowling Ball",
              "#085 bowling ball (10 Dec 2026, chat Claude: Sun 27 Dec 6pm): a glossy marbled ball; the halving "
              "shows the odd-shaped yellow weight block inside the grey filler.", 0.07)
    PURPLE, BLUE, FILL, CORE, CAP = [0.22, 0.02, 0.45], [0.03, 0.1, 0.55], [0.4, 0.4, 0.44], [0.95, 0.7, 0.0], [0.85, 0.1, 0.05]
    holes = [{"kind": "ellipsoid", "at": [x, -0.03, z], "half": [0.004, 0.012, 0.004], "color": [0.01, 0.01, 0.01],
              "soft": 0.1, "roughness": 0.9, "_name": "finger hole"} for x, z in ((-0.006, 0.05), (0.006, 0.05), (0.0, 0.037))]
    r["material"] = {
        "_about": "bowling ball: glossy purple-blue marble; coverstock, grey filler, yellow weight block, red cap",
        "outer": {"color": PURPLE, "roughness": 0.06, "coat": 1.0, "coat_roughness": 0.03, "specular": 0.6,
                  "spot": [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.035], "half": [1.0, 1.0, 1.0], "color": PURPLE,
                            "soft": 0.0, "palette": [PURPLE, BLUE, [0.45, 0.08, 0.62], PURPLE, [0.08, 0.2, 0.7]],
                            "piece_mm": 9.0, "gap": 0.0, "roughness": 0.06, "_name": "purple and blue marbling"}] + holes,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.0, "coarse_var": 0.0, "bump": 0.0,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": PURPLE, "until": 0.88}, {"color": FILL}], "roughness": 0.6, "ring_power": 2,
                   "ring_wobble": [{"scale_mm": 12.0, "amount": 0.03}],
                   "spot": [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.031], "half": [0.012, 0.012, 0.017], "color": CORE,
                             "soft": 0.04, "roughness": 0.4, "_name": "weight block bulb"},
                            {"kind": "ellipsoid", "at": [0.0, 0.0, 0.045], "half": [0.016, 0.016, 0.006], "color": CORE,
                             "soft": 0.04, "roughness": 0.4, "_name": "weight block cap"},
                            {"kind": "box", "at": [0.0, 0.0, 0.051], "half": [0.008, 0.008, 0.003], "color": CAP,
                             "soft": 0.05, "roughness": 0.4, "_name": "red top pin"}],
                   "grain": {"scale_mm": 0.4, "coarse_mm": 1.5, "color_var": 0.04, "coarse_var": 0.04, "bump": 0.15,
                             "pits": 0.05, "pit_depth": 0.2}},
        **_look([FILL, PURPLE, CORE, BLUE], [0.4, 0.3, 0.18, 0.12])}
    r["flecks"] = {"colors": [PURPLE, CORE], "juice": None, "_about": "resin chips"}
    _tone(r, [0.08, 0.06, 0.02], "warm amber")
    return r


def pinata():
    """Piñata (Fri 25 Dec 6pm): the star cookie's outline made thick (a 5 cm star), covered in rainbow
    paper fringe bands; inside a thin cardboard shell packed with colourful wrapped sweets."""
    r = _base("056_star_cookie_v6", 84, "1 Cut vs 10,000 Cuts: Piñata",
              "#084 piñata (10 Dec 2026, chat Claude: Fri 25 Dec 6pm): a rainbow paper star; the halving shows it "
              "packed with colourful sweets.")
    r["object"].update({"size": [0.0868, 0.0832, 0.05], "_about": "a 8.7 cm star piñata, 5 cm thick (the star "
                                                                   "outline's own width and height, 11 Dec)"})
    BANDS = [[0.85, 0.05, 0.3], [0.95, 0.4, 0.0], [0.95, 0.78, 0.02], [0.1, 0.65, 0.15], [0.02, 0.45, 0.85],
             [0.45, 0.1, 0.7]]
    CARD = [0.55, 0.38, 0.18]
    fringe = zband_list([(round(0.05 * (k + 1) / 6, 4) if k < 5 else None, c, 0.7, "paper fringe")
                         for k, c in enumerate(BANDS)])
    sweets = [{"kind": "box", "at": [0.0, 0.0, 0.025], "half": [1.0, 1.0, 0.0215], "color": [0.1, 0.06, 0.03],
               "soft": 0.0, "palette": BANDS + [[0.95, 0.95, 0.9], [0.85, 0.05, 0.3]], "piece_mm": 4.5,
               "gap": 0.08, "roughness": 0.2, "_name": "wrapped sweets"}]
    r["material"] = {
        "_about": "piñata: rainbow crepe-paper fringe bands; cardboard shell; packed with sweets",
        "outer": {"color": BANDS[0], "roughness": 0.75, "specular": 0.2, "z_bands": fringe,
                  "grain": {"scale_mm": 0.4, "coarse_mm": 2.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.6,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": CARD}], "roughness": 0.4, "spot": sweets,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.02, "coarse_var": 0.02, "bump": 0.1,
                             "pits": 0.0, "pit_depth": 0.0}},
        **_look(BANDS, [0.17] * 5 + [0.15])}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": BANDS[:4], "juice": None, "_about": "paper and sweet bits"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 2.5})
    _tone(r, [0.03, 0.05, 0.12], "deep blue")
    return r


def matryoshka():
    """Matryoshka doll (Tue 22 Dec main): a tall rounded doll (the cake shape with a dome top), painted
    red with a gold band, a face, a black headscarf edge and a flower apron. Inside: four smaller dolls,
    each a thin pale-wood shell painted a different colour, with a dark hollow gap between them, and
    a smallest solid doll in the middle. Every cut shows the nested shells."""
    r = _base("054_christmas_pudding_v6", 72, "1 Cut vs 10,000 Cuts: Matryoshka Doll",
              "#072 matryoshka doll (10 Dec 2026, chat Claude: Tue 22 Dec main): a painted wooden doll; the halving "
              "shows four smaller painted dolls nested inside, each in its own colour.")
    # try 2 (12 Dec, chat Claude 11 Dec 20:15: "the cut face passes, frame 0 reads as a red egg"): the doll
    # shape (a round head narrower than the body, a waist between), a painted face (eyes, rosy cheeks, red lips,
    # hair), a headscarf, a floral apron, glossy lacquer; inside, the nested shells follow the doll's outline
    # (the cone family's "profile") with thin near-black gaps between them, so it reads as dolls inside dolls
    import math
    X, W, H = 0.056, 0.056, 0.088
    prof = []
    for k in range(41):
        u = k / 40
        body = math.sqrt(max(0.0, 1 - ((u - 0.3) / 0.42) ** 2))
        head = 0.74 * math.sqrt(max(0.0, 1 - ((u - 0.775) / 0.235) ** 2))
        w = (body ** 6 + head ** 6) ** (1 / 6)          # a smooth union: the waist eases into the head
        prof.append([round(u, 4), round(max(w, 0.03), 4)])
    PROF = {"t": 0.0, "profile": prof, "from": -1.0}
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.12,
                   "taper_z": PROF,
                   "_about": "a matryoshka 8.8 cm tall: a 5.6 cm round body, a waist and a 4.1 cm round head"}
    RED, GOLD, SKIN, BLACK, WOOD, GAP = ([0.7, 0.03, 0.03], [0.85, 0.55, 0.05], [0.95, 0.72, 0.55],
                                         [0.02, 0.02, 0.02], [0.85, 0.62, 0.35], [0.008, 0.005, 0.003])
    BLUE, GREEN, YEL, PINK = [0.03, 0.18, 0.7], [0.03, 0.45, 0.12], [0.95, 0.7, 0.03], [0.85, 0.15, 0.4]
    HAIR, CREAM, LIPS, ROSE = [0.18, 0.07, 0.02], [0.96, 0.92, 0.8], [0.8, 0.02, 0.05], [0.95, 0.35, 0.35]
    fy, hz = -0.02, 0.0682                    # the face: on the head's front
    face = [{"kind": "ellipsoid", "at": [0.0, fy, hz], "half": [0.0115, 0.012, 0.0125], "color": SKIN,
             "soft": 0.06, "roughness": 0.2, "_name": "face"},
            {"kind": "ellipsoid", "at": [0.0, fy, hz + 0.0102], "half": [0.0118, 0.012, 0.0045], "color": HAIR,
             "soft": 0.1, "roughness": 0.25, "_name": "hair"},
            {"kind": "ellipsoid", "at": [-0.0042, fy, hz + 0.0012], "half": [0.0014, 0.012, 0.0017], "color": BLACK,
             "soft": 0.1, "roughness": 0.2, "_name": "left eye"},
            {"kind": "ellipsoid", "at": [0.0042, fy, hz + 0.0012], "half": [0.0014, 0.012, 0.0017], "color": BLACK,
             "soft": 0.1, "roughness": 0.2, "_name": "right eye"},
            {"kind": "ellipsoid", "at": [-0.0063, fy, hz - 0.0035], "half": [0.0028, 0.012, 0.0024], "color": ROSE,
             "soft": 0.4, "roughness": 0.2, "_name": "left rosy cheek"},
            {"kind": "ellipsoid", "at": [0.0063, fy, hz - 0.0035], "half": [0.0028, 0.012, 0.0024], "color": ROSE,
             "soft": 0.4, "roughness": 0.2, "_name": "right rosy cheek"},
            {"kind": "ellipsoid", "at": [0.0, fy, hz - 0.0068], "half": [0.0027, 0.012, 0.0012], "color": LIPS,
             "soft": 0.15, "roughness": 0.2, "_name": "red lips"},
            {"kind": "ellipsoid", "at": [0.0, -0.028, 0.025], "half": [0.016, 0.012, 0.02], "color": CREAM,
             "soft": 0.05, "roughness": 0.2, "_name": "apron"}]
    for (x, z, c) in ((0.0, 0.03, PINK), (-0.0075, 0.019, BLUE), (0.0075, 0.019, YEL), (0.0, 0.012, PINK)):
        face += [{"kind": "ellipsoid", "at": [x, -0.03, z], "half": [0.0042, 0.012, 0.0042], "color": c, "soft": 0.1,
                  "roughness": 0.2, "palette": [c, c, GOLD], "piece_mm": 2.0, "gap": 0.15, "_name": "flower on the apron"},
                 {"kind": "ellipsoid", "at": [x, -0.03, z], "half": [0.0013, 0.012, 0.0013], "color": GOLD, "soft": 0.1,
                  "roughness": 0.2, "_name": "flower's centre"}]
    for k in range(10):                        # the headscarf's little gold flowers, round the head
        a = 2 * math.pi * k / 10 + 0.3
        if abs(math.sin(a) + 1) < 0.45:        # (not over the face, which is at the front: -y)
            continue
        face.append({"kind": "ellipsoid", "at": [round(0.0205 * math.cos(a), 5), round(0.0205 * math.sin(a), 5), 0.071],
                     "half": [0.0024, 0.0024, 0.0024], "color": GOLD, "soft": 0.2, "roughness": 0.2,
                     "_name": "gold flower on the headscarf"})
    bands = zband_list([(0.051, RED, 0.18, "red dress"), (0.0545, GOLD, 0.15, "gold band at the waist"),
                        (None, RED, 0.18, "red headscarf")])
    for b_ in bands:
        if b_.get("_name", "").startswith("gold"):
            b_["metallic"] = 0.7
    shells, u = [], 0.985
    for col in (RED, BLUE, GREEN, YEL):
        shells += [{"color": col, "until": round(u - 0.03, 3)}, {"color": WOOD, "until": round(u - 0.085, 3)},
                   {"color": GAP, "until": round(u - 0.13, 3)}]
        u -= 0.17
    shells += [{"color": PINK, "until": round(u - 0.04, 3)}, {"color": WOOD}]
    r["material"] = {
        "_about": "matryoshka: glossy lacquered painted wood, a face, hair, headscarf, floral apron; inside four nested "
                  "painted shells following the doll's outline with dark gaps, and a solid little doll",
        "outer": {"color": RED, "roughness": 0.15, "coat": 1.0, "coat_roughness": 0.04, "specular": 0.5,
                  "z_bands": bands, "spot": face,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 4.0, "color_var": 0.02, "coarse_var": 0.03, "bump": 0.02,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": shells, "roughness": 0.5, "ring_power": 2, "along_x": 1.0, "taper_z": PROF,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.5, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.1,
                             "pits": 0.0, "pit_depth": 0.0}},
        **_look([RED, BLUE, GREEN, YEL, WOOD], [0.24, 0.2, 0.2, 0.18, 0.18])}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [RED, WOOD, BLUE], "juice": None, "_about": "painted wood chips"}
    r["sound_profile"] = "hard"
    r["camera"].update({"aim_z_cm": 4.2})
    r["frame0_rest"] = {"z": 1.06, "_about": "frame 0: the knife's edge just above the head, so the face shows"}
    _tone(r, [0.02, 0.06, 0.1], "deep teal")
    return r


def cassette():
    """Cassette tape (Tue 22 Dec 6pm): a black cassette lying flat, a cream label with an orange stripe
    and a clear window over two reels. Inside: the black shell, two big reels of brown tape round white
    hubs, and a thin metal shield strip at the front. A stylised 2 cm thick cassette, so the cubes have
    room to show the reels."""
    S = [0.092, 0.059, 0.02]    # 11 Dec: 10 cm was longer than the knife's path (about 9.4 cm); now 9.2
    r = _box_dessert(81, "1 Cut vs 10,000 Cuts: Cassette Tape",
                     "#081 cassette tape (10 Dec 2026, chat Claude: Tue 22 Dec 6pm): a black cassette with a label "
                     "and window; the halving shows the reels of brown tape round their white hubs.", S)
    r["object"].update({"roundness": 0.12, "_about": "a 9.2 x 5.9 cm cassette, 2 cm thick (stylised)"})
    r["rounds"][0].update({"halves_flat": True})
    r["rounds"][0].pop("halves_lean_deg", None)
    SHELL, LABEL, STRIPE, TAPE, HUB, WIN = ([0.03, 0.03, 0.035], [0.9, 0.84, 0.68], [0.95, 0.35, 0.02],
                                           [0.22, 0.1, 0.04], [0.92, 0.92, 0.9], [0.25, 0.28, 0.3])
    top = S[2]
    deco = [{"kind": "box", "at": [0.0, 0.005, top], "half": [0.04, 0.02, 0.002], "color": LABEL, "soft": 0.03,
             "roughness": 0.6, "_name": "label"},
            {"kind": "box", "at": [0.0, 0.0175, top], "half": [0.04, 0.003, 0.002], "color": STRIPE, "soft": 0.05,
             "roughness": 0.6, "_name": "orange stripe"},
            {"kind": "box", "at": [0.0, 0.003, top], "half": [0.026, 0.008, 0.003], "color": WIN, "soft": 0.05,
             "roughness": 0.05, "_name": "window"}]
    reels = []
    for sx in (-1, 1):
        reels += [{"kind": "ellipsoid", "at": [sx * 0.021, 0.003, top / 2], "half": [0.016, 0.016, 0.0065],
                   "color": TAPE, "soft": 0.05, "roughness": 0.15, "_name": "reel of tape"},
                  {"kind": "ellipsoid", "at": [sx * 0.021, 0.003, top / 2], "half": [0.0055, 0.0055, 0.0075],
                   "color": HUB, "soft": 0.08, "roughness": 0.4, "_name": "white hub"},
                  {"kind": "ellipsoid", "at": [sx * 0.021, 0.003, top / 2], "half": [0.0022, 0.0022, 0.009],
                   "color": SHELL, "soft": 0.1, "roughness": 0.4, "_name": "hub hole"},
                  {"kind": "ellipsoid", "at": [sx * 0.021, 0.003, top], "half": [0.0055, 0.0055, 0.002],
                   "color": HUB, "soft": 0.1, "roughness": 0.4, "_name": "hub seen through the top"}]
    shield = [{"kind": "box", "at": [0.0, -0.0245, top / 2], "half": [0.02, 0.0015, 0.006], "color": [0.7, 0.7, 0.72],
               "soft": 0.05, "roughness": 0.2, "metallic": 1.0, "_name": "metal shield strip"}]
    r["material"] = {
        "_about": "cassette: black plastic shell, label, window; inside reels of brown tape on white hubs",
        "outer": {"color": SHELL, "roughness": 0.3, "coat": 0.3, "specular": 0.5, "spot": deco + reels[3::4],
                  "grain": {"scale_mm": 0.4, "coarse_mm": 2.0, "color_var": 0.01, "coarse_var": 0.01, "bump": 0.05,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": SHELL, "until": 0.88}, {"color": [0.08, 0.08, 0.09]}], "roughness": 0.35,
                   "ring_power": 6, "spot": reels + shield},
        **_look([TAPE, SHELL, HUB, STRIPE], [0.5, 0.3, 0.12, 0.08])}
    r["flecks"] = {"colors": [TAPE, SHELL], "juice": None, "_about": "plastic chips and tape bits"}
    r["sound_profile"] = "hard"
    _tone(r, [0.1, 0.05, 0.02], "warm orange (retro)")
    return r


def flip_phone():
    """Retro flip phone (Sun 3 Jan 6pm): a closed flip phone standing upright like the TV, its front (the
    small outer screen and camera) to the camera. Inside, front to back (axis_bands along Y): the front
    shell, the main screen's glass and green-lit LCD, the keypad's rubber keys, the green circuit board
    with gold contacts and chips, the blue battery, the back shell. Every cut shows the stack."""
    S = [0.05, 0.024, 0.095]
    r = _base("038_television_v6", 92, "1 Cut vs 10,000 Cuts: Retro Flip Phone",
              "#092 retro flip phone (10 Dec 2026, chat Claude: Sun 3 Jan 6pm): a silver flip phone; every cut "
              "shows the screen, keypad, circuit board and battery stacked inside.")
    r["object"] = {"shape": "cake", "size": S, "roundness": 0.25, "roundness_x": 0.25, "roundness_z": 0.25,
                   "_about": "a closed flip phone 9.5 cm tall, 5 cm wide, 2.4 cm thick, standing upright"}
    r["rounds"][0].update({"halves_lean_deg": 22})
    r["rounds"][0].pop("static_hiss", None)      # (the TV's static sound)
    r.pop("frame0_rest", None)
    SILVER, DARK, GLASS, LCD, KEYS, PCB, GOLDC, BATT = ([0.6, 0.62, 0.66], [0.06, 0.06, 0.08], [0.1, 0.12, 0.14],
                                                       [0.3, 0.75, 0.25], [0.15, 0.15, 0.18], [0.03, 0.4, 0.12],
                                                       [0.85, 0.6, 0.1], [0.02, 0.2, 0.7])
    y0 = -S[1] / 2
    bands = [(y0 + 0.002, SILVER, "front shell"), (y0 + 0.0035, GLASS, "screen glass"), (y0 + 0.006, LCD, "green LCD"),
             (y0 + 0.008, DARK, "frame"), (y0 + 0.0105, KEYS, "rubber keys"), (y0 + 0.013, PCB, "circuit board"),
             (y0 + 0.0195, BATT, "battery"), (None, SILVER, "back shell")]
    ab = {"axis": "Y", "from": y0, "soft": 0.0005,
          "bands": [({"until": round(u, 4)} if u is not None else {}) | {"color": c, "_name": n} for u, c, n in bands]}
    chips = [{"kind": "box", "at": [0.0, y0 + 0.0118, z], "half": [0.012, 0.0014, 0.005], "color": DARK, "soft": 0.05,
              "roughness": 0.3, "_name": "chip"} for z in (0.03, 0.06)]
    contacts = [{"kind": "box", "at": [0.0, y0 + 0.0118, 0.045], "half": [0.02, 0.0012, 0.04], "color": PCB,
                 "soft": 0.0, "palette": [PCB, PCB, GOLDC, PCB], "piece_mm": 2.0, "gap": 0.1, "roughness": 0.4,
                 "_name": "gold contacts on the board"}]
    front = [{"kind": "box", "at": [0.0, y0, 0.07], "half": [0.014, 0.003, 0.011], "color": [0.02, 0.06, 0.12],
              "soft": 0.05, "roughness": 0.05, "_name": "outer screen"},
             {"kind": "ellipsoid", "at": [0.0, y0, 0.087], "half": [0.0028, 0.003, 0.0028], "color": DARK, "soft": 0.1,
              "roughness": 0.05, "_name": "camera lens"},
             {"kind": "box", "at": [0.0, y0, 0.048], "half": [0.026, 0.002, 0.0012], "color": DARK, "soft": 0.2,
              "roughness": 0.4, "_name": "hinge line"}]
    r["material"] = {
        "_about": "flip phone: brushed silver shell; inside screen, LCD, keys, circuit board, battery",
        "outer": {"color": SILVER, "roughness": 0.25, "metallic": 0.85, "coat": 0.3, "specular": 0.6, "spot": front,
                  "grain": {"scale_mm": 0.3, "coarse_mm": 3.0, "color_var": 0.02, "coarse_var": 0.02, "bump": 0.05,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": SILVER}], "roughness": 0.35, "axis_bands": ab, "spot": contacts + chips},
        **_look([PCB, BATT, LCD, SILVER, KEYS], [0.3, 0.3, 0.15, 0.15, 0.1])}
    r.pop("screen", None)
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [SILVER, PCB, BATT], "juice": None, "_about": "plastic and board chips"}
    r["sound_profile"] = "hard"
    r["camera"].update({"aim_z_cm": 4.6})
    _tone(r, [0.02, 0.05, 0.1], "deep blue")
    return r


def light_bulb():
    """Light bulb (Thu 31 Dec 6pm): an old-style bulb lying on its side (the egg shape with a strong
    taper: the narrow +X end is the neck), a pale frosted glass globe, a silver screw base with a black
    insulator ring and a brass tip. Inside: dark gas, a glowing orange coil filament running across
    the middle (the halving cuts along it), two support wires and the glass stem."""
    from new_batch import load
    r = _base("035_pomegranate_v6", 89, "1 Cut vs 10,000 Cuts: Light Bulb",
              "#089 light bulb (10 Dec 2026, chat Claude: Thu 31 Dec 6pm): a frosted bulb with a screw base; the "
              "halving shows the glowing filament, the wires and the glass stem inside.")
    r.pop("frame0_rest", None)
    # try 3 (12 Dec, chat Claude 11 Dec 20:15: "a white egg with a black cap"): a real A19 bulb standing on its
    # screw base. The cone family's "dome" form: a straight silver screw base, then a sphere cut far below its
    # equator, so a narrow neck flares into the pear-shaped globe. Clear glass (dark, the room behind it)
    # with the glass stem, two support wires and the coiled filament showing through; silver base with spiral
    # threads, a black insulator ring and (on the board) a brass tip. The cut face keeps the warm glow.
    import math
    X = W = 0.06
    H = 0.105
    BASE_H = 0.024
    zn = lambda z: round(-1 + 2 * z / H, 4)
    DOME = {"t": 0.0, "dome": 1.0, "dome_cut": 0.88, "from": zn(BASE_H) + 0.0002, "pot_top": zn(BASE_H),
            "pot_w": 0.44, "trunk_w": 0.44}
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.12,
                   "taper_z": DOME,
                   "_about": "an A19 bulb 10.5 cm tall standing on its screw base (2.6 cm across, 2.4 cm tall); the "
                             "glass narrows into a neck and swells to a 6 cm pear-shaped globe"}
    CLEAR, GAS, FIL, FIL2, WIRE, STEM = ([0.03, 0.03, 0.035], [0.012, 0.012, 0.016], [1.0, 0.55, 0.05],
                                         [1.0, 0.82, 0.3], [0.55, 0.55, 0.58], [0.75, 0.8, 0.85])
    SILV, SILV2, INS, GLASS = [0.75, 0.75, 0.78], [0.42, 0.42, 0.45], [0.02, 0.02, 0.02], [0.85, 0.88, 0.9]
    base = [(0.003, INS, 0.4, "black insulator")]
    z = 0.003
    while z < BASE_H - 0.0016:
        base += [(round(z + 0.0011, 4), SILV, 0.2, "screw thread"), (round(z + 0.0018, 4), SILV2, 0.3, "thread groove")]
        z += 0.0018
    base.append((BASE_H, SILV, 0.2, "base rim"))
    outer_bands = zband_list(base + [(None, CLEAR, 0.02, "clear glass")])
    for b in outer_bands:
        if b.get("_name") in ("screw thread", "thread groove", "base rim"):
            b["metallic"] = 1.0
    D = 0.04                                            # painted through the glass, front to back
    FZ = 0.077                                          # the filament's height
    seen = [
        {"kind": "ellipsoid", "at": [0.0, 0.0, 0.045], "half": [0.0032, D, 0.017], "color": [0.5, 0.55, 0.6],
         "soft": 0.15, "roughness": 0.03, "_name": "the glass stem through the glass"},
        {"kind": "ellipsoid", "at": [-0.0065, 0.0, 0.066], "half": [0.0007, D, 0.012], "color": WIRE, "soft": 0.1,
         "roughness": 0.03, "metallic": 1.0, "_name": "left support wire"},
        {"kind": "ellipsoid", "at": [0.0065, 0.0, 0.066], "half": [0.0007, D, 0.012], "color": WIRE, "soft": 0.1,
         "roughness": 0.03, "metallic": 1.0, "_name": "right support wire"},
        {"kind": "ellipsoid", "at": [0.0, 0.0, FZ], "half": [0.0072, D, 0.0013], "color": FIL, "soft": 0.1,
         "palette": [FIL, FIL2, FIL, [0.9, 0.3, 0.02]], "piece_mm": 0.7, "gap": 0.2, "roughness": 0.2, "emit": 3.0,
         "_name": "the coiled filament, glowing"}]
    inner = [{"kind": "ellipsoid", "at": [0.0, 0.0, FZ], "half": [0.012, 0.016, 0.01], "color": [0.35, 0.14, 0.02],
              "soft": 0.7, "roughness": 0.4, "emit": 1.0, "_name": "warm glow round the filament"},
             {"kind": "ellipsoid", "at": [0.0, 0.0, 0.045], "half": [0.004, 0.0045, 0.018], "color": STEM, "soft": 0.1,
              "roughness": 0.05, "_name": "glass stem"},
             {"kind": "ellipsoid", "at": [0.0, -0.0065, 0.066], "half": [0.0012, 0.0009, 0.012], "color": WIRE,
              "soft": 0.1, "metallic": 1.0, "roughness": 0.3, "_name": "support wire"},
             {"kind": "ellipsoid", "at": [0.0, 0.0065, 0.066], "half": [0.0012, 0.0009, 0.012], "color": WIRE,
              "soft": 0.1, "metallic": 1.0, "roughness": 0.3, "_name": "support wire"},
             {"kind": "ellipsoid", "at": [0.0, 0.0, FZ], "half": [0.0018, 0.0075, 0.0016], "color": FIL, "soft": 0.1,
              "palette": [FIL, FIL2, FIL, [0.9, 0.3, 0.02]], "piece_mm": 0.6, "gap": 0.2, "roughness": 0.3,
              "emit": 4.0, "_name": "glowing coiled filament, along the cut"}]
    r["material"] = {
        "_about": "A19 light bulb: clear glass with stem, wires and glowing coil filament showing through, silver "
                  "threaded screw base, black insulator; inside dark gas, a glass rim, the glowing filament, wires, stem",
        "outer": {"color": CLEAR, "roughness": 0.02, "coat": 1.0, "coat_roughness": 0.01, "specular": 0.9,
                  "z_bands": outer_bands, "spot": seen,
                  "grain": {"scale_mm": 0.3, "coarse_mm": 2.0, "color_var": 0.01, "coarse_var": 0.01, "bump": 0.0,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": GLASS, "until": 0.93}, {"color": GAS}], "roughness": 0.2, "along_x": 1.0,
                   "ring_power": 2, "taper_z": DOME,
                   "z_bands": zband_list([(0.003, INS, 0.4, "insulator"), (BASE_H, SILV, 0.25, "metal base")]),
                   "spot": inner},
        **_look([GAS, GLASS, FIL, SILV], [0.35, 0.3, 0.2, 0.15])}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [GLASS, FIL], "juice": None, "_about": "glass chips and filament sparks"}
    r["sound_profile"] = "hard"
    r["camera"].update({"aim_z_cm": 5.0})
    r["frame0_rest"] = {"z": 1.06, "_about": "frame 0: the knife's edge just above the bulb, so the filament shows"}
    _tone(r, [0.08, 0.05, 0.01], "warm amber")
    return r



def christmas_tree():
    """Christmas tree (Fri 25 Dec main, chat Claude's 21:05 note): a decorated tree standing in a red pot
    band, built on the new cone family ("taper_z", 11 Dec 2026: the cake shape narrowing to the top).
    Outside: dark green needles, red and gold baubles, warm string lights, a gold tip (the star: the
    pipeline paints the surface, so the star is a gold tip, not a five-pointed shape). Inside: layers of
    green needles that follow the cone, a brown trunk with darker rings in the middle, and every bauble
    the cuts pass through cut open (a thin shiny shell round a dark hollow)."""
    import math
    r = _base("054_christmas_pudding_v6", 73, "1 Cut vs 10,000 Cuts: Christmas Tree",
              "#073 Christmas tree (10 Dec 2026, chat Claude 21:05: Fri 25 Dec main): a decorated tree; the halving "
              "shows the brown trunk rings, green needle layers and the baubles cut open.")
    # try 3 (11 Dec, chat Claude 09:45 + 09:50, David: "looks so bad"): it read as a green party hat. Now 4
    # stacked tiers with jagged branch tips and dark shade under each tier (the cone family's tiered
    # form, rounds_plan.taper_w), baubles that stand out of the needles (small domes on the mesh), warm
    # lights, a gold star tip, a short brown trunk in a red pot, and a needle texture
    X = W = 0.078
    H = 0.12
    # polish (12 Dec, chat Claude 11 Dec 20:15, "the form passes"): bigger in frame (60% of its height), a big
    # glossy gold star topper the frame-0 knife doesn't cover, perfect glossy bauble spheres, warm glowing
    # lights spiralling round the tree, the red pot and brown trunk visible below the lowest tier, and a cut
    # face of dark dense needles round a ringed brown trunk with the baubles cut into thin shells
    POT_H, TRUNK_H, TIERS = 0.022, 0.034, 4
    zn = lambda z: -1 + 2 * z / H
    TAPER = {"t": 0.93, "tiers": TIERS, "depth": 0.42, "p": 0.78, "from": round(zn(TRUNK_H), 4),
             "pot_top": round(zn(POT_H), 4), "pot_w": 0.5, "trunk_w": 0.15}
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.15,
                   "taper_z": TAPER, "jag": 0.16, "branches": 13, "spheres": [], "ring_verts": 320,
                   "_about": "a tiered tree 12 cm tall in a red pot: pot 2.2 cm, trunk 1.2 cm, then 4 tiers of "
                             "branches (each widest at its bottom), 7.8 cm across the lowest tier; glass baubles "
                             "standing out as true spheres, a gold star topper"}
    GREEN, DARK, MID = [0.02, 0.2, 0.05], [0.005, 0.06, 0.015], [0.05, 0.32, 0.08]
    NEED1, NEED2 = [0.008, 0.07, 0.02], [0.02, 0.15, 0.04]
    RED, GOLD, LIGHT, BARK, RING, POT = ([0.78, 0.02, 0.03], [0.95, 0.62, 0.05], [1.0, 0.5, 0.1],
                                          [0.16, 0.075, 0.03], [0.07, 0.03, 0.012], [0.7, 0.03, 0.03])
    SILVER = [0.8, 0.82, 0.86]
    import rounds_plan
    rad = lambda z: W / 2 * rounds_plan.taper_w(zn(z), TAPER)
    TH = (H - TRUNK_H) / TIERS
    baubles, cut_baubles, lights = [], [], []
    k = 0
    for j in range(TIERS):
        per = (5, 4, 3, 2)[j]
        for q in range(per):
            z = TRUNK_H + TH * (j + 0.2 + 0.08 * (q % 2))
            a = q * 2 * math.pi / per + 0.6 * j + 0.4
            R = round((0.0055, 0.005, 0.0045, 0.004)[j], 4)
            rc = rad(z) * (1 - 0.16 * 0.4) + R * 0.25          # the sphere's centre, just outside the needles
            c = [round(rc * math.cos(a), 5), round(rc * math.sin(a), 5), round(z, 5)]
            col = (RED, GOLD, SILVER)[k % 3]
            k += 1
            r["object"]["spheres"].append({"c": c, "R": R})
            baubles.append({"kind": "ellipsoid", "at": c, "half": [round(R * 1.12, 5)] * 3, "color": col,
                            "soft": 0.04, "roughness": 0.05, "metallic": 0.8, "smooth": True, "_name": "glass bauble"})
            cut_baubles += [{**baubles[-1], "half": [round(R * 1.02, 5)] * 3},
                            {"kind": "ellipsoid", "at": c, "half": [round(R * 0.86, 5)] * 3,
                             "color": [0.03, 0.015, 0.01], "soft": 0.03, "roughness": 0.3,
                             "_name": "bauble's hollow (a thin shell)"}]
    NL = 60
    for q in range(NL):
        u = (q + 0.5) / NL
        z = TRUNK_H + 0.004 + u * (H - TRUNK_H - 0.014)
        a = u * 2 * math.pi * 5.5                                  # a wire spiralling 5.5 times round the tree
        rr = rad(z) * (1 - 0.16 * 0.55)
        lights.append({"kind": "ellipsoid", "at": [round(rr * math.cos(a), 5), round(rr * math.sin(a), 5), round(z, 5)],
                       "half": [0.0034] * 3, "color": [0.9, 0.35, 0.04], "soft": 0.8, "roughness": 0.4, "emit": 0.8,
                       "_name": "warm glow round the light"})
        # 12 Dec polish 2: at emit 4 the bulbs blew out to plain white dots; a warm core at a lower strength
        # plus a soft orange glow round it
        lights.append({"kind": "ellipsoid", "at": lights[-1]["at"], "half": [0.0018] * 3, "color": LIGHT, "soft": 0.3,
                       "roughness": 0.1, "emit": 1.6, "smooth": True, "_name": "warm string light"})
    star = [{"kind": "ellipsoid", "at": [0.0, 0.0, H - 0.004], "half": [0.016, 0.016, 0.02], "color": GOLD,
             "soft": 0.03, "roughness": 0.05, "metallic": 1.0, "smooth": True, "_name": "gold star topper"}]
    r["object"]["spheres"].append({"c": [0.0, 0.0, round(H - 0.009, 5)], "R": 0.0075})
    bands = [(POT_H - 0.002, POT, 0.25, "glossy red pot"), (POT_H, [0.08, 0.04, 0.02], 0.9, "soil at the pot's rim"),
             (TRUNK_H, BARK, 0.8, "brown trunk")]
    for j in range(TIERS):
        z_j = TRUNK_H + TH * j
        bands += [(z_j + TH * 0.12, DARK, 0.8, "shade under the branches"),
                  (z_j + TH * 0.55, GREEN, 0.7, "needles"),
                  (z_j + TH * 0.78, MID, 0.7, "needles in the light")]
        if j < TIERS - 1:
            bands.append((z_j + TH, DARK, 0.8, "shade under the next tier"))
    bands.append((None, MID, 0.7, "tip"))
    trunk = [{"color": RING if q % 2 else BARK, "until": round(0.2 - 0.035 * q, 3)} for q in range(5)]
    needles = [{"color": NEED1 if q % 2 else NEED2, "until": round(0.96 - 0.1 * q, 3)} for q in range(8)]
    r["material"] = {
        "_about": "Christmas tree (polish): tiered needles with dark shade under each tier, glossy glass baubles, warm "
                  "glowing lights on a spiral, gold star topper, brown trunk, red pot; inside dark dense needles, a "
                  "ringed brown trunk, baubles cut into thin shells",
        "outer": {"color": GREEN, "roughness": 0.7, "specular": 0.3,
                  "z_bands": zband_list(bands),
                  "spot": lights + baubles + star,
                  "mottle": {"scale_mm": 1.4, "amount": 0.55, "detail": 6.0},
                  "grain": {"scale_mm": 0.35, "coarse_mm": 1.6, "color_var": 0.2, "coarse_var": 0.18, "bump": 1.0,
                            "pits": 0.45, "pit_depth": 0.6, "sparkle": 0.0}},
        "inside": {"layers": needles + trunk + [{"color": BARK}],
                   "roughness": 0.7, "ring_power": 2, "along_x": 1.0, "taper_z": TAPER,
                   "z_bands": zband_list([(POT_H - 0.002, POT, 0.4, "red pot wall"), (POT_H, [0.1, 0.05, 0.02], 0.9, "soil"),
                                          (TRUNK_H, BARK, 0.8, "trunk")]),
                   "ring_wobble": [{"scale_mm": 0.8, "amount": 0.04}],
                   "spot": cut_baubles,
                   "grain": {"scale_mm": 0.25, "coarse_mm": 1.0, "color_var": 0.3, "coarse_var": 0.15, "bump": 0.8,
                             "pits": 0.3, "pit_depth": 0.5}},
        **_look([MID, DARK, RED, GOLD, LIGHT], [0.38, 0.24, 0.16, 0.13, 0.09])}
    r.pop("strands", None)
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [MID, RED, GOLD], "juice": None, "_about": "needles and bauble glints"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 5.6})
    r["frame0_rest"] = {"z": 1.1, "_about": "frame 0: the knife's edge rests just above the star, so it never hides it"}
    r["camera_v62"] = {"width_cm": 9.8, "pull_back": {"frames": [4, 40], "to_width_cm": 17.5},
                       "_about": "the tree fills about 60% of the frame height at frame 0; the planned pull back runs "
                                 "during the halving, so the long halves fit"}
    _tone(r, [0.12, 0.02, 0.03], "deep red")
    return r


def party_popper():
    """Party popper (Fri 1 Jan main, 11 Dec 2026: swapped in for the disco ball, which failed twice: its
    mirror tiles never showed and its foam inside was a weak reveal). A big party popper standing on its
    wide open end (the cone family, "taper_z"): shiny gold foil with a red and a silver stripe, a white
    card cap at the base and a white pull string at the tip. Inside: a thin card shell packed with
    confetti in every colour, so every cut and both heaps stay bright."""
    r = _base("054_christmas_pudding_v6", 93, "1 Cut vs 10,000 Cuts: Party Popper",
              "#093 party popper (11 Dec 2026, for Fri 1 Jan in place of the disco ball): a gold foil popper; the "
              "halving shows it packed with confetti in every colour.")
    X = W = 0.058
    H = 0.095
    T = 0.72
    r["object"] = {"shape": "cake", "size": [X, W, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.15,
                   "taper_z": T,
                   "_about": "a popper 9.5 cm tall, 5.8 cm across its open end, narrowing to 1.6 cm at the tip"}
    GOLD, RED, SILVER, CARD, STRING = ([0.85, 0.58, 0.08], [0.8, 0.03, 0.05], [0.75, 0.76, 0.8],
                                       [0.92, 0.88, 0.8], [0.95, 0.95, 0.93])
    CONF = [[0.9, 0.05, 0.35], [0.98, 0.75, 0.02], [0.05, 0.55, 0.95], [0.1, 0.75, 0.2], [0.98, 0.4, 0.0],
            [0.55, 0.12, 0.85], [0.0, 0.75, 0.75], [0.95, 0.1, 0.05]]
    bands = zband_list([(0.008, CARD, 0.6, "white card cap (the open end)"), (0.036, GOLD, 0.2, "gold foil"),
                        (0.044, RED, 0.3, "red stripe"), (0.07, GOLD, 0.2, "gold foil"),
                        (0.076, SILVER, 0.2, "silver stripe"), (None, GOLD, 0.2, "gold foil")])
    for b in bands:
        if b["color"] in (GOLD, SILVER):
            b["metallic"] = 0.85
    string = [{"kind": "ellipsoid", "at": [0.0, 0.0, H], "half": [0.003, 0.003, 0.012], "color": STRING,
               "soft": 0.1, "roughness": 0.6, "_name": "pull string at the tip"}]
    confetti = [{"kind": "ellipsoid", "at": [0.0, 0.0, H / 2], "half": [1.0, 1.0, 1.0], "color": CONF[0],
                 "soft": 0.0, "palette": CONF, "piece_mm": 2.6, "gap": 0.12, "roughness": 0.35,
                 "_name": "confetti packed inside (gaps show the dark tube)"}]
    r["material"] = {
        "_about": "party popper: gold foil with red and silver stripes, white card cap, pull string; inside a "
                  "card shell packed with confetti in every colour",
        "outer": {"color": GOLD, "roughness": 0.2, "metallic": 0.85, "coat": 0.5, "specular": 0.6,
                  "z_bands": bands, "spot": string,
                  "grain": {"scale_mm": 0.4, "coarse_mm": 3.0, "color_var": 0.04, "coarse_var": 0.06, "bump": 0.25,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.3}},
        "inside": {"layers": [{"color": GOLD, "until": 0.96}, {"color": CARD, "until": 0.9},
                              {"color": [0.08, 0.06, 0.05]}],
                   "roughness": 0.4, "ring_power": 2, "along_x": 1.0, "taper_z": T, "spot": confetti,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.2,
                             "pits": 0.0, "pit_depth": 0.0}},
        **_look(CONF, [0.125] * 8)}
    r.pop("strands", None)
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": CONF[:5], "juice": None, "_about": "confetti"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 4.6})
    _tone(r, [0.05, 0.02, 0.1], "deep purple (party)")
    return r

BUILD = {"071": ("071_snow_globe", snow_globe), "074": ("074_watermelon", watermelon), "080": ("080_passion_fruit", passion_fruit),
         "089": ("089_light_bulb", light_bulb),
         "092": ("092_flip_phone", flip_phone), "073": ("073_christmas_tree", christmas_tree),
         "093": ("093_party_popper", party_popper),
         "072": ("072_matryoshka", matryoshka), "081": ("081_cassette_tape", cassette),
         "075": ("075_kiwano", kiwano), "077": ("077_disco_ball", disco_ball), "079": ("079_baseball", baseball),
         "084": ("084_pinata", pinata), "085": ("085_bowling_ball", bowling_ball),
         "076": ("076_battenberg", battenberg), "086": ("086_fig", fig), "088": ("088_mooncake", mooncake),
         "091": ("091_crayon_bundle", crayon_bundle),
         "083": ("083_red_cabbage", red_cabbage), "087": ("087_candy_beetroot", candy_beetroot),
         "078": ("078_red_dragon_fruit", red_dragon_fruit), "082": ("082_blood_orange", blood_orange)}

if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json", "and", stem + "_v6_bright.json")
