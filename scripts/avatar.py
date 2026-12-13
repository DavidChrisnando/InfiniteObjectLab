"""
Channel profile picture options (13 Dec 2026, chat Claude's 21:50 note). Three 2048x2048 stills, built from scratch
(no template), photoreal procedural materials in the spirit of realism.py, warm key + rim light, dark background.

  1  "The Cut":        pomegranate halves parting, polished chef's knife diagonal (top-right -> bottom-left),
                        jewel arils on the cut faces, a few glossy aril cubes floating off the cut.
  2  "Infinite Cubes": one wet mango cube in the centre, smaller cubes spiralling out and fading into glowing dust.
  3  "Knife + Mark":   knife standing upright between the two halves of a blood orange, cut faces to camera,
                        a thin mint (counter colour) rim on the steel.

  Blender -b --factory-startup --python scripts/avatar.py -- <1|2|3> <out.png> [percent=100] [samples=64]
"""
import bpy
import bmesh
import math
import random
import sys
from mathutils import Vector, Matrix, Euler

MINT = (0.36, 0.92, 0.78)
WARM = (1.0, 0.80, 0.60)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1", "/tmp/a.png"]
OPT = int(argv[0])
OUT = argv[1]
PCT = int(argv[2]) if len(argv) > 2 else 100
SAMPLES = int(argv[3]) if len(argv) > 3 else 64


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = 2048
    sc.render.resolution_percentage = PCT
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    sc.eevee.taa_render_samples = SAMPLES
    for attr, v in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(sc.eevee, attr):
            setattr(sc.eevee, attr, v)
    if hasattr(sc.eevee, "ray_tracing_options"):
        sc.eevee.ray_tracing_options.resolution_scale = "1"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"     # rich colour on a dark ground (Medium High Contrast washed orange to peach)
    except TypeError:
        pass
    sc.unit_settings.scale_length = 1.0
    return sc


def world(sc, hdri_strength=0.5):
    """Camera and diffuse rays see near-black; glossy rays see the studio HDRI (steel and wet faces reflect a studio)."""
    import os
    w = bpy.data.worlds.new("AvatarWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    dark = nt.nodes.new("ShaderNodeBackground")
    dark.inputs["Color"].default_value = (0.0025, 0.0022, 0.002, 1)
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource("DATAFILES"),
                                                  "studiolights", "world", "studio.exr"))
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = hdri_strength
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Glossy Ray"], mix.inputs["Fac"])
    nt.links.new(dark.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def camera(sc, loc, aim, lens=85, dof=None, fstop=4.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.01
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof
        cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    d = Vector(aim) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


LMUL = 0.16     # first preview (13 Dec) was blown out: lights are scaled for a 0.1 m subject at 0.5 m


def card(sc, name, loc, aim, w, h, strength, color=(1, 1, 1), gradient=True):
    """A soft emissive card only the steel and wet surfaces see (hidden from camera, diffuse and shadow rays):
    gives polished metal a studio streak to reflect instead of black."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= w; v.co.y *= h
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    m = bpy.data.materials.new(name + "Mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if gradient:      # bright in the middle, soft to both ends: a real softbox's falloff
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, h / 2
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = strength, 0.0
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(sep.outputs["Y"], ab.inputs[0]); nt.links.new(ab.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    for attr in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_volume_scatter", "visible_transmission"):
        if hasattr(o, attr):
            setattr(o, attr, False)
    return o


def area(sc, name, loc, aim, energy, size, color=WARM, size_y=None, spread=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy * LMUL
    ld.color = color
    if size_y:
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size, size_y
    else:
        ld.shape = "DISK"
        ld.size = size
    if spread:
        ld.spread = math.radians(spread)
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def spot(sc, name, loc, aim, energy, color, size_deg=40, blend=1.0, radius=0.05):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy * LMUL
    ld.color = color
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def backdrop(sc, y=1.0, colour=(0.02, 0.017, 0.015)):
    """A far wall: the key's falloff on it gives a soft warm glow behind the subject, never a flat black."""
    me = bpy.data.meshes.new("Wall")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0)
    bm.to_mesh(me)
    o = bpy.data.objects.new("Wall", me)
    sc.collection.objects.link(o)
    o.location = (0, y, 0)
    o.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new("WallMat")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.0
    me.materials.append(m)
    return o


def ground(sc, z, colour=(0.02, 0.017, 0.015), rough=0.32):
    """Dark slate: soft contact shadows and a blurred reflection ground the subject."""
    me = bpy.data.meshes.new("Ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2.0)
    bm.to_mesh(me)
    o = bpy.data.objects.new("Ground", me)
    sc.collection.objects.link(o)
    o.location = (0, 0, z)
    m = bpy.data.materials.new("Slate")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - 0.12
    mr.inputs["To Max"].default_value = rough + 0.15
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.15
    bp.inputs["Distance"].default_value = 0.0003
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    me.materials.append(m)
    return o


# ------------------------------------------------------------------ material helpers
def mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k].default_value = v
    return n


def noise(nt, vec, scale, detail=4.0, rough=0.55, stretch=None):
    if stretch:
        mp = node(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nt.links.new(vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    n = node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=rough)
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def ramp(nt, fac, stops):
    r = node(nt, "ShaderNodeValToRGB")
    cr = r.color_ramp
    for i, (p, c) in enumerate(stops):
        e = cr.elements[i] if i < 2 else cr.elements.new(p)
        e.position = p
        e.color = (*c, 1) if len(c) == 3 else c
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def maprange(nt, fac, a0, a1, b0, b1):
    m = node(nt, "ShaderNodeMapRange")
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a0, a1
    m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = b0, b1
    nt.links.new(fac, m.inputs["Value"])
    return m.outputs["Result"]


def bump(nt, b, height, strength, dist, chain=None, target="Normal"):
    bp = node(nt, "ShaderNodeBump", Strength=strength, Distance=dist)
    nt.links.new(height, bp.inputs["Height"])
    if chain is not None:
        nt.links.new(chain, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs[target])
    return bp.outputs["Normal"]


def sss(b, weight, radius_rgb, scale):
    b.inputs["Subsurface Weight"].default_value = weight
    b.inputs["Subsurface Radius"].default_value = radius_rgb
    b.inputs["Subsurface Scale"].default_value = scale


def wet(nt, b, weight=0.8, rough=0.06, vec=None):
    b.inputs["Coat Weight"].default_value = weight
    b.inputs["Coat Roughness"].default_value = rough
    b.inputs["Coat IOR"].default_value = 1.33
    if vec is not None:   # juice beads: the coat has its own unevenness, so the sheen breaks up
        bump(nt, b, noise(nt, vec, 900, 2, 0.5), 0.3, 0.0003, target="Coat Normal")


def steel_mat():
    m, nt, b = mat("Steel")
    b.inputs["Base Color"].default_value = (0.86, 0.86, 0.87, 1)
    b.inputs["Metallic"].default_value = 1.0
    tc = node(nt, "ShaderNodeTexCoord")
    brushed = noise(nt, tc.outputs["Object"], 300, 6, 0.6, stretch=(0.02, 1, 1))   # long brush lines along the blade
    nt.links.new(maprange(nt, brushed, 0.3, 0.7, 0.07, 0.16), b.inputs["Roughness"])
    bump(nt, b, brushed, 0.04, 0.00005)
    return m


def handle_mat():
    m, nt, b = mat("Handle")
    tc = node(nt, "ShaderNodeTexCoord")
    grain = noise(nt, tc.outputs["Object"], 120, 6, 0.65, stretch=(0.08, 1, 1))
    nt.links.new(ramp(nt, grain, [(0.3, (0.018, 0.010, 0.007)), (0.7, (0.07, 0.035, 0.02))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.15
    bump(nt, b, grain, 0.1, 0.0002)
    return m


# ------------------------------------------------------------------ knife
def knife(sc, L=0.20, H=0.046):
    """Chef's knife in its own XZ plane: blade along +X from the heel (x=0) to the tip (x=L), edge at the bottom,
    spine on top, flat faces toward +-Y; handle along -X. Returns the root empty."""
    root = bpy.data.objects.new("Knife", None)
    sc.collection.objects.link(root)
    steel, hmat = steel_mat(), handle_mat()

    def edge_z(x):
        u = x / L
        return 0.0 if u < 0.42 else 0.78 * H * ((u - 0.42) / 0.58) ** 2.2

    def spine_z(x):
        u = x / L
        return H if u < 0.55 else H - 0.22 * H * ((u - 0.55) / 0.45) ** 1.3

    NX, NZ = 140, 16
    bm = bmesh.new()
    sheets = []
    for side in (1, -1):
        grid = []
        for i in range(NX + 1):
            x = L * i / NX
            ze, zs = edge_z(x), spine_z(x)
            col = []
            for j in range(NZ + 1):
                s = j / NZ
                z = ze + (zs - ze) * s
                # full-flat grind: thin at the edge, 2.2 mm at the spine, thinner toward the tip
                t = 0.0022 * (s ** 0.8) * (1 - 0.6 * (x / L) ** 2)
                if j == 0:
                    t = 0.0
                col.append(bm.verts.new((x, side * t / 2, z)))
            grid.append(col)
        sheets.append(grid)
    for side, grid in enumerate(sheets):
        for i in range(NX):
            for j in range(NZ):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                bm.faces.new(q if side == 0 else q[::-1])
    a, c = sheets
    for i in range(NX):                       # spine strip
        bm.faces.new([a[i][NZ], a[i + 1][NZ], c[i + 1][NZ], c[i][NZ]][::-1])
    for j in range(NZ):                       # heel
        bm.faces.new([a[0][j], a[0][j + 1], c[0][j + 1], c[0][j]][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Blade")
    bm.to_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(steel)
    blade = bpy.data.objects.new("Blade", me)
    sc.collection.objects.link(blade)
    blade.parent = root

    def box(name, x0, x1, z0, z1, hy, m, bevel):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), v.co.y * 2 * hy, (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        o.parent = root
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width, bv.segments = bevel, 5
        o.modifiers.new("Smooth", "WEIGHTED_NORMAL")
        for p in me.polygons:
            p.use_smooth = True
        return o

    box("Bolster", -0.012, 0.0, -0.001, H + 0.001, 0.0042, steel, 0.0025)
    box("Handle", -0.125, -0.011, 0.007, H - 0.006, 0.0095, hmat, 0.0075)
    for k, x in enumerate((-0.03, -0.065, -0.1)):       # rivets
        for sgn in (1, -1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0028, depth=0.0006,
                                                location=(x, sgn * 0.0095, (H + 0.001) / 2 + 0.0005),
                                                rotation=(math.radians(90), 0, 0))
            r = bpy.context.active_object
            r.data.materials.append(steel)
            r.parent = root
    return root


# ------------------------------------------------------------------ fruit halves
def half_mesh(name, R, scale=(1, 1, 1), facets=0, facet_amt=0.0, segs=128, rings=64):
    """Half a fruit: a sphere with its axis along X, cut at x=0; the dome toward -X, a flat cap face facing +X
    (material slot 1). Returns (mesh, cap radius)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=R)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    for v in bm.verts:
        phi = math.atan2(v.co.z, v.co.y)
        k = 1 + facet_amt * math.cos(facets * phi) if facets else 1.0
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1] * k, v.co.z * scale[2] * k))
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    f = bmesh.ops.edgeloop_fill(bm, edges=edges)["faces"]
    for face in bm.faces:
        face.smooth = True
        face.material_index = 0
    for face in f:
        face.material_index = 1
        face.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    return me


def poisson_disk(rng, radius, spacing, keep, tries=30, n_max=4000):
    pts, active = [], []
    grid, cell = {}, spacing / math.sqrt(2)

    def ok(p):
        gx, gy = int(p[0] // cell), int(p[1] // cell)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                q = grid.get((gx + dx, gy + dy))
                if q and (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < spacing ** 2:
                    return False
        return True

    start = (0.0, spacing * 0.3)
    pts.append(start); active.append(start); grid[(int(start[0] // cell), int(start[1] // cell))] = start
    while active and len(pts) < n_max:
        i = rng.randrange(len(active))
        base = active[i]
        for _ in range(tries):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(spacing, 2 * spacing)
            p = (base[0] + d * math.cos(a), base[1] + d * math.sin(a))
            if p[0] ** 2 + p[1] ** 2 <= radius ** 2 and ok(p):
                pts.append(p); active.append(p); grid[(int(p[0] // cell), int(p[1] // cell))] = p
                break
        else:
            active.pop(i)
    return [p for p in pts if keep(p)]


def jewel_mat(name, dark, light, sss_rgb, rough=0.05):
    """Arils / juice sacs: translucent, wet, every one its own shade (Object Info random)."""
    m, nt, b = mat(name)
    oi = node(nt, "ShaderNodeObjectInfo")
    nt.links.new(ramp(nt, oi.outputs["Random"], [(0.0, dark), (1.0, light)]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = 1.38
    sss(b, 1.0, sss_rgb, 0.006)
    b.inputs["Transmission Weight"].default_value = 0.25
    wet(nt, b, 1.0, 0.02)
    b.inputs["Specular IOR Level"].default_value = 0.65
    return m


def scatter(sc, parent, proto, pts, z_of, rng, scale_jit=0.18, radial=True, name="Bit"):
    """Linked copies of proto on the cap face (cap plane x=0, normal +X): each point (u,v) -> (z_of, u, v)."""
    objs = []
    for (u, v) in pts:
        o = bpy.data.objects.new(name, proto)
        sc.collection.objects.link(o)
        o.parent = parent
        o.location = (z_of(u, v), u, v)
        s = 1 + rng.uniform(-scale_jit, scale_jit)
        o.scale = (s * rng.uniform(0.85, 1.1), s, s)
        ang = math.atan2(v, u) if radial else rng.uniform(0, math.pi)
        o.rotation_euler = Euler((ang + rng.uniform(-0.35, 0.35), rng.uniform(-0.15, 0.15), rng.uniform(-0.2, 0.2)), "XYZ")
        objs.append(o)
    return objs


def ellipsoid(name, rx, ry, rz, m, sub=3, jitter=0.0, rng=None, cube=0.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        if cube:     # pressed against each other: arils are faceted, not round
            q = Vector((math.copysign(abs(p.x) ** 0.6, p.x), math.copysign(abs(p.y) ** 0.6, p.y), math.copysign(abs(p.z) ** 0.6, p.z)))
            p = p.lerp(q, cube)
        if jitter and rng:
            p *= 1 + rng.uniform(-jitter, jitter)
        v.co = Vector((p.x * ry, p.y * rx, p.z * rz))    # long axis along local Y (= radial on the cap)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return me


def rounded_cube_mesh(name, size, m, bevel=0.18, segs=4):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=size * bevel, segments=segs, affect="EDGES",
                    profile=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return me


# ------------------------------------------------------------------ option 1: pomegranate
def pomegranate_materials():
    m, nt, b = mat("PomSkin")
    tc = node(nt, "ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    big = noise(nt, vec, 18, 4, 0.55)
    nt.links.new(ramp(nt, big, [(0.25, (0.30, 0.015, 0.02)), (0.55, (0.55, 0.05, 0.04)), (0.85, (0.75, 0.32, 0.12))]),
                 b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.25
    sss(b, 0.15, (1.0, 0.25, 0.2), 0.003)
    n1 = bump(nt, b, noise(nt, vec, 140, 4, 0.6), 0.25, 0.0004)
    dots = node(nt, "ShaderNodeTexVoronoi", Scale=420.0)
    nt.links.new(vec, dots.inputs["Vector"])
    bump(nt, b, maprange(nt, dots.outputs["Distance"], 0.0, 0.25, 0.0, 1.0), 0.15, 0.0002, chain=n1)
    skin = m

    # cap: rind ring (thin red line + cream pith) outside, cream membrane between the arils inside
    m, nt, b = mat("PomCap")
    tc = node(nt, "ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    yy = node(nt, "ShaderNodeMath", _operation="MULTIPLY")
    nt.links.new(sep.outputs["Y"], yy.inputs[0]); nt.links.new(sep.outputs["Y"], yy.inputs[1])
    zz = node(nt, "ShaderNodeMath", _operation="MULTIPLY")
    nt.links.new(sep.outputs["Z"], zz.inputs[0]); nt.links.new(sep.outputs["Z"], zz.inputs[1])
    rr = node(nt, "ShaderNodeMath", _operation="ADD")
    nt.links.new(yy.outputs[0], rr.inputs[0]); nt.links.new(zz.outputs[0], rr.inputs[1])
    r = node(nt, "ShaderNodeMath", _operation="SQRT")
    nt.links.new(rr.outputs[0], r.inputs[0])
    # r in metres; the cap radius is about 0.039
    col = ramp(nt, r.outputs[0], [(0.0, (0.55, 0.30, 0.22)), (0.0355, (0.66, 0.46, 0.32)),
                                  (0.0375, (0.75, 0.6, 0.4)), (0.0385, (0.45, 0.04, 0.04))])
    mixn = noise(nt, vec, 200, 3, 0.5)
    mc = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    mc.inputs["Factor"].default_value = 0.25
    nt.links.new(col, mc.inputs[6]); nt.links.new(ramp(nt, mixn, [(0.3, (0.85, 0.8, 0.75)), (0.7, (1, 1, 1))]), mc.inputs[7])
    nt.links.new(mc.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    sss(b, 0.6, (1.0, 0.7, 0.45), 0.004)
    wet(nt, b, 0.5, 0.1, vec)
    bump(nt, b, noise(nt, vec, 260, 4, 0.6), 0.35, 0.0003)
    cap = m

    aril = jewel_mat("Aril", (0.36, 0.0, 0.025), (0.78, 0.03, 0.07), (1.0, 0.08, 0.1))
    crown = skin
    return skin, cap, aril, crown


def pomegranate_half(sc, name, R, skin, cap, aril_me, rng, crown=False):
    me = half_mesh(name, R, scale=(0.94, 1, 1), facets=6, facet_amt=0.018)
    me.materials.append(skin)
    me.materials.append(cap)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    if crown:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=0.0095, radius2=0.0068, depth=0.012)
        for v in bm.verts:
            if v.co.z > 0:
                a = math.atan2(v.co.y, v.co.x)
                if round(a / (2 * math.pi / 12)) % 2 == 0:
                    v.co.z += 0.006
                    v.co.x *= 1.35; v.co.y *= 1.35
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0012)
        cme = bpy.data.meshes.new("Crown")
        bm.to_mesh(cme)
        for p in cme.polygons:
            p.use_smooth = True
        cme.materials.append(skin)
        c = bpy.data.objects.new("Crown", cme)
        sc.collection.objects.link(c)
        c.parent = o
        c.location = (-R * 0.94 - 0.002, 0, 0)
        c.rotation_euler = (0, math.radians(-90), 0)
    # arils: chambers separated by 6 cream septa and a small core
    Rc = R * 0.985
    sept = [math.radians(30 + 60 * k + rng.uniform(-8, 8)) for k in range(6)]

    def keep(p):
        r = math.hypot(*p)
        if r > Rc - 0.0042 or r < 0.0035:
            return False
        for a in sept:
            d = abs(-math.sin(a) * p[0] + math.cos(a) * p[1])
            along = math.cos(a) * p[0] + math.sin(a) * p[1]
            if along > 0 and d < 0.0011:
                return False
        return True

    pts = poisson_disk(rng, Rc, 0.0056, keep)
    scatter(sc, o, aril_me, pts, lambda u, v: 0.0008 + rng.uniform(-0.0005, 0.0005), rng, name="Aril")
    return o, len(pts)


def option1(sc):
    rng = random.Random(35)
    world(sc, 0.55)
    backdrop(sc, 0.55)
    skin, cap, aril, _ = pomegranate_materials()
    aril_me = ellipsoid("ArilMe", 0.0042, 0.0028, 0.003, aril, sub=3, cube=0.35)
    R = 0.04
    gap = 0.014
    turn = math.radians(42)
    L, n1 = pomegranate_half(sc, "PomL", R, skin, cap, aril_me, rng, crown=False)
    Rh, n2 = pomegranate_half(sc, "PomR", R, skin, cap, aril_me, rng, crown=True)
    # left half: cap faces +X, turned toward camera (-Y); right half: mirrored (cap faces -X), turned too
    L.location = (-gap, 0, 0)
    L.rotation_euler = (math.radians(-8), 0, -turn)
    Rh.location = (gap, 0.004, 0.003)
    Rh.rotation_euler = (math.radians(6), 0, math.pi + turn)
    # floating aril cubes leaving the cut, up and to the left, shrinking
    cube_m = jewel_mat("CubeJewel", (0.42, 0.0, 0.03), (0.7, 0.025, 0.06), (1.0, 0.08, 0.1), rough=0.04)
    path = [(-0.004, -0.012, 0.030, 0.0068), (-0.016, -0.016, 0.043, 0.0052), (-0.03, -0.012, 0.052, 0.0040),
            (-0.043, -0.008, 0.058, 0.0030), (-0.052, -0.006, 0.061, 0.0022)]
    for i, (x, y, z, s) in enumerate(path):
        cme = rounded_cube_mesh(f"Cube{i}", s, cube_m, 0.14)
        c = bpy.data.objects.new(f"Cube{i}", cme)
        sc.collection.objects.link(c)
        c.location = (x, y, z)
        c.rotation_euler = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))
    # knife: diagonal top-right (handle) -> bottom-left (tip), passing in front of the gap, flat to camera
    k = knife(sc)
    k.scale = (0.8, 0.8, 0.8)
    # local +X (tip) -> world down-left; flat faces the camera; sits behind the halves, in the gap
    k.rotation_euler = Euler((0, math.radians(38), math.radians(180)), "XYZ")
    k.location = (0.062, 0.026, 0.05)
    card(sc, "SteelCard", (-0.1, -0.7, 0.35), (0, 0, 0), 0.25, 0.9, 6.0)
    card(sc, "SteelCard2", (0.25, -0.5, -0.1), (0, 0, 0), 0.15, 0.6, 2.0, (1.0, 0.85, 0.7))
    cam = camera(sc, (-0.004, -0.54, 0.08), (-0.004, 0.0, 0.008), lens=85, dof=0.54, fstop=8)
    area(sc, "Key", (-0.35, -0.3, 0.45), (0, 0, 0), 55, 0.35)
    area(sc, "Rim", (0.25, 0.35, 0.22), (0, 0, 0.01), 40, 0.18, color=(1.0, 0.9, 0.8))
    area(sc, "Rim2", (-0.3, 0.3, 0.1), (0, 0, 0.0), 18, 0.15, color=(1.0, 0.85, 0.75))
    area(sc, "Fill", (0.3, -0.4, -0.05), (0, 0, 0), 6, 0.4, color=(0.85, 0.9, 1.0))
    spot(sc, "Glow", (0.0, -0.1, 0.25), (0.0, 0.55, 0.0), 30, (1.0, 0.62, 0.38), 50, 1.0, 0.1)
    return f"{n1 + n2} arils"


# ------------------------------------------------------------------ option 2: mango cubes
def mango_mat():
    m, nt, b = mat("MangoFlesh")
    tc = node(nt, "ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    fib = noise(nt, vec, 260, 5, 0.6, stretch=(1.0, 0.08, 1.0))          # fibres
    blot = noise(nt, vec, 35, 3, 0.5)
    c1 = ramp(nt, blot, [(0.3, (1.0, 0.30, 0.0)), (0.7, (1.0, 0.50, 0.0))])
    c2 = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    c2.inputs["Factor"].default_value = 0.3
    nt.links.new(c1, c2.inputs[6])
    nt.links.new(ramp(nt, fib, [(0.35, (1.0, 0.75, 0.45)), (0.65, (1, 1, 1))]), c2.inputs[7])     # fibres a deeper orange, not grey
    nt.links.new(c2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.22
    sss(b, 0.25, (1.0, 0.35, 0.0), 0.002)
    b.inputs["Specular Tint"].default_value = (1.0, 0.7, 0.4, 1)
    wet(nt, b, 1.0, 0.03)
    n1 = bump(nt, b, fib, 0.25, 0.00025)
    return m


def dust_mat():
    m, nt, b = mat("Dust")
    oi = node(nt, "ShaderNodeObjectInfo")
    nt.links.new(ramp(nt, oi.outputs["Random"], [(0, (1.0, 0.45, 0.05)), (1, (1.0, 0.72, 0.25))]), b.inputs["Base Color"])
    nt.links.new(ramp(nt, oi.outputs["Random"], [(0, (1.0, 0.45, 0.05)), (1, (1.0, 0.72, 0.25))]), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 6.0
    b.inputs["Roughness"].default_value = 0.3
    return m


def option2(sc):
    rng = random.Random(64)
    world(sc, 0.6)
    backdrop(sc, 1.0, (0.02, 0.017, 0.014))
    mango = mango_mat()
    dust = dust_mat()
    S0 = 0.04
    card(sc, "Softbox", (-0.18, -0.55, 0.3), (0, 0, 0), 0.2, 0.2, 10.0, gradient=False)
    card(sc, "Strip", (0.3, -0.2, 0.05), (0, 0, 0), 0.03, 0.4, 6.0)
    main = bpy.data.objects.new("Main", rounded_cube_mesh("MainMe", S0, mango, 0.09, 5))
    sc.collection.objects.link(main)
    main.rotation_euler = (math.radians(28), math.radians(-18), math.radians(36))
    # two spiral arms (an infinity of halvings): size halves every ~third of a turn; the last ones are glowing dust
    meshes = {}
    n = 0
    for arm in (0, 1):
        th0 = arm * math.pi + 0.5
        pts, t, last = [], 0.0, None
        while t <= 1.0:                       # walk the spiral; a new cube only once the last one is cleared
            th = th0 + t * 2.3 * math.pi
            r = 0.034 + 0.07 * t ** 0.9
            s = S0 * 0.4 * (0.5 ** (t * 4.6))
            x, z = r * math.cos(th), r * math.sin(th)
            if last is None or math.hypot(x - last[0], z - last[1]) > max(1.5 * s, 0.0016):
                pts.append((t, th, r, s, x, z)); last = (x, z)
            t += 0.0015
        for (t, th, r, s, x, z) in pts:
            y = 0.015 * math.sin(th * 1.3) - 0.01 * t
            glow = t > 0.62
            key = ("d" if glow else "c", round(s, 4))
            if key not in meshes:
                if glow:
                    bm = bmesh.new()
                    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s * 0.45)
                    me = bpy.data.meshes.new("DustMe")
                    bm.to_mesh(me)
                    me.materials.append(dust)
                else:
                    me = rounded_cube_mesh("SmallMe", s, mango, 0.12, 3)
                meshes[key] = me
            o = bpy.data.objects.new("Bit", meshes[key])
            sc.collection.objects.link(o)
            jit = 0.004 * t
            o.location = (x + rng.uniform(-jit, jit), y, z + rng.uniform(-jit, jit))
            o.rotation_euler = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))
            n += 1
            if glow and rng.random() < 0.8:          # extra fine dust around the tail
                for _ in range(2):
                    d = bpy.data.objects.new("Dust", meshes[key])
                    sc.collection.objects.link(d)
                    d.location = (x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.005, 0.005), z + rng.uniform(-0.006, 0.006))
                    d.scale = [rng.uniform(0.3, 0.8)] * 3
                    n += 1
    camera(sc, (0.0, -0.5, 0.015), (0.0, 0.0, 0.0), lens=85, dof=0.5, fstop=5.6)   # cube big enough to read at 48 px
    area(sc, "Key", (-0.35, -0.32, 0.42), (0, 0, 0), 90, 0.35)
    area(sc, "Rim", (0.3, 0.35, 0.25), (0, 0, 0), 45, 0.2, color=(1.0, 0.88, 0.75))
    area(sc, "Rim2", (-0.3, 0.3, -0.15), (0, 0, 0), 25, 0.2, color=(1.0, 0.8, 0.6))
    area(sc, "Fill", (0.35, -0.4, -0.1), (0, 0, 0), 5, 0.4, color=(0.85, 0.9, 1.0))
    spot(sc, "Glow", (0.0, 0.3, 0.3), (0.0, 1.0, 0.0), 60, (1.0, 0.55, 0.25), 45, 1.0, 0.1)
    return f"{n} cubes and dust"


# ------------------------------------------------------------------ option 3: blood orange + knife
def blood_orange_materials():
    m, nt, b = mat("OrangePeel")
    tc = node(nt, "ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    blush = noise(nt, vec, 14, 3, 0.5)
    nt.links.new(ramp(nt, blush, [(0.3, (0.75, 0.22, 0.02)), (0.6, (0.62, 0.08, 0.02)), (0.85, (0.38, 0.03, 0.02))]),
                 b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.18
    sss(b, 0.2, (1.0, 0.4, 0.1), 0.003)
    pores = node(nt, "ShaderNodeTexVoronoi", Scale=900.0)
    nt.links.new(vec, pores.inputs["Vector"])
    bump(nt, b, maprange(nt, pores.outputs["Distance"], 0.0, 0.5, 0.0, 1.0), 0.35, 0.0003)
    peel = m

    m, nt, b = mat("OrangeCap")
    tc = node(nt, "ShaderNodeTexCoord")
    vec = tc.outputs["Object"]
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    ln = node(nt, "ShaderNodeVectorMath", _operation="LENGTH")
    cmb = node(nt, "ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], cmb.inputs["Y"]); nt.links.new(sep.outputs["Z"], cmb.inputs["Z"])
    nt.links.new(cmb.outputs["Vector"], ln.inputs[0])
    pith = noise(nt, vec, 300, 4, 0.6)
    col = ramp(nt, ln.outputs["Value"], [(0.0, (0.85, 0.72, 0.6)), (0.004, (0.4, 0.02, 0.02)),
                                         (0.0315, (0.4, 0.02, 0.02)), (0.0325, (0.93, 0.82, 0.62)),
                                         (0.0368, (0.88, 0.70, 0.45)), (0.0375, (0.75, 0.25, 0.03))])
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    sss(b, 0.6, (1.0, 0.75, 0.5), 0.003)
    bump(nt, b, pith, 0.5, 0.0004)
    cap = m

    sac = jewel_mat("Sac", (0.22, 0.0, 0.008), (0.5, 0.012, 0.015), (1.0, 0.06, 0.04), rough=0.06)
    memb = jewel_mat("Membrane", (0.85, 0.7, 0.6), (0.95, 0.82, 0.7), (1.0, 0.8, 0.6), rough=0.2)
    return peel, cap, sac, memb


def orange_half(sc, name, R, peel, cap, sac_me, memb_me, rng, segs=10):
    me = half_mesh(name, R, scale=(0.96, 1, 1))
    me.materials.append(peel)
    me.materials.append(cap)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    Rf = 0.0312          # flesh radius (inside the pith ring)
    off = rng.uniform(0, 1)
    walls = [2 * math.pi * (k + off) / segs for k in range(segs)]

    def keep(p):
        r = math.hypot(*p)
        if r > Rf - 0.0008 or r < 0.0045:
            return False
        for a in walls:
            d = abs(-math.sin(a) * p[0] + math.cos(a) * p[1])
            along = math.cos(a) * p[0] + math.sin(a) * p[1]
            if along > 0 and d < 0.0007:
                return False
        return True

    pts = poisson_disk(rng, Rf, 0.0021, keep)
    scatter(sc, o, sac_me, pts, lambda u, v: 0.0001 + rng.uniform(-0.0003, 0.0002), rng, 0.25, name="Sac")
    # segment walls: thin pale membranes standing slightly proud
    for a in walls:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        L0, L1 = 0.0045, Rf - 0.0005
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.0012, (L0 + L1) / 2 + v.co.y * (L1 - L0), v.co.z * 0.0006))
        wme = bpy.data.meshes.new("Wall")
        bm.to_mesh(wme)
        wme.materials.append(memb_me)
        w = bpy.data.objects.new("SegWall", wme)
        sc.collection.objects.link(w)
        w.parent = o
        w.rotation_euler = (a - math.pi / 2, 0, 0)
        w.location = (0.0003, 0, 0)
        mod = w.modifiers.new("Bevel", "BEVEL"); mod.width = 0.00025; mod.segments = 2
    return o, len(pts)


def option3(sc):
    rng = random.Random(82)
    world(sc, 0.45)
    backdrop(sc, 0.55)
    z0 = -0.034
    ground(sc, z0, (0.004, 0.0035, 0.003), 0.75)   # matte: a glossy slate threw a grey glare into the circle
    peel, cap, sac, memb = blood_orange_materials()
    sac_me = ellipsoid("SacMe", 0.0016, 0.0009, 0.0009, sac, sub=2, cube=0.25)
    R = 0.0375
    A, na = orange_half(sc, "OrL", R, peel, cap, sac_me, memb, rng)
    B, nb = orange_half(sc, "OrR", R, peel, cap, sac_me, memb, rng)
    # the halves fell open either side of the blade: each lies on its dome, cut face tipped up and toward camera
    A.rotation_euler = Euler((0, math.radians(-38), math.radians(-35)), "XYZ")
    A.location = (-0.041, 0.004, z0 + 0.0305)
    B.rotation_euler = Euler((0, math.radians(-38), math.radians(180 + 35)), "XYZ")
    B.location = (0.041, 0.004, z0 + 0.0305)
    # knife upright, tip in the slate between the halves, blade turned 28 deg so the flat catches the mint strip
    k = knife(sc, L=0.21, H=0.048)
    # tip straight down into the slate, spine toward the back, flat turned 50 deg toward the camera
    M = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0)))          # columns: local X->-Z, Y->-X, Z->+Y
    k.matrix_world = (Matrix.Rotation(math.radians(32), 4, "Z") @ M.to_4x4())
    k.scale = (0.6, 0.6, 0.6)
    k.location = (0.0, 0.006, z0 + 0.6 * 0.21 - 0.004)
    camera(sc, (0.0, -0.47, 0.26), (0.0, 0.0, 0.03), lens=75, dof=0.52, fstop=8)
    # a vertical blade mirrors what is low and to the left of it: put a warm softbox and a thin mint strip there
    card(sc, "SteelCard", (-0.42, -0.02, 0.04), (0, 0.006, 0.07), 0.14, 0.45, 5.0)
    card(sc, "MintStrip", (-0.38, -0.2, 0.04), (0, 0.006, 0.07), 0.008, 0.5, 40.0, MINT, gradient=False)
    card(sc, "MintEdge", (0.3, -0.25, 0.25), (0, 0.006, 0.07), 0.01, 0.5, 40.0, MINT, gradient=False)
    card(sc, "MintBack", (0.1, 0.35, 0.2), (0, 0.006, 0.07), 0.01, 0.5, 40.0, MINT, gradient=False)
    card(sc, "WhiteCard", (-0.42, 0.12, 0.04), (0, 0.006, 0.07), 0.12, 0.45, 4.0)
    area(sc, "Key", (-0.32, -0.3, 0.45), (0, 0, 0), 60, 0.35)
    area(sc, "Rim", (0.12, 0.3, 0.25), (0, 0, 0.0), 30, 0.12, color=(1.0, 0.88, 0.78), spread=25)
    area(sc, "Fill", (0.35, -0.4, 0.0), (0, 0, 0), 6, 0.4, color=(0.85, 0.9, 1.0))
    # mint strip lights: only the knife sees them (light linking), so the steel carries a thin mint rim
    mints = [area(sc, "MintL", (-0.16, 0.12, 0.1), (0, 0.006, 0.1), 30, 0.012, color=MINT, size_y=0.5),
             area(sc, "MintR", (0.12, -0.2, 0.1), (0, 0.006, 0.1), 14, 0.01, color=MINT, size_y=0.5)]
    kc = bpy.data.collections.new("KnifeOnly")
    for o in [k] + list(k.children_recursive):
        kc.objects.link(o)
    for ml in mints:
        ml.light_linking.receiver_collection = kc
    return f"{na + nb} juice sacs"


# ------------------------------------------------------------------ main
sc = reset()
info = {1: option1, 2: option2, 3: option3}[OPT](sc)
sc.render.filepath = OUT
import time
t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f"[avatar] option {OPT}: {info}; {time.time() - t0:.0f} s render -> {OUT}", flush=True)
