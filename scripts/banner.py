"""
YouTube banner v2 (16 Dec 2026, chat Claude's 15 Dec 23:50 note): rendered in Blender with the videos' look.
2560x1440. Important things inside the centre band y 508-931; phones only see x 507-2053 of it; the middle
(x 800-1760) stays calm and darker for the text, which banner_text.py adds afterwards.

Scene: dark studio, scanned wood board, warm spotlights. Left: a pizza slice and a Dubai chocolate bar, each cut
in half. Right: a pomegranate and a mango, cut in half. From each object a trail of small cubes flows toward the
middle, into a low glossy heap of mixed cubes (dropped with a short rigid-body sim). A knife rests on the board.

  Blender -b --factory-startup --python scripts/banner.py -- <out.png> [percent=100] [samples=64]
Helpers (materials, knife, pomegranate halves, lights) come from avatar.py (its main is not run).
"""
import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_src = open(os.path.join(HERE, "avatar.py")).read().split("# ------------------------------------------------------------------ main")[0]
_g = {"__name__": "avatar_lib", "__file__": os.path.join(HERE, "avatar.py")}
_argv = sys.argv
sys.argv = ["x", "--", "1", "/tmp/x.png"]
exec(compile(_src, "avatar.py", "exec"), _g)
sys.argv = _argv
A = type("A", (), _g)          # A.mat, A.node, A.noise, ...

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/banner.png"]
OUT = argv[0]
PCT = int(argv[1]) if len(argv) > 1 else 100
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
rng = random.Random(2560)

mat, node, noise, ramp, bump, sss, wet, maprange = (A.mat, A.node, A.noise, A.ramp, A.bump, A.sss, A.wet, A.maprange)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


# ------------------------------------------------------------------ scene, board, lights
sc = A.reset()
sc.render.resolution_x, sc.render.resolution_y = 2560, 1440
sc.render.resolution_percentage = PCT
sc.eevee.taa_render_samples = SAMPLES
A.world(sc, 0.45)
A.backdrop(sc, 0.75, (0.012, 0.011, 0.012))


def board_mat():
    m, nt, b = mat("Board")
    tc = node(nt, "ShaderNodeTexCoord")
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 2.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = os.path.join(ROOT, "library", "textures", "Wood049")

    def tex(kind, colour=False):
        t = node(nt, "ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(d, f"Wood049_2K-JPG_{kind}.jpg"), check_existing=True)
        if not colour:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    c = tex("Color", True)
    hsv = node(nt, "ShaderNodeHueSaturation", Saturation=0.95, Value=0.4)
    nt.links.new(c.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    r = tex("Roughness")
    nt.links.new(maprange(nt, r.outputs["Color"], 0, 1, 0.45, 0.8), b.inputs["Roughness"])
    nm = node(nt, "ShaderNodeNormalMap", Strength=0.6)
    nt.links.new(tex("NormalGL").outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co = Vector((v.co.x * 1.5, v.co.y * 0.76, v.co.z * 0.03 - 0.015))
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.004, segments=3, affect="EDGES")
me = bpy.data.meshes.new("Board")
bm.to_mesh(me)
me.materials.append(board_mat())
board = link(bpy.data.objects.new("Board", me))
board.location = (0, -0.10, 0)

# camera: a wide shot, slightly above, the board's front edge just below the frame
cam = A.camera(sc, (0, -1.10, 0.42), (0, -0.02, 0.022), lens=74, dof=1.17, fstop=4.0)

# warm spots on the two groups, a softer one on the heap, cool-ish faint rim from behind
A.spot(sc, "SpotL", (-0.17, -0.08, 0.70), (-0.17, 0.0, 0.0), 650, (1.0, 0.78, 0.55), 26, 0.8, 0.05)
A.spot(sc, "SpotR", (0.17, -0.08, 0.70), (0.17, 0.0, 0.0), 650, (1.0, 0.78, 0.55), 26, 0.8, 0.05)
A.spot(sc, "SpotHeap", (0.0, -0.26, 0.70), (0.0, -0.118, 0.0), 200, (1.0, 0.74, 0.5), 12, 0.9, 0.04)
A.area(sc, "Rim", (0.0, 0.55, 0.30), (0, 0, 0.02), 70, 0.8, color=(1.0, 0.86, 0.72), size_y=0.15)
A.area(sc, "Fill", (0.0, -1.0, 0.25), (0, 0, 0.02), 8, 1.0, color=(0.8, 0.86, 1.0), size_y=0.3)
A.card(sc, "SteelCard", (0.1, -0.7, 0.5), (0.3, 0.05, 0), 0.4, 1.0, 5.0)


# ------------------------------------------------------------------ helpers
def cap_mat(name, inner, outer, wfrac, hfrac, inner_rough=0.35, outer_rough=0.3, grain=0.0):
    """Cut face of a layered box: `inner` inside |y|<wfrac*W/2 and |z|<hfrac*H/2 (object coords, normalised by
    the generated box), `outer` around it (shell)."""
    m, nt, b = mat(name)
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    def inside(ch, frac):
        ab = node(nt, "ShaderNodeMath", _operation="ABSOLUTE")
        sub = node(nt, "ShaderNodeMath", _operation="SUBTRACT")
        sub.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[ch], sub.inputs[0])
        nt.links.new(sub.outputs[0], ab.inputs[0])
        lt = node(nt, "ShaderNodeMath", _operation="LESS_THAN")
        lt.inputs[1].default_value = frac / 2
        nt.links.new(ab.outputs[0], lt.inputs[0])
        return lt.outputs[0]
    mul = node(nt, "ShaderNodeMath", _operation="MULTIPLY")
    nt.links.new(inside("Y", wfrac), mul.inputs[0])
    nt.links.new(inside("Z", hfrac), mul.inputs[1])
    vec = tc.outputs["Object"]
    gn = noise(nt, vec, 420, 5, 0.65)
    ci = ramp(nt, gn, [(0.3, tuple(x * 0.6 for x in inner)), (0.7, inner)])
    mix = node(nt, "ShaderNodeMix", _data_type="RGBA")
    nt.links.new(mul.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*outer, 1)
    nt.links.new(ci, mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    rm = node(nt, "ShaderNodeMapRange")
    nt.links.new(mul.outputs[0], rm.inputs["Value"])
    rm.inputs["To Min"].default_value, rm.inputs["To Max"].default_value = outer_rough, inner_rough
    nt.links.new(rm.outputs["Result"], b.inputs["Roughness"])
    if grain:
        bmul = node(nt, "ShaderNodeMath", _operation="MULTIPLY")
        nt.links.new(gn, bmul.inputs[0]); nt.links.new(mul.outputs[0], bmul.inputs[1])
        bump(nt, b, bmul.outputs[0], grain, 0.0006)
    return m


def box_half(name, size, skin, cap, bevel=0.15):
    """A box (X long), the +X end face is the cut (material 1); origin at the bottom centre of the cut face."""
    X, W, H = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((v.co.x - 0.5) * X, v.co.y * W, (v.co.z + 0.5) * H))
    bevel_edges = [e for e in bm.edges if not all(abs(v.co.x) < 1e-6 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=bevel_edges, offset=min(W, H) * bevel, segments=4, affect="EDGES", profile=0.5)
    for f in bm.faces:
        f.material_index = 1 if f.normal.x > 0.99 and all(abs(v.co.x) < 1e-6 for v in f.verts) else 0
        f.smooth = f.material_index == 0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    me.materials.append(skin)
    me.materials.append(cap)
    return link(bpy.data.objects.new(name, me))


def cube_obj(name, s, m, at, rot=None, bevel=0.16):
    o = link(bpy.data.objects.new(name, A.rounded_cube_mesh(name, s, m, bevel)))
    o.location = at
    o.rotation_euler = rot or Euler((0, 0, rng.uniform(0, math.pi)))
    return o


# ------------------------------------------------------------------ materials
def chocolate():
    m, nt, b = mat("Choc")
    tc = node(nt, "ShaderNodeTexCoord")
    n = noise(nt, tc.outputs["Object"], 90, 4, 0.5)
    nt.links.new(ramp(nt, n, [(0.3, (0.045, 0.018, 0.008)), (0.7, (0.075, 0.032, 0.014))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.12
    bump(nt, b, n, 0.05, 0.0002)
    return m


def solid(name, col, rough=0.3, coat=0.0, ssw=0.0, ssr=(1, 0.4, 0.2)):
    m, nt, b = mat(name)
    tc = node(nt, "ShaderNodeTexCoord")
    n = noise(nt, tc.outputs["Object"], 160, 4, 0.55)
    nt.links.new(ramp(nt, n, [(0.3, tuple(c * 0.8 for c in col)), (0.7, col)]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if ssw:
        sss(b, ssw, ssr, 0.003)
    bump(nt, b, n, 0.08, 0.0002)
    return m


CHOC = chocolate()
PISTACHIO = (0.22, 0.42, 0.04)
CHOC_CAP = cap_mat("ChocCap", PISTACHIO, (0.05, 0.02, 0.009), 0.82, 0.62, 0.6, 0.25, grain=0.5)
CHOC_CUBE = cap_mat("ChocCube", PISTACHIO, (0.05, 0.02, 0.009), 0.7, 0.5, 0.6, 0.25, grain=0.3)
MANGO = A.mango_mat()
POM_SKIN, POM_CAP, ARIL, _ = A.pomegranate_materials()
POM_CUBE = A.jewel_mat("PomCube", (0.42, 0.0, 0.03), (0.72, 0.03, 0.07), (1.0, 0.08, 0.1), rough=0.04)
CRUST = solid("Crust", (0.62, 0.34, 0.11), 0.6)
CHEESE = solid("Cheese", (0.95, 0.72, 0.28), 0.28, coat=0.3, ssw=0.3, ssr=(1, 0.8, 0.4))
PEPPERONI = solid("Pepperoni", (0.45, 0.04, 0.02), 0.3, coat=0.4)
PIZZA_CAP = cap_mat("PizzaCap", (0.55, 0.06, 0.02), (0.85, 0.62, 0.30), 1.0, 0.18, 0.3, 0.55, grain=0.3)


def mango_skin():
    m, nt, b = mat("MangoSkin")
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    n = noise(nt, tc.outputs["Object"], 25, 3, 0.5)
    add = node(nt, "ShaderNodeMath", _operation="MULTIPLY_ADD")
    nt.links.new(sep.outputs["Z"], add.inputs[0]); add.inputs[1].default_value = 0.7
    nt.links.new(n, add.inputs[2])
    nt.links.new(ramp(nt, add.outputs[0], [(0.45, (0.18, 0.40, 0.04)), (0.75, (0.85, 0.55, 0.04)), (1.05, (0.75, 0.08, 0.04))]),
                 b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.3
    bump(nt, b, noise(nt, tc.outputs["Object"], 300, 3, 0.5), 0.1, 0.0002)
    return m


MANGO_SKIN = mango_skin()

# ------------------------------------------------------------------ the four objects
# left group: pizza (outer) and Dubai chocolate (inner). right: pomegranate (inner), mango (outer)
GROUPS = {}


def pizza(cx, cy):
    """A slice (tip toward the middle), cut in half along its length; the halves parted a little."""
    L, Wc, H = 0.115, 0.085, 0.014
    parts = []
    for side in (1, -1):
        bm = bmesh.new()
        # half a triangle: tip at x=+L/2, crust at x=-L/2; this half spans y in [0, Wc/2] (side=1) or mirrored
        pts = [(L / 2, 0.0), (-L / 2, 0.0), (-L / 2, side * Wc / 2)]
        vs_b = [bm.verts.new((x, y, 0.0)) for x, y in pts]
        vs_t = [bm.verts.new((x, y, H)) for x, y in pts]
        bm.faces.new(vs_b[::-1] if side > 0 else vs_b)
        top = bm.faces.new(vs_t if side > 0 else vs_t[::-1])
        for i in range(3):
            j = (i + 1) % 3
            q = [vs_b[i], vs_b[j], vs_t[j], vs_t[i]]
            bm.faces.new(q if side > 0 else q[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            c = f.calc_center_median()
            f.material_index = 1 if (abs(f.normal.z) > 0.9 and f.normal.z > 0) else (2 if abs(c.y) < 1e-6 and abs(f.normal.y) > 0.9 else 0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
        me = bpy.data.meshes.new("Pizza")
        bm.to_mesh(me)
        for mm in (CRUST, CHEESE, PIZZA_CAP):
            me.materials.append(mm)
        o = link(bpy.data.objects.new("PizzaHalf", me))
        o.location = (cx, cy + side * 0.006, 0)
        o.rotation_euler = (0, 0, math.radians(-35) + side * math.radians(6))
        # crust rim along the back edge
        bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=Wc / 2, location=(0, 0, 0))
        cr = bpy.context.active_object
        cr.data.materials.append(CRUST)
        cr.parent = o
        cr.location = (-L / 2, side * Wc / 4, H * 0.75)
        cr.rotation_euler = (math.radians(90), 0, 0)
        cr.scale = (1, 0.9, 1)
        bpy.ops.object.shade_smooth()
        # pepperoni
        for (px, py) in [(-0.025, 0.018), (0.012, 0.010), (-0.035, 0.034)]:
            if px > L / 2 - abs(py) * L / (Wc / 2) * 0.5:
                pass
            bpy.ops.mesh.primitive_cylinder_add(radius=0.0085, depth=0.0025, location=(0, 0, 0))
            p = bpy.context.active_object
            p.data.materials.append(PEPPERONI)
            p.parent = o
            p.location = (px, side * py, H + 0.0008)
            bpy.ops.object.shade_smooth()
        parts.append(o)
    return parts, (cx + 0.06, cy - 0.02)


def dubai(cx, cy):
    size = (0.050, 0.046, 0.022)
    a = box_half("DubaiA", size, CHOC, CHOC_CAP)
    b = box_half("DubaiB", size, CHOC, CHOC_CAP)
    a.location = (cx - 0.004, cy, 0); a.rotation_euler = (0, 0, math.radians(-38))      # cut face toward camera-right
    b.location = (cx + 0.010, cy - 0.005, 0); b.rotation_euler = (0, 0, math.radians(180 + 30))
    # pressed-square grooves on top are skipped: at banner size the bar reads by its green filling
    return [a, b], (cx + 0.035, cy - 0.03)


def pomegranate(cx, cy):
    aril_me = A.ellipsoid("ArilMe", 0.0042, 0.0028, 0.003, ARIL, sub=2, cube=0.35)
    R = 0.036
    L, _ = A.pomegranate_half(sc, "PomL", R, POM_SKIN, POM_CAP, aril_me, rng, crown=False)
    Rh, _ = A.pomegranate_half(sc, "PomR", R, POM_SKIN, POM_CAP, aril_me, rng, crown=True)
    # cap (cut face, +X local) turned toward the camera and up a bit
    L.location = (cx - 0.012, cy, R * 0.9)
    L.rotation_euler = Euler((0, math.radians(-35), math.radians(-60)), "XYZ")
    Rh.location = (cx + 0.040, cy + 0.025, R * 0.95)
    Rh.rotation_euler = Euler((0, math.radians(-10), math.radians(-120)), "XYZ")
    return [L, Rh], (cx - 0.04, cy - 0.03)


def mango(cx, cy):
    out = []
    for i, (dx, dy, yaw, tilt) in enumerate([(-0.030, 0.0, -80, -62), (0.030, 0.030, -100, -58)]):
        me = A.half_mesh(f"Mango{i}", 0.04, scale=(0.62, 1.0, 0.78))
        me.materials.append(MANGO_SKIN)
        me.materials.append(MANGO)
        o = link(bpy.data.objects.new(f"MangoHalf{i}", me))
        o.location = (cx + dx, cy + dy, 0.031)
        o.rotation_euler = Euler((0, math.radians(tilt), math.radians(yaw)), "XYZ")
        out.append(o)
    return out, (cx - 0.045, cy - 0.035)


# 16 Dec 2026 try 2: the four objects come from the video pipeline itself (objects.build + the recipe's outer and
# inside materials, exactly what the videos render), cut in half here with the same cross cut as round 1.
sys.path.insert(0, HERE)
import json
import objects as P_OBJ
import materials as P_MAT


def pipeline_halves(rec, cx, cy, yaw_deg, gap, lean_deg, scale=1.0, spin_deg=0.0):
    r = json.load(open(os.path.join(ROOT, "recipes", "queue", rec + ".json")))
    src = P_OBJ.build(r["object"], rec[:12])
    link(src)
    P_MAT.apply_outer_and_inside(src, r["material"]["outer"], r["material"]["inside"])
    xs = [v.co.x for v in src.data.vertices]
    xc = (max(xs) + min(xs)) / 2
    halves = []
    for side in (1, -1):
        bm = bmesh.new()
        bm.from_mesh(src.data)
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(xc, 0, 0),
                                     plane_no=(1, 0, 0), clear_inner=side > 0, clear_outer=side < 0)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        new_faces = bmesh.ops.holes_fill(bm, edges=edges)["faces"]
        if new_faces:
            bmesh.ops.triangulate(bm, faces=new_faces)
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(c.x - xc) < 1e-5 and abs(f.normal.x) > 0.95:
                f.material_index = 1
                f.smooth = False
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{rec}_{side}")
        bm.to_mesh(me)
        bm.free()
        for m in src.data.materials:
            me.materials.append(m)
        o = link(bpy.data.objects.new(f"{rec}_{side}", me))
        # each half parts from the cut and tips outward a little, so the cut face turns up (as in round 1);
        # pivot on the bottom edge furthest from the cut
        lean = math.radians(lean_deg) * side
        par = bpy.data.objects.new(f"{rec}_pivot{side}", None)
        link(par)
        o.parent = par
        o.location = (-xc, 0, 0)
        par.location = (side * gap, 0, 0)
        par.rotation_euler = (0, lean, -math.radians(spin_deg) if side < 0 else 0.0)   # spin: each half turns its cut face to the camera
        halves.append((o, par))
    # the pair: a parent per group, turned so the cut faces look toward the camera
    grp = link(bpy.data.objects.new(rec + "_grp", None))
    for o, par in halves:
        par.parent = grp
    grp.location = (cx, cy, 0)
    grp.rotation_euler = (0, 0, math.radians(yaw_deg))
    grp.scale = (scale, scale, scale)
    bpy.data.objects.remove(src)
    # lift each tipped half so it rests on the board
    bpy.context.view_layer.update()
    for o, par in halves:
        zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
        par.location.z -= zmin / scale
    bpy.context.view_layer.update()
    return [h[0] for h in halves], r


def trail_start(objs, toward):
    pts = [o.matrix_world @ v.co for o in objs for v in list(o.data.vertices)[::50]]
    c = sum(pts, Vector()) / len(pts)
    d = (Vector((toward.x, toward.y, 0)) - Vector((c.x, c.y, 0))).normalized()
    return (c.x + d.x * 0.04, c.y + d.y * 0.04)


def cube_mat(rec_r, name):
    """A cube's material: the recipe's own inside (all faces are cut faces) on a unit-size cube."""
    return P_MAT.inside_from_recipe(name, rec_r["material"]["inside"],
                                    tuple(x / 2 for x in rec_r["object"]["size"]), (0, 0, 0))


XO, XI = 0.205, 0.128
HEAP = Vector((0.0, -0.118, 0.0))
specs = [("pizza", "041_pizza_slice_v62", -0.225, 0.06, 25, 0.008, 6, 0),
         ("dubai", "040_dubai_chocolate_v62", -0.158, -0.045, 8, 0.022, 0, 62),
         ("pom", "035_pomegranate_v6", 0.170, -0.03, -10, 0.010, 58, 0),
         ("mango", "064_mango_v62", 0.226, 0.085, -14, 0.008, 55, 0)]
groups = []
for name, rec, x, y, yaw, gap, lean, spin in specs:
    objs, rr = pipeline_halves(rec, x, y, yaw, gap, lean, spin_deg=spin, scale=0.88 if name in ("pom", "mango") else 1.0)
    st = trail_start(objs, HEAP)
    cm = [m for o in objs for m in o.data.materials][1]           # the inside material, as on the cubes in the videos
    groups.append((name, (objs, st), cm, [cm]))
CHEESE, CHOC_CUBE, POM_CUBE, MANGO = (g[2] for g in groups)
for m in (CHEESE, CHOC_CUBE, POM_CUBE, MANGO):     # "neat glossy heap": a wet coat on every cube
    bb = m.node_tree.nodes.get("Principled BSDF") or next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bb.inputs["Coat Weight"].default_value = 0.6
    bb.inputs["Coat Roughness"].default_value = 0.06

# ------------------------------------------------------------------ trails and heap
HEAP = Vector((0.0, -0.118, 0.0))
trail_objs = []
for gi, (name, (objs, start), _, mats) in enumerate(groups):
    s0 = Vector((start[0], start[1], 0))
    n = 16
    for i in range(n):
        u = (i + 0.5) / n
        # gentle S toward the heap, staying low and in front
        p = s0.lerp(HEAP, u * 0.9)
        p.y += -0.03 * math.sin(math.pi * u) + rng.uniform(-0.012, 0.012)
        p.x += rng.uniform(-0.008, 0.008)
        s = 0.0095 * (1 - 0.55 * u) * rng.uniform(0.8, 1.1)
        m = mats[rng.randrange(len(mats))]
        lift = 0.0
        if rng.random() < 0.25 and u < 0.6:      # a few still tumbling, just off the board
            lift = rng.uniform(0.004, 0.018)
            rot = Euler((rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3)))
        else:
            rot = Euler((0, 0, rng.uniform(0, math.pi)))
        trail_objs.append(cube_obj(f"T{name}{i}", s, m, (p.x, p.y, s / 2 + lift), rot))

# heap: cubes dropped onto the board with a short rigid-body sim, then frozen
sc.rigidbody_world is None and bpy.ops.rigidbody.world_add()
rbw = sc.rigidbody_world
rbw.substeps_per_frame = 20
rbw.solver_iterations = 20
sc.frame_start, sc.frame_end = 1, 160
rbw.point_cache.frame_start, rbw.point_cache.frame_end = 1, 160
bpy.context.view_layer.objects.active = board
bpy.ops.rigidbody.object_add(type="PASSIVE")
board.rigid_body.collision_shape = "BOX"
board.rigid_body.friction = 0.9
cube_mats = [g[2] for g in groups]
heap = []
NH = 95
heap_pts = []
k = 0
for lz in range(40):
    for lx in range(-2, 3):
        for ly in range(-1, 2):
            if (lx * lx) / 5.0 + (ly * ly) / 1.2 > 1.0 or len(heap_pts) >= NH:
                continue
            heap_pts.append((HEAP.x + lx * 0.0115 + rng.uniform(-0.002, 0.002),
                             HEAP.y + ly * 0.0115 + rng.uniform(-0.002, 0.002), 0.008 + lz * 0.0115))
heap = []
for i, at in enumerate(heap_pts):
    s = rng.uniform(0.0055, 0.0085)
    o = cube_obj(f"H{i}", s, cube_mats[i % len(cube_mats)], at,
                 Euler((rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))))
    heap.append(o)
for o in heap:
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    o.rigid_body.collision_shape = "BOX"
    o.rigid_body.friction = 0.8
    o.rigid_body.restitution = 0.05
    o.rigid_body.linear_damping = 0.4
    o.rigid_body.angular_damping = 0.6
    o.rigid_body.mass = 0.002
    o.select_set(False)
for f in range(1, 161):
    sc.frame_set(f)
sc.frame_set(160)
bpy.ops.object.select_all(action="DESELECT")
for o in heap:
    o.select_set(True)
bpy.context.view_layer.objects.active = heap[0]
bpy.ops.object.visual_transform_apply()
for o in heap:
    bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_remove()
bpy.context.view_layer.objects.active = board
bpy.ops.rigidbody.object_remove()
low = sum(1 for o in heap if o.location.z < 0.0)
print(f"[banner] heap: {NH} cubes, max height {max(o.location.z for o in heap) * 100:.1f} cm, {low} below the board",
      flush=True)

# ------------------------------------------------------------------ knife resting on the board (right, behind)
k = A.knife(sc)
k.scale = (1.1, 1.1, 1.1)
# the blade's flat faces +-Y locally: roll it 90 degrees so it lies flat, edge toward the camera
k.rotation_euler = Euler((math.radians(-90), 0, math.radians(-12)), "XYZ")
k.location = (-0.36, 0.17, 0.0012)

sc.frame_set(160)
sc.render.filepath = OUT
import time
t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f"[banner] {time.time() - t0:.0f} s render -> {OUT}", flush=True)
