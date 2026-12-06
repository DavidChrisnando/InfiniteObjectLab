"""
Recipes for the 27 Dec to 2 Jan batch (5 Dec 2026, chat Claude's picks from the 14 candidates in
SCHEDULE.md). Objects people know instantly with a striking inside. Same v6 spec as the 15 to 26 Dec
batch (scripts/new_batch.py, whose helpers this uses), dark and bright, end card on.

    python3 scripts/new_batch2.py 057 058 ...

Backups if a preview fails twice: croissant (built 6 Dec as 063c, replacing the honeycomb), then burrito (not built yet).
"""
import json
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_batch import Q, load, base_from as _base_from, tone, zband_list, dome_z, bright  # noqa: E402


def base_from(stem, num, title, about):
    r = _base_from(stem, num, title, about)
    r["_about_v6"] = f"27 Dec to 2 Jan batch (5 Dec 2026): built by scripts/new_batch2.py from {stem}.json (rounds, tracker, finale, loop)"
    r["end_card"] = True
    r["_about_end_card"] = "5 Dec 2026 (chat Claude growth plan, point 4): 1.0 s 'Follow for tomorrow's object' card before the loop point (finish.END_CARD)."
    return r


SOFT_GRAIN = {"scale_mm": 0.35, "coarse_mm": 1.2, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.4,
              "pits": 0.12, "pit_depth": 0.4}


def _look(colors, shares):
    return {"powder_colors": colors,
            "powder_look": {"sheen": 0.0, "shares": shares, "glint_rough": 0.5,
                            "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}


# ------------------------------------------------------------------ 057 red velvet cake slice
def red_velvet():
    r = base_from("041_pizza_slice_v6", 57, "1 Cut vs 10,000 Cuts: Red Velvet Cake",
                  "#057 red velvet cake slice (5 Dec 2026): a tall wedge, three deep red sponge layers and white "
                  "cream-cheese frosting between them and on top, red crumbs scattered on the frosting; the red and "
                  "white bands in every cut.")
    H = 0.05
    r["object"] = {"shape": "pizza_slice", "size": [0.0664, 0.0898, H], "roundness": 0.15,
                   "_about": "the pizza slice's circle-sector outline (silhouette.py PIZZA_SLICE), 5 cm tall: a cake wedge"}
    RED, FROST, CRUMB = [0.4, 0.01, 0.02], [0.93, 0.9, 0.84], [0.5, 0.02, 0.03]
    bands = [(0.013, RED, 0.75, "red sponge"), (0.017, FROST, 0.45, "frosting"), (0.03, RED, 0.75, "red sponge"),
             (0.034, FROST, 0.45, "frosting"), (0.0455, RED, 0.75, "red sponge"), (None, FROST, 0.4, "frosting top")]
    rng = random.Random(57)
    spots = []
    for _ in range(34):      # red velvet crumbs on the white top: the signature from above
        x, y = rng.uniform(-0.02, 0.02), rng.uniform(-0.03, 0.035)
        h = rng.uniform(0.0012, 0.0024)
        spots.append({"at": [round(x, 5), round(y, 5), H], "half": [h, h * rng.uniform(0.7, 1.0), 0.0015],
                      "color": CRUMB, "soft": 0.3, "wobble": 0.3, "roughness": 0.8, "_name": "red crumb"})
    r["material"] = {
        "_about": "red velvet: deep red sponge, white cream-cheese frosting layers and top, red crumbs on top",
        "outer": {"color": FROST, "roughness": 0.5, "coat": 0.1, "coat_roughness": 0.3, "specular": 0.4,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.05, "coarse_var": 0.06, "bump": 0.25,
                            "pits": 0.08, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 5.0, "amount": 0.1, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": RED}], "roughness": 0.75, "z_bands": zband_list(bands), "grain": SOFT_GRAIN},
        **_look([RED, FROST, CRUMB], [0.62, 0.3, 0.08])}
    r["score_open"] = {"width_x": 1.3, "color": "outer", "band_cover": 0.3,
                       "_about": "the cut lines keep the red and white bands; band_cover 0.3 (preview 1, 5 Dec: the 10K band turned the sides muddy grey-brown)"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [RED, FROST], "juice": None, "_about": "sponge crumbs and frosting"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.4, "elevation_deg": 38})   # low enough to see the layers
    tone(r, [0.05, 0.08, 0.12], "slate blue")
    return r


# ------------------------------------------------------------------ 058 Neapolitan ice cream block
def neapolitan():
    r = base_from("040_dubai_chocolate_v6", 58, "1 Cut vs 10,000 Cuts: Neapolitan Ice Cream",
                  "#058 Neapolitan ice cream block (5 Dec 2026): a frosty block in three side-by-side bands, "
                  "strawberry pink, vanilla cream and chocolate brown, visible on the top and the front; the three "
                  "bands all through, so the heaps come out in three colours. Cuts like firm cake: no melting.")
    X = 0.09
    S = [X, 0.05, 0.045]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.08,
                   "_about": "a 9 x 5 x 4.5 cm ice cream block with softly rounded edges"}
    PINK, VAN, CHOC = [0.85, 0.32, 0.4], [0.93, 0.86, 0.66], [0.2, 0.08, 0.035]
    third = X / 3
    ab = {"axis": "X", "from": -X / 2, "soft": 0.0008,
          "bands": [{"until": round(-X / 2 + third, 5), "color": PINK, "_name": "strawberry"},
                    {"until": round(-X / 2 + 2 * third, 5), "color": VAN, "_name": "vanilla"},
                    {"color": CHOC, "_name": "chocolate"}]}
    r["material"] = {
        "_about": "Neapolitan: strawberry, vanilla and chocolate side by side, a soft frosty matte surface",
        "outer": {"color": VAN, "roughness": 0.55, "coat": 0.15, "coat_roughness": 0.4, "specular": 0.45,
                  "axis_bands": ab,
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.04, "coarse_var": 0.06, "bump": 0.3,
                            "pits": 0.1, "pit_depth": 0.3, "sparkle": 0.15},
                  "mottle": {"scale_mm": 4.0, "amount": 0.1, "detail": 3}},
        "inside": {"layers": [{"color": VAN}], "roughness": 0.5, "axis_bands": ab,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.3,
                             "pits": 0.1, "pit_depth": 0.3}},
        **_look([PINK, VAN, CHOC], [0.34, 0.33, 0.33])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each flavour's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [PINK, VAN, CHOC], "juice": None, "_about": "little curls of ice cream"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 13.0, "aim_z_cm": 2.2, "elevation_deg": 40})
    tone(r, [0.03, 0.09, 0.13], "frosty blue")
    return r


# ------------------------------------------------------------------ 059 club sandwich
def club_sandwich():
    r = base_from("041_pizza_slice_v6", 59, "1 Cut vs 10,000 Cuts: Club Sandwich",
                  "#059 club sandwich triangle (5 Dec 2026): toasted bread, then ham, lettuce, tomato, cheese and egg "
                  "in a tall stack, a cocktail stick with a green olive on top; the same layers in every cut.")
    H = 0.054
    r["object"] = {"shape": "pizza_slice", "size": [0.0664, 0.0898, H], "roundness": 0.1,
                   "_about": "the pizza slice's sector outline as a sandwich triangle, 5.4 cm tall"}
    # preview 2 (5 Dec): stronger fillings and a darker toasted crust (preview 1 read as a beige wedge with faint stripes)
    TOAST, CRUST, HAM, LET, TOM, CHEESE, EGG = ([0.85, 0.62, 0.3], [0.6, 0.32, 0.08], [0.95, 0.45, 0.5],
                                                [0.2, 0.68, 0.04], [0.85, 0.05, 0.02], [1.0, 0.62, 0.02],
                                                [0.97, 0.93, 0.75])
    out = [(0.009, CRUST, 0.7, "bottom toast"), (0.0155, HAM, 0.5, "ham"), (0.0205, LET, 0.4, "lettuce"),
           (0.0255, TOM, 0.35, "tomato"), (0.0325, CRUST, 0.7, "middle toast"), (0.0375, CHEESE, 0.35, "cheese"),
           (0.0425, EGG, 0.45, "egg"), (0.0475, LET, 0.4, "lettuce"), (None, CRUST, 0.65, "top toast")]
    ins = [(0.0015, CRUST, 0.7, "crust"), (0.009, TOAST, 0.8, "bread"), (0.0155, HAM, 0.5, "ham"), (0.0205, LET, 0.45, "lettuce"),
           (0.0255, TOM, 0.4, "tomato"), (0.0325, TOAST, 0.8, "bread"), (0.0375, CHEESE, 0.4, "cheese"), (0.0425, EGG, 0.5, "egg"),
           (0.0475, LET, 0.45, "lettuce"), (0.0525, TOAST, 0.8, "bread"), (None, CRUST, 0.7, "crust")]
    rng = random.Random(59)
    spots = []
    for k in range(6):       # grill stripes on the top toast
        spots.append({"kind": "box", "at": [round(-0.025 + k * 0.01, 5), 0.0, H], "half": [0.0028, 0.05, 0.0012],
                      "color": [0.2, 0.08, 0.02], "soft": 0.3, "roughness": 0.7, "_name": "grill stripe"})
    # preview 2: the olive is gone (a flat green dot on the top read as a mark, not an olive)
    for _ in range(14):      # toasted speckle
        x, y = rng.uniform(-0.02, 0.02), rng.uniform(-0.03, 0.035)
        spots.append({"at": [round(x, 5), round(y, 5), H], "half": [0.0015, 0.0015, 0.001], "color": [0.42, 0.2, 0.05],
                      "soft": 0.5, "roughness": 0.7, "_name": "toast speckle"})
    r["material"] = {
        "_about": "club sandwich: golden toast with grill stripes, ham, lettuce, tomato, cheese and egg layers, an olive on a stick",
        "outer": {"color": CRUST, "roughness": 0.65, "coat": 0.05, "specular": 0.35,
                  "z_bands": zband_list(out),
                  "grain": {"scale_mm": 0.6, "coarse_mm": 4.0, "color_var": 0.07, "coarse_var": 0.1, "bump": 0.35,
                            "pits": 0.15, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 5.0, "amount": 0.2, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": TOAST}], "roughness": 0.75, "z_bands": zband_list(ins), "grain": SOFT_GRAIN},
        **_look([TOAST, HAM, LET, TOM, CHEESE, EGG], [0.4, 0.14, 0.14, 0.1, 0.1, 0.12])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [TOAST, LET, TOM], "juice": None, "_about": "toast crumbs and bits of lettuce"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.6, "elevation_deg": 28})   # preview 2: lower, more of the layered side
    tone(r, [0.04, 0.1, 0.06], "deli green")
    return r


# ------------------------------------------------------------------ 060 papaya half
def papaya():
    r = base_from("031_rainbow_cake_v6", 60, "1 Cut vs 10,000 Cuts: Papaya",
                  "#060 papaya half (5 Dec 2026): a long papaya half lying cut side up, bright orange flesh with a "
                  "hollow full of glossy black seeds, green-yellow skin underneath; orange flesh and black seeds in "
                  "every cut.")
    # preview 2 (5 Dec): preview 1 read as a peach-coloured pancake with chocolate chips: deeper coral-orange
    # flesh, a taller, longer half with green-yellow skin showing on the sides, a darker sunken seed hollow
    S = [0.1, 0.062, 0.038]   # 10 cm long passed the knife-path check in preview 1
    H = S[2]
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.6,
                   "_about": "an oval half 10 x 6.2 cm, 3.8 cm tall, a flat cut face on top, rounded skin below"}
    SKIN, SKIN2, FLESH, SEED, GEL = [0.18, 0.42, 0.04], [0.8, 0.62, 0.04], [0.95, 0.22, 0.02], [0.015, 0.01, 0.008], [0.45, 0.12, 0.02]
    rng = random.Random(60)
    spots = [{"kind": "ellipsoid", "at": [0.0, 0.0, H], "half": [0.028, 0.0135, 0.007], "color": GEL, "soft": 0.15,
              "roughness": 0.25, "_name": "seed hollow"}]
    while len(spots) < 1 + 70:   # black seeds packed into the hollow
        x, y = rng.uniform(-0.025, 0.025), rng.uniform(-0.012, 0.012)
        if (x / 0.026) ** 2 + (y / 0.0125) ** 2 > 1:
            continue
        spots.append({"kind": "ellipsoid", "at": [round(x, 5), round(y, 5), H], "half": [0.0024, 0.0024, 0.0026],
                      "color": SEED, "soft": 0.1, "roughness": 0.12, "_name": "black seed"})
    bands = [(0.017, SKIN, 0.5, "green skin"), (0.03, SKIN2, 0.45, "ripening yellow skin"), (round(H - 0.003, 4), [0.9, 0.45, 0.05], 0.4, "orange skin blush"),
             (None, FLESH, 0.3, "cut flesh")]
    r["material"] = {
        "_about": "papaya: green-to-yellow skin, a glossy bright orange cut face, black seeds in the hollow",
        "outer": {"color": FLESH, "roughness": 0.35, "coat": 0.25, "coat_roughness": 0.2, "specular": 0.45,
                  "subsurface": 0.05, "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.05, "coarse_var": 0.08, "bump": 0.15,
                            "pits": 0.04, "pit_depth": 0.2, "sparkle": 0.0},
                  "mottle": {"scale_mm": 6.0, "amount": 0.12, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": FLESH}], "roughness": 0.35, "specular": 0.45, "subsurface": 0.05,
                   "z_bands": zband_list([(0.002, SKIN, 0.5, "skin"), (None, FLESH, 0.35, "flesh")]),
                   "strands": {"color": SEED, "core_half": [0.026, 0.012, 0.007], "core_centre": [0, 0, round(H - 0.006, 4)],
                               "len_mm": 2.4, "w_mm": 2.2, "share": 0.45, "roughness": 0.15},
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.5, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.25,
                             "pits": 0.04, "pit_depth": 0.3}},
        **_look([FLESH, SEED, SKIN2, SKIN], [0.66, 0.16, 0.1, 0.08])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the orange flesh"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [FLESH, SEED], "juice": [0.95, 0.45, 0.1], "_about": "flesh flecks and orange juice"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 14.5, "aim_z_cm": 1.8, "elevation_deg": 45})   # preview 2: lower, the skin shows on the side
    tone(r, [0.03, 0.1, 0.08], "tropical green")
    return r


# ------------------------------------------------------------------ 061 rainbow jelly
def rainbow_jelly():
    r = base_from("031_rainbow_cake_v6", 61, "1 Cut vs 10,000 Cuts: Rainbow Jelly",
                  "#061 rainbow jelly (5 Dec 2026): a glossy, slightly see-through jelly dome in six clear rainbow "
                  "layers, red at the bottom to purple on top, visible from outside; the layers all through. "
                  "Wobbly: no particles, only small gel chips.")
    S = [0.076, 0.076, 0.058]
    rz = 0.8
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": rz,
                   "_about": "a jelly-mould dome 7.6 cm across, 5.8 cm tall"}
    COLS = [[0.75, 0.02, 0.03], [0.95, 0.3, 0.0], [0.95, 0.75, 0.02], [0.1, 0.6, 0.08], [0.03, 0.25, 0.85], [0.4, 0.05, 0.65]]
    names = ["red", "orange", "yellow", "green", "blue", "purple"]
    step = S[2] / 6
    bands = [(round(step * (i + 1), 4) if i < 5 else None, c, 0.1, names[i]) for i, c in enumerate(COLS)]
    r["material"] = {
        "_about": "rainbow jelly: glossy gel with light scattering inside it, six rainbow layers all through",
        "outer": {"color": COLS[2], "roughness": 0.08, "metallic": 0.0, "coat": 0.9, "coat_roughness": 0.05,
                  "specular": 0.6, "subsurface": 0.55, "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 1.5, "coarse_mm": 8.0, "color_var": 0.02, "coarse_var": 0.02, "bump": 0.02,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": COLS[2], "_name": "gel"}], "roughness": 0.15, "specular": 0.5, "subsurface": 0.5,
                   "z_bands": zband_list(bands)},
        **_look(COLS, [0.17, 0.17, 0.17, 0.17, 0.16, 0.16])}
    r["material"]["powder_look"]["sheen"] = 0.3
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "none"
    r["flecks"] = {"colors": COLS[:3], "juice": None, "_about": "small gel chips"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.8, "elevation_deg": 32})   # low: all six layers in view
    tone(r, [0.02, 0.04, 0.12], "deep blue")
    return r


# ------------------------------------------------------------------ 062 chocolate caramel bar
def candy_bar():
    r = base_from("040_dubai_chocolate_v6", 62, "1 Cut vs 10,000 Cuts: Chocolate Caramel Bar",
                  "#062 chocolate caramel bar (5 Dec 2026, generic, no brand look): a thick milk chocolate bar with "
                  "a wavy drizzle on top; its sides show the layers, a nougat base, golden caramel full of peanuts "
                  "and a chocolate coat; the layers in every cut.")
    S = [0.09, 0.036, 0.03]   # preview 1 (5 Dec): 10 cm stopped the run (the knife handle passes over anything longer than about 9.4 cm)
    H = S[2]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.12,
                   "_about": "a 9 x 3.6 cm bar, 3 cm tall, softly rounded edges"}
    CHOC, NOUGAT, CARAMEL, PEANUT, DRIZZLE = [0.2, 0.08, 0.03], [0.85, 0.68, 0.45], [0.75, 0.38, 0.05], [0.68, 0.45, 0.2], [0.08, 0.03, 0.012]
    bands = [(0.003, CHOC, 0.35, "chocolate base"), (0.016, NOUGAT, 0.6, "nougat"), (0.025, CARAMEL, 0.25, "caramel and peanuts"),
             (None, CHOC, 0.3, "chocolate top")]
    rng = random.Random(62)
    spots = []
    for k in range(9):          # the wavy drizzle: a zig-zag of dark lines over the top
        x = -0.04 + k * 0.01
        spots.append({"kind": "ellipsoid", "at": [round(x, 5), 0.0, H], "half": [0.0016, 0.019, 0.0012],
                      "color": DRIZZLE, "soft": 0.2, "wobble": 0.3, "roughness": 0.2, "_name": "drizzle line"})
    for _ in range(26):         # peanuts in the caramel band, showing on the sides
        x, side = rng.uniform(-0.041, 0.041), rng.choice([-1, 1])
        spots.append({"kind": "ellipsoid", "at": [round(x, 5), round(side * S[1] / 2, 5), round(rng.uniform(0.0175, 0.0235), 5)],
                      "half": [0.0028, 0.002, 0.0022], "color": PEANUT, "soft": 0.2, "roughness": 0.5, "_name": "peanut"})
    r["material"] = {
        "_about": "chocolate caramel bar: milk chocolate with a dark drizzle, nougat, caramel and peanut layers on the sides",
        "outer": {"color": CHOC, "roughness": 0.3, "coat": 0.35, "coat_roughness": 0.15, "specular": 0.5,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.6, "coarse_mm": 4.0, "color_var": 0.04, "coarse_var": 0.06, "bump": 0.1,
                            "pits": 0.04, "pit_depth": 0.2, "sparkle": 0.0},
                  "spot": spots},
        "inside": {"layers": [{"color": NOUGAT}], "roughness": 0.55, "z_bands": zband_list(bands),
                   "strands": {"color": PEANUT, "core_half": [0.043, 0.017, 0.0045], "core_centre": [0, 0, 0.0205],
                               "len_mm": 3.0, "w_mm": 2.2, "share": 0.3, "roughness": 0.5},
                   "grain": SOFT_GRAIN},
        **_look([NOUGAT, CARAMEL, CHOC, PEANUT], [0.36, 0.26, 0.28, 0.1])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the layers' colours"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [CHOC, NOUGAT, PEANUT], "juice": None, "_about": "chocolate and peanut crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 14.0, "aim_z_cm": 1.6, "elevation_deg": 34})
    tone(r, [0.12, 0.04, 0.03], "deep red")
    return r


# ------------------------------------------------------------------ 063 honeycomb chunk
def honeycomb():
    r = base_from("040_dubai_chocolate_v6", 63, "1 Cut vs 10,000 Cuts: Honeycomb",
                  "#063 honeycomb chunk (5 Dec 2026): a block of golden comb, a grid of glossy amber honey cells "
                  "with pale wax walls on top, honey drips down the front; amber honey and wax all through.")
    S = [0.08, 0.055, 0.035]
    H = S[2]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.1,
                   "_about": "an 8 x 5.5 cm block of comb, 3.5 cm tall"}
    # preview 2 (5 Dec): preview 1 read as a checkered box with pale cut faces. Bigger round amber cells
    # with thin wax walls (a staggered grid of cells), deeper amber all through
    WAX, HONEY, DEEP = [0.95, 0.72, 0.25], [0.62, 0.26, 0.01], [0.42, 0.14, 0.005]
    spots = []
    rng = random.Random(63)
    for k in range(9):           # honey drips over the front edge
        x = -0.034 + k * 0.0085 + rng.uniform(-0.002, 0.002)
        spots.append({"kind": "ellipsoid", "at": [round(x, 5), round(-S[1] / 2, 5), round(H - rng.uniform(0.006, 0.012), 5)],
                      "half": [0.0032, 0.0025, rng.uniform(0.006, 0.011)], "color": HONEY, "soft": 0.15,
                      "roughness": 0.05, "_name": "honey drip"})
    r["material"] = {
        "_about": "honeycomb: a grid of glossy amber cells in pale golden wax, honey drips on the front",
        "outer": {"color": WAX, "roughness": 0.1, "coat": 0.8, "coat_roughness": 0.05, "specular": 0.6,
                  "subsurface": 0.3,
                  "diamonds": {"pitch_mm": 8.0, "line": 0.06, "eye": 0.62, "groove": [0.98, 0.8, 0.35], "eye_color": DEEP,
                               "centre": [0.0, -1.0], "radius": 1.0, "until_x": 1.0},
                  "grain": {"scale_mm": 0.8, "coarse_mm": 4.0, "color_var": 0.04, "coarse_var": 0.06, "bump": 0.1,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0},
                  "spot": spots},
        "inside": {"layers": [{"color": HONEY}], "roughness": 0.15, "specular": 0.55, "subsurface": 0.3,
                   "strands": {"color": WAX, "core_half": [0.04, 0.027, 0.017], "core_centre": [0, 0, 0.0175],
                               "len_mm": 4.0, "w_mm": 0.7, "share": 0.18, "roughness": 0.5}},
        **_look([HONEY, WAX, DEEP], [0.5, 0.35, 0.15])}
    r["material"]["powder_look"]["sheen"] = 0.3
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the amber and wax"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [WAX, HONEY], "juice": [0.85, 0.5, 0.05], "_about": "wax bits and honey"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 1.8, "elevation_deg": 45})
    tone(r, [0.05, 0.04, 0.1], "dusk violet")
    return r


# ------------------------------------------------------------------ 063 croissant (backup 1, 6 Dec 2026)
def croissant():
    r = base_from("050_swiss_roll_v6", 63, "1 Cut vs 10,000 Cuts: Croissant",
                  "#063 croissant (6 Dec 2026, backup 1 after the honeycomb failed two previews): a plump golden "
                  "croissant lying along x, glossy egg-washed crust with deep curved ridges, tapering to both "
                  "tips; inside, a spiral of pale buttery layers with golden lines, in every cut.")
    # preview 2 (6 Dec): preview 1 read as a ridged bread roll (a grub): even ridges, blunt ends, pale crust.
    # Pointed tips (roundness_x 1.6), a wider middle, five deeper ridges, a darker glossy egg-washed crust
    S = [0.09, 0.056, 0.04]
    H = S[2]
    r["object"] = {"shape": "cucumber", "size": S, "roundness": 1.0, "roundness_x": 1.6, "bow_mm": 6.0,
                   "ridge_mm": 4.5, "ridges": 5,
                   "_about": "cylinder family: a 9 cm body tapering to both tips, seven deep ridges (inward only, a slight "
                             "twist), a gentle 6 mm bow away from the camera (the knife's model can't follow a croissant's "
                             "full crescent, so it reads as a straight croissant)"}
    CRUST, DARK, CRUMB, LINE = [0.5, 0.19, 0.025], [0.25, 0.08, 0.01], [0.96, 0.82, 0.5], [0.78, 0.48, 0.12]
    spiral = {"pitch_mm": 5.0, "share": 0.26, "cream": LINE, "sponge": CRUMB, "centre": [0.0, H / 2]}
    r["material"] = {
        "_about": "croissant: glossy golden-brown egg-washed crust, darker in the ridges; pale buttery crumb rolled in a spiral",
        "outer": {"color": CRUST, "roughness": 0.35, "coat": 0.65, "coat_roughness": 0.15, "specular": 0.5,
                  "grain": {"scale_mm": 0.6, "coarse_mm": 4.0, "color_var": 0.07, "coarse_var": 0.12, "bump": 0.3,
                            "pits": 0.1, "pit_depth": 0.3, "pit_color": DARK, "sparkle": 0.0},
                  "mottle": {"scale_mm": 6.0, "amount": 0.35, "detail": 3}},
        "inside": {"layers": [{"color": CRUMB}], "roughness": 0.75, "spiral": spiral,
                   "grain": {"scale_mm": 0.35, "coarse_mm": 1.2, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.4,
                             "pits": 0.2, "pit_depth": 0.45}},
        **_look([CRUMB, CRUST, LINE], [0.55, 0.3, 0.15])}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the golden crust"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [CRUST, CRUMB], "juice": None, "_about": "flaky pastry crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 14.0, "aim_z_cm": 2.0, "elevation_deg": 38})
    tone(r, [0.05, 0.06, 0.12], "slate blue")
    return r


# ------------------------------------------------------------------ 064 mango (viewer request, 7 Dec 2026)
def mango():
    """Viewer request (@itz.zuni_9, CHAT_NOTES.md 7 Dec 2026): v6.2 mango. The halving shows deep orange
    flesh around the flat white stone; the cubes are deep orange with a green-red skin edge. Object and
    skin from the v4 mango (#024, 26 Nov 2026), on the pomegranate's v6 rounds."""
    r = base_from("035_pomegranate_v6", 64, "1 Cut vs 10,000 Cuts: Mango",
                  "#064 mango (7 Dec 2026, viewer request): a whole mango lying on its flatter side, green skin with "
                  "a red blush and a yellow flush; inside deep orange flesh around a large flat white stone.")
    r.pop("frame0_rest", None)
    old = load("024_mango")
    # 7 Dec preview 1: at 9 cm long the knife handle clipped it as the knife came in for round 3's
    # squeezed lengthwise pass (the knife's limit is about 9.4 cm). Scaled to 8 cm: the v6.2 camera
    # frames by size, so it looks just as big. The skin patches and the stone scale with it.
    k = 0.89
    r["object"] = old["object"]
    r["object"]["size"] = [round(v * k, 4) for v in old["object"]["size"]]
    m = json.loads(json.dumps(old["material"]))
    for part in (m["outer"], m["inside"]):
        for sp in part.get("spot", []):
            sp["at"] = [round(v * k, 4) for v in sp["at"]]
            sp["half"] = [round(v * k, 4) for v in sp["half"]]
    FLESH, STONE, SKIN, BLUSH = [0.98, 0.42, 0.01], [0.9, 0.86, 0.72], [0.22, 0.42, 0.05], [0.62, 0.06, 0.05]
    m["_about"] = ("Mango v6.2 (7 Dec 2026, from v1 of 26 Nov): satin green skin, red blush, yellow flush; deep orange "
                   "flesh, a thin green-red skin edge, a large flat pale stone.")
    m["inside"]["layers"] = [{"color": [0.3, 0.32, 0.04], "until": 0.975, "_name": "green-red skin edge"},
                             {"color": FLESH, "_name": "flesh"}]
    m["inside"]["spot"][0]["color"] = STONE
    m.update(_look([FLESH, STONE, SKIN, BLUSH], [0.78, 0.1, 0.07, 0.05]))
    r["material"] = m
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the skin's own colours"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [FLESH, [0.9, 0.5, 0.05]], "juice": [0.95, 0.5, 0.05], "_about": "flesh flecks and orange juice"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.8})
    tone(r, [0.03, 0.1, 0.08], "tropical green")
    return r


BUILD = {"057": ("057_red_velvet_cake", red_velvet), "058": ("058_neapolitan_ice_cream", neapolitan),
         "059": ("059_club_sandwich", club_sandwich), "060": ("060_papaya", papaya),
         "061": ("061_rainbow_jelly", rainbow_jelly), "062": ("062_caramel_bar", candy_bar),
         "063": ("063_honeycomb", honeycomb),
         "063c": ("063_croissant", croissant), "064": ("064_mango", mango)}

if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json", "and", stem + "_v6_bright.json")
