"""
Profile picture v2 (26 Nov 2026, your brief): the pink cube scientist, cute and cool.
Reuses scripts/branding_mascot.py (shapes, coat, goggles, lights, render settings) in an empty
Blender scene; never opens the video template.

  * chibi: a squishy, soft-bevelled jelly cube (subsurface glow, glossy coat), short stubby arms
    and legs;
  * big glossy eyes with two white highlights each, rosy blush, a tiny happy open smile;
  * lab goggles pushed up on the forehead, a mini lab coat with a mint pocket;
  * a small cleaver held proudly; one top corner sliced clean off, showing a juicy pink
    cross-section, with a few tiny cubes floating beside it;
  * a mint-to-teal gradient background, a soft rim light, two small sparkles, and a thick white
    sticker outline round the character so it pops in dark and light mode;
  * centred, filling about 80% of the circle crop.

Variants: wink, cheer (cleaver up), peek (looking over at the sliced corner), proud (chest out).

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/branding_mascot_v2.py [-- wink cheer]

Writes output/branding/v2/mascot_v2_<variant>.png (1080 x 1080) and
mascot_v2_<variant>_preview110.png (a 110 px circle, as a profile picture shows it).
"""
import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import branding_mascot as BM   # noqa: E402

OUT = os.path.join(BM.PROJECT, "output", "branding", "v2")
SIZE = 1080
PINK = BM.PINK_WARM
JUICE = (1.0, 0.16, 0.36)      # brighter and more saturated than the body (v2.1)
BLUSH = (1.0, 0.58, 0.66)
MINT = (0.10, 0.78, 0.60)
BG_TOP = (0.60, 0.96, 0.84)        # sRGB: bright mint (the counter's label colour) ...
BG_BOTTOM = (0.07, 0.62, 0.60)     # ... to teal

VARIANTS = {
    "wink":  {"eyes": ("open", "closed"), "arm_r": "side",  "arm_l": "wave",  "turn": -24, "lean": 0, "no_cut": True},
    # cheer v2.1 (your pick): no sliced corner (on the round corner it read as a stain at 110 px)
    "cheer": {"eyes": ("open", "open"),   "arm_r": "up",    "arm_l": "up",    "turn": -20, "lean": 0, "mouth": "big",
              "no_cut": True},
    # peek v2.2: a more compact pose (arms in), so the face comes out bigger in the frame
    "peek":  {"eyes": ("look", "look"),   "arm_r": "low",   "arm_l": "hip",   "turn": -26, "lean": 0, "no_cut": True},
    "proud": {"eyes": ("closed", "closed"), "arm_r": "side", "arm_l": "hip",  "turn": -18, "lean": -7, "no_cut": True,
              "bold_eyes": True},
}

CUT_CO = Vector((0.30, -0.30, 0.30))
CUT_NO = Vector((1.0, -1.0, 1.0)).normalized()     # takes the top front right corner off
STEEL_DARK = STEEL_BEVEL = REFLECT = RIM_STEEL = None


def mat(name, color, rough=0.4, sss=0.0, coat=0.0, emit=0.0, metal=0.0):
    m = BM.material(name, color, rough=rough, sss=sss, coat=coat)
    b = m.node_tree.nodes["Principled BSDF"]
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if metal:
        b.inputs["Metallic"].default_value = metal
    return m


def jelly_body():
    """The squishy cube: big soft bevels, a touch squashed, a little wider at the bottom, and one
    top corner sliced off (the cut face filled with the juicy inside). Returns (mesh, uncut mesh)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.3, segments=12, profile=0.5, affect="EDGES")
    for v in bm.verts:
        x, y, z = v.co
        k = 1 + 0.05 * (0.5 - z)                        # a bit wider toward the bottom (it sags)
        v.co = (x * k, y * k, z * 0.93)
    for f in bm.faces:
        f.smooth = True
    uncut = bpy.data.meshes.new("Uncut")
    bm.to_mesh(uncut)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=CUT_CO, plane_no=CUT_NO, clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    filled = bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]
    for f in bm.faces:
        f.material_index = 0
    for f in filled:
        f.material_index = 1
        f.smooth = False
    me = bpy.data.meshes.new("Body")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me, uncut


def tiny_cube(loc, size, rot, body, juice):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=size * 0.18, segments=4, profile=0.5, affect="EDGES")
    for i, f in enumerate(bm.faces):
        f.material_index = 1 if f.normal.dot(Vector((1, -1, 1))) > 0.5 else 0    # one juicy cut face
        f.smooth = True
    me = bpy.data.meshes.new("Tiny")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(body)
    me.materials.append(juice)
    o = BM._link(bpy.data.objects.new("Tiny", me))
    o.location = loc
    o.rotation_euler = rot
    return o


def arc_curve(name, cx, cz, rx, rz, a0, a1, y, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 23)), y,
            cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / 23))) for i in range(24)]
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    cu.materials.append(m)
    return BM._link(bpy.data.objects.new(name, cu))


def front_y(z):
    """Where the jelly body's front surface is at height z (it bulges forward a little toward the
    bottom, see jelly_body), so the face sits on it, not inside it."""
    z0 = z / 0.93
    return -0.5 * (1 + 0.05 * (0.5 - z0))


def face(v, dark, white, blush, tongue):
    objs = []
    ez = 0.03
    for side, x in (("r", -0.175), ("l", 0.175)):        # the character's right is the viewer's left
        kind = v["eyes"][0 if side == "r" else 1]
        if kind == "closed":                           # a happy closed eye: an upside-down U
            bold = v.get("bold_eyes")              # proud v2.2: thicker, bolder curves (read at 110 px)
            objs.append(arc_curve("EyeClosed", x, ez - 0.03, 0.085 if bold else 0.075, 0.075 if bold else 0.065,
                                  15, 165, -0.505, 0.034 if bold else 0.019, dark))
            continue
        e = BM._sphere("Eye", (x, -0.49, ez), 0.1, dark, scale=(0.95, 0.42, 1.2))
        objs.append(e)
        dx, dz = (0.03, 0.03) if kind == "look" else (0.0, 0.0)
        # two white highlights: a big one up and to the left, a small one down and to the right
        objs.append(BM._sphere("Hi1", (x - 0.032 + dx, -0.535, ez + 0.045 + dz), 0.034, white, scale=(1, 0.3, 1)))
        objs.append(BM._sphere("Hi2", (x + 0.035 + dx, -0.532, ez - 0.045 + dz), 0.016, white, scale=(1, 0.3, 1)))
    for x in (-0.3, 0.3):                              # rosy blush
        objs.append(BM._sphere("Blush", (x, front_y(-0.075) + 0.008, -0.075), 0.065, blush, scale=(1.25, 0.25, 0.72)))
    # a tiny happy open smile with a little tongue
    big = v.get("mouth") == "big"
    rx, rz = (0.085, 0.085) if big else (0.06, 0.055)
    pts = [(rx * math.cos(math.radians(a)), -0.1 + rz * math.sin(math.radians(a))) for a in range(180, 361, 10)]
    objs.append(BM._flat_shape("Mouth", pts, 0.008, dark, front_y(-0.1) + 0.002))
    tp = [(rx * 0.55 * math.cos(math.radians(a)), -0.1 - rz * 0.62 + rz * 0.3 * math.sin(math.radians(a)))
          for a in range(0, 361, 15)][:-1]
    objs.append(BM._flat_shape("Tongue", tp, 0.004, tongue, front_y(-0.1) - 0.0075, smooth=True))
    return objs


def goggles_up(rim, glint, strap, src):
    """Lab goggles pushed up onto the forehead, tilted back on the top front edge."""
    objs = []
    z, y = 0.32, -0.47
    for x in (-0.15, 0.10):                 # a touch left, clear of the sliced corner
        bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.022, location=(x, y, z),
                                         rotation=(math.radians(55), 0, 0), major_segments=48, minor_segments=16)
        r = bpy.context.object
        r.data.materials.append(rim)
        bpy.ops.object.shade_smooth()
        objs.append(r)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.01, location=(x, y - 0.004, z),
                                            rotation=(math.radians(55), 0, 0), vertices=40)
        lens = bpy.context.object
        lens.data.materials.append(glint)
        objs.append(lens)
    objs += BM._capsule("Bridge", (-0.07, y, z), (0.02, y, z), 0.016, rim)
    objs.append(BM.band(src, z - 0.03, z + 0.03, 0.012, strap, "Strap",
                        keep=lambda c: not (c.y < -0.3 and abs(c.x) < 0.22)))
    return objs


def cleaver(silver, handle, glow, hole, rivet, hand, tilt=20.0):
    """A classic meat cleaver (v2.2, the same on every pose): a wide rectangular blade in bright
    polished silver, a small round hole near its top back corner, a dark handle with two rivets
    below the blade, and a thin bright edge line along the bottom (cutting) edge.
    Drawn in the blade's own frame (u along the blade, from the handle out; w across it, the
    cutting edge at w < 0), then stood up in the hand, leaning outward by tilt degrees, so the
    edge faces away from the body."""
    x0, z0, y = hand[0], hand[2], hand[1] - 0.10
    th = math.radians(90 - tilt)                      # the blade points up, leaning out
    cu, su = math.cos(th), math.sin(th)

    def P(pts):
        return [(x0 + u * cu + w * su, z0 + u * su - w * cu) for u, w in pts]
    rect = lambda u0, u1, w0, w1: [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
    objs = []
    # handle: from below the hand up to the blade (held in the middle), rounded ends
    hp = [(-0.12, -0.03), (0.07, -0.03), (0.08, -0.02), (0.08, 0.02), (0.07, 0.03), (-0.12, 0.03), (-0.135, 0.015), (-0.135, -0.015)]
    h = BM._flat_shape("CleaverHandle", P(hp), 0.05, handle, y + 0.035)
    bv = h.modifiers.new("soft", "BEVEL")
    bv.width, bv.segments = 0.012, 4
    objs.append(h)
    for u in (-0.07, 0.0):                            # two silver rivets on the handle
        rv = [(u + 0.012 * math.cos(math.radians(t)), 0.012 * math.sin(math.radians(t))) for t in range(0, 360, 30)]
        objs.append(BM._flat_shape("Rivet", P(rv), 0.004, rivet, y - 0.016, smooth=True))
    # the blade: wide and rectangular, its back flush over the end of the handle
    blade = [(0.07, -0.075), (0.36, -0.075), (0.375, -0.06), (0.375, 0.165), (0.36, 0.18), (0.07, 0.18)]
    objs.append(BM._flat_shape("Blade", P(blade), 0.014, silver, y + 0.007))
    # a thin darker steel rim round the blade, so the bright blade stands off the white sticker
    # outline and the bright edge line shows (v2.2)
    rim_pts = [(0.06, -0.088), (0.365, -0.088), (0.388, -0.065), (0.388, 0.17), (0.365, 0.193), (0.06, 0.193)]
    objs.append(BM._flat_shape("BladeRim", P(rim_pts), 0.01, RIM_STEEL, y + 0.012))
    # the bright edge line along the cutting edge
    objs.append(BM._flat_shape("Edge", P(rect(0.075, 0.37, -0.075, -0.06)), 0.002, glow, y - 0.009))
    # the round hole near the top back corner
    hole_pts = [(0.115 + 0.024 * math.cos(math.radians(t)), 0.13 + 0.024 * math.sin(math.radians(t))) for t in range(0, 360, 20)]
    objs.append(BM._flat_shape("Hole", P(hole_pts), 0.002, hole, y - 0.009, smooth=True))
    return objs


ARMS = {   # (shoulder, hand) for the character's right arm (holding the cleaver, viewer's right)
    "side":  ((0.44, -0.1, -0.12), (0.7, -0.22, -0.05), -10),
    "up":    ((0.42, -0.1, 0.0), (0.62, -0.25, 0.46), -25),
    "low":   ((0.44, -0.1, -0.15), (0.66, -0.25, -0.2), 15),
    "chest": ((0.42, -0.12, -0.12), (0.22, -0.58, -0.17), 55),
}
LEFT = {   # the other arm (viewer's left), no prop
    "wave":  ((-0.44, -0.1, -0.08), (-0.66, -0.22, 0.18)),
    "up":    ((-0.42, -0.1, 0.0), (-0.62, -0.25, 0.46)),
    "point": ((-0.44, -0.1, -0.1), (-0.68, -0.3, 0.02)),
    "hip":   ((-0.44, -0.1, -0.2), (-0.6, -0.14, -0.3)),
}


def character(v):
    body = mat("Jelly", PINK, rough=0.22, sss=0.35, coat=0.55)
    body.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.08
    body.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.2, 0.06, 0.08)
    juice = mat("Juice", (0.95, 0.05, 0.2), rough=0.32, sss=0.0, coat=0.0)
    me, uncut = jelly_body()
    if v.get("no_cut"):
        me = uncut.copy()
    me.materials.append(body)
    me.materials.append(juice)
    parts = [BM._link(bpy.data.objects.new("Body", me))]
    dark = mat("Face", BM.FACE, rough=0.15, coat=0.8)
    white = mat("White", (1, 1, 1), rough=0.3, emit=2.5)
    blush = mat("Blush", BLUSH, rough=0.6, sss=0.1, emit=0.25)
    tongue = mat("Tongue", (0.95, 0.12, 0.2), rough=0.4)
    parts += face(v, dark, white, blush, tongue)
    coat_white = mat("CoatWhite", (1, 1, 1), rough=0.65, sss=0.1, emit=0.45)
    rim = mat("Rim", BM.TEAL_DARK, rough=0.3, coat=0.5)
    glint = mat("Lens", (0.75, 0.97, 1.0), rough=0.05, emit=0.6)
    parts += goggles_up(rim, glint, mat("Strap", BM.TEAL_DARK, rough=0.5), uncut)
    coat = BM.lab_coat2(uncut, coat_white, mat("Trim", (0.55, 0.6, 0.6), rough=0.6))
    mint = mat("Mint", MINT, rough=0.5, emit=0.15)
    for o in coat:
        if o.name.startswith("Pocket") and "Edge" not in o.name:
            o.data.materials[0] = mint
    parts += coat
    # short stubby legs with round feet
    for x in (-0.19, 0.19):
        parts += BM._capsule("Leg", (x, -0.08, -0.4), (x * 1.05, -0.12, -0.56), 0.075, body)
        parts.append(BM._sphere("Foot", (x * 1.05, -0.17, -0.6), 0.095, body, scale=(1.0, 1.35, 0.62)))
    # arms: the right one holds the cleaver, the left one depends on the pose
    sh, hand, _ = ARMS[v["arm_r"]]
    parts += BM._capsule("ArmR", sh, hand, 0.065, coat_white)
    parts.append(BM._sphere("HandR", hand, 0.08, body))
    shl, handl = LEFT[v["arm_l"]]
    parts += BM._capsule("ArmL", shl, handl, 0.065, coat_white)
    parts.append(BM._sphere("HandL", handl, 0.08, body))
    # bright polished silver (v2.2): light, a soft glow so it never reads dark grey, little mirror
    global RIM_STEEL
    RIM_STEEL = mat("RimSteel", (0.32, 0.35, 0.39), rough=0.25, metal=0.8)
    silver = mat("Silver", (0.93, 0.94, 0.96), rough=0.14, metal=0.55)
    sb = silver.node_tree.nodes["Principled BSDF"]
    sb.inputs["Emission Color"].default_value = (0.9, 0.92, 0.95, 1)
    sb.inputs["Emission Strength"].default_value = 0.4
    parts += cleaver(silver, mat("Handle", (0.04, 0.03, 0.025), rough=0.35, coat=0.4), mat("Glow", (1, 1, 1), emit=3.0),
                     mat("HoleDark", (0.06, 0.25, 0.24), rough=0.5), mat("Rivet", (0.85, 0.86, 0.88), rough=0.2, emit=0.6), hand)
    # tiny floating cubes: above the head on the other side from the cleaver, clear of the face
    for loc, sz, rot in (((-0.3, -0.25, 0.8), 0.1, (0.4, 0.7, 0.2)), ((-0.08, -0.2, 0.95), 0.075, (1.1, 0.2, 0.9)),
                         ((-0.5, -0.3, 0.66), 0.065, (0.3, 1.2, 0.5))):
        parts.append(tiny_cube(loc, sz, rot, body, juice))
    return parts


def render_variant(key, v, dist=6.4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in
        bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.film_transparent = True
    sc.eevee.taa_render_samples = 64
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    parts = character(v)
    rig = bpy.data.objects.new("Mascot", None)
    sc.collection.objects.link(rig)
    for o in parts:
        if o.parent is None:
            o.parent = rig
    rig.rotation_euler = (math.radians(v.get("lean", 0)), 0, math.radians(v["turn"]))
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 85
    cam = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    elev = math.radians(14)
    aim = Vector((0.02, 0, 0.06))
    cam.location = aim + Vector((0, -dist * math.cos(elev), dist * math.sin(elev)))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    BM.lights(BM.srgb_to_lin(BG_TOP))
    # a stronger soft rim light from behind
    ld = bpy.data.lights.new("Rim2", "AREA")
    ld.energy, ld.size = 260, 2.0
    lo = bpy.data.objects.new("Rim2", ld)
    lo.location = (-1.6, 2.6, 2.2)
    lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
    os.makedirs(OUT, exist_ok=True)
    raw = os.path.join(OUT, f"_raw_{key}.png")
    sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    rr = composite(raw, os.path.join(OUT, f"mascot_v2_{key}.png"))
    os.remove(raw)
    return rr


def composite(raw, out):
    fg = BM._load(raw)
    h, w = fg.shape[:2]
    ys, xs = np.nonzero(fg[..., 3] > 0.5)
    dx = int(round(w / 2 - (xs.min() + xs.max()) / 2))
    dy = int(round(h / 2 - (ys.min() + ys.max()) / 2))
    fg = np.roll(fg, (dy, dx), axis=(0, 1))
    a = fg[..., 3]
    # sticker outline: the silhouette grown by about 22 px, smooth-edged
    grown = BM._blur((a > 0.5).astype(np.float32), 9)
    sticker = np.clip((grown - 0.03) * 12, 0, 1)
    sticker = np.clip(BM._blur(sticker, 2) * 1.05, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w]
    # background: mint (top left) to teal (bottom right); rows run from the bottom
    t = np.clip(((w - xx) * 0 + xx) / w * 0.45 + (h - yy) / h * 0.55, 0, 1)[..., None]
    top, bot = np.array(BG_TOP, np.float32), np.array(BG_BOTTOM, np.float32)
    base = top * (1 - t) + bot * t
    # a soft drop shadow under the sticker, so it lifts off the background
    sh = np.roll(BM._blur(sticker, 10), (-14, 6), axis=(0, 1)) * 0.28
    base = base * (1 - sh[..., None])
    # two small sparkles (four-point stars), away from the character, inside the circle
    def sparkle(cx, cy, s):
        X, Y = (xx - cx) / s, (yy - cy) / s
        star = np.exp(-(X * X * 60 + Y * Y)) + np.exp(-(Y * Y * 60 + X * X))
        return np.clip(star * np.exp(-(X * X + Y * Y) * 0.6), 0, 1)
    sp = np.zeros((h, w), np.float32)
    for cx, cy, s in ((0.2 * w, 0.72 * h, 34), (0.8 * w, 0.26 * h, 26), (0.74 * w, 0.78 * h, 18)):
        sp = np.maximum(sp, sparkle(cx, cy, s))
    sp *= (1 - sticker)
    base = base * (1 - sp[..., None]) + sp[..., None]
    rgb = base * (1 - sticker[..., None]) + sticker[..., None]          # white sticker
    rgb = fg[..., :3] * a[..., None] + rgb * (1 - a[..., None])
    BM._save(np.concatenate([rgb, np.ones((h, w, 1), np.float32)], axis=-1), out)
    ys, xs = np.nonzero(sticker > 0.5)
    rr = np.hypot(xs - w / 2, ys - h / 2).max() / (w / 2)
    print(f"[mascot v2] {os.path.basename(out)}: reaches {rr * 100:.0f}% of the circle's radius", flush=True)
    return rr


if __name__ == "__main__":
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VARIANTS)
    for key in wanted:
        d = 6.4
        rr = render_variant(key, VARIANTS[key], d)
        target = 0.87                          # v2.1: fill about 85 to 90% of the circle (sticker inside it)
        for _ in range(2):
            if abs(rr - target) <= 0.02:
                break
            d = d * rr / target
            rr = render_variant(key, VARIANTS[key], d)
        BM.preview(os.path.join(OUT, f"mascot_v2_{key}.png"), os.path.join(OUT, f"mascot_v2_{key}_preview110.png"))
    print(f"[mascot v2] saved in {OUT}", flush=True)
