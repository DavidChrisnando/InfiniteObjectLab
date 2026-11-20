"""
Heaps for the fine rounds (4 = grainy mound, 5 = fine mound, 6 = soft powder).

Past round 3 the cubes are smaller than a pixel or two, so they are not built as real
pieces (round 6 would be 32 million). Instead (DECISIONS.md, 21 Nov 2026):
  * the heap is one soft, slightly lumpy mound mesh with the bar's volume (plus a little
    for the air between grains), its footprint a bit longer than wide, like a bar that
    slumped where it stood;
  * its surface is a grain texture at the round's real cube size, coloured in the soap's
    own proportions (about 54% mint core, 31% cream, 15% pink shell by volume), with
    larger patches where one colour clusters, the way layers stay together in a collapse;
  * rounds 4 and 5 also get loose grains scattered over it (instanced little cubes at the
    round's cube size), and round 6 a fine dust that catches the light.
The CUBES count still comes from the cutting plan (rounds_plan.py), never from this drawing.

render_heap() is called by rounds.py with --heaps.
"""

import bpy
import bmesh
import math
import os
import numpy as np

# colour shares by volume (shell, cream, mint), measured from the recipe's layers
SHARES = (0.15, 0.31, 0.54)
LOOKS = {   # grain size on screen, how many loose grains, mound bulk, texture softness
    4: {"loose_per_mm2": 1.6, "bulk": 1.25, "bump": 0.55, "sheen": 0.25, "lumps": 0.07},
    5: {"loose_per_mm2": 1.2, "bulk": 1.30, "bump": 0.40, "sheen": 0.45, "lumps": 0.06},
    6: {"loose_per_mm2": 0.0, "bulk": 1.35, "bump": 0.22, "sheen": 0.70, "lumps": 0.05},
}


def _noise2(x, y, seed, octaves=4, base=1.0):
    """Smooth value noise in numpy (no Blender needed): sum of a few random sine waves per octave."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(x)
    amp, freq = 1.0, base
    for _ in range(octaves):
        for _ in range(3):
            ang = rng.uniform(0, math.pi)
            ph = rng.uniform(0, 2 * math.pi)
            out += amp * np.sin(freq * (x * math.cos(ang) + y * math.sin(ang)) + ph) / 3
        amp *= 0.5
        freq *= 2.1
    return out


def mound_mesh(name, volume, seed, lumps):
    """A soft heap: rounded top, flaring skirt, slightly uneven outline and surface."""
    p = 1.4                                    # profile h = H0 (1 - r^2)^p
    ratio = 1.12                               # footprint length / width
    slope = 0.75                               # height / length radius (powder piles steeply, ~37 deg)
    # V = pi a b H0 / (p + 1) with b = a / ratio, H0 = slope a
    a = (volume * (p + 1) * ratio / (math.pi * slope)) ** (1 / 3)
    b, H0 = a / ratio, slope * a
    step = 0.0003
    xs = np.arange(-a * 1.15, a * 1.15 + step, step)
    ys = np.arange(-b * 1.15, b * 1.15 + step, step)
    X, Y = np.meshgrid(xs, ys)
    ang = np.arctan2(Y / b, X / a)
    edge = (1 + 0.07 * _noise2(np.cos(ang) * 3, np.sin(ang) * 3, seed, 3)       # uneven outline
            + 0.025 * _noise2(np.cos(ang) * 14, np.sin(ang) * 14, seed + 3, 2))  # ragged at small scale
    r2 = ((X / a) ** 2 + (Y / b) ** 2) / edge ** 2
    h = H0 * np.clip(1 - r2, 0, None) ** p
    bumps = lumps * H0 * _noise2(X * 90, Y * 90, seed + 1, 4) + 0.012 * H0 * _noise2(X * 600, Y * 600, seed + 2, 3)
    h = np.where(h > 0, np.clip(h + bumps * np.clip(h / (0.25 * H0), 0, 1), 0.00005, None), 0)
    # a thin dusting around the foot, so the heap fades into the board instead of a hard rim
    rr = np.sqrt(r2)
    foot = 0.0007 * np.clip((1.16 - rr) / 0.16, 0, 1) ** 2 * (0.6 + 0.4 * _noise2(X * 400, Y * 400, seed + 4, 2))
    h = np.maximum(h, np.where(rr < 1.16, foot, 0))
    ny, nx = h.shape
    verts = np.stack([X, Y, h], axis=-1).reshape(-1, 3)
    idx = np.arange(nx * ny).reshape(ny, nx)
    keep = (h[:-1, :-1] > 0) | (h[1:, :-1] > 0) | (h[:-1, 1:] > 0) | (h[1:, 1:] > 0)
    a0, a1, b1, b0 = idx[:-1, :-1][keep], idx[:-1, 1:][keep], idx[1:, 1:][keep], idx[1:, :-1][keep]
    faces = np.stack([a0, a1, b1, b0], axis=1)
    used = np.unique(faces)
    remap = -np.ones(len(verts), dtype=np.int64)
    remap[used] = np.arange(len(used))
    verts = verts[used]
    verts[:, 2] = np.maximum(verts[:, 2], 0.00004)              # never below the board
    faces = remap[faces]
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.update()
    return mesh, (a, b, H0)


def _layer_colors(recipe):
    layers = recipe["material"]["inside"]["layers"]       # shell, cream, core
    return [tuple(l["color"]) for l in layers]


def powder_material(name, recipe, grain, look, use_instancer=False):
    """Grain-by-grain colour in the soap's proportions, clustered in soft patches,
    with a soft sheen and the odd sparkling grain."""
    shell, cream, mint = _layer_colors(recipe)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Sheen Weight"].default_value = look["sheen"]
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
    b.inputs["Subsurface Scale"].default_value = 0.1
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*shell, 1)
    e[1].position, e[1].color = SHARES[0], (*cream, 1)
    e.new(SHARES[0] + SHARES[1]).color = (*mint, 1)
    if use_instancer:
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_type = "INSTANCER"
        attr.attribute_name = "gcol"
        pick = attr.outputs["Fac"]
        bump_src = None
    else:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.inputs["Scale"].default_value = 1.0 / grain
        vor.inputs["Randomness"].default_value = 1.0
        nt.links.new(coord.outputs["Object"], vor.inputs["Vector"])
        # patches: low-frequency noise shifts which colour a grain is likely to be
        patch = nt.nodes.new("ShaderNodeTexNoise")
        patch.inputs["Scale"].default_value = 60.0
        patch.inputs["Detail"].default_value = 3.0
        nt.links.new(coord.outputs["Object"], patch.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation = "MULTIPLY_ADD"
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = 0.5
        nt.links.new(patch.outputs["Fac"], sub.inputs[0])
        nt.links.new(sub.outputs[0], mix.inputs[0])
        mix.inputs[1].default_value = 0.7
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vor.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[0], mix.inputs[2])
        wrap = nt.nodes.new("ShaderNodeMath")
        wrap.operation = "WRAP"
        wrap.inputs[1].default_value = 1.0
        wrap.inputs[2].default_value = 0.0
        nt.links.new(mix.outputs[0], wrap.inputs[0])
        pick = wrap.outputs[0]
        bump_src = vor.outputs["Distance"]
        # sparkle: about 1 grain in 40 is glossy and catches the light
        glint = nt.nodes.new("ShaderNodeMath")
        glint.operation = "GREATER_THAN"
        glint.inputs[1].default_value = 0.975
        nt.links.new(sep.outputs[1], glint.inputs[0])
        rough = nt.nodes.new("ShaderNodeMapRange")
        rough.inputs["To Min"].default_value = 0.78
        rough.inputs["To Max"].default_value = 0.18
        nt.links.new(glint.outputs[0], rough.inputs["Value"])
        nt.links.new(rough.outputs["Result"], b.inputs["Roughness"])
    nt.links.new(pick, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if bump_src is not None:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = look["bump"]
        bump.inputs["Distance"].default_value = grain * 0.6
        nt.links.new(bump_src, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def _sock(sockets, name):
    """The visible socket called name. Random Value keeps hidden copies of its sockets
    for each data type, so a plain sockets[name] can pick the wrong (hidden) one."""
    for s in sockets:
        if s.name == name and s.enabled:
            return s
    raise KeyError(f"no visible socket {name!r}")


def scatter_grains(obj, grain_dims, density_per_m2, material, seed):
    """Loose grains on the heap: little cubes of the round's size, tumbled at random."""
    ng = bpy.data.node_groups.new("LooseGrains", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    L = ng.links
    gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = density_per_m2
    dist.inputs["Seed"].default_value = seed
    cube = N.new("GeometryNodeMeshCube")
    cube.inputs["Size"].default_value = grain_dims
    inst = N.new("GeometryNodeInstanceOnPoints")
    rrot = N.new("FunctionNodeRandomValue")
    rrot.data_type = "FLOAT_VECTOR"
    _sock(rrot.inputs, "Max").default_value = (6.283, 6.283, 6.283)
    rsc = N.new("FunctionNodeRandomValue")
    rsc.data_type = "FLOAT"
    _sock(rsc.inputs, "Min").default_value = 0.7
    _sock(rsc.inputs, "Max").default_value = 1.15
    rcol = N.new("FunctionNodeRandomValue")
    rcol.data_type = "FLOAT"
    _sock(rcol.inputs, "Seed").default_value = seed + 5
    store = N.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "INSTANCE"
    store.inputs["Name"].default_value = "gcol"
    setm = N.new("GeometryNodeSetMaterial")
    setm.inputs["Material"].default_value = material
    join = N.new("GeometryNodeJoinGeometry")
    L.new(gin.outputs[0], dist.inputs["Mesh"])
    L.new(dist.outputs["Points"], inst.inputs["Points"])
    L.new(cube.outputs["Mesh"], inst.inputs["Instance"])
    L.new(_sock(rrot.outputs, "Value"), inst.inputs["Rotation"])
    L.new(_sock(rsc.outputs, "Value"), inst.inputs["Scale"])
    L.new(inst.outputs["Instances"], store.inputs["Geometry"])
    L.new(_sock(rcol.outputs, "Value"), _sock(store.inputs, "Value"))
    L.new(store.outputs["Geometry"], setm.inputs["Geometry"])
    L.new(gin.outputs[0], join.inputs[0])
    L.new(setm.outputs["Geometry"], join.inputs[0])
    L.new(join.outputs[0], gout.inputs[0])
    mod = obj.modifiers.new("LooseGrains", "NODES")
    mod.node_group = ng


def render_heap(scene, recipe, rd, size, out_dir, preview=False, samples=None, seed=11):
    """Builds round rd's final heap and renders one still: heap_round<N>.png."""
    look = LOOKS.get(rd["round"], LOOKS[6])
    X, W, H = size
    bar_volume = 0.000142                                        # measured from the bar mesh
    try:
        import objects
        bar = objects.build(recipe["object"], "HeapBar")
        bm = bmesh.new()
        bm.from_mesh(bar.data)
        bar_volume = bm.calc_volume()
        bm.free()
        bpy.data.objects.remove(bar)
    except Exception:
        pass
    cell = sorted(rd["cell_mm"])                                 # mm, smallest first
    grain = max(0.00012, cell[0] / 1000)
    mesh, (a, b, H0) = mound_mesh(f"Heap{rd['round']}", bar_volume * look["bulk"], seed + rd["round"], look["lumps"])
    heap = bpy.data.objects.new(f"Heap{rd['round']}", mesh)
    bpy.data.collections["SUBJECT"].objects.link(heap)
    mesh.materials.append(powder_material(f"Powder{rd['round']}", recipe, grain, look))
    if look["loose_per_mm2"] > 0:
        gm = powder_material(f"Grains{rd['round']}", recipe, grain, look, use_instancer=True)
        dims = (cell[2] / 1000, cell[1] / 1000, cell[0] / 1000)
        per_m2 = look["loose_per_mm2"] / (dims[0] * dims[1] * 1e6) * 1e6 / 4
        scatter_grains(heap, dims, per_m2, gm, seed)
    hidden = []
    for o in scene.objects:                                       # only the heap, board and lights
        if o.name.startswith("Round") or o.name in ("Knife", "KnifeHandle"):
            if not o.hide_render:
                hidden.append(o)
                o.hide_render = True
    r = scene.render
    r.resolution_percentage = 50 if preview else 100
    scene.eevee.taa_render_samples = samples or (8 if preview else 32)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.filepath = os.path.join(out_dir, f"heap_round{rd['round']}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[powder] round {rd['round']} heap: {a * 200:.1f} x {b * 200:.1f} cm, {H0 * 100:.1f} cm high, "
          f"grain {grain * 1000:.2f} mm -> {r.filepath}", flush=True)
    for o in hidden:
        o.hide_render = False
    bpy.data.objects.remove(heap)
