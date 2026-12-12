"""
The 6pm YouTube objects (8 Dec 2026, chat Claude's 20:15 note, point 3): the objects that did best for
@cubix_cuts, as v6 recipes that scripts/make_v62.py then turns into v6.2. Colourful cut faces first:
orange and lemon segments, the six colours inside the Rubik's cube, the ice cream sandwich's layers,
the chocolate cheesecake's layers. (Rainbow jello is #061 rainbow jelly, already built.)

    python3 scripts/new_batch3.py 065 066 067 068 069
    -> recipes/queue/<stem>_v6.json and <stem>_v6_bright.json
    then: <Blender python> scripts/make_v62.py <stem> ...
"""
import json
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_batch import Q, load, zband_list, bright  # noqa: E402
from new_batch2 import base_from, _look  # noqa: E402

ABOUT = "6pm YouTube slot (8 Dec 2026, chat Claude's 20:15 note): built by scripts/new_batch3.py from {}"


def _base(stem, num, title, about):
    r = base_from(stem, num, title, about)
    r["_about_v6"] = ABOUT.format(stem + ".json")
    return r


def _tone(r, rgb, what):
    r["lighting"]["darken_backdrop"] = rgb
    r["lighting"]["_own"] = f"own element: {what} background tone"


# ------------------------------------------------------------------ 065 orange
def orange():
    """The v4 orange (#007, 24 Nov 2026: 11 juicy segments, thin white pith and membranes) on the
    pomegranate's v6 rounds, like the mango. The halving shows the ring of segments."""
    r = _base("035_pomegranate_v6", 65, "1 Cut vs 10,000 Cuts: Orange",
              "#065 orange (8 Dec 2026, 6pm slot): a whole glossy orange lying on its side; inside 11 juicy "
              "segments with thin white membranes and pith, so every cut face shows the orange wheel.")
    r.pop("frame0_rest", None)
    old = load("007_orange")
    r["object"] = old["object"]
    m = json.loads(json.dumps(old["material"]))
    FLESH, PITH, PEEL = [0.98, 0.5, 0.02], [0.93, 0.86, 0.7], [0.9, 0.36, 0.0]
    m.update(_look([FLESH, PEEL, PITH], [0.75, 0.15, 0.1]))
    r["material"] = m
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the peel's colour"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [FLESH, PEEL], "juice": [0.98, 0.55, 0.05], "_about": "orange flesh flecks and juice"}
    r["sound_profile"] = "soft"
    H = r["object"]["size"][2]
    r["camera"].update({"aim_z_cm": round(H * 100 * 0.55, 1)})
    _tone(r, [0.02, 0.06, 0.13], "deep blue (the orange's opposite)")
    return r


# ------------------------------------------------------------------ 066 Rubik's cube
CUBE_COLORS = {"white": [0.88, 0.88, 0.85], "yellow": [0.95, 0.78, 0.02], "red": [0.72, 0.02, 0.03],
               "orange": [0.95, 0.3, 0.0], "blue": [0.01, 0.16, 0.72], "green": [0.0, 0.5, 0.13]}


def rubiks():
    """A scrambled puzzle cube: black plastic with 3 x 3 coloured stickers on every face (scrambled, so
    all six colours show at frame 0), and inside 27 coloured blocks with thin black seams, so every
    cut face is a grid of the six colours (chat Claude: 'the six colours inside')."""
    r = _base("040_dubai_chocolate_v6", 66, "1 Cut vs 10,000 Cuts: Rubik's Cube",
              "#066 puzzle cube (8 Dec 2026, 6pm slot): a scrambled 3 x 3 cube, black plastic with bright "
              "stickers; inside 27 blocks in the six sticker colours with black seams, so every cut shows a "
              "colour grid and the heaps come out in six colours.")
    S = 0.066
    r["object"] = {"shape": "rounded_box", "size": [S, S, S], "roundness": 0.06,
                   "_about": "a 6.6 cm cube with slightly rounded edges (the present cake's size, which framed well)"}
    rnd = random.Random(66)
    names = list(CUBE_COLORS)
    p = S / 3
    stickers = []
    # the five faces that can be seen (not the bottom); a scramble, but no two neighbours alike on a face
    for axis, sign in (("z", 1), ("x", -1), ("x", 1), ("y", -1), ("y", 1)):
        grid = {}
        for i in range(3):
            for j in range(3):
                bad = {grid.get((i - 1, j)), grid.get((i, j - 1))}
                grid[(i, j)] = rnd.choice([n for n in names if n not in bad])
                a, b = (i - 1) * p, (j - 1) * p
                if axis == "z":
                    at, half = [a, b, S], [0.42 * p, 0.42 * p, 0.0015]
                elif axis == "x":
                    at, half = [sign * S / 2, a, S / 2 + b], [0.0015, 0.42 * p, 0.42 * p]
                else:
                    at, half = [a, sign * S / 2, S / 2 + b], [0.42 * p, 0.0015, 0.42 * p]
                stickers.append({"kind": "box", "at": [round(v, 5) for v in at], "half": [round(v, 5) for v in half],
                                 "color": CUBE_COLORS[grid[(i, j)]], "soft": 0.06, "roughness": 0.25,
                                 "_name": f"{grid[(i, j)]} sticker"})
    blocks = []
    order = names * 5
    rnd.shuffle(order)
    k = 0
    for i in range(3):
        for j in range(3):
            for h in range(3):
                n = order[k]
                k += 1
                blocks.append({"kind": "box", "at": [round((i - 1) * p, 5), round((j - 1) * p, 5), round((h + 0.5) * p, 5)],
                               "half": [round(0.46 * p, 5)] * 3, "color": CUBE_COLORS[n], "soft": 0.03,
                               "roughness": 0.35, "_name": f"{n} block"})
    BLACK = [0.012, 0.012, 0.014]
    r["material"] = {
        "_about": "puzzle cube: glossy black plastic, 45 scrambled stickers on the five visible faces; inside 27 "
                  "blocks in the six colours with black seams",
        "outer": {"color": BLACK, "roughness": 0.3, "coat": 0.3, "coat_roughness": 0.2, "specular": 0.5,
                  "spot": stickers},
        "inside": {"layers": [{"color": BLACK}], "roughness": 0.4, "spot": blocks},
        **_look([CUBE_COLORS[n] for n in names] + [BLACK], [0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.1])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the stickers' colours"}
    r["particles"] = "none"
    r["flecks"] = {"colors": [CUBE_COLORS[n] for n in names], "juice": None, "_about": "plastic chips"}
    r["sound_profile"] = "hard"
    r["camera"].update({"aim_z_cm": 3.0})
    _tone(r, [0.05, 0.05, 0.06], "neutral grey (the stickers are the colour)")
    return r


# ------------------------------------------------------------------ 067 lemon
def lemon():
    """The v4 lemon (#015, 25 Nov 2026: 9 pale translucent segments, white pith, a few seeds) on the
    pomegranate's v6 rounds."""
    r = _base("035_pomegranate_v6", 67, "1 Cut vs 10,000 Cuts: Lemon",
              "#067 lemon (8 Dec 2026, 6pm slot): a bright yellow lemon lying on its side; inside 9 pale "
              "yellow juicy segments with white membranes and pith, so every cut shows the lemon wheel.")
    r.pop("frame0_rest", None)
    old = load("015_lemon")
    r["object"] = old["object"]
    m = json.loads(json.dumps(old["material"]))
    FLESH, PITH, PEEL = [0.96, 0.74, 0.04], [0.97, 0.96, 0.9], [0.95, 0.75, 0.01]
    # 8 Dec preview 1: the cut face was pale and the segments barely showed (flesh too close to the
    # membranes, and the see-through jelly washed it out). Deeper yellow flesh, whiter wider membranes.
    ins = m["inside"]
    ins["layers"][-1]["color"] = FLESH
    ins["layers"][1]["color"] = PITH
    sg = ins["segments"]
    sg.update({"membrane": PITH, "membrane_w": 0.032})
    sg["jelly"]["subsurface"] = 0.4
    sg["sacs"]["dark"] = 0.3
    sg["seeds"]["color"] = [0.95, 0.93, 0.82]
    m.update(_look([FLESH, PEEL, PITH], [0.7, 0.2, 0.1]))
    r["material"] = m
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the peel's colour"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [FLESH, PEEL], "juice": [0.97, 0.9, 0.4], "_about": "lemon flesh flecks and juice"}
    r["sound_profile"] = "soft"
    H = r["object"]["size"][2]
    r["camera"].update({"aim_z_cm": round(H * 100 * 0.55, 1)})
    _tone(r, [0.02, 0.07, 0.1], "deep teal")
    return r


# ------------------------------------------------------------------ 068 ice cream sandwich
def ice_cream_sandwich():
    r = _base("040_dubai_chocolate_v6", 68, "1 Cut vs 10,000 Cuts: Ice Cream Sandwich",
              "#068 ice cream sandwich (8 Dec 2026, 6pm slot): a thick block of vanilla ice cream between two "
              "soft dark chocolate wafers; the brown, cream, brown stripes in every cut.")
    S = [0.088, 0.05, 0.032]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.12,
                   "_about": "an 8.8 x 5 x 3.2 cm ice cream sandwich, softly rounded edges"}
    WAFER, VAN = [0.07, 0.03, 0.015], [0.95, 0.9, 0.74]
    bands = [(0.006, WAFER, 0.7, "bottom wafer"), (0.026, VAN, 0.5, "vanilla ice cream"), (None, WAFER, 0.7, "top wafer")]
    holes = []
    for i in range(-3, 4):
        for j in (-1, 0, 1):
            holes.append({"kind": "ellipsoid", "at": [round(i * 0.0115, 4), round(j * 0.0135, 4), S[2]],
                          "half": [0.0016, 0.0016, 0.0008], "color": [0.03, 0.012, 0.006], "soft": 0.3,
                          "roughness": 0.85, "_name": "wafer dimple"})
    r["material"] = {
        "_about": "ice cream sandwich: dark chocolate wafers with rows of dimples, a thick vanilla middle",
        "outer": {"color": VAN, "roughness": 0.55, "coat": 0.1, "coat_roughness": 0.4, "specular": 0.4,
                  "z_bands": zband_list(bands), "spot": holes,
                  "grain": {"scale_mm": 0.4, "coarse_mm": 2.0, "color_var": 0.04, "coarse_var": 0.05, "bump": 0.35,
                            "pits": 0.15, "pit_depth": 0.3, "sparkle": 0.1}},
        "inside": {"layers": [{"color": VAN}], "roughness": 0.5, "z_bands": zband_list(bands),
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.3,
                             "pits": 0.1, "pit_depth": 0.3}},
        **_look([VAN, WAFER], [0.62, 0.38])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [WAFER, VAN], "juice": None, "_about": "wafer crumbs and ice cream curls"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 1.6})
    _tone(r, [0.03, 0.09, 0.13], "frosty blue")
    return r


# ------------------------------------------------------------------ 069 chocolate cheesecake
def chocolate_cheesecake():
    """The strawberry cheesecake (#047) wedge, in chocolate: a biscuit base, a milk chocolate cheesecake
    body and a glossy dark ganache top with cream rosettes."""
    r = _base("041_pizza_slice_v6", 69, "1 Cut vs 10,000 Cuts: Chocolate Cheesecake",
              "#069 chocolate cheesecake slice (8 Dec 2026, 6pm slot): a wedge with a biscuit base, a milk "
              "chocolate cheesecake body and a glossy near-black ganache top; three layers in every cut.")
    H = 0.028
    r["object"] = {"shape": "pizza_slice", "size": [0.0664, 0.0898, H], "roundness": 0.2,
                   "_about": "the cheesecake's circle-sector outline, 2.8 cm tall"}
    # 8 Dec preview 1: the cream rosettes read as polka dots and the top was not dark enough. No rosettes,
    # a near-black glossy ganache top over a lighter milk chocolate body, so the three layers contrast.
    BASE, BODY, GANACHE, CREAM = [0.5, 0.28, 0.1], [0.42, 0.2, 0.08], [0.025, 0.009, 0.004], [0.94, 0.88, 0.76]
    # 12 Dec 2026 (chat Claude 16:55, breakout rules: no all-brown frame 0): a glossy red berry layer on top,
    # over a thin ganache line, with raspberries and blueberries on it
    BERRY, RASP, BLUE = [0.55, 0.008, 0.03], [0.8, 0.03, 0.08], [0.05, 0.04, 0.22]
    bands = [(0.006, BASE, 0.8, "biscuit base"), (0.0205, BODY, 0.45, "chocolate cheesecake"),
             (0.0235, GANACHE, 0.12, "dark ganache"), (None, BERRY, 0.04, "glossy red berry layer")]
    spots = []
    rng = __import__("random").Random(69)
    for k in range(16):
        x, y = rng.uniform(-0.02, 0.02), rng.uniform(-0.03, 0.035)
        col = RASP if k % 3 else BLUE
        spots.append({"at": [round(x, 5), round(y, 5), H], "half": [0.0032, 0.0032, 0.0025], "color": col, "soft": 0.2,
                      "palette": [col, [c * 0.7 for c in col], col], "piece_mm": 0.9, "gap": 0.15,
                      "roughness": 0.15, "_name": "raspberry" if k % 3 else "blueberry"})
    r["material"] = {
        "_about": "chocolate cheesecake: biscuit base, milk chocolate body, glossy dark ganache with cream rosettes",
        "outer": {"color": BODY, "roughness": 0.45, "coat": 0.35, "coat_roughness": 0.12, "specular": 0.5,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.03, "coarse_var": 0.05, "bump": 0.1,
                            "pits": 0.02, "pit_depth": 0.2, "sparkle": 0.0},
                  "mottle": {"scale_mm": 6.0, "amount": 0.06, "detail": 3}, "spot": spots},
        "inside": {"layers": [{"color": BODY}], "roughness": 0.55, "z_bands": zband_list(bands),
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.3,
                             "pits": 0.05, "pit_depth": 0.3}},
        **_look([BODY, BERRY, BASE, GANACHE], [0.45, 0.25, 0.18, 0.12])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [BASE, BODY, BERRY], "juice": None, "_about": "biscuit and chocolate crumbs"}
    r["sound_profile"] = "soft"
    _tone(r, [0.14, 0.08, 0.04], "warm caramel")
    return r


# ------------------------------------------------------------------ 070 tiramisu
def tiramisu():
    """9 Dec 2026 (chat Claude 18:55): 6pm Sun 20 Dec, in place of the chocolate cheesecake. Deep
    colours from the start (the orange and lemon heaps washed out to tan and pale: 9 Dec 14:55)."""
    r = _base("040_dubai_chocolate_v6", 70, "1 Cut vs 10,000 Cuts: Tiramisu",
              "#070 tiramisu (9 Dec 2026, 6pm Sun 20 Dec): a square slice of coffee-soaked sponge and "
              "mascarpone cream in two layers each, under a dark cocoa top; the stripes show on every side "
              "and in every cut.")
    S = [0.075, 0.06, 0.045]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.08,
                   "_about": "a 7.5 x 6 x 4.5 cm tiramisu slice, softly rounded edges"}
    # 10 Dec stills (try 1): the cocoa top read terracotta, the cream khaki and sandy, the 10K heap beige.
    # Try 2: a near-black cocoa, a cleaner cream with less grain, more sponge and cocoa in the dust
    SPONGE, CREAM, COCOA = [0.3, 0.12, 0.035], [0.95, 0.86, 0.62], [0.045, 0.016, 0.005]
    bands = [(0.011, SPONGE, 0.75, "coffee sponge"), (0.021, CREAM, 0.5, "mascarpone cream"),
             (0.031, SPONGE, 0.75, "coffee sponge"), (0.0415, CREAM, 0.5, "mascarpone cream"),
             (None, COCOA, 0.95, "cocoa top")]
    r["material"] = {
        "_about": "tiramisu: coffee sponge and mascarpone cream stripes, a matt dusty cocoa top",
        "outer": {"color": CREAM, "roughness": 0.6, "coat": 0.05, "coat_roughness": 0.5, "specular": 0.3,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.35, "coarse_mm": 1.6, "color_var": 0.04, "coarse_var": 0.04, "bump": 0.15,
                            "pits": 0.06, "pit_depth": 0.2, "sparkle": 0.0}},
        "inside": {"layers": [{"color": CREAM}], "roughness": 0.55, "z_bands": zband_list(bands),
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.04, "coarse_var": 0.04, "bump": 0.15,
                             "pits": 0.06, "pit_depth": 0.2}},
        **_look([CREAM, SPONGE, COCOA], [0.36, 0.44, 0.2])}
    # the halves lean back 25 degrees so the striped cut faces turn to the camera (try 1, flat on the
    # board like the other boxes: they stood upright and hid the stripes, as on the cheesecake)
    r["rounds"][0].update({"halves_flat": False, "halves_lean_deg": 25})
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [SPONGE, CREAM, COCOA], "juice": None, "_about": "sponge crumbs, cream curls, cocoa dust"}
    r["sound_profile"] = "soft"
    r["camera"].update({"aim_z_cm": 2.2})
    _tone(r, [0.1, 0.06, 0.03], "warm coffee")
    return r


BUILD = {"065": ("065_orange", orange), "066": ("066_rubiks_cube", rubiks), "067": ("067_lemon", lemon),
         "068": ("068_ice_cream_sandwich", ice_cream_sandwich), "069": ("069_chocolate_cheesecake", chocolate_cheesecake),
         "070": ("070_tiramisu", tiramisu)}

if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json", "and", stem + "_v6_bright.json")
