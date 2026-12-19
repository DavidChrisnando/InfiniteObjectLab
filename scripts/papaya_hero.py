"""
Papaya hero still (19 Dec 2026, ChatGPT's PR #1 review 04:13 UTC): ONE full-resolution first-cut beauty still
before any more animation. Runs inside rounds.py --stills when STILL_HOOK=papaya_hero is set (opt-in, no other
recipe is touched), at a frame where round 1's halves have settled (frame 44: round 1 ends at 45). The physics
and the settled transforms are exactly the pipeline's; nothing here changes the cut plan or the falls.

Renders, all 1080 x 1920, same camera and framing:
  A_eevee_current.png   the pilot3 look as the pipeline renders it (baseline)
  B_eevee_hero.png      the asset upgrade below, Eevee (production engine, 24 samples)
  C_cycles_hero.png     the same scene in Cycles (HERO_CYCLES_SAMPLES, default 160, denoised), as a reference

Asset upgrade (render-only, this still):
  1. Seated seed geometry on the two round-1 cut faces: small wrinkled glossy seeds (about 1.6 x 1.3 mm, 0.9 mm
     tall) placed in the chamber field (the same q field as the shader, materials.papaya_q_np), each sunk about
     40% into the face so it reads as seated, each wrapped in a thin clear gel sac (sarcotesta). Never added
     to CUBES or the physics; only for the halves on screen.
  2. Cut face: the chamber gets a tan membrane and a gentle recess (shader already), the flesh a richer orange
     (saturation up, SSS halved so it does not wash out), the painted seed dots are kept underneath as shadow.
  3. Skin: less plastic: roughness +0.12, coat 0.15 -> 0.04, base specular 0.5 -> 0.35, fine pore bump.
  4. Light: the hard spot pool at 45%, a broad soft side key (0.45 m area light from the front left), a dim
     large fill from the right; the knife's reflection card unchanged.
"""
import math
import os
import random
import resource
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector, Matrix


def _log(msg):
    print(f"[hero] {msg}", flush=True)


def _render(scene, path):
    t = time.perf_counter()
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    dt = time.perf_counter() - t
    mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9    # bytes on macOS
    _log(f"{os.path.basename(path)}: {dt:.1f} s, peak memory {mem:.2f} GB")
    return dt


def _bsdf(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _add_to_input(nt, sock, add, mul=1.0):
    """sock := sock * mul + add, whether it is linked or a plain value."""
    if sock.is_linked:
        src = sock.links[0].from_socket
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(src, m.inputs[0])
        m.inputs[1].default_value = mul
        m.inputs[2].default_value = add
        nt.links.new(m.outputs[0], sock)
    else:
        sock.default_value = sock.default_value * mul + add


# ------------------------------------------------------------------ seeds
def _seed_mesh():
    """One seed: a slightly flattened, wrinkled ellipsoid (1.6 x 1.3 x 0.9 mm), plus its gel sac."""
    me = bpy.data.meshes.new("HeroSeed")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    rng = np.random.default_rng(7)
    for v in bm.verts:
        n = v.co.normalized()
        wr = 1.0 + 0.09 * math.sin(9 * math.atan2(n.y, n.x) + 3 * n.z) + 0.04 * rng.standard_normal()
        v.co = Vector((n.x * 0.80e-3 * wr, n.y * 0.65e-3 * wr, n.z * 0.45e-3 * wr))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    sac = bpy.data.meshes.new("HeroSeedSac")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        v.co = Vector((n.x * 1.0e-3, n.y * 0.85e-3, n.z * 0.62e-3))
    bm.to_mesh(sac)
    bm.free()
    for p in sac.polygons:
        p.use_smooth = True
    return me, sac


def _seed_materials():
    seed = bpy.data.materials.new("HeroSeed")
    seed.use_nodes = True
    nt = seed.node_tree
    b = _bsdf(seed)
    b.inputs["Base Color"].default_value = (0.012, 0.008, 0.005, 1)
    b.inputs["Roughness"].default_value = 0.30
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2500.0          # wrinkles ~0.4 mm (object space is metres)
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.00008
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    sac = bpy.data.materials.new("HeroSeedSac")
    sac.use_nodes = True
    s = _bsdf(sac)
    s.inputs["Base Color"].default_value = (0.55, 0.35, 0.20, 1)
    s.inputs["Roughness"].default_value = 0.08
    s.inputs["Transmission Weight"].default_value = 0.92
    s.inputs["IOR"].default_value = 1.34
    s.inputs["Alpha"].default_value = 0.55
    if hasattr(sac, "surface_render_method"):
        sac.surface_render_method = "BLENDED"           # Eevee: see the seed through its sac
    return seed, sac


def place_seeds(recipe, frame, spacing_mm=2.1, q_max=0.80, seat=0.40, seed_cap=140):
    """Seeds on round 1's cut faces at this frame, from the pipeline's own mesh and rest attribute."""
    import materials
    obj = bpy.data.objects.get("Round1")
    if obj is None:
        _log("no Round1 object: no seeds")
        return 0
    g = recipe["material"]["inside"]["papaya_chamber"]
    me = obj.data
    inside_idx = [i for i, m in enumerate(me.materials) if m and m.name.endswith("Inside")]
    rest = me.attributes.get("rest")
    if not inside_idx or rest is None:
        _log("no inside material or rest attribute: no seeds")
        return 0
    n = len(me.vertices)
    R = np.empty(n * 3)
    rest.data.foreach_get("vector", R)
    R = R.reshape(n, 3)
    Wm = obj.matrix_world
    me.calc_loop_triangles()
    tris = [t for t in me.loop_triangles if t.material_index in inside_idx]
    if not tris:
        _log("no cut-face triangles at this frame")
        return 0
    V = np.array([(Wm @ v.co)[:] for v in me.vertices])
    T = np.array([t.vertices[:] for t in tris])
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    cr = np.cross(b - a, c - a)
    area = np.linalg.norm(cr, axis=1) / 2
    nrm = cr / np.maximum(2 * area, 1e-12)[:, None]
    # flip normals that point into the piece (cut faces must face out of the half): use each triangle's
    # rest-space centre vs the chamber centre is not enough, so use the loop-triangle normal (Blender keeps
    # the caps outward) as the reference
    tn = np.array([(Wm.to_3x3() @ Vector(t.normal)).normalized()[:] for t in tris])
    nrm = np.where((np.sum(nrm * tn, axis=1) < 0)[:, None], -nrm, nrm)
    rng = np.random.default_rng(19)
    K = 60000
    pick = rng.choice(len(tris), size=K, p=area / area.sum())
    r1, r2 = rng.random(K), rng.random(K)
    s = np.sqrt(r1)
    w0, w1, w2 = 1 - s, s * (1 - r2), s * r2
    P = w0[:, None] * a[pick] + w1[:, None] * b[pick] + w2[:, None] * c[pick]
    Rp = w0[:, None] * R[T[pick, 0]] + w1[:, None] * R[T[pick, 1]] + w2[:, None] * R[T[pick, 2]]
    q = materials.papaya_q_np(Rp, g)
    keep = q < q_max
    P, Nn, Rp, q = P[keep], nrm[pick][keep], Rp[keep], q[keep]
    order = rng.permutation(len(P))
    chosen = []
    C = np.empty((0, 3))
    sp = spacing_mm / 1000
    for i in order:                     # dart throwing: no two seeds closer than spacing
        p = P[i]
        if len(C) == 0 or np.min(np.linalg.norm(C - p, axis=1)) >= sp:
            chosen.append(i)
            C = np.vstack([C, p])
            if len(chosen) >= seed_cap:
                break
    seed_me, sac_me = _seed_mesh()
    seed_mat, sac_mat = _seed_materials()
    seed_me.materials.append(seed_mat)
    sac_me.materials.append(sac_mat)
    col = bpy.data.collections.new("HeroSeeds")
    bpy.context.scene.collection.children.link(col)
    for k, i in enumerate(chosen):
        nz = Vector(Nn[i]).normalized()
        yaw = rng.random() * 2 * math.pi
        rot = nz.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(yaw, 4, "Z")
        sc = 0.85 + 0.35 * rng.random()
        # seated: the centre sits below the face so about 60% of the seed's height shows
        loc = Vector(P[i]) - nz * (seat * 0.45e-3 * sc)
        for me_, nm in ((seed_me, "Seed"), (sac_me, "Sac")):
            o = bpy.data.objects.new(f"Hero{nm}{k:03d}", me_)
            o.matrix_world = Matrix.Translation(loc) @ rot @ Matrix.Scale(sc, 4)
            col.objects.link(o)
    _log(f"{len(chosen)} seated seeds on {len(tris)} cut-face triangles (q < {q_max}, {spacing_mm} mm apart)")
    return len(chosen)


# ------------------------------------------------------------------ materials and light
def upgrade_materials():
    for m in bpy.data.materials:
        if not (m.use_nodes and m.name.startswith("R1_")):
            continue
        b = _bsdf(m)
        if b is None:
            continue
        nt = m.node_tree
        if m.name.endswith("Skin"):
            _add_to_input(nt, b.inputs["Roughness"], 0.12)
            b.inputs["Coat Weight"].default_value = 0.04
            b.inputs["Coat Roughness"].default_value = 0.35
            b.inputs["Specular IOR Level"].default_value = 0.35
            _log(f"{m.name}: roughness +0.12, coat 0.04, specular 0.35")
        elif m.name.endswith("Inside"):
            bc = b.inputs["Base Color"]
            if bc.is_linked:
                hs = nt.nodes.new("ShaderNodeHueSaturation")
                hs.inputs["Saturation"].default_value = 1.25
                hs.inputs["Value"].default_value = 0.92
                nt.links.new(bc.links[0].from_socket, hs.inputs["Color"])
                nt.links.new(hs.outputs["Color"], bc)
            _add_to_input(nt, b.inputs["Subsurface Weight"], 0.0, 0.5)
            _log(f"{m.name}: flesh saturation x1.25, value x0.92, SSS weight x0.5")


def upgrade_light(scene):
    spot = bpy.data.objects.get("Spot")
    if spot is not None:
        spot.data.energy *= 0.45
    key = bpy.data.lights.new("HeroSideKey", "AREA")
    key.energy, key.size, key.color = 9.0, 0.45, (1.0, 0.93, 0.84)
    ko = bpy.data.objects.new("HeroSideKey", key)
    ko.location = (-0.30, -0.22, 0.26)
    ko.rotation_euler = (-ko.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ko)
    fill = bpy.data.lights.new("HeroFill", "AREA")
    fill.energy, fill.size, fill.color = 2.0, 0.6, (0.92, 0.95, 1.0)
    fo = bpy.data.objects.new("HeroFill", fill)
    fo.location = (0.35, -0.30, 0.18)
    fo.rotation_euler = (-fo.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(fo)
    _log(f"spot x0.45 ({spot.data.energy:.1f} W), soft side key 9 W 0.45 m, fill 2 W 0.6 m" if spot else "no Spot light found")


# ------------------------------------------------------------------ entry point (rounds.py)
def run(scene, frame, out_dir, recipe):
    t0 = time.perf_counter()
    os.makedirs(out_dir, exist_ok=True)
    times = {}
    times["A"] = _render(scene, os.path.join(out_dir, "A_eevee_current.png"))
    n = place_seeds(recipe, frame)
    upgrade_materials()
    upgrade_light(scene)
    times["B"] = _render(scene, os.path.join(out_dir, "B_eevee_hero.png"))
    if os.environ.get("HERO_CYCLES", "1") != "0":
        eng = scene.render.engine
        scene.render.engine = "CYCLES"
        cy = scene.cycles
        cy.samples = int(os.environ.get("HERO_CYCLES_SAMPLES", "160"))
        cy.use_denoising = True
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = True
            cy.device = "GPU"
        except Exception as e:                   # CPU still works, just slower
            _log(f"GPU not available ({e}); Cycles on CPU")
        times["C"] = _render(scene, os.path.join(out_dir, "C_cycles_hero.png"))
        scene.render.engine = eng
    _log(f"frame {frame}: {n} seeds; times {', '.join(f'{k} {v:.0f} s' for k, v in times.items())}; "
         f"total {time.perf_counter() - t0:.0f} s")
