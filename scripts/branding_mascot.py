"""
Channel mascot: profile picture options (21 Nov 2026). Separate from the video template:
it runs in an empty Blender scene and never opens lab_template.blend.

The mascot is one rounded cube with two dot eyes and a small smile, soft soap / clay look,
no arms or legs. A thin clean cut runs across its top corner, with the soap's inside (shell,
cream ring, mint core) showing in the cut.
    a: pink cube on soft mint        b: mint cube on soft pink        c: as a, split open along the cut

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/branding_mascot.py

Writes output/branding/mascot_<x>.png (1080 x 1080) and mascot_<x>_preview110.png (110 x 110
circle crop, to see it at profile-picture size). The cube stays inside the middle 70% of the
frame so a circle crop never cuts it.
"""

import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJECT, "output", "branding")
SIZE = 1080

PINK = (0.92, 0.25, 0.48)          # the soap's pink (linear, as in the recipes)
MINT = (0.10, 0.70, 0.55)
MINT_CORE = (0.05, 0.62, 0.52)     # the soap's mint core
CREAM = (1.0, 0.94, 0.84)
FACE = (0.025, 0.02, 0.025)
BG_MINT = (0.81, 0.95, 0.90)       # soft backgrounds (sRGB, composited after the render)
BG_PINK = (0.98, 0.85, 0.89)

VARIANTS = {
    "a": {"body": PINK, "shell": PINK, "bg": BG_MINT, "open": False},
    "b": {"body": MINT, "shell": MINT, "bg": BG_PINK, "open": False},
    "c": {"body": PINK, "shell": PINK, "bg": BG_MINT, "open": True},
}

# the cut: a slightly tilted plane across the cube's top, passing above the eyes
CUT_POINT = Vector((0.0, 0.0, 0.24))
CUT_NORMAL = Vector((-0.30, -0.22, 1.0)).normalized()   # tilted a little toward the camera, so you see into the cut


def material(name, color, rough=0.42, sss=0.1, coat=0.25):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.08, 0.05, 0.04)
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.3
    return m


def inside_material(shell):
    """The soap's inside, by depth below the skin: a thin shell, a cream ring, the mint core."""
    m = bpy.data.materials.new("Inside")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Subsurface Weight"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def math_node(op, a, v=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        nt.links.new(a, n.inputs[0]) if not isinstance(a, float) else None
        if isinstance(a, float):
            n.inputs[0].default_value = a
        if v is not None:
            if isinstance(v, float):
                n.inputs[1].default_value = v
            else:
                nt.links.new(v, n.inputs[1])
        return n.outputs[0]
    # a rounded "radius" (6-norm) that follows the cube's soft shape; depth = 0.5 - radius
    parts = [math_node("POWER", math_node("ABSOLUTE", sep.outputs[i]), 6.0) for i in range(3)]
    r = math_node("POWER", math_node("ADD", math_node("ADD", parts[0], parts[1]), parts[2]), 1 / 6)
    depth = math_node("SUBTRACT", 0.5, r)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*shell, 1)
    els[1].position, els[1].color = 0.12, (*CREAM, 1)
    e = els.new(0.30)
    e.color = (*MINT_CORE, 1)
    nt.links.new(math_node("MULTIPLY", depth, 10.0), ramp.inputs[0])   # 0.012 / 0.03 deep
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    return m


def rounded_cube():
    """A 1 m cube with soft, round edges (bevel), as a bmesh."""
    me = bpy.data.meshes.new("tmp")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.24, segments=10,
                    profile=0.5, affect="EDGES")
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    return me


def half(src_mesh, keep_above, name, mats):
    """One side of the cut, with its cut face filled: shell ring, cream ring, mint core."""
    bm = bmesh.new()
    bm.from_mesh(src_mesh)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=CUT_POINT, plane_no=CUT_NORMAL,
                                 clear_inner=keep_above, clear_outer=not keep_above)
    cut_edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    filled = bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)["faces"]
    for f in bm.faces:
        f.material_index = 0
    for f in filled:                                           # the cut face: the inside material
        f.smooth = False
        f.material_index = 1
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def face(parent_mats):
    """Two dot eyes and a small smile on the front face (y = -0.5)."""
    dark = material("Face", FACE, rough=0.25, sss=0.0, coat=0.6)
    objs = []
    for x in (-0.15, 0.15):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.062, location=(x, -0.5, 0.03), segments=32, ring_count=16)
        e = bpy.context.object
        e.scale = (1.0, 0.45, 1.15)
        e.data.materials.append(dark)
        bpy.ops.object.shade_smooth()
        objs.append(e)
    cu = bpy.data.curves.new("Smile", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.016
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    pts = []
    for i in range(24):
        a = math.radians(205 + (335 - 205) * i / 23)
        pts.append((0.085 * math.cos(a), -0.503, -0.07 + 0.085 * math.sin(a) + 0.03))
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    sm = bpy.data.objects.new("Smile", cu)
    cu.materials.append(dark)
    bpy.context.scene.collection.objects.link(sm)
    objs.append(sm)
    return objs


def lights(bg_lin):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*bg_lin, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
    sc.world = w
    for name, loc, energy, size in (("Key", (-2.2, -2.6, 3.0), 260, 2.6),
                                    ("Fill", (2.8, -1.8, 1.2), 90, 3.0),
                                    ("Rim", (0.8, 3.0, 2.6), 160, 2.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size = energy, size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)


def srgb_to_lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def render_variant(key, v):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in
        bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.eevee.taa_render_samples = 64
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"     # the same look as the videos: colours that pop
    except TypeError:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"

    mats = [material("Body", v["body"]), inside_material(v["shell"])]
    src = rounded_cube()
    low = half(src, False, "Low", mats)
    top = half(src, True, "Top", mats)
    eyes = face(mats)
    n = CUT_NORMAL
    side = n.cross(Vector((0, -1, 0))).normalized()        # along the cut, across the front
    if v["open"]:
        # split open: the top piece lifts off the cut and tilts back, showing the inside
        hinge = Matrix.Rotation(math.radians(-14), 4, side)
        top.matrix_world = Matrix.Translation(n * 0.10 + side * 0.03 + Vector((0, 0.04, 0))) @ hinge
    else:
        # a thin clean cut line: the top piece sits a hair off and slid a touch, so a sliver
        # of the inside shows along the cut
        top.location = n * 0.032

    # the whole character: turned a little to show one side, sitting slightly back
    rig = bpy.data.objects.new("Mascot", None)
    sc.collection.objects.link(rig)
    for o in [low, top] + eyes:
        o.parent = rig
    rig.rotation_euler = (0, 0, math.radians(-22))

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 85
    cam = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    elev = math.radians(17)
    dist = 6.0
    aim = Vector((0, 0, 0.04))
    cam.location = aim + Vector((0, -dist * math.cos(elev), dist * math.sin(elev)))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()

    bg = v["bg"]
    lights(srgb_to_lin(bg))
    os.makedirs(OUT, exist_ok=True)
    raw = os.path.join(OUT, f"_raw_{key}.png")
    sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    composite(raw, os.path.join(OUT, f"mascot_{key}.png"), bg)
    os.remove(raw)


def _load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return a


def _save(arr, path):
    h, w = arr.shape[:2]
    im = bpy.data.images.new("out", w, h, alpha=True)
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def _blur(x, r):
    """Box blur, three passes (close to a Gaussian)."""
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode="edge"), axis=ax)
            x = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return x


def composite(raw, out, bg):
    """Character over a soft flat background, with a soft shadow on the ground below it."""
    fg = _load(raw)                                  # rows from the bottom
    a = fg[..., 3:4]
    h, w = a.shape[:2]
    ys, xs = np.nonzero(a[..., 0] > 0.5)
    cx, bottom = xs.mean(), ys.min()                # lowest row of the character
    width = xs.max() - xs.min()
    yy, xx = np.mgrid[0:h, 0:w]
    # the shadow sits under the cube's base (just above its lowest, front corner), so it rests on the ground
    shadow = np.exp(-(((xx - cx) / (0.5 * width)) ** 2 + ((yy - bottom - 0.05 * width) / (0.075 * width)) ** 2) * 1.6)
    shadow = _blur(shadow, 6) * 0.28
    base = np.ones((h, w, 3), np.float32) * np.array(bg, np.float32)
    base *= (1 - shadow[..., None])
    # a gentle light falloff toward the corners keeps the flat colour from looking dead
    r = np.hypot((xx - w / 2) / w, (yy - h / 2) / h)
    base *= (1 - 0.06 * np.clip(r / 0.7, 0, 1) ** 2)[..., None]
    rgb = fg[..., :3] * a + base * (1 - a)
    _save(np.concatenate([rgb, np.ones((h, w, 1), np.float32)], axis=-1), out)
    # fit check: the character must stay inside the middle 70% (a circle crop keeps it)
    rr = np.hypot(xs - w / 2, ys - h / 2).max() / (w / 2)
    print(f"[mascot] {os.path.basename(out)}: character reaches {rr * 100:.0f}% of the half-width "
          f"from the centre (limit 70%)", flush=True)


def preview(src, out, px=110):
    """Small circle-cropped preview, like a profile picture in an app."""
    im = bpy.data.images.load(src)
    im.scale(px, px)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(px, px, 4)
    bpy.data.images.remove(im)
    yy, xx = np.mgrid[0:px, 0:px] + 0.5
    d = np.hypot(xx - px / 2, yy - px / 2)
    a[..., 3] = np.clip(px / 2 - d + 0.5, 0, 1)
    _save(a, out)


if __name__ == "__main__":
    for key, v in VARIANTS.items():
        render_variant(key, v)
    for key in VARIANTS:
        preview(os.path.join(OUT, f"mascot_{key}.png"), os.path.join(OUT, f"mascot_{key}_preview110.png"))
    print(f"[mascot] saved in {OUT}", flush=True)
