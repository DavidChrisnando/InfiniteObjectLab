"""
v6.2 recipes from v6 ones (6 Dec 2026, chat Claude's note, addenda 1 to 3 and review in CHAT_NOTES.md).

    <Blender python> scripts/make_v62.py 055_pineapple 057_red_velvet_cake ...
    <Blender python> scripts/make_v62.py --share 0.70 064_mango     (a closer camera: the object 70% wide)
    -> recipes/queue/<stem>_v62.json and <stem>_v62_bright.json, from <stem>_v6.json and <stem>_v6_bright.json

What changes (everything else stays v6, the end card is on):
  * rounds 2 to 4 (10, 50, 250 cuts): rows fall behind the knife as it frees them ("release": "rows"),
    the lengthwise and flat passes squeezed into the first second ("lengthwise_s": 1.0)
  * the 10K round: cross strokes only, so dust falls behind the knife from the first stroke
    ("order": "cross_led", "follow"), 2 strokes a frame blurred into a smear ("stroke_frames": 1,
    "smear": 2), 6 s with a 0.7 s hold, a low wide heap of grains in the object's footprint ("heap")
  * round 1: flat objects' halves slide apart flat (rounds.py decides from the object's shape)
  * camera: closer (the object about 58% of the frame width at frame 0, inside the band between the
    CUTS and CUBES text), a gentle pull back for the cube heaps and again during the 10K round
The camera rule is calibrated on the gummy bear (10.8 cm at 58% wide, filling the clear band).
"""
import json
import math
import os
import sys

Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recipes", "queue")

# How much of the frame width the object fills at frame 0 (8 Dec 2026, chat Claude's point 7: a setting, so
# it can go from 58% to 70% if the mango's stayed-to-watch says so; NOT changed yet). Set it here or pass
# --share 0.70 on the command line. Everything below scales from the gummy bear's calibration at 0.58.
SHARE = 0.58
H_FILL0 = 1.336       # frame width / the object's box width across the screen at 58% (gummy: 10.8 cm / 8.08 cm)
V_FILL0 = 1.157       # frame width / the object's estimated height on screen at 58% (keeps it inside the text band)
H_FILL, V_FILL = H_FILL0, V_FILL0


def set_share(share):
    """A bigger share = a closer camera (a narrower frame). 0.70 makes the frame 0.58 / 0.70 = 83% as wide."""
    global SHARE, H_FILL, V_FILL
    SHARE = share
    H_FILL, V_FILL = H_FILL0 * 0.58 / share, V_FILL0 * 0.58 / share
PULL = 1.3            # the cube-round heaps: pull back to this x the frame-0 width (as v6 did, gentler)
HEAP_AIM = 0.8         # cm: the finale camera's aim height (the gummy's, whose heap sat right)
FINALE = 1.57         # the 10K round: pull back to this x (gummy 17 cm), so the heap clears the text


def camera(r):
    X, W, H = r["object"]["size"]
    c = r["camera"]
    y, e = math.radians(c.get("yaw_deg", 12)), math.radians(c.get("elevation_deg", 45))
    across = (X * math.cos(y) + W * math.sin(y)) * 100
    tall = ((W * math.cos(y) + X * math.sin(y)) * math.sin(e) + H * math.cos(e)) * 100
    w = round(max(H_FILL * across, V_FILL * tall), 1)
    return w, across, tall


def convert(r, stem):
    r = json.loads(json.dumps(r))
    w, across, tall = camera(r)
    r["camera"]["width_cm"] = w
    pb = r["camera"].get("pull_back") or {"frames": [28, 100], "to_aim_x_cm": 0.3}
    # 8 Dec 2026: at least 14.0 cm (the gummy's): at 11.6 cm, and by a hair at 13.4 cm, the macaron's knife
    # tip left the frame on far-end cross cuts, which stopped the run before rendering
    pb["to_width_cm"] = max(14.0, round(w * PULL, 1))
    r["camera"]["pull_back"] = pb
    # the 10K heap is low (about 1 cm), so aim the finale camera at heap height: on tall objects (geode,
    # 7 Dec preview) the frame-0 aim at mid-height left the heap low in the frame, over the CUBES counter
    r["finale_camera"] = {"width_cm": round(w * FINALE, 1), "in_s": 3.0,
                          "aim_z_cm": min(r["camera"].get("aim_z_cm", HEAP_AIM), HEAP_AIM),
                          "_about": "v6.2: pull back gently during the 10K round so the heap clears the CUBES counter "
                                    "and the end-card line; the loop takes it back to frame 0's framing"}
    rd = r["rounds"]
    for i in (1, 2, 3):
        for k in ("burst_s", "burst_push", "top_first", "burst_delay"):
            rd[i].pop(k, None)
        rd[i]["release"] = "rows"
        rd[i]["lengthwise_s"] = 1.0
        rd[i]["collapse_s"] = 0.8       # the cubes settle in about half a second (gummy try 2: a 1.5 to 2.4 s still heap)
    # 8 Dec 2026: box and wedge shapes (bars, slices) keep their halves flat on the board (chat Claude's
    # addendum 1); rounds.py's height test alone let the Dubai bar's halves lean 38 degrees on one edge
    # (10 Dec: a recipe that sets "halves_lean_deg" itself, the tiramisu, keeps its lean so the cut faces show)
    if r["object"].get("shape") in ("rounded_box", "pizza_slice", "controller") and "halves_lean_deg" not in rd[0]:   # controller: 8 Dec, its halves stood on edge
        rd[0]["halves_flat"] = True
    rd[1]["seconds"] = 5.5
    rd[3]["seconds"] = 11.0
    rd[4].update({"follow": True, "order": "cross_led", "stroke_frames": 1, "smear": 2, "seconds": 6.0,
                  "hold_s": 0.7, "collapse_s": 0.6, "heap": "footprint"})
    rd[4]["_about"] = ("10K finale (v6.2): cross-led knife smear, dust falls behind the knife from the first stroke "
                       "into a low, wide, grainy heap in the object's footprint; 0.7 s hold; the loop plays the drop backwards")
    r["end_card"] = True
    r["_about_v62"] = (f"v6.2 (6 Dec 2026, chat Claude, CHAT_NOTES.md): made from {stem}_v6 by scripts/make_v62.py. "
                       f"Camera {w} cm wide (object about {SHARE:.0%} of the frame width at frame 0; about {across:.1f} cm across, {tall:.1f} cm tall on screen).")
    if r.get("camera_v62"):
        # a recipe's own framing (12 Dec 2026, the tree: 60% of the frame height at frame 0, then the planned
        # pull back during the halving so the long halves fit)
        cv = r["camera_v62"]
        r["camera"]["width_cm"] = cv.get("width_cm", r["camera"]["width_cm"])
        r["camera"]["pull_back"].update(cv.get("pull_back", {}))
    return r


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--share" in args:
        i = args.index("--share")
        set_share(float(args[i + 1]))
        del args[i:i + 2]
    for stem in args:
        for suf in ("", "_bright"):
            src = os.path.join(Q, f"{stem}_v6{suf}.json")
            out = convert(json.load(open(src)), stem)
            json.dump(out, open(os.path.join(Q, f"{stem}_v62{suf}.json"), "w"), indent=1, ensure_ascii=False)
        print(f"{stem}: camera {out['camera']['width_cm']} cm (was {json.load(open(src))['camera']['width_cm']}), "
              f"finale {out['finale_camera']['width_cm']} cm")
