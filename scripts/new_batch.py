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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
    # 12 Dec 2026 (chat Claude 16:55, breakout rules): a bigger white brandy-butter cap with long drips down
    # the sides, holly with red berries; the cut a dark glossy cake studded with red glace cherries and green
    # and orange peel
    BODY, ICE, LEAF, BERRY = [0.07, 0.025, 0.012], [0.96, 0.93, 0.84], [0.03, 0.3, 0.06], [0.8, 0.02, 0.02]
    FRUIT = [[0.35, 0.12, 0.03], [0.02, 0.008, 0.005], [0.6, 0.3, 0.05], [0.45, 0.03, 0.03]]
    CHERRY, GPEEL, OPEEL = [0.85, 0.02, 0.05], [0.2, 0.6, 0.06], [0.98, 0.5, 0.03]
    CAP = 0.014                                             # the cap reaches this far down from the top
    spots = []
    rng = random.Random(54)
    rr = next(q / 1000 for q in range(36, 0, -1) if dome_z(q / 1000, 0, S, rz) >= S[2] - CAP)   # the cap's edge radius
    for i in range(16):                                     # drips of brandy butter hanging below its edge
        a = 2 * math.pi * i / 16 + rng.uniform(-0.12, 0.12)
        z = dome_z(rr * math.cos(a), rr * math.sin(a), S, rz)
        spots.append({"kind": "ellipsoid", "at": [round(rr * math.cos(a), 5), round(rr * math.sin(a), 5), round(z - 0.005, 5)],
                      "half": [0.0045, 0.0045, rng.uniform(0.008, 0.0135)], "color": ICE, "soft": 0.12,
                      "roughness": 0.2, "_name": "brandy butter drip"})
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
    bands = [(round(S[2] - CAP, 4), BODY, 0.3, "glossy pudding"), (None, ICE, 0.2, "brandy butter cap")]   # preview 2: a smaller icing cap, more dark pudding showing
    r["material"] = {
        "_about": "Christmas pudding: dark fruity dome, white icing poured over the top with drips, holly on top",
        "outer": {"color": BODY, "roughness": 0.3, "coat": 0.5, "coat_roughness": 0.15, "specular": 0.5,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.8, "coarse_mm": 3.0, "color_var": 0.08, "coarse_var": 0.1, "bump": 0.3,
                            "pits": 0.08, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 4.0, "amount": 0.25, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": BODY}], "roughness": 0.5,
                   "z_bands": zband_list([(round(S[2] - CAP, 4), [0.045, 0.014, 0.006], 0.5, "dark pudding"), (None, ICE, 0.25, "brandy butter")]),
                   "spot": [{"at": [round(0.031 * math.cos(2.4 * k) * ((k % 9 + 1) / 9) ** 0.5, 5),
                             round(0.031 * math.sin(2.4 * k) * ((k % 9 + 1) / 9) ** 0.5, 5), round(0.006 + 0.0034 * (k % 10), 5)],
                             "half": [0.0038, 0.0038, 0.0036] if k % 3 == 0 else [0.0042, 0.0024, 0.0024],
                             "color": (CHERRY, GPEEL, OPEEL)[k % 3], "soft": 0.15, "roughness": 0.15,
                             "_name": ("glace cherry", "green peel", "orange peel")[k % 3]} for k in range(48)],
                   "strands": {"color": [0.16, 0.025, 0.01], "core_half": [0.034, 0.034, 0.02], "core_centre": [0, 0, 0.02],
                               "len_mm": 2.6, "w_mm": 1.8, "share": 0.2, "roughness": 0.4},   # 12 Dec try 3: dark raisins (tan strands made the cut read tan)
                   "grain": {"scale_mm": 0.4, "coarse_mm": 1.5, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.4,
                             "pits": 0.1, "pit_depth": 0.4}},
        "powder_colors": [[0.11, 0.04, 0.018], ICE, CHERRY, GPEEL, OPEEL],
        "powder_look": {"sheen": 0.15, "shares": [0.5, 0.24, 0.1, 0.08, 0.08], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the icing white and the pudding dark"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [[0.11, 0.04, 0.018], ICE, [0.6, 0.3, 0.05]], "juice": None, "_about": "pudding crumbs and fruit"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.0, "aim_z_cm": 2.7})
    tone(r, [0.16, 0.08, 0.03], "candle-lit amber")
    return r


# ------------------------------------------------------------------ 046 / 053 iced cookies (4 Dec 2026)
COOKIE, COOKIE_IN = [0.42, 0.2, 0.06], [0.62, 0.36, 0.13]
ICE_W = [0.95, 0.94, 0.9]


def _cookie_material(top, spots, powder, shares, about):
    """An iced cookie: baked biscuit sides, a 2.2 mm flood of coloured icing on top, piped details."""
    H = 0.012
    bands = [(round(H - 0.0022, 4), COOKIE, 0.72, "baked cookie"), (None, top, 0.3, "icing flood")]
    return {
        "_about": about,
        "outer": {"color": COOKIE, "roughness": 0.6, "coat": 0.15, "coat_roughness": 0.3, "specular": 0.4,
                  "z_bands": zband_list(bands),
                  "grain": {"scale_mm": 0.8, "coarse_mm": 5.0, "color_var": 0.06, "coarse_var": 0.1, "bump": 0.3,
                            "pits": 0.12, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 5.0, "amount": 0.12, "detail": 3},
                  "spot": spots},
        "inside": {"layers": [{"color": COOKIE_IN}], "roughness": 0.75,
                   "z_bands": zband_list([(round(H - 0.0022, 4), COOKIE_IN, 0.75, "ginger crumb"), (None, top, 0.35, "icing")]),
                   "grain": {"scale_mm": 0.35, "coarse_mm": 1.2, "color_var": 0.1, "coarse_var": 0.08, "bump": 0.4,
                             "pits": 0.12, "pit_depth": 0.4}},
        "powder_colors": powder,
        "powder_look": {"sheen": 0.0, "shares": shares, "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}


def _dot(x, y, r, col, rough=0.3, name="piped dot", metallic=None):
    d = {"at": [round(x, 5), round(y, 5), 0.012], "half": [r, r, 0.0025], "color": col, "soft": 0.05,
         "roughness": rough, "_name": name}
    if metallic:
        d["metallic"] = metallic
    return d


def _cookie_recipe(num, title, about, shape, size, tone_rgb, tone_name):
    r = base_from("041_pizza_slice_v6", num, title, about)
    r["object"] = {"shape": shape, "size": size, "roundness": 0.2,
                   "_about": f"a 1.2 cm iced cookie lying flat, the {shape} outline in silhouette.py (4 Dec 2026)"}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the icing's colour"}
    r["particles"] = "crumbs"
    r["sound_profile"] = "soft"
    tone(r, tone_rgb, tone_name)
    return r


def tree_cookie():
    r = _cookie_recipe(46, "1 Cut vs 10,000 Cuts: Christmas Tree Cookie",
                       "#046 Christmas tree cookie (4 Dec 2026): a three-tier tree cut-out flooded with green icing, "
                       "white piped garlands, red, gold and blue bauble dots, a gold star on top and a bare cookie trunk; "
                       "ginger crumb inside under a green icing layer.",
                       "tree_cookie", [0.0796, 0.0874, 0.012], [0.16, 0.05, 0.05], "deep cranberry")
    import silhouette
    tip_y = max(p[1] for p in silhouette.TREE["pts"])
    trunk_y = min(p[1] for p in silhouette.TREE["pts"])
    GREEN, RED, GOLD, BLUE = [0.04, 0.36, 0.1], [0.8, 0.03, 0.03], [0.9, 0.6, 0.12], [0.05, 0.25, 0.85]
    sp = [{"kind": "box", "at": [0.0, round(trunk_y + 0.0075, 5), 0.006], "half": [0.0085, 0.0082, 0.01],
           "color": COOKIE, "soft": 0.02, "roughness": 0.72, "_name": "bare cookie trunk (no icing)"}]
    # white garlands: rows of small piped dots sagging across each tier
    for y0, half_w in ((tip_y - 0.016, 0.011), (tip_y - 0.035, 0.019), (tip_y - 0.057, 0.027)):
        for k in range(11):
            t = -1 + 2 * k / 10
            sp.append(_dot(t * half_w, y0 - 0.0035 * (1 - t * t) + 0.002 * t, 0.0011, ICE_W, 0.4, "garland dot"))
    rng = random.Random(46)
    for (x, y), col in zip(((-0.006, tip_y - 0.022), (0.008, tip_y - 0.027), (-0.014, tip_y - 0.043),
                            (0.0, tip_y - 0.046), (0.015, tip_y - 0.041), (-0.022, tip_y - 0.065),
                            (-0.007, tip_y - 0.068), (0.009, tip_y - 0.066), (0.024, tip_y - 0.063)),
                           (RED, BLUE, GOLD, RED, BLUE, RED, GOLD, BLUE, RED)):
        sp.append(_dot(x + rng.uniform(-0.001, 0.001), y, 0.0026, col, 0.15, "bauble", 0.3 if col == GOLD else None))
    sp.append({"at": [0.0, round(tip_y - 0.0045, 5), 0.012], "half": [0.0055, 0.0055, 0.003], "color": GOLD,
               "soft": 0.03, "roughness": 0.2, "metallic": 0.6, "_name": "gold star on the tip"})
    r["material"] = _cookie_material(GREEN, sp, [GREEN, COOKIE_IN, ICE_W, RED, GOLD],
                                     [0.42, 0.34, 0.1, 0.08, 0.06],
                                     "Christmas tree cookie: green icing flood, white garlands, bauble dots, a gold star")
    r["flecks"] = {"colors": [GREEN, COOKIE_IN, RED], "juice": None, "_about": "cookie crumbs and icing bits"}
    return r


def stocking_cookie():
    r = _cookie_recipe(53, "1 Cut vs 10,000 Cuts: Stocking Cookie",
                       "#053 Christmas stocking cookie (4 Dec 2026): a stocking cut-out flooded with red icing, a fluffy "
                       "white cuff, white heel and toe, a green holly sprig; ginger crumb inside under a red icing layer.",
                       "stocking_cookie", [0.0648, 0.0928, 0.012], [0.04, 0.12, 0.07], "Christmas-tree green")
    import silhouette
    P = silhouette.STOCKING["pts"]
    top_y = max(p[1] for p in P)
    RED, GREEN, BERRY = [0.62, 0.02, 0.03], [0.04, 0.36, 0.1], [0.85, 0.03, 0.03]
    xs = [p[0] for p in P]
    cuff_cx = (P[0][0] + P[1][0]) / 2
    sp = [{"kind": "box", "at": [round(cuff_cx, 5), round(top_y - 0.0068, 5), 0.0121], "half": [0.03, 0.0066, 0.0022],
           "color": ICE_W, "soft": 0.03, "roughness": 0.7, "_name": "fluffy white cuff"},
          {"at": [round(min(xs) + 0.007, 5), round(min(p[1] for p in P) + 0.009, 5), 0.012], "half": [0.0075, 0.0075, 0.0025],
           "color": ICE_W, "soft": 0.05, "roughness": 0.6, "_name": "white heel"},
          {"at": [round(max(xs) - 0.0065, 5), round(P[6][1], 5), 0.012], "half": [0.0072, 0.0095, 0.0025],
           "color": ICE_W, "soft": 0.05, "roughness": 0.6, "_name": "white toe"}]
    cy = top_y - 0.0068
    for dx in (-0.0035, 0.0035):
        sp.append({"at": [round(cuff_cx + dx * 1.6, 5), round(cy - 0.0005, 5), 0.0122], "half": [0.004, 0.0022, 0.0026],
                   "color": GREEN, "soft": 0.05, "roughness": 0.25, "_name": "holly leaf"})
    for dx, dy in ((0.0, -0.0022), (-0.0024, -0.0006), (0.0024, -0.0006)):
        sp.append({"at": [round(cuff_cx + dx, 5), round(cy + dy, 5), 0.0123], "half": [0.0016, 0.0016, 0.0027],
                   "color": BERRY, "soft": 0.05, "roughness": 0.15, "_name": "holly berry"})
    rng = random.Random(53)
    for _ in range(10):      # little white snowflake dots on the red leg
        sp.append(_dot(rng.uniform(-0.014, 0.008), rng.uniform(-0.02, 0.022), 0.0009, ICE_W, 0.4, "snow dot"))
    r["material"] = _cookie_material(RED, sp, [RED, COOKIE_IN, ICE_W, GREEN],
                                     [0.42, 0.34, 0.18, 0.06],
                                     "stocking cookie: red icing flood, white cuff, heel and toe, a holly sprig")
    r["flecks"] = {"colors": [RED, COOKIE_IN, ICE_W], "juice": None, "_about": "cookie crumbs and icing bits"}
    return r


# ------------------------------------------------------------------ 049 peppermint swirl (4 Dec 2026)
def peppermint():
    r = base_from("031_rainbow_cake_v6", 49, "1 Cut vs 10,000 Cuts: Peppermint Swirl",
                  "#049 giant peppermint swirl (4 Dec 2026): a round, pillowy hard sweet with glossy red and white "
                  "pinwheel arms; the swirl runs all the way through, so every cut shows it.")
    S = [0.07, 0.07, 0.02]
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.75,
                   "_about": "a round sweet 7 cm across and 2 cm thick, softly domed top and bottom edges"}
    RED, WHITE = [0.68, 0.006, 0.015], [0.9, 0.88, 0.85]
    sw = {"arms": 8, "twist": 55.0, "share": 0.5, "red": RED, "white": WHITE, "centre": [0.0, 0.0], "core_mm": 2.5}
    r["material"] = {
        "_about": "peppermint swirl: glossy hard candy, red and white pinwheel arms all through",
        "outer": {"color": WHITE, "roughness": 0.14, "metallic": 0.0, "coat": 0.55, "coat_roughness": 0.1,
                  "specular": 0.5, "swirl": sw,
                  "grain": {"scale_mm": 1.5, "coarse_mm": 8.0, "color_var": 0.02, "coarse_var": 0.02, "bump": 0.04,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0}},
        "inside": {"layers": [{"color": WHITE}], "roughness": 0.3, "swirl": sw},
        "powder_colors": [WHITE, RED, [0.75, 0.03, 0.05]],
        "powder_look": {"sheen": 0.0, "shares": [0.5, 0.42, 0.08], "glint_rough": 0.4,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the red and white arms"}
    r["particles"] = "none"
    r["flecks"] = {"colors": [WHITE, RED], "juice": None, "_about": "candy chips"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 11.5, "aim_z_cm": 1.0, "elevation_deg": 55})
    tone(r, [0.04, 0.12, 0.07], "Christmas-tree green")
    return r


# ------------------------------------------------------------------ 050 Swiss roll (4 Dec 2026)
def swiss_roll():
    r = base_from("031_rainbow_cake_v6", 50, "1 Cut vs 10,000 Cuts: Swiss Roll",
                  "#050 Swiss roll (4 Dec 2026): a golden sponge log dusted with sugar, the cream and raspberry jam "
                  "spiral showing on its end; the spiral in every cut.")
    X, D = 0.086, 0.046
    r["object"] = {"shape": "cake", "size": [X, D, D], "roundness": 1.0, "roundness_x": 0.12, "roundness_z": 1.0,
                   "_about": "a log lying along x: round cross-section 4.6 cm, 8.6 cm long, flat ends with soft edges"}
    SPONGE, SKIN, CREAM, JAM = [0.85, 0.56, 0.24], [0.55, 0.26, 0.07], [0.95, 0.92, 0.84], [0.62, 0.03, 0.06]
    spiral = {"pitch_mm": 7.5, "share": 0.34, "cream": CREAM, "sponge": SPONGE, "centre": [0.0, D / 2]}
    rng = random.Random(50)
    sugar = []
    for _ in range(70):      # icing-sugar dusting on the top of the log
        x, a = rng.uniform(-X / 2 + 0.004, X / 2 - 0.004), rng.uniform(-1.0, 1.0)
        sugar.append({"at": [round(x, 5), round(D / 2 * math.sin(a), 5), round(D / 2 + D / 2 * math.cos(a), 5)],
                      "half": [0.0011, 0.0011, 0.0011], "color": [0.95, 0.94, 0.92], "soft": 0.5, "roughness": 0.8,
                      "_name": "icing sugar"})
    r["material"] = {
        "_about": "Swiss roll: baked golden skin, sponge and cream spiral (jam on the cream's edge), sugar dusting",
        "outer": {"color": SKIN, "roughness": 0.7, "coat": 0.05, "specular": 0.35,
                  "spiral": dict(spiral, ends_mm=2.5, half_x=X / 2),
                  "grain": {"scale_mm": 0.6, "coarse_mm": 4.0, "color_var": 0.06, "coarse_var": 0.1, "bump": 0.3,
                            "pits": 0.15, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 5.0, "amount": 0.2, "detail": 3},
                  "spot": sugar},
        "inside": {"layers": [{"color": SPONGE}], "roughness": 0.75, "spiral": spiral,
                   "grain": {"scale_mm": 0.35, "coarse_mm": 1.2, "color_var": 0.08, "coarse_var": 0.06, "bump": 0.4,
                             "pits": 0.15, "pit_depth": 0.4}},
        "powder_colors": [SPONGE, CREAM, SKIN, JAM],
        "powder_look": {"sheen": 0.0, "shares": [0.52, 0.3, 0.12, 0.06], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the baked skin's colour"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [SPONGE, CREAM, SKIN], "juice": None, "_about": "sponge crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"yaw_deg": 18, "width_cm": 13.5, "aim_z_cm": 2.2, "elevation_deg": 40,
                        "pull_back": {"to_width_cm": 20.0, "frames": [28, 100], "to_aim_x_cm": 0.3}})   # 30 put the blade out of frame on cross cuts (preview 1)
    tone(r, [0.12, 0.05, 0.1], "plum")
    return r


# ------------------------------------------------------------------ 051 chocolate bauble (4 Dec 2026)
def bauble():
    r = base_from("054_christmas_pudding_v6", 51, "1 Cut vs 10,000 Cuts: Chocolate Bauble",
                  "#051 chocolate bauble (12 Dec 2026 upgrade): a glossy red foil-wrapped chocolate bauble standing "
                  "up, a gold cap and hanger knob on top and a gold band; the cut shows a thin chocolate shell round "
                  "a bright golden salted caramel filling.")
    # 12 Dec 2026 (chat Claude 16:55, breakout rules): frame 0 a glossy red foil bauble with its hanger on top
    # (the lathe mesh can't make a real loop, a ring with a hole, so a gold cap and a round hanger knob); the
    # cut a thin dark chocolate shell round glossy golden caramel. The cake shape with the cone family's
    # "profile": a ball resting on a small flat, the cap, a short neck and the knob.
    import math
    D, X = 0.07, 0.07
    H = D + 0.0125
    pts = []
    for k in range(34):                                    # the ball, from its small resting flat to the cap
        z = (D - 0.005) * (1 - math.cos(math.pi * k / 33)) / 2
        w = math.sqrt(max(0.0, 1 - ((z - D / 2) / (D / 2)) ** 2))
        pts.append([z, max(w, 0.18)])
    for z, w in ((D - 0.005, 0.24), (D + 0.005, 0.24), (D + 0.0052, 0.06), (D + 0.0078, 0.06),
                 (D + 0.0085, 0.1), (D + 0.0103, 0.12), (D + 0.0118, 0.09), (H, 0.03)):
        pts.append([z, w])
    prof = [[round(z / H, 5), round(w, 4)] for z, w in pts]
    PROF = {"t": 0.0, "profile": prof, "from": -1.0}
    r["object"] = {"shape": "cake", "size": [X, X, H], "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.12,
                   "taper_z": PROF,
                   "_about": "a 7 cm bauble standing up, a 1.7 cm gold cap and a round hanger knob on top, 8.3 cm tall"}
    RED, RED2, GOLD, DARK = [0.62, 0.008, 0.02], [0.4, 0.004, 0.012], [0.95, 0.62, 0.12], [0.08, 0.028, 0.012]
    CARAMEL, CARAMEL2 = [0.62, 0.2, 0.008], [0.85, 0.38, 0.02]   # try 2: deeper amber (try 1 read pale beige)
    bands = zband_list([(round(D / 2 - 0.0022, 4), RED, 0.18, "red foil"), (round(D / 2 + 0.0022, 4), GOLD, 0.15, "gold band"),
                        (round(D - 0.005, 4), RED, 0.18, "red foil"), (None, GOLD, 0.12, "gold cap and hanger")])
    for b in bands:
        b["metallic"] = 1.0 if b["_name"].startswith("gold") else 0.55
    r["material"] = {
        "_about": "chocolate bauble: crinkled glossy red foil, gold band, cap and hanger; inside a thin chocolate shell "
                  "round golden salted caramel",
        "outer": {"color": RED, "roughness": 0.18, "metallic": 0.55, "coat": 0.5, "coat_roughness": 0.08,
                  "specular": 0.6, "z_bands": bands,
                  "grain": {"scale_mm": 0.9, "coarse_mm": 3.5, "color_var": 0.06, "coarse_var": 0.1, "bump": 0.35,
                            "pits": 0.0, "pit_depth": 0.0, "sparkle": 0.0},
                  "mottle": {"scale_mm": 2.5, "amount": 0.2, "detail": 4}},
        "inside": {"layers": [{"color": RED, "until": 0.985, "_name": "foil"}, {"color": DARK, "until": 0.83, "_name": "thin chocolate shell"},
                              {"color": CARAMEL, "until": 0.4, "_name": "salted caramel"}, {"color": CARAMEL2, "_name": "caramel heart"}],
                   "roughness": 0.45, "specular": 0.4, "ring_power": 2, "along_x": 1.0, "taper_z": PROF,
                   "grain": {"scale_mm": 0.4, "coarse_mm": 2.0, "color_var": 0.04, "coarse_var": 0.05, "bump": 0.05,
                             "pits": 0.0, "pit_depth": 0.0}},
        "powder_colors": [CARAMEL, RED, DARK, GOLD],
        "powder_look": {"sheen": 0.25, "shares": [0.4, 0.32, 0.2, 0.08], "glint_rough": 0.3,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the red foil red"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [DARK, RED, CARAMEL], "juice": None, "_about": "chocolate shards and caramel"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 12.5, "aim_z_cm": 4.0})
    r["frame0_rest"] = {"z": 1.08, "_about": "frame 0: the knife's edge just above the hanger, so the cap shows"}
    tone(r, [0.04, 0.12, 0.07], "Christmas-tree green")
    return r


# ------------------------------------------------------------------ 052 mince pie (4 Dec 2026)
def mince_pie():
    r = base_from("031_rainbow_cake_v6", 52, "1 Cut vs 10,000 Cuts: Mince Pie",
                  "#052 mince pie (4 Dec 2026): a golden crimped pastry case, dark fruity mincemeat showing on top "
                  "under a golden pastry star, dusted with icing sugar; pastry base and mincemeat in every cut.")
    S = [0.072, 0.072, 0.03]
    H = S[2]
    r["object"] = {"shape": "cake", "size": S, "roundness": 1.0, "roundness_x": 1.0, "roundness_z": 0.35,
                   "_about": "a round pie 7.2 cm across and 3 cm tall, softly rounded top edge"}
    # 12 Dec 2026 (chat Claude 16:55, breakout rules): a golden crust, a big star lid dusted bright white with
    # icing sugar; the cut shows a glossy deep red and amber fruit filling with raisins and orange peel
    PASTRY, CRIMP, MINCE, STAR, SUGAR = [0.6, 0.29, 0.05], [0.36, 0.14, 0.02], [0.3, 0.015, 0.015], [0.7, 0.36, 0.07], [0.98, 0.98, 0.97]   # try 2: golden, try 1 read beige
    FRUIT, RAISIN = [0.92, 0.45, 0.03], [0.07, 0.01, 0.008]
    sp = [{"at": [0.0, 0.0, H], "half": [0.0265, 0.0265, 0.004], "color": MINCE, "soft": 0.08, "wobble": 0.12,
           "roughness": 0.3, "_name": "mincemeat showing on top"}]
    for k in range(28):     # crimped rim: darker baked ridges all round the top edge
        a = 2 * math.pi * k / 28
        sp.append({"at": [round(0.031 * math.cos(a), 5), round(0.031 * math.sin(a), 5), round(H - 0.001, 5)],
                   "half": [0.0024, 0.0024, 0.004], "color": CRIMP, "soft": 0.5, "roughness": 0.6, "_name": "crimp"})
    for arm in range(5):    # the pastry star: five arms of tapering dots (spots can't rotate)
        a = math.pi / 2 + 2 * math.pi * arm / 5
        for j, (d, rad) in enumerate(((0.0, 0.0095), (0.0085, 0.0074), (0.0148, 0.0056), (0.0198, 0.004), (0.024, 0.0024))):
            sp.append({"at": [round(d * math.cos(a), 5), round(d * math.sin(a) - 0.001, 5), H], "half": [rad, rad, 0.0045],
                       "color": STAR, "soft": 0.1, "roughness": 0.55, "_name": "pastry star"})
    rng = random.Random(52)
    sp.append({"at": [0.0, -0.001, H], "half": [0.006, 0.006, 0.0046], "color": SUGAR, "soft": 0.6, "roughness": 0.85,
               "_name": "icing sugar dusting the star's middle"})
    for _ in range(110):    # icing sugar dusted over the star and the rim
        a, rr = rng.uniform(0, 2 * math.pi), rng.choice([rng.uniform(0.0, 0.02), rng.uniform(0.0, 0.02), rng.uniform(0.028, 0.034)])
        sp.append({"at": [round(rr * math.cos(a), 5), round(rr * math.sin(a), 5), H], "half": [0.0011, 0.0011, 0.005],
                   "color": SUGAR, "soft": 0.5, "roughness": 0.85, "_name": "icing sugar"})
    bands = [(0.005, PASTRY, 0.7, "pastry base"), (None, MINCE, 0.15, "glossy mincemeat")]
    r["material"] = {
        "_about": "mince pie: golden crimped pastry, dark mincemeat top with a pastry star, icing sugar",
        "outer": {"color": PASTRY, "roughness": 0.65, "coat": 0.05, "specular": 0.35,
                  "grain": {"scale_mm": 0.7, "coarse_mm": 4.0, "color_var": 0.07, "coarse_var": 0.12, "bump": 0.35,
                            "pits": 0.15, "pit_depth": 0.3, "sparkle": 0.0},
                  "mottle": {"scale_mm": 4.0, "amount": 0.25, "detail": 3},
                  "spot": sp},
        "inside": {"layers": [{"color": MINCE}], "roughness": 0.45, "z_bands": zband_list(bands),
                   "strands": {"color": FRUIT, "core_half": [0.033, 0.033, 0.011], "core_centre": [0, 0, 0.017],
                               "len_mm": 2.8, "w_mm": 1.5, "share": 0.26, "roughness": 0.45},
                   "spot": [{"at": [round(0.03 * math.cos(2.4 * k) * ((k % 7 + 1) / 7) ** 0.5, 5),
                             round(0.03 * math.sin(2.4 * k) * ((k % 7 + 1) / 7) ** 0.5, 5), round(0.009 + 0.0025 * (k % 6), 5)],
                             "half": [0.0019, 0.0019, 0.0017], "color": RAISIN, "soft": 0.2, "roughness": 0.2,
                             "_name": "raisin"} for k in range(34)],
                   "grain": {"scale_mm": 0.35, "coarse_mm": 1.2, "color_var": 0.14, "coarse_var": 0.1, "bump": 0.4,
                             "pits": 0.08, "pit_depth": 0.4}},
        "powder_colors": [PASTRY, MINCE, FRUIT, SUGAR],
        "powder_look": {"sheen": 0.1, "shares": [0.45, 0.32, 0.15, 0.08], "glint_rough": 0.5,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the pastry golden"}
    r["particles"] = "crumbs"
    r["flecks"] = {"colors": [PASTRY, MINCE, SUGAR], "juice": None, "_about": "pastry crumbs"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 11.5, "aim_z_cm": 1.5, "elevation_deg": 52})
    tone(r, [0.16, 0.05, 0.05], "deep cranberry")
    return r


def star_cookie():
    r = _cookie_recipe(56, "1 Cut vs 10,000 Cuts: Star Cookie",
                       "#056 star cookie (4 Dec 2026, the swap for the Swiss roll, which failed the frame-0 rule twice): a "
                       "plump five-point star flooded with golden-yellow icing, a white piped dotted outline inset from the "
                       "edge, a silver sugar ball in each point; ginger crumb inside under a yellow icing layer.",
                       "star_cookie", [0.0868, 0.0832, 0.012], [0.03, 0.05, 0.16], "midnight blue")
    import silhouette
    P = silhouette.STAR["pts"]
    YELLOW, SILVER = [0.98, 0.5, 0.02], [0.85, 0.85, 0.88]   # preview 2: deeper gold (preview 1 read pale butter)
    sp = []
    # the white piped outline: dots along the star's edges, 0.74 of the way out
    k_in = 0.74
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
        for t in (0.0, 0.25, 0.5, 0.75):
            sp.append(_dot(k_in * (x0 + t * (x1 - x0)), k_in * (y0 + t * (y1 - y0)), 0.0012, ICE_W, 0.4, "piped outline dot"))
    for x, y in P[0::2]:                                     # the five points
        sp.append(_dot(0.5 * x, 0.5 * y, 0.0023, SILVER, 0.15, "silver sugar ball", 0.8))
    sp.append(_dot(0.0, 0.0, 0.0034, ICE_W, 0.35, "white centre dot"))
    r["material"] = _cookie_material(YELLOW, sp, [YELLOW, COOKIE_IN, ICE_W, SILVER],
                                     [0.5, 0.34, 0.11, 0.05],
                                     "star cookie: golden-yellow icing flood, white dotted outline, silver sugar balls")
    r["flecks"] = {"colors": [YELLOW, COOKIE_IN, ICE_W], "juice": None, "_about": "cookie crumbs and icing bits"}
    return r


# ------------------------------------------------------------------ 055 pineapple (4 Dec 2026)
def pineapple():
    r = base_from("035_pomegranate_v6", 55, "1 Cut vs 10,000 Cuts: Pineapple",
                  "#055 pineapple (4 Dec 2026): a golden pineapple lying on its side, a diamond-grid skin with dark "
                  "eyes and a spiky green crown at +X; juicy yellow flesh with a paler core inside.")
    X, D = 0.068, 0.05   # preview 2: shorter body, longer crown tips; with the crown the whole length must stay under about 9.6 cm (the knife handle check)
    r["object"] = {"shape": "pomegranate", "size": [X, D, D], "roundness": 1.0, "v_segments": 192, "facets": 8,
                   "facet_mm": 0.4, "dent_mm": 0.2, "crown_r": 0.42, "crown_mm": 6.0, "crown_tips": 9, "tip_mm": 8.0,
                   "_about": "the pomegranate's body, longer (6.8 x 5 cm, 9.6 cm with the crown), with a wide crown of 9 spiky leaf tips at +X"}
    GOLD, GROOVE, EYE, GREEN = [0.78, 0.4, 0.04], [0.2, 0.08, 0.01], [0.28, 0.13, 0.02], [0.1, 0.45, 0.06]   # preview 2: more golden, brighter crown
    FLESH, CORE, RIND = [0.95, 0.6, 0.03], [0.95, 0.78, 0.3], [0.62, 0.38, 0.05]   # preview 2: deeper yellow (preview 1 read cream)
    sp = [{"kind": "box", "at": [round(X / 2 + 0.004, 5), 0.0, round(D / 2, 5)], "half": [0.0085, 0.05, 0.05],
           "color": GREEN, "soft": 0.03, "roughness": 0.45, "_name": "green crown leaves"},
          {"kind": "box", "at": [round(-X / 2, 5), 0.0, round(D / 2, 5)], "half": [0.003, 0.05, 0.05],
           "color": [0.4, 0.24, 0.06], "soft": 0.2, "roughness": 0.7, "_name": "the cut-off base"}]
    r["material"] = {
        "_about": "pineapple: golden skin with a diamond grid and dark eyes, green crown; yellow flesh, paler core",
        "outer": {"color": GOLD, "roughness": 0.55, "metallic": 0.0, "coat": 0.1, "specular": 0.4,
                  "diamonds": {"pitch_mm": 8.0, "line": 0.12, "eye": 0.24, "groove": GROOVE, "eye_color": EYE,
                               "centre": [0.0, D / 2], "radius": D / 2, "until_x": X / 2 - 0.004},
                  "grain": {"scale_mm": 0.8, "coarse_mm": 4.0, "color_var": 0.08, "coarse_var": 0.12, "bump": 0.4,
                            "pits": 0.12, "pit_depth": 0.35, "sparkle": 0.0},
                  "spot": sp},
        "inside": {"layers": [{"color": RIND, "until": 0.96, "_name": "rind"}, {"color": FLESH, "until": 0.3, "_name": "flesh"},
                              {"color": CORE, "_name": "core"}],
                   "roughness": 0.35, "specular": 0.45, "subsurface": 0.05, "along_x": 1.0, "ring_power": 2,
                   "grain": {"scale_mm": 0.3, "coarse_mm": 1.5, "color_var": 0.06, "coarse_var": 0.05, "bump": 0.3,
                             "pits": 0.05, "pit_depth": 0.3}},
        "powder_colors": [FLESH, CORE, GOLD, GREEN],
        "powder_look": {"sheen": 0.2, "shares": [0.55, 0.2, 0.17, 0.08], "glint_rough": 0.35,
                        "patch_mix": 5.0, "patch_scale": 60.0, "grain_mix": 0.15, "color_cell_mm": 1.0}}
    r["score_open"] = {"width_x": 2.2, "color": "outer", "_about": "the cut lines keep the golden skin"}
    r["particles"] = "juice"
    r["flecks"] = {"colors": [FLESH, CORE], "juice": [0.85, 0.62, 0.08], "_about": "flesh flecks and pale yellow juice"}
    r["sound_profile"] = "soft"
    r["camera"].update({"width_cm": 13.5, "aim_z_cm": 2.2})
    tone(r, [0.04, 0.1, 0.12], "deep teal")
    return r


BUILD = {"044": ("044_cheeseburger", burger), "045": ("045_lasagna_slice", lasagna),
         "047": ("047_strawberry_cheesecake", cheesecake), "048": ("048_present_cake", present),
         "054": ("054_christmas_pudding", pudding),
         "046": ("046_tree_cookie", tree_cookie), "053": ("053_stocking_cookie", stocking_cookie),
         "049": ("049_peppermint_swirl", peppermint), "050": ("050_swiss_roll", swiss_roll),
         "051": ("051_chocolate_bauble", bauble), "052": ("052_mince_pie", mince_pie),
         "055": ("055_pineapple", pineapple), "056": ("056_star_cookie", star_cookie)}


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
