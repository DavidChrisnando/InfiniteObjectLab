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

PINK_WARM = (1.0, 0.13, 0.26)      # bright warm pink (second set: the first pink read as dusty mauve)
WHITE = (1.0, 1.0, 1.0)
TEAL_DARK = (0.02, 0.30, 0.26)
SILVER = (0.97, 0.97, 0.98)
HANDLE = (0.05, 0.035, 0.03)

VARIANTS = {
    "a": {"body": PINK, "shell": PINK, "bg": BG_MINT, "open": False},
    "b": {"body": MINT, "shell": MINT, "bg": BG_PINK, "open": False},
    "c": {"body": PINK, "shell": PINK, "bg": BG_MINT, "open": True},
    # second set (uncut, bright warm pink, bigger grin)
    "e":  {"body": PINK_WARM, "bg": BG_MINT, "uncut": True, "props": ["goggles", "coat", "arm_sleeve", "lab_knife"]},
    "e2": {"body": PINK_WARM, "bg": BG_MINT, "uncut": True, "props": ["goggles", "coat", "arm_sleeve", "clipboard"]},
    "d":  {"body": PINK_WARM, "bg": BG_MINT, "uncut": True, "props": ["chef_hat", "arm", "chef_knife"]},
    # the final profile picture (21 Nov 2026): mascot e with a proper coat and a brighter knife
    "profile": {"body": PINK_WARM, "bg": BG_MINT, "uncut": True,
                "props": ["goggles", "coat2", "arm_sleeve", "lab_knife", "bright_blade"]},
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


# ---------------------------------------------------------------- second set: characters
def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mesh_obj(name, bm, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    for f in bm.faces:
        f.smooth = smooth
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return _link(bpy.data.objects.new(name, me))


def _flat_shape(name, outline, thick, mat, y, smooth=False):
    """A flat shape on the front (outline in x, z), extruded toward the camera by thick."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, z in outline]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0, -thick, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(name, bm, mat, smooth)


def _sphere(name, loc, r, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=40, ring_count=20)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def _capsule(name, a, b, r, mat):
    """A rounded stick from a to b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=40)
    c = bpy.context.object
    c.name = name
    c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    c.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return [c, _sphere(name + "_a", a, r, mat), _sphere(name + "_b", b, r, mat)]


def grin(dark, tongue_mat):
    """A big open happy grin: a dark half-moon with a little tongue."""
    out = []
    pts = [(0.135 * math.cos(math.radians(a)), -0.045 + 0.12 * math.sin(math.radians(a)))
           for a in range(180, 361, 6)]
    out.append(_flat_shape("Grin", pts, 0.008, dark, -0.500, smooth=False))
    tp = [(0.07 * math.cos(math.radians(a)), -0.140 + 0.045 * math.sin(math.radians(a)))
          for a in range(0, 361, 10)][:-1]
    tp = [(x, max(z, -0.163 + 0.0)) for x, z in tp]
    out.append(_flat_shape("Tongue", tp, 0.004, tongue_mat, -0.5085, smooth=True))
    return out


def eyes_only(dark, z=0.09):
    objs = []
    for x in (-0.15, 0.15):
        e = _sphere("Eye", (x, -0.5, z), 0.062, dark, scale=(1.0, 0.45, 1.15))
        objs.append(e)
    return objs


def band(src_mesh, z0, z1, grow, mat, name, keep=None, splits=()):
    """A ring of the cube's skin between heights z0 and z1, grown outward a little (strap, coat)."""
    bm = bmesh.new()
    bm.from_mesh(src_mesh)
    for co, no, inner in (((0, 0, z0), (0, 0, 1), True), ((0, 0, z1), (0, 0, 1), False)):
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_inner=inner, clear_outer=not inner)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y) or 1
        v.co.x *= 1 + grow / r * 0.5 * 2
        v.co.y *= 1 + grow / r * 0.5 * 2
    for co, no in splits:        # cut big faces first, so keep() can remove just part of them
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
    if keep:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context="FACES")
    o = _mesh_obj(name, bm, mat, smooth=True)
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.022
    sol.offset = 1.0
    return o


def goggles(src, rim_mat, lens_mat, strap_mat, z=0.09):
    objs = []
    for x in (-0.15, 0.15):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.098, minor_radius=0.021, location=(x, -0.545, z),
                                         rotation=(math.radians(90), 0, 0), major_segments=48, minor_segments=16)
        rim = bpy.context.object
        rim.data.materials.append(rim_mat)
        bpy.ops.object.shade_smooth()
        objs.append(rim)
        # clear glass, drawn as a cartoon glint: a short white streak and a dot on the lens.
        # (A real see-through lens greyed the eyes behind it, even almost invisible.)
        glint = _sphere("Glint", (x - 0.042, -0.552, z + 0.045), 0.03, lens_mat, scale=(0.75, 0.15, 0.32))
        glint.rotation_euler = (0, math.radians(40), 0)
        objs.append(glint)
        objs.append(_sphere("Glint2", (x - 0.062, -0.552, z + 0.004), 0.009, lens_mat, scale=(1, 0.3, 1)))
    objs += _capsule("Bridge", (-0.06, -0.548, z + 0.012), (0.06, -0.548, z + 0.012), 0.017, rim_mat)
    # the strap runs round the sides and back only, from one goggle rim to the other
    objs.append(band(src, z - 0.035, z + 0.035, 0.012, strap_mat, "Strap",
                     keep=lambda c: not (c.y < -0.3 and abs(c.x) < 0.255)))
    return objs


def lab_coat(src, white):
    """A white coat wrapped round the bottom of the cube, open in a V at the front, with lapels."""
    def keep(c):          # cut a V opening in the front
        return not (c.y < -0.3 and abs(c.x) < 0.9 * (c.z + 0.43))
    objs = [band(src, -0.505, -0.2, 0.02, white, "Coat", keep)]
    for sgn in (-1, 1):
        # a lapel: a flat fold lying along the edge of the V, turned outward
        pts = [(sgn * 0.07, -0.39), (sgn * 0.20, -0.215), (sgn * 0.31, -0.235), (sgn * 0.25, -0.30)]
        if sgn < 0:
            pts = pts[::-1]
        lap = _flat_shape("Lapel", pts, 0.014, white, -0.546, smooth=False)
        bev = lap.modifiers.new("soft", "BEVEL")
        bev.width, bev.segments = 0.006, 3
        objs.append(lap)
    return objs


def stub_arm(mat_sleeve, mat_hand, hand=(0.8, -0.2, 0.0)):
    objs = _capsule("Arm", (0.42, -0.08, -0.16), hand, 0.06, mat_sleeve)
    objs.append(_sphere("Hand", hand, 0.078, mat_hand))
    return objs


def lab_coat2(src, white, trim):
    """The final coat: it comes up higher, with a collar rising up the sides of the cube,
    longer lapels and a small chest pocket. Open in a V at the front for the face."""
    def front_v(c):
        return not (c.y < -0.3 and abs(c.x) < 0.9 * (c.z + 0.43))
    # the V's two edges, x = +-0.9 (z + 0.43), split the big front face before the V is cut out
    v_edges = [((0.387, 0, 0), (1, 0, -0.9)), ((-0.387, 0, 0), (1, 0, 0.9)), ((0, 0, 0), (1, 0, 0))]
    objs = [band(src, -0.505, -0.06, 0.02, white, "Coat", front_v, splits=v_edges)]
    # collar: a raised rim on the sides and back, standing a little proud of the coat
    objs.append(band(src, -0.10, 0.04, 0.05, white, "Collar",
                     keep=lambda c: not (c.y < -0.25 and abs(c.x) < 0.36)))
    for sgn in (-1, 1):
        pts = [(sgn * 0.075, -0.39), (sgn * 0.265, -0.10), (sgn * 0.335, -0.125), (sgn * 0.235, -0.28)]
        if sgn < 0:
            pts = pts[::-1]
        lap = _flat_shape("Lapel", pts, 0.014, white, -0.546, smooth=False)
        bev = lap.modifiers.new("soft", "BEVEL")
        bev.width, bev.segments = 0.006, 3
        objs.append(lap)
    # a small chest pocket on the character's right (viewer's left), with a stitched top edge
    objs.append(surface_patch(src, -0.24, -0.13, -0.42, -0.34, 0.044, 0.008, white, "Pocket"))
    objs.append(surface_patch(src, -0.24, -0.13, -0.352, -0.342, 0.053, 0.002, trim, "PocketEdge"))
    return objs


def surface_patch(src_mesh, x0, x1, z0, z1, lift, thick, mat, name):
    """A patch of the cube's front skin (x0..x1, z0..z1), lifted off it along its normals:
    something sewn on that follows the cube's curve instead of floating off it."""
    bm = bmesh.new()
    bm.from_mesh(src_mesh)
    for co, no, inner in (((x0, 0, 0), (1, 0, 0), True), ((x1, 0, 0), (1, 0, 0), False),
                          ((0, 0, z0), (0, 0, 1), True), ((0, 0, z1), (0, 0, 1), False)):
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_inner=inner, clear_outer=not inner)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > -0.2], context="FACES")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * lift
    o = _mesh_obj(name, bm, mat, smooth=True)
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 1.0
    bev = o.modifiers.new("soft", "BEVEL")
    bev.width, bev.segments = 0.003, 2
    return o


def blade_highlight(glow, hand):
    """A thin bright streak along the blade, so the knife reads at small sizes."""
    x0, z0, y = hand[0], hand[2], hand[1] - 0.09
    pts = [(x0 - 0.013, z0 + 0.10), (x0 - 0.003, z0 + 0.10), (x0 - 0.003, z0 + 0.33), (x0 - 0.013, z0 + 0.31)]
    return [_flat_shape("BladeHighlight", pts, 0.002, glow, y + 0.0)]


def knife(silver, handle_mat, hand, chef=False):
    """A small knife held upright in the hand, blade facing the camera."""
    x0, z0 = hand[0], hand[2]
    y = hand[1] - 0.09
    objs = []
    hb = bmesh.new()
    bmesh.ops.create_cube(hb, size=1.0)
    bmesh.ops.scale(hb, vec=(0.06, 0.05, 0.2), verts=hb.verts)
    bmesh.ops.translate(hb, vec=(x0, y + 0.02, z0 - 0.02), verts=hb.verts)
    h = _mesh_obj("KnifeHandle", hb, handle_mat)
    bv = h.modifiers.new("soft", "BEVEL")
    bv.width, bv.segments = 0.02, 4
    objs.append(h)
    if chef:      # a wide chef's blade, edge on the right, curving to the tip
        pts = [(-0.04, 0.08), (0.12, 0.08), (0.12, 0.20), (0.10, 0.31), (0.05, 0.40), (-0.04, 0.44)]
    else:         # a slim lab knife with a pointed tip
        pts = [(-0.03, 0.08), (0.035, 0.08), (0.035, 0.30), (0.0, 0.40), (-0.03, 0.32)]
    objs.append(_flat_shape("Blade", [(x0 + px, z0 + pz) for px, pz in pts], 0.012, silver, y + 0.006))
    return objs


def clipboard(board_mat, paper, clip, line_mat, hand):
    x0, z0 = hand[0] + 0.07, hand[2] + 0.14
    y = hand[1] - 0.10
    w, hgt = 0.30, 0.40
    objs = []
    rect = lambda cx, cz, ww, hh: [(cx - ww / 2, cz - hh / 2), (cx + ww / 2, cz - hh / 2), (cx + ww / 2, cz + hh / 2), (cx - ww / 2, cz + hh / 2)]
    b = _flat_shape("Board", rect(x0, z0, w, hgt), 0.018, board_mat, y + 0.018)
    bv = b.modifiers.new("soft", "BEVEL")
    bv.width, bv.segments = 0.012, 3
    objs.append(b)
    objs.append(_flat_shape("Paper", rect(x0, z0 - 0.02, w - 0.05, hgt - 0.09), 0.004, paper, y - 0.0))
    for i in range(4):
        objs.append(_flat_shape("Line", rect(x0 - 0.01, z0 + 0.08 - i * 0.065, w - 0.11, 0.012), 0.002, line_mat, y - 0.004))
    c = _flat_shape("Clip", rect(x0, z0 + hgt / 2 - 0.02, 0.12, 0.06), 0.02, clip, y - 0.0)
    bv = c.modifiers.new("soft", "BEVEL")
    bv.width, bv.segments = 0.008, 3
    objs.append(c)
    for o in objs:          # tilted a little, like it is being shown off
        o.rotation_euler = (0, math.radians(-8), 0)
        o.location = Vector((0, 0, 0))
    pivot = Vector(hand)
    for o in objs:
        o.matrix_world = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-8), 4, "Y") @ Matrix.Translation(-pivot)
    return objs


def chef_hat(white):
    objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.27, depth=0.2, location=(0, 0.02, 0.56), vertices=64)
    c = bpy.context.object
    c.data.materials.append(white)
    bv = c.modifiers.new("soft", "BEVEL")
    bv.width, bv.segments = 0.03, 4
    bpy.ops.object.shade_smooth()
    objs.append(c)
    # the puffy top: soft overlapping balls
    for x, y, z, r in ((0, 0.02, 0.80, 0.26), (-0.19, -0.02, 0.74, 0.19), (0.19, -0.02, 0.74, 0.19),
                       (0, -0.16, 0.73, 0.19), (0, 0.19, 0.74, 0.19), (-0.1, -0.1, 0.86, 0.17), (0.12, 0.05, 0.87, 0.17)):
        objs.append(_sphere("Puff", (x, y, z), r, white))
    for o in objs:          # worn at a jaunty tilt
        o.matrix_world = Matrix.Rotation(math.radians(-7), 4, "Y") @ o.matrix_world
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


def character(v, src):
    """The second set: an uncut cube with a big grin, plus its props."""
    body = material("Body", v["body"], rough=0.38, sss=0.08, coat=0.3)
    me = src.copy()
    me.materials.append(body)
    cube = _link(bpy.data.objects.new("Cube", me))
    dark = material("Face", FACE, rough=0.25, sss=0.0, coat=0.6)
    tongue = material("Tongue", (0.85, 0.08, 0.12), rough=0.4, sss=0.1, coat=0.3)
    parts = [cube] + eyes_only(dark) + grin(dark, tongue)
    white = material("White", WHITE, rough=0.65, sss=0.12, coat=0.0)
    wb = white.node_tree.nodes["Principled BSDF"]
    wb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    wb.inputs["Emission Strength"].default_value = 0.45      # lifts the white so it reads white, not grey
    props = v.get("props", [])
    hand = (0.8, -0.2, -0.02)
    if "goggles" in props:
        lens = material("Glint", (1, 1, 1), rough=0.3, sss=0.0, coat=0.0)
        lb = lens.node_tree.nodes["Principled BSDF"]
        lb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        lb.inputs["Emission Strength"].default_value = 1.5
        lb.inputs["Alpha"].default_value = 0.85
        parts += goggles(src, material("Rim", TEAL_DARK, rough=0.3, sss=0.0, coat=0.5), lens,
                         material("Strap", TEAL_DARK, rough=0.5, sss=0.0, coat=0.0))
    if "coat2" in props:
        parts += lab_coat2(src, white, material("Trim", (0.55, 0.6, 0.6), rough=0.6, sss=0.0, coat=0.0))
    if "coat" in props:
        parts += lab_coat(src, white)
    if "arm_sleeve" in props:
        parts += stub_arm(white, body, hand)
    if "arm" in props:
        parts += stub_arm(body, body, hand)
    silver = material("Silver", SILVER, rough=0.12, sss=0.0, coat=0.0)
    silver.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    handle = material("Handle", HANDLE, rough=0.4, sss=0.0, coat=0.3)
    if "bright_blade" in props:
        # brighter clean silver: less mirror (it reflected the mint background as grey),
        # a soft white glow, and a highlight streak
        sb = silver.node_tree.nodes["Principled BSDF"]
        sb.inputs["Metallic"].default_value = 0.55
        sb.inputs["Roughness"].default_value = 0.18
        sb.inputs["Emission Color"].default_value = (0.92, 0.94, 0.97, 1)
        sb.inputs["Emission Strength"].default_value = 0.35
        glow = material("BladeGlow", (1, 1, 1), rough=0.3, sss=0.0, coat=0.0)
        gb = glow.node_tree.nodes["Principled BSDF"]
        gb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        gb.inputs["Emission Strength"].default_value = 2.0
        parts += blade_highlight(glow, hand)
    if "lab_knife" in props:
        parts += knife(silver, handle, hand)
    if "chef_knife" in props:
        parts += knife(silver, handle, hand, chef=True)
    if "clipboard" in props:
        parts += clipboard(material("Clipboard", (0.05, 0.45, 0.38), rough=0.4, sss=0.0, coat=0.4),
                           material("Paper", (0.95, 0.95, 0.93), rough=0.8, sss=0.0, coat=0.0), silver,
                           material("Ink", (0.3, 0.32, 0.35), rough=0.8, sss=0.0, coat=0.0), hand)
    if "chef_hat" in props:
        parts += chef_hat(white)
    return parts


def file_name(key):
    return "profile" if key == "profile" else f"mascot_{key}"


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

    src = rounded_cube()
    if v.get("uncut"):
        parts = character(v, src)
    else:
        mats = [material("Body", v["body"]), inside_material(v["shell"])]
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
        parts = [low, top] + eyes

    # the whole character: turned a little to show one side, sitting slightly back
    rig = bpy.data.objects.new("Mascot", None)
    sc.collection.objects.link(rig)
    for o in parts:
        if o.parent is None:
            o.parent = rig
    rig.rotation_euler = (0, 0, math.radians(-22))

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 85
    cam = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    elev = math.radians(17)
    dist = v.get("dist", 6.0)
    aim = Vector((0, 0, 0.04))
    cam.location = aim + Vector((0, -dist * math.cos(elev), dist * math.sin(elev)))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()

    bg = v["bg"]
    lights(srgb_to_lin(bg))
    os.makedirs(OUT, exist_ok=True)
    raw = os.path.join(OUT, f"_raw_{key}.png")
    sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    rr = composite(raw, os.path.join(OUT, f"{file_name(key)}.png"), bg)
    os.remove(raw)
    return rr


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
    h, w = fg.shape[:2]
    ys, xs = np.nonzero(fg[..., 3] > 0.5)
    # centre the character in the frame (hats and props make it lopsided)
    dx = int(round(w / 2 - (xs.min() + xs.max()) / 2))
    dy = int(round(h / 2 - (ys.min() + ys.max()) / 2))
    fg = np.roll(fg, (dy, dx), axis=(0, 1))
    a = fg[..., 3:4]
    ys, xs = np.nonzero(a[..., 0] > 0.5)
    bottom = ys.min()                               # lowest row of the character
    base_rows = ys < bottom + 0.12 * (ys.max() - bottom)
    cx = xs[base_rows].mean()                       # the shadow sits under the cube's base
    width = xs[base_rows].max() - xs[base_rows].min()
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
    return rr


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
    import sys
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VARIANTS)
    for key in wanted:
        v = VARIANTS[key]
        rr = render_variant(key, v)
        if rr > 0.66:                       # too big for the circle: step the camera back and render again
            v["dist"] = v.get("dist", 6.0) * rr / 0.62
            render_variant(key, v)
    for key in wanted:
        preview(os.path.join(OUT, f"{file_name(key)}.png"), os.path.join(OUT, f"{file_name(key)}_preview110.png"))
    print(f"[mascot] saved in {OUT}", flush=True)
