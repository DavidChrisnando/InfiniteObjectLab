"""
Recipes for the 15 to 26 Dec batch (3 Dec 2026, chat Claude, David approved; SCHEDULE.md).
Each object is built from an existing v6 recipe of the same family (layer stack: 031 rainbow cake;
box: 040 Dubai chocolate; flat outline: 041 pizza slice), then the bright TikTok version is made
the same way as scripts/make_bright.py does.

    python3 scripts/new_batch.py 044 045 ...

Frame 0 rule (v6 checklist 3e): identifiable at phone size within 0.3 s; no plain white, grey or
brown face toward the camera; a signature feature visible from outside.
"""
import copy
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(HERE, "recipes", "queue")


def load(stem):
    return json.load(open(os.path.join(Q, stem + ".json")))


def base_from(stem, num, title, about):
    r = copy.deepcopy(load(stem))
    for k in [k for k in r if k.startswith("_about") and k != "_about_particles"] + ["recipe_note", "score_open"]:
        r.pop(k, None)
    r["test_number"] = num
    r["title"] = title
    r["_about"] = about
    r["_about_v6"] = f"15 to 26 Dec batch (3 Dec 2026): built by scripts/new_batch.py from {stem}.json (rounds, tracker, finale, loop)"
    return r


def tone(r, rgb, what):
    r["lighting"]["darken_backdrop"] = rgb
    r["lighting"]["_own"] = f"own element: {what} background tone"


def zband_list(bands):
    """[(top_z or None, colour, roughness, name), ...] -> recipe z_bands."""
    out = []
    for top, col, rough, name in bands:
        b = {"color": col, "roughness": rough, "_name": name}
        if top is not None:
            b = {"until_z": top, **b}
        out.append(b)
    return out


def dome_z(x, y, size, rz):
    """Top surface height of the cake shape (|x/a|^2 + |y/b|^2 + |z'/c|^nz = 1) at (x, y)."""
    a, b, c = size[0] / 2, size[1] / 2, size[2] / 2
    q = (x / a) ** 2 + (y / b) ** 2
    if q >= 1:
        return c
    return c + c * (1 - q) ** (rz / 2)


# ------------------------------------------------------------------ 044 cheeseburger
def burger():
    r = base_from("031_rainbow_cake_v6", 44, "1 Cut vs 10,000 Cuts: Cheeseburger",
                  "#044 cheeseburger (3 Dec 2026): sesame bun on top; lettuce, melted cheese, patty and tomato "
                  "layers on the side facing the camera; the same layers in every cut.")
    S = [0.076, 0.076, 0.054]
    rz = 0.55
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": rz,
                   "_about": "a domed stack (the cake shape, rounder top and bottom edges): 7.6 cm across, 5.4 cm tall"}
    BUN, BUN_LO, CRUMB = [0.5, 0.2, 0.045], [0.62, 0.34, 0.1], [0.86, 0.68, 0.4]
    PATTY, CHEESE, TOM, LET = [0.1, 0.04, 0.02], [0.95, 0.5, 0.02], [0.62, 0.035, 0.015], [0.16, 0.5, 0.04]
    layers = [(0.013, BUN_LO, 0.55, "bottom bun"), (0.0225, PATTY, 0.7, "beef patty"), (0.026, CHEESE, 0.3, "melted cheese"),
              (0.0305, TOM, 0.35, "tomato"), (0.0345, LET, 0.45, "lettuce"), (None, BUN, 0.4, "top bun")]
    inner = [(0.0015, BUN_LO, 0.6, "bottom crust"), (0.013, CRUMB, 0.8, "bun crumb"), (0.0225, PATTY, 0.75, "patty"),
             (0.026, CHEESE, 0.35, "cheese"), (0.0305, TOM, 0.4, "tomato"), (0.0345, LET, 0.5, "lettuce"),
             (0.052, CRUMB, 0.8, "bun crumb"), (None, BUN, 0.45, "top crust")]
    rng = random.Random(44)
    seeds = []
    while len(seeds) < 46:
        x, y = rng.uniform(-0.028, 0.028), rng.uniform(-0.028, 0.028)
        if x * x + y * y > 0.027 ** 2 or any((x - s["at"][0]) ** 2 + (y - s["at"][1]) ** 2 < 0.0052 ** 2 for s in seeds):
            continue
        long_x = rng.random() < 0.5
        seeds.append({"at": [round(x, 5), round(y, 5), round(dome_z(x, y, S, rz), 5)],
                      "half": [0.0014, 0.0008, 0.0012] if long_x else [0.0008, 0.0014, 0.0012],
                      "color": [0.92, 0.82, 0.58], "soft": 0.25, "roughness": 0.45, "_name": "sesame seed"})
    r["material"] = {
        "_about": "cheeseburger: glossy golden-brown sesame bun, green lettuce, red tomato, orange cheese, dark patty",
        "outer": {"color": BUN, "roughness": 0.4, "coat": 0.25, "coat_roughness": 0.35, "specular": 0.45,
                  "z_bands": zband_list(layers),
                  "grain": {"scale_mm": 0.6, "coarse_mm": 4.0, "color_var": 0.05, "coarse_var": 0.08, "bump": 0.15,
                            "pits": 0.03, "pit_depth": 0.2, "sparkle": 0.0},
                  "mottle": {"scale_mm": 8.0, "amount": 0.12, "detail": 3},
                  "spot": seeds},
        "inside": {"layers": [{"color": CRUMB}], "roughness": 0.75, "z_bands": zband_list(inner),
                   "grain": {"scale_mm": 0.4, "coarse_mm": 1.2, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.45,
                             "pits": 0.12, "pit_depth": 0.4}},
        "powder_colors": [CRUMB, PATTY, CHEESE, LET, TOM, BUN],
        "powder_look": {"sheen": 0.0, "shares": [0.34, 0.2, 0.12, 0.12, 0.1, 0.12], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer",
                       "_about": "the cut lines keep each layer's colour (3 Dec: a single inside colour washes the skin out)"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [CRUMB, LET, CHEESE, BUN], "juice": None, "_about": "bun crumbs and bits of lettuce"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.6})
    tone(r, [0.2, 0.06, 0.04], "warm diner red")
    return r


# ------------------------------------------------------------------ 045 lasagna slice
def lasagna():
    r = base_from("040_dubai_chocolate_v6", 45, "1 Cut vs 10,000 Cuts: Lasagna",
                  "#045 lasagna slice (3 Dec 2026): stripes of pasta, red ragu and white bechamel on the front face; "
                  "a browned, bubbly cheese top; the layers all through.")
    S = [0.084, 0.05, 0.04]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.08,
                   "_about": "a neat lasagna slice: 8.4 x 5 cm, 4 cm tall, softly rounded edges"}
    PASTA, RAGU, BECH, CHEESE = [0.88, 0.68, 0.3], [0.42, 0.05, 0.015], [0.9, 0.84, 0.66], [0.62, 0.27, 0.04]   # preview 2: deeper golden cheese
    bands = []
    z = 0.0
    for i in range(3):
        bands += [(round(z + 0.003, 4), PASTA, 0.5, "pasta sheet"), (round(z + 0.0085, 4), RAGU, 0.55, "ragu"),
                  (round(z + 0.0112, 4), BECH, 0.45, "bechamel")]
        z += 0.0112
    bands.append((None, CHEESE, 0.4, "browned cheese"))
    spots = []
    rng = random.Random(45)
    for _ in range(16):
        x, y = rng.uniform(-0.036, 0.036), rng.uniform(-0.02, 0.02)
        h = rng.uniform(0.0035, 0.006)
        spots.append({"at": [round(x, 4), round(y, 4), S[2]], "half": [h, h * rng.uniform(0.7, 1.0), 0.003],
                      "color": [0.26, 0.08, 0.02], "soft": 0.6, "wobble": 0.25, "roughness": 0.5, "_name": "browned bubble"})
    for _ in range(9):   # preview 2 (4 Dec): red ragu peeking through the cheese, the signature from outside
        x, y = rng.uniform(-0.034, 0.034), rng.uniform(-0.019, 0.019)
        h = rng.uniform(0.003, 0.0055)
        spots.append({"at": [round(x, 4), round(y, 4), S[2]], "half": [h * 1.4, h, 0.003],
                      "color": RAGU, "soft": 0.5, "wobble": 0.35, "roughness": 0.35, "_name": "ragu peeking through"})
    r["material"] = {
        "_about": "lasagna: pasta, ragu and bechamel stripes; golden cheese top with browned bubbles",
        "outer": {"color": CHEESE, "roughness": 0.4, "coat": 0.2, "coat_roughness": 0.3, "specular": 0.45,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.6, "coarse_mm": 3.0, "color_var": 0.06, "coarse_var": 0.1, "bump": 0.3,
                            "pits": 0.08, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 5.0, "amount": 0.2, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": PASTA}], "roughness": 0.6, "z_bands": zband_list(bands),
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.35,
                             "pits": 0.06, "pit_depth": 0.35}},
        "powder_colors": [PASTA, RAGU, BECH, CHEESE],
        "powder_look": {"sheen": 0.0, "shares": [0.3, 0.32, 0.24, 0.14], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer",
                       "_about": "the cut lines keep each layer's colour (3 Dec: a single inside colour washes the skin out)"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [RAGU, PASTA, CHEESE], "juice": None, "_about": "small bits of ragu and pasta"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 2.0, "elevation_deg": 40})   # preview 2: more of the layered front
    tone(r, [0.1, 0.12, 0.05], "olive green")
    return r


# ------------------------------------------------------------------ 047 strawberry cheesecake slice
def cheesecake():
    r = base_from("041_pizza_slice_v6", 47, "1 Cut vs 10,000 Cuts: Strawberry Cheesecake",
                  "#047 strawberry cheesecake slice (3 Dec 2026): a wedge with a glossy red strawberry top and "
                  "strawberry halves, a cream body and a biscuit base; the three layers in every cut.")
    H = 0.026
    r["object"] = {"shape": "pizza_slice", "size": [0.0664, 0.0898, H], "roundness": 0.2,
                   "_about": "the pizza slice's circle-sector outline (silhouette.py PIZZA_SLICE), 2.6 cm tall"}
    BASE, CREAM, RED, BERRY = [0.5, 0.26, 0.08], [0.93, 0.85, 0.66], [0.55, 0.012, 0.03], [0.75, 0.03, 0.05]
    bands = [(0.006, BASE, 0.8, "biscuit base"), (0.0225, CREAM, 0.45, "cream cheese"), (None, RED, 0.15, "strawberry glaze")]
    spots = []
    for x, y in ((0.0, -0.018), (-0.011, 0.002), (0.011, 0.004), (0.0, 0.022), (-0.017, 0.026), (0.018, 0.027)):
        spots.append({"at": [x, y, H], "half": [0.0062, 0.0054, 0.0018], "color": BERRY, "soft": 0.2, "wobble": 0.1,
                      "roughness": 0.2, "_name": "strawberry half"})
        spots.append({"at": [x, y - 0.0008, H], "half": [0.0026, 0.0022, 0.0018], "color": [0.95, 0.55, 0.55], "soft": 0.5,
                      "roughness": 0.3, "_name": "strawberry's pale centre"})
    r["material"] = {
        "_about": "strawberry cheesecake: biscuit base, cream cheese body, glossy red glaze with strawberry halves",
        "outer": {"color": CREAM, "roughness": 0.45, "coat": 0.3, "coat_roughness": 0.15, "specular": 0.45,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.5, "coarse_mm": 3.0, "color_var": 0.03, "coarse_var": 0.05, "bump": 0.1,
                            "pits": 0.02, "pit_depth": 0.2, "sparkle": 0.0},
                  "mottle": {"scale_mm": 6.0, "amount": 0.08, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": CREAM}], "roughness": 0.55, "z_bands": zband_list(bands),
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.0, "color_var": 0.05, "coarse_var": 0.05, "bump": 0.3,
                             "pits": 0.05, "pit_depth": 0.3}},
        "powder_colors": [CREAM, BASE, RED, BERRY],
        "powder_look": {"sheen": 0.0, "shares": [0.5, 0.2, 0.2, 0.1], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep each layer's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [BASE, CREAM, RED], "juice": None, "_about": "biscuit crumbs"}
    r["sound_profile"] = "soft"
    tone(r, [0.16, 0.06, 0.1], "raspberry")
    return r


# ------------------------------------------------------------------ 048 present cake
def present():
    r = base_from("031_rainbow_cake_v6", 48, "1 Cut vs 10,000 Cuts: Present Cake",
                  "#048 present cake (3 Dec 2026): a red box with a gold ribbon cross over the top and down every side, "
                  "and a gold bow; rainbow sponge layers inside.")
    S = [0.066, 0.066, 0.05]
    r["object"] = {"shape": "rounded_box", "size": S, "roundness": 0.1,
                   "_about": "a square gift-box cake, 6.6 cm a side and 5 cm tall, softly rounded edges"}
    RED, GOLD = [0.58, 0.012, 0.02], [0.85, 0.55, 0.12]
    rib = 0.0055
    spots = [{"kind": "box", "at": [0.0, 0.0, S[2] / 2], "half": [0.05, rib, 0.05], "color": GOLD, "soft": 0.04,
              "roughness": 0.25, "metallic": 0.6, "_name": "ribbon along x (top and both ends)"},
             {"kind": "box", "at": [0.0, 0.0, S[2] / 2], "half": [rib, 0.05, 0.05], "color": GOLD, "soft": 0.04,
              "roughness": 0.25, "metallic": 0.6, "_name": "ribbon along y (top, front and back)"}]
    for sx in (-1, 1):
        spots.append({"kind": "ellipsoid", "at": [sx * 0.009, 0.0, S[2]], "half": [0.009, 0.0062, 0.004], "color": GOLD,
                      "soft": 0.15, "roughness": 0.25, "metallic": 0.6, "_name": "bow loop"})
    spots.append({"kind": "ellipsoid", "at": [0.0, 0.0, S[2]], "half": [0.0042, 0.0042, 0.004], "color": [0.7, 0.4, 0.06],
                  "soft": 0.2, "roughness": 0.3, "metallic": 0.6, "_name": "bow knot"})
    cake = load("031_rainbow_cake_v6")["material"]["inside"]
    zb = []
    for b in cake["z_bands"]:
        b = dict(b)
        if "until_z" in b:
            b["until_z"] = round(b["until_z"] * S[2] / 0.048, 4)
        zb.append(b)
    zb[0]["color"] = zb[-1]["color"] = RED
    r["material"] = {
        "_about": "present cake: glossy red fondant, gold ribbon and bow; rainbow sponge inside, red fondant on the top and bottom",
        "outer": {"color": RED, "roughness": 0.3, "coat": 0.3, "coat_roughness": 0.2, "specular": 0.5,
                  "grain": {"scale_mm": 0.8, "coarse_mm": 3.0, "color_var": 0.02, "coarse_var": 0.03, "bump": 0.06,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0},
                  "spot": spots},
        "inside": {"layers": [{"color": [0.92, 0.9, 0.88]}],   # preview 2 (4 Dec): one layer, or the rainbow z_bands are skipped (materials.py)
                   "roughness": 0.7, "ring_power": 6, "z_bands": zb, "grain": cake["grain"]},
        "powder_colors": [[0.8, 0.02, 0.02], [0.95, 0.25, 0.0], [0.95, 0.72, 0.02], [0.06, 0.55, 0.08],
                          [0.02, 0.2, 0.85], [0.32, 0.04, 0.62], RED],
        "powder_look": {"sheen": 0.0, "shares": [0.16, 0.15, 0.15, 0.15, 0.15, 0.14, 0.1], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the red and gold"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [RED, [0.95, 0.72, 0.02], [0.02, 0.2, 0.85]], "juice": None, "_about": "fondant and sponge crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 11.5, "aim_z_cm": 2.5})
    tone(r, [0.04, 0.12, 0.07], "Christmas-tree green")
    return r


# ------------------------------------------------------------------ 054 Christmas pudding
def pudding():
    r = base_from("031_rainbow_cake_v6", 54, "1 Cut vs 10,000 Cuts: Christmas Pudding",
                  "#054 Christmas pudding (3 Dec 2026): a dark fruit dome with white icing poured over the top in drips, "
                  "and a holly sprig (green leaves, red berries); dark fruit pudding with fruit flecks inside.")
    S = [0.072, 0.072, 0.056]
    rz = 0.9
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": rz,
                   "_about": "a round pudding dome (the cake shape with a round top), 7.2 cm across, 5.6 cm tall"}
    BODY, ICE, LEAF, BERRY = [0.07, 0.025, 0.012], [0.92, 0.9, 0.86], [0.03, 0.3, 0.06], [0.75, 0.02, 0.02]
    FRUIT = [[0.35, 0.12, 0.03], [0.02, 0.008, 0.005], [0.6, 0.3, 0.05], [0.45, 0.03, 0.03]]
    spots = []
    rng = random.Random(54)
    for i in range(14):                                     # drips of icing hanging below its edge
        a = 2 * math.pi * i / 14 + rng.uniform(-0.12, 0.12)
        rr = 0.026   # preview 2: drips hang from the smaller cap edge (z 0.047 at r 0.027)
        z = dome_z(rr * math.cos(a), rr * math.sin(a), S, rz)
        spots.append({"kind": "ellipsoid", "at": [round(rr * math.cos(a), 5), round(rr * math.sin(a), 5), round(z - 0.004, 5)],
                      "half": [0.0042, 0.0042, rng.uniform(0.006, 0.0095)], "color": ICE, "soft": 0.15,
                      "roughness": 0.25, "_name": "icing drip"})
    for _ in range(40):                                     # fruit in the pudding's surface
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0.02, 0.036)
        x, y = rr * math.cos(a), rr * math.sin(a)
        zt = dome_z(x, y, S, rz)
        z = rng.uniform(0.006, max(0.007, zt - 0.012))
        spots.append({"kind": "ellipsoid", "at": [round(x, 5), round(y, 5), round(z, 5)], "half": [0.0016, 0.0016, 0.0016],
                      "color": rng.choice(FRUIT), "soft": 0.3, "roughness": 0.5, "_name": "raisin / peel"})
    for k, (x, y) in enumerate(((-0.0095, 0.0), (0.0095, 0.0022))):   # preview 2: holly about 1.6x bigger
        spots.append({"kind": "ellipsoid", "at": [x, y, S[2]], "half": [0.0135, 0.006, 0.004], "color": LEAF, "soft": 0.1,
                      "roughness": 0.25, "_name": "holly leaf"})
    for x, y in ((0.0, -0.0055), (-0.005, -0.0088), (0.0054, -0.0092)):
        spots.append({"kind": "ellipsoid", "at": [x, y, S[2]], "half": [0.0036, 0.0036, 0.004], "color": BERRY, "soft": 0.1,
                      "roughness": 0.15, "_name": "holly berry"})
    bands = [(round(S[2] - 0.009, 4), BODY, 0.6, "pudding"), (None, ICE, 0.3, "icing")]   # preview 2: a smaller icing cap, more dark pudding showing
    r["material"] = {
        "_about": "Christmas pudding: dark fruity dome, white icing poured over the top with drips, holly on top",
        "outer": {"color": BODY, "roughness": 0.55, "coat": 0.15, "coat_roughness": 0.3, "specular": 0.4,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.8, "coarse_mm": 3.0, "color_var": 0.08, "coarse_var": 0.1, "bump": 0.3,
                            "pits": 0.08, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 4.0, "amount": 0.25, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": BODY}], "roughness": 0.65,
                   "z_bands": zband_list([(round(S[2] - 0.009, 4), [0.11, 0.04, 0.018], 0.65, "pudding"), (None, ICE, 0.35, "icing")]),
                   "strands": {"color": [0.6, 0.3, 0.05], "core_half": [0.034, 0.034, 0.02], "core_centre": [0, 0, 0.02],
                               "len_mm": 2.6, "w_mm": 1.8, "share": 0.3, "roughness": 0.4},   # preview 2: fruit pieces you can see
                   "grain": {"scale_mm": 0.4, "coarse_mm": 1.5, "color_var": 0.18, "coarse_var": 0.12, "bump": 0.4,
                             "pits": 0.1, "pit_depth": 0.4}},
        "powder_colors": [[0.11, 0.04, 0.018], ICE, [0.6, 0.3, 0.05], LEAF, BERRY],
        "powder_look": {"sheen": 0.0, "shares": [0.55, 0.22, 0.1, 0.07, 0.06], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the icing white and the pudding dark"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [[0.11, 0.04, 0.018], ICE, [0.6, 0.3, 0.05]], "juice": None, "_about": "pudding crumbs and fruit"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.0, "aim_z_cm": 2.7})
    tone(r, [0.16, 0.08, 0.03], "candle-lit amber")
    return r


BUILD = {"044": ("044_cheeseburger", burger), "045": ("045_lasagna_slice", lasagna),
         "047": ("047_strawberry_cheesecake", cheesecake), "048": ("048_present_cake", present),
         "054": ("054_christmas_pudding", pudding)}


def bright(r, stem):
    b = copy.deepcopy(r)
    gone = [k for k in ("lighting", "board") if b.pop(k, None) is not None]
    b["overlay_light_bg"] = True
    b["_about_bright"] = (f"TikTok bright version: made from {stem}_v6.json by scripts/new_batch.py, removed: "
                          + ", ".join(gone) + ". Same animation, timing and audio.")
    return b


if __name__ == "__main__":
    for num in sys.argv[1:]:
        stem, fn = BUILD[num]
        r = fn()
        json.dump(r, open(os.path.join(Q, stem + "_v6.json"), "w"), indent=4, ensure_ascii=False)
        json.dump(bright(r, stem), open(os.path.join(Q, stem + "_v6_bright.json"), "w"), indent=4, ensure_ascii=False)
        print("wrote", stem + "_v6.json", "and", stem + "_v6_bright.json")
