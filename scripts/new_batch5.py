"""
Chat Claude's 14 Dec 2026 16:00 note (David approved): new 9am objects and the 12pm swaps, under the new quality
bar (round-1 stills to chat Claude for PASS before any full render; two failed tries = dropped). Iconic fruit with
saturated, colourful insides; the new realism look (scanned board, HDRI) comes from make_hold's "scans" block.

    python3 scripts/new_batch5.py 094 095 096 097 098 099 016 054
    -> recipes/queue/<stem>_v6.json and <stem>_v6_bright.json
    then: <Blender python> scripts/make_v62.py <stem> ...; python3 scripts/make_v7_26s.py <stem> ...;
          <Blender python> scripts/make_hold.py <stem>_v7_26s ...
"""
import copy
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_batch import Q, bright, load  # noqa: E402
from new_batch2 import _look  # noqa: E402
from new_batch4 import _base, _fruit, _tone  # noqa: E402

ABOUT = "chat Claude 14 Dec 2026 16:00 (David approved): built by scripts/new_batch5.py"
REAL = {"kind": "fruit", "try": 3, "_about": "SSS and wet cut faces (realism.py); board, steel and HDRI from 'scans'"}


def _done(r, about):
    r["_about"] = about
    r["_about_v6"] = ABOUT
    r["realism"] = copy.deepcopy(REAL)
    return r


def _pit(at_z, half, color, rough=0.8):
    return {"at": [0.0, 0.0, at_z], "half": half, "color": color, "soft": 0.06, "wobble": 0.04,
            "roughness": rough, "subsurface": 0.0, "crumb": {"mm": 1.2, "bump": 1.0, "var": 0.2}, "_name": "pit"}


# ------------------------------------------------------------------ 094 kiwi
def kiwi():
    r = _fruit(94, "1 Cut vs 10,000 Cuts: Kiwi", "", "010_kiwi")
    m = r["material"]
    SKIN, RIM, GREEN, CORE, SEED = [0.2, 0.12, 0.05], [0.25, 0.55, 0.02], [0.2, 0.6, 0.02], [0.92, 0.9, 0.7], [0.01, 0.01, 0.005]
    m["outer"]["color"] = SKIN
    L = m["inside"]["layers"]
    L[0]["color"], L[1]["color"], L[2]["color"] = SKIN, GREEN, CORE
    seg = m["inside"].setdefault("segments", {})
    seg.update({"membrane": RIM})
    seg["seeds"] = {"mm": 2.0, "size": 0.36, "share": 0.7, "color": SEED, "from": 0.38, "to": 0.62}
    seg["jelly"] = {"subsurface": 0.6, "gloss": 0.3}
    m.update(_look([GREEN, SEED, CORE], [0.78, 0.12, 0.1]))
    r["flecks"] = {"colors": [GREEN, GREEN], "juice": [0.4, 0.7, 0.05], "_about": "green flesh flecks and juice"}
    _tone(r, [0.1, 0.02, 0.06], "deep plum (green's opposite)")
    return _done(r, "#094 kiwi (14 Dec 2026, chat Claude: Wed 23 Dec 9am): fuzzy brown skin; inside a bright green "
                    "flesh ring, a ring of black seeds and a white-cream core.")


# ------------------------------------------------------------------ 095 cherry
def cherry():
    """A single big glossy cherry (try 1). The note asks for two cherries on stems: the pipeline cuts one
    closed object, so a pair needs a new two-body shape; try 1 checks the cherry's look first."""
    r = _fruit(95, "1 Cut vs 10,000 Cuts: Cherry", "", "019_peach")
    r["object"].update({"size": [0.064, 0.066, 0.064], "seam_mm": 0.6, "dent_mm": 0.2, "cavity_mm": 3.0,
                        "_about": "a giant cherry (the peach shape: a faint seam and a deep stem hollow), 6.5 cm"})
    m = r["material"]
    SKIN, FLESH, DEEP, PIT = [0.32, 0.0, 0.025], [0.62, 0.02, 0.06], [0.38, 0.0, 0.03], [0.82, 0.62, 0.42]
    o = m["outer"]
    for k in ("sheen", "sheen_tint", "sheen_roughness", "fibres"):
        o.pop(k, None)
    o.update({"color": SKIN, "roughness": 0.12, "coat": 0.9, "coat_roughness": 0.04, "specular": 0.6})
    o["spot"] = [{"at": [0.004, -0.02, 0.056], "half": [0.04, 0.04, 0.035], "color": [0.5, 0.02, 0.05],
                  "soft": 0.7, "wobble": 0.25, "_name": "lighter red where the sun hit"}]
    i = m["inside"]
    i["layers"] = [{"color": SKIN, "until": 0.985}, {"color": FLESH, "until": 0.55}, {"color": DEEP}]
    i["subsurface"] = 0.6
    i["spot"] = [_pit(0.032, [0.011, 0.009, 0.009], PIT, 0.5)]
    m.update(_look([FLESH, DEEP, PIT], [0.7, 0.22, 0.08]))
    r["flecks"] = {"colors": [FLESH, FLESH], "juice": [0.55, 0.0, 0.05], "_about": "red flesh flecks and juice"}
    _tone(r, [0.02, 0.07, 0.05], "deep green (red's opposite)")
    return _done(r, "#095 cherry (14 Dec 2026, chat Claude: Wed 23 Dec 12pm): a glossy dark-red cherry; inside "
                    "red flesh and a pale pit. Try 1 is one cherry; the pair on stems needs a new shape.")


# ------------------------------------------------------------------ 096 lychee
def lychee():
    r = _fruit(96, "1 Cut vs 10,000 Cuts: Lychee", "", "019_peach")
    r["object"].update({"size": [0.06, 0.058, 0.06], "seam_mm": 0.0, "dent_mm": 0.3, "cavity_mm": 1.0,
                        "_about": "a giant lychee, round, 6 cm"})
    m = r["material"]
    SHELL, DARK, FLESH, SEED = [0.7, 0.05, 0.1], [0.4, 0.02, 0.05], [0.93, 0.9, 0.84], [0.28, 0.1, 0.03]
    o = m["outer"]
    for k in ("sheen", "sheen_tint", "sheen_roughness", "fibres"):
        o.pop(k, None)
    o.update({"color": SHELL, "roughness": 0.55, "coat": 0.1, "specular": 0.3})
    # the knobbly shell: small raised scales, darker in the cracks
    o["grain"] = {"scale_mm": 2.4, "coarse_mm": 4.0, "color_var": 0.25, "coarse_var": 0.15, "bump": 2.2,
                  "pits": 0.5, "pit_depth": 1.2, "sparkle": 0.0}
    o["spot"] = [{"kind": "ellipsoid", "at": [0.0, 0.0, 0.0], "half": [1.0, 1.0, 1.0], "color": SHELL, "soft": 0.0,
                  "palette": [SHELL] * 4 + [DARK, [0.85, 0.2, 0.2]], "piece_mm": 2.4, "gap": 0.0,
                  "_name": "pink-red scales, some darker"}]
    i = m["inside"]
    i["layers"] = [{"color": SHELL, "until": 0.985}, {"color": [0.98, 0.96, 0.9], "until": 0.95}, {"color": FLESH}]
    i["subsurface"] = 0.85
    i["roughness"] = 0.12
    i["spot"] = [_pit(0.03, [0.016, 0.011, 0.011], SEED, 0.25)]
    m.update(_look([FLESH, SHELL, SEED], [0.6, 0.3, 0.1]))
    r["flecks"] = {"colors": [FLESH, FLESH], "juice": [0.9, 0.88, 0.8], "_about": "white flesh flecks and juice"}
    _tone(r, [0.02, 0.06, 0.05], "deep teal")
    return _done(r, "#096 lychee (14 Dec 2026, chat Claude: Thu 24 Dec 9am): a bumpy pink-red shell; inside "
                    "translucent white flesh round a glossy brown seed.")


# ------------------------------------------------------------------ 097 peach
def peach():
    r = _fruit(97, "1 Cut vs 10,000 Cuts: Peach", "", "019_peach")
    m = r["material"]
    YEL, RED, GOLD, PITRED, PIT = [0.95, 0.55, 0.05], [0.7, 0.04, 0.04], [0.98, 0.6, 0.06], [0.75, 0.12, 0.05], [0.42, 0.12, 0.06]
    o = m["outer"]
    o["color"] = YEL
    o["spot"] = [{"at": [0.004, -0.02, 0.056], "half": [0.045, 0.045, 0.04], "color": RED, "soft": 0.6, "wobble": 0.3,
                  "_name": "red blush over the top and the camera side"}]
    i = m["inside"]
    i["layers"] = [{"color": [0.85, 0.3, 0.05], "until": 0.985}, {"color": GOLD, "until": 0.45}, {"color": PITRED}]
    i["subsurface"] = 0.6
    i["spot"][0]["color"] = PIT
    m.update(_look([GOLD, PITRED, RED], [0.72, 0.16, 0.12]))
    r["flecks"] = {"colors": [GOLD, GOLD], "juice": [0.95, 0.6, 0.1], "_about": "golden flesh flecks and juice"}
    _tone(r, [0.03, 0.03, 0.1], "deep indigo")
    return _done(r, "#097 peach v7 (14 Dec 2026, chat Claude: Fri 25 Dec 9am): blush red and yellow skin; inside "
                    "golden flesh turning red round a red-brown pit.")


# ------------------------------------------------------------------ 098 plum
def plum():
    r = _fruit(98, "1 Cut vs 10,000 Cuts: Plum", "", "019_peach")
    r["object"].update({"size": [0.064, 0.06, 0.062], "seam_mm": 1.0, "_about": "a plum, 6.4 cm, a soft seam"})
    m = r["material"]
    SKIN, AMBER, RED, PIT = [0.14, 0.015, 0.12], [0.95, 0.58, 0.05], [0.72, 0.1, 0.06], [0.45, 0.2, 0.08]
    o = m["outer"]
    o.pop("fibres", None)
    o.update({"color": SKIN, "roughness": 0.45, "coat": 0.25, "coat_roughness": 0.3, "sheen": 0.6,
              "sheen_tint": [0.55, 0.6, 0.85], "sheen_roughness": 0.5})       # the dusty blue bloom
    o["spot"] = [{"at": [0.004, -0.02, 0.056], "half": [0.04, 0.04, 0.035], "color": [0.28, 0.02, 0.14],
                  "soft": 0.7, "wobble": 0.25, "_name": "redder purple on top"}]
    i = m["inside"]
    i["layers"] = [{"color": RED, "until": 0.985}, {"color": AMBER, "until": 0.45}, {"color": [0.85, 0.35, 0.05]}]
    i["subsurface"] = 0.6
    i["spot"][0]["color"] = PIT
    m.update(_look([AMBER, SKIN, RED], [0.7, 0.2, 0.1]))
    r["flecks"] = {"colors": [AMBER, AMBER], "juice": [0.9, 0.5, 0.05], "_about": "amber flesh flecks and juice"}
    _tone(r, [0.02, 0.06, 0.04], "deep green")
    return _done(r, "#098 plum (14 Dec 2026, chat Claude: Sat 26 Dec 9am): deep purple skin with a blue bloom; "
                    "inside amber flesh, red under the skin, round a brown pit.")


# ------------------------------------------------------------------ 099 strawberry
def strawberry():
    r = _fruit(99, "1 Cut vs 10,000 Cuts: Strawberry", "", "018_strawberry_v5")
    m = r["material"]
    m["outer"].update({"color": [0.7, 0.01, 0.03], "roughness": 0.2, "coat": 0.6, "coat_roughness": 0.08})
    L = m["inside"]["layers"]
    # deep red under the skin to a white-pink heart
    cols = [[0.6, 0.01, 0.03], [0.72, 0.03, 0.05], [0.85, 0.12, 0.14], [0.93, 0.35, 0.38], [0.97, 0.7, 0.72], [0.98, 0.88, 0.86]]
    for l, c in zip(L, cols):
        l["color"] = c
    m["inside"]["subsurface"] = 0.6
    RED, PINK = [0.75, 0.03, 0.05], [0.95, 0.6, 0.62]
    m.update(_look([RED, PINK, [0.2, 0.45, 0.05]], [0.7, 0.24, 0.06]))
    r["flecks"] = {"colors": [RED, RED], "juice": [0.75, 0.02, 0.05], "_about": "red flesh flecks and juice"}
    _tone(r, [0.02, 0.06, 0.04], "deep green")
    return _done(r, "#099 strawberry v7 (14 Dec 2026, chat Claude: Sun 27 Dec 9am): glossy red with seeds and a "
                    "green calyx; inside red to a white-pink heart.")


# ------------------------------------------------------------------ 016 avocado v7
def avocado():
    r = _fruit(16, "1 Cut vs 10,000 Cuts: Avocado", "", "016_avocado")
    m = r["material"]
    L = m["inside"]["layers"]
    # brighter, more saturated green flesh (no beige): deep green under the skin to bright yellow-green
    L[1]["color"], L[2]["color"], L[3]["color"], L[4]["color"] = [0.12, 0.4, 0.02], [0.35, 0.65, 0.05], [0.7, 0.82, 0.18], [0.82, 0.86, 0.3]
    m["inside"]["subsurface"] = 0.4
    G1, G2 = [0.35, 0.65, 0.05], [0.75, 0.84, 0.25]
    m.update(_look([G2, G1, [0.35, 0.18, 0.06]], [0.62, 0.3, 0.08]))
    r["flecks"] = {"colors": [G2, G2], "juice": [0.6, 0.75, 0.2], "_about": "green flesh flecks"}
    _tone(r, [0.1, 0.02, 0.06], "deep plum")
    return _done(r, "#016 avocado v7 dark (14 Dec 2026, chat Claude: Mon 28 Dec 9am): dark pebbly Hass skin; inside "
                    "bright green to yellow-green flesh round a brown stone.")


# ------------------------------------------------------------------ 054 Christmas pudding, brown upgrade
def pudding():
    r = load("054_christmas_pudding_v6")
    r["_about_v6"] = ABOUT + " (brown upgrade of 054_christmas_pudding_v6)"
    m = r["material"]
    FRUIT, ICING, BERRY, HOLLY = [0.12, 0.02, 0.012], [0.98, 0.97, 0.95], [0.85, 0.0, 0.03], [0.02, 0.32, 0.04]
    o = m["outer"]
    o.update({"color": FRUIT, "roughness": 0.18, "coat": 0.85, "coat_roughness": 0.06})
    o["z_bands"][0].update({"color": FRUIT, "roughness": 0.18})
    o["z_bands"][1].update({"color": ICING, "roughness": 0.15})
    for s in o.get("spot", []):
        n = s.get("_name", "")
        if "drip" in n:
            s.update({"color": ICING, "roughness": 0.15})
        elif "holly berry" in n:
            s.update({"color": BERRY, "roughness": 0.08})
            s["half"] = [h * 1.3 for h in s["half"]]
        elif "holly leaf" in n:
            s.update({"color": HOLLY, "roughness": 0.2})
            s["half"] = [h * 1.25 for h in s["half"]]
    i = m["inside"]
    i["layers"][0]["color"] = [0.1, 0.02, 0.01]
    i["z_bands"][0]["color"] = [0.09, 0.02, 0.01]
    i["z_bands"][1]["color"] = ICING
    for s in i.get("spot", []):
        n = s.get("_name", "")
        if "cherry" in n:
            s["color"] = BERRY
            s["half"] = [h * 1.35 for h in s["half"]]
        elif "orange" in n:
            s["color"] = [1.0, 0.5, 0.0]
            s["half"] = [h * 1.35 for h in s["half"]]
        elif "green" in n:
            s["color"] = [0.15, 0.6, 0.05]
    m["powder_colors"] = [[0.12, 0.02, 0.012], ICING, BERRY]
    r["lighting"]["darken_backdrop"] = [0.02, 0.06, 0.04]
    r["lighting"]["_own"] = "own element: deep green background tone (holly), not brown"
    r["_about_brown_upgrade"] = ("14 Dec 2026 (chat Claude 16:00): glossy dark fruit, bright white icing drip, bigger "
                                 "red berries and green holly; inside bigger red cherries and orange peel; green background.")
    r["realism"] = {"kind": "baked", "try": 3, "_about": REAL["_about"]}
    return r


BUILD = {"094": ("094_kiwi", kiwi), "095": ("095_cherry", cherry), "096": ("096_lychee", lychee),
         "097": ("097_peach", peach), "098": ("098_plum", plum), "099": ("099_strawberry", strawberry),
         "016": ("016_avocado", avocado), "054": ("054_christmas_pudding", pudding)}

if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        if num == "054":
            stem = "054_christmas_pudding_up"      # keep the original v6 recipe as it was
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json")
