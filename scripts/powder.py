"""
Heaps for the drawn rounds (looks: "grains" mound, "fine" mound, "powder" = the 1,000-cut finale).

Past about 100 cuts the cubes are smaller than a pixel or two, so they are not built as real
pieces (the 1,000-cut round would be 27 million). Instead (DECISIONS.md, 21 Nov 2026):
  * the heap is one soft, slightly lumpy, gently pointed mound mesh with the bar's volume
    (plus a little for the air between grains);
  * its surface is a grain texture at the round's real cube size, coloured pink, cream
    and mint, with much more pink than the soap really has (55%), so it reads as pink
    soap powder (feedback on test #0003), in soft patches where one colour clusters;
  * loose grains lie scattered around the base (and, in the "grains" and "fine" looks, on the slopes);
  * a low side light rakes across the heap so the grain shows and one side falls into
    soft shadow (heap_lighting()).
The CUBES count still comes from the cutting plan (rounds_plan.py), never from this drawing.

render_heap() is called by rounds.py with --heaps.
"""

import bpy
import bmesh
import math
import os
import numpy as np

# colour shares by volume (shell, cream, mint), measured from the recipe's layers
# Share of pink, cream and mint grains. By volume the soap is 15 / 31 / 54, but pink and
# mint are opposite colours: grains too small to see blend into grey. Pink has to be the
# clear majority for the powder to read as pink soap (feedback on test #0003).
SHARES = (0.55, 0.20, 0.25)
LOOKS = {   # grain size on screen, how many loose grains, mound bulk, texture softness
    "grains": {"loose_per_mm2": 1.6, "bulk": 1.25, "bump": 0.65, "sheen": 0.25, "lumps": 0.06, "around": 1400},
    # v5's 250-cut round (28 Nov 2026): "fine cubes", not sand. The same drawn crumble, but every
    # grain on and around the heap is a tiny cube at the real cell size (about 0.56 mm, 4 px)
    # (first test: 3.2 per mm2 in the old pink-cream-mint mix read as pink sand, too like the finale)
    # A dense skin of cubes over the heap, mostly the object's outer colour
    "fine_cubes": {"loose_per_mm2": 14.0, "bulk": 1.25, "bump": 0.65, "sheen": 0.2, "lumps": 0.06, "around": 6000,
                   "grain_shape": "cube", "shares": (0.62, 0.23, 0.15)},
    "fine": {"loose_per_mm2": 1.2, "bulk": 1.30, "bump": 0.50, "sheen": 0.35, "lumps": 0.05, "around": 2200},
    "powder": {"loose_per_mm2": 0.0, "bulk": 1.35, "bump": 0.35, "sheen": 0.40, "lumps": 0.04, "around": 1800,
        # the powder round's grains are far below a pixel, so the mix blends to one tone: with 55%
        # pink it read as plain flour on a phone. 70% pink keeps it clearly pink soap powder.
        "shares": (0.70, 0.13, 0.17)},
}


def look_for(rd, recipe):
    """The round's heap look, with the recipe's own changes on top (material "powder_look")."""
    base = LOOKS.get(rd.get("look"), LOOKS["powder"])
    return {**base, **recipe.get("material", {}).get("powder_look", {})}


def shares(look):
    """Pink, cream and mint shares for this round's grains (any number of shares from 28 Nov 2026,
    one per powder colour: the rainbow jawbreaker has 8)."""
    return look.get("shares", SHARES)


def pick_values(look):
    """The ramp value each grain colour is drawn with (one per share). Three colours keep the
    original values exactly; more colours use the middle of each colour's band."""
    sh = list(shares(look))
    if len(sh) == 3:
        return [0.05, sh[0] + 0.02, 0.95]
    out, c = [], 0.0
    for x in sh:
        out.append(c + x / 2)
        c += x
    return out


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


def vnoise(X, Y, cell, seed):
    """Irregular smooth noise in -1..1 (random values on a grid of the given cell size, blended
    smoothly). Unlike _noise2's sine waves it has no direction or repeating pattern, so a powder
    surface built from it never looks stamped or printed (23 Nov 2026)."""
    rng = np.random.default_rng(seed)
    T = rng.uniform(-1, 1, (257, 257))
    u, v = X / cell + 1000.3, Y / cell + 1000.7
    i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
    fu, fv = u - i, v - j
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    i, j = i % 256, j % 256
    a, b, c, d = T[i, j], T[i + 1, j], T[i, j + 1], T[i + 1, j + 1]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv


def fbm(X, Y, cell, seed, octaves=3):
    """vnoise at several sizes (cell, cell/2, ...), each half as strong: natural-looking roughness."""
    out, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * vnoise(X, Y, cell / 2 ** k, seed + 31 * k)
        tot += amp
        amp *= 0.5
    return out / tot


def mound_size(volume):
    """(a, b, H0) of the heap holding this volume: length radius, width radius, height."""
    q, p = 1.35, 1.25
    ratio = 1.08                               # footprint length / width
    slope = 0.85                               # height / length radius
    # volume = a b H0 * integral of 2 pi r (1 - r^q)^p dr over 0..1, with b = a / ratio, H0 = slope a
    rr_ = np.linspace(0, 1, 4001)
    shape_int = np.trapezoid(2 * math.pi * rr_ * (1 - rr_ ** q) ** p, rr_)
    a = (volume * ratio / (shape_int * slope)) ** (1 / 3)
    return a, a / ratio, slope * a


def mound_heights(X, Y, a, b, H0, seed, lumps):
    """Heap heights at points X, Y (relative to its centre): gently pointed top, flaring skirt,
    slightly uneven outline and surface, a solid rounded foot."""
    q, p = 1.35, 1.25                          # profile h = H0 (1 - r^q)^p: q < 2 gives a softly pointed top
    ang = np.arctan2(Y / b, X / a)
    edge = (1 + 0.07 * _noise2(np.cos(ang) * 3, np.sin(ang) * 3, seed, 3)       # uneven outline
            + 0.025 * _noise2(np.cos(ang) * 14, np.sin(ang) * 14, seed + 3, 2))  # ragged at small scale
    r2 = ((X / a) ** 2 + (Y / b) ** 2) / edge ** 2
    h = H0 * np.clip(1 - np.sqrt(r2) ** q, 0, None) ** p
    bumps = lumps * H0 * _noise2(X * 90, Y * 90, seed + 1, 4) + 0.012 * H0 * _noise2(X * 600, Y * 600, seed + 2, 3)
    h = np.where(h > 0, np.clip(h + bumps * np.clip(h / (0.25 * H0), 0, 1), 0.00005, None), 0)
    # a solid, rounded foot: at least 1.5 mm thick right up to the outline, then a quick
    # rounded drop to the board. (The old thin dusted skirt read as translucent: video #1.)
    rr = np.sqrt(r2)
    rim = 0.0015 * np.clip((1.0 - rr) / 0.035, 0, 1) ** 0.5
    return np.where(rr < 1.0, np.maximum(h, rim), 0)


def mound_mesh(name, volume, seed, lumps):
    """A soft heap: gently pointed top, flaring skirt, slightly uneven outline and surface."""
    a, b, H0 = mound_size(volume)
    step = 0.0003
    xs = np.arange(-a * 1.15, a * 1.15 + step, step)
    ys = np.arange(-b * 1.15, b * 1.15 + step, step)
    X, Y = np.meshgrid(xs, ys)
    h = mound_heights(X, Y, a, b, H0, seed, lumps)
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
    """The three powder colours (outer, second, third; their mix is set by the look's "shares"),
    from any number of inside layers (23 Nov 2026: the onion has 22 rings in 3 colours, which
    crashed the old "shell, cream, mint = layers"). The distinct colours in the order they
    first appear from the outside in; with more than 3, the outermost plus the two that fill
    the most of the inside; with fewer, the last one repeats. A recipe can also set
    material "powder_colors" directly."""
    m = recipe["material"]
    if m.get("powder_colors"):
        cols = [tuple(c) for c in m["powder_colors"]]
    else:
        # layers run from the outside in; each "until" is the ring's inner edge (as a share of
        # the radius), the last layer is the core. Volume of a ring ~ outer^3 - inner^3.
        vol, order, outer = {}, [], 1.0
        for l in m["inside"]["layers"]:
            c = tuple(l["color"])
            inner = l.get("until") or 0.0
            if c not in vol:
                vol[c] = 0.0
                order.append(c)
            vol[c] += abs(outer ** 3 - inner ** 3)
            outer = inner
        if len(order) > 3:
            keep = set(sorted(order[1:], key=lambda c: -vol[c])[:2])
            order = [order[0]] + [c for c in order[1:] if c in keep]
        cols = order
    while len(cols) < 3:
        cols.append(cols[-1])
    return cols if m.get("powder_colors") and len(cols) > 3 else cols[:3]


def powder_material(name, recipe, grain, look, use_instancer=False, world=False):
    """Grain-by-grain colour in the soap's proportions, clustered in soft patches,
    with a soft sheen and the odd sparkling grain. world=True pins the grain pattern to
    the board instead of the heap, so grains keep their size while the heap grows."""
    cols = _layer_colors(recipe)
    if len(cols) == 3:
        shell, cream, mint = cols
        cream = tuple(c * 0.85 for c in cream)         # near-white cream would glare in the side light
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Sheen Weight"].default_value = look["sheen"]
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.03     # a touch only: more made thin edges see-through
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
    b.inputs["Subsurface Scale"].default_value = 0.1
    import realism                     # rule 7 (12 Dec 2026): grains keep their colours with a little sheen
    rp = realism.realism_powder(recipe)
    if rp:
        b.inputs["Roughness"].default_value = rp["roughness"]
        b.inputs["Sheen Weight"].default_value = look["sheen"] + rp["sheen"]
        b.inputs["Coat Weight"].default_value = rp["coat"]
        b.inputs["Coat Roughness"].default_value = 0.35
        b.inputs["Subsurface Weight"].default_value = 0.08
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    sh = shares(look)
    if len(cols) == 3:
        e[0].position, e[0].color = 0.0, (*shell, 1)
        e[1].position, e[1].color = sh[0], (*cream, 1)
        e.new(sh[0] + sh[1]).color = (*mint, 1)
    else:                                              # N colours, each over its share of the ramp
        assert len(sh) == len(cols), f"powder_look shares ({len(sh)}) must match powder_colors ({len(cols)})"
        e[0].position, e[0].color = 0.0, (*cols[0], 1)
        e[1].position, e[1].color = sh[0], (*cols[1], 1)
        c = sh[0] + sh[1]
        for col, x in zip(cols[2:], sh[2:]):
            e.new(c).color = (*col, 1)
            c += x
    if use_instancer:
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_type = "INSTANCER"
        attr.attribute_name = "gcol"
        pick = attr.outputs["Fac"]
        bump_src = None
    else:
        if world:
            coord_out = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        else:
            coord_out = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.inputs["Scale"].default_value = 1.0 / grain
        vor.inputs["Randomness"].default_value = 1.0
        nt.links.new(coord_out, vor.inputs["Vector"])
        # patches: low-frequency noise shifts which colour a grain is likely to be
        patch = nt.nodes.new("ShaderNodeTexNoise")
        patch.inputs["Scale"].default_value = look.get("patch_scale", 60.0)
        patch.inputs["Detail"].default_value = 3.0
        nt.links.new(coord_out, patch.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation = "MULTIPLY_ADD"
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = 0.5
        nt.links.new(patch.outputs["Fac"], sub.inputs[0])
        nt.links.new(sub.outputs[0], mix.inputs[0])
        mix.inputs[1].default_value = look.get("patch_mix", 0.7)    # higher: bigger single-colour patches (rainbow sand)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        cvor = vor
        if look.get("color_cell_mm"):
            # 28 Nov 2026 (jawbreaker v2): pick the colour on sprinkle-sized cells, so the mound stays
            # visibly multicoloured at phone size (grain-sized colour averages out to beige)
            cvor = nt.nodes.new("ShaderNodeTexVoronoi")
            cvor.feature = "F1"
            cvor.inputs["Scale"].default_value = 1000.0 / look["color_cell_mm"]
            cvor.inputs["Randomness"].default_value = 1.0
            nt.links.new(coord_out, cvor.inputs["Vector"])
        nt.links.new(cvor.outputs["Color"], sep.inputs[0])
        if "grain_mix" in look:
            # 28 Nov 2026 (rainbow jawbreaker): less grain-by-grain randomness, so the colour comes in
            # patches (rainbow sand) instead of averaging out to one pastel at phone size
            gm = nt.nodes.new("ShaderNodeMath")
            gm.operation = "MULTIPLY"
            gm.inputs[1].default_value = look["grain_mix"]
            nt.links.new(sep.outputs[0], gm.inputs[0])
            nt.links.new(gm.outputs[0], mix.inputs[2])
        else:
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
        # matte materials (cocoa, chalk) set "glint_rough" near the base roughness: no sparkle
        rough.inputs["To Max"].default_value = look.get("glint_rough", 0.18)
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
    # papaya pilot4 (PR #2, section 3): finish (roughness, coat, SSS) by grain band
    if recipe.get("papaya4") is True:
        mat["papaya4"] = True
        for key, values in [
            ("Roughness",(.54,.48,.33,.285,.17)),
            ("Coat Weight",(.055,.065,.13,.17,.78)),
            ("Coat Roughness",(.36,.36,.20,.19,.105)),
            ("Subsurface Weight",(0.,0.,.045,.045,0.))]:
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.interpolation = "CONSTANT"
            for i,(stop,v) in enumerate(zip(sorted(e,key=lambda a:a.position),values)):
                t = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(stop.position)
                t.position = stop.position
                t.color = (v,v,v,1)
            nt.links.new(pick,r.inputs["Fac"])
            nt.links.new(r.outputs["Color"],b.inputs[key])
        b.inputs["Subsurface Scale"].default_value = .00012
        b.inputs["Subsurface Radius"].default_value = (1.,.52,.24)
        b.inputs["Sheen Weight"].default_value = 0.
        b.inputs["Coat IOR"].default_value = 1.335
        if bump_src is not None:
            bump.inputs["Strength"].default_value = .28
            bump.inputs["Distance"].default_value = grain*.24
            nt.links.new(bump.outputs["Normal"],b.inputs["Coat Normal"])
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
    mul = N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L.new(_sock(rsc.outputs, "Value"), mul.inputs[0])
    size = N.new("ShaderNodeValue")          # grain size factor, set per frame while a heap grows
    size.name = "GrainSize"
    size.outputs[0].default_value = 1.0
    L.new(size.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], inst.inputs["Scale"])
    L.new(inst.outputs["Instances"], store.inputs["Geometry"])
    L.new(_sock(rcol.outputs, "Value"), _sock(store.inputs, "Value"))
    L.new(store.outputs["Geometry"], setm.inputs["Geometry"])
    L.new(gin.outputs[0], join.inputs[0])
    L.new(setm.outputs["Geometry"], join.inputs[0])
    L.new(join.outputs[0], gout.inputs[0])
    mod = obj.modifiers.new("LooseGrains", "NODES")
    mod.node_group = ng
    return size


def scatter_around(name, a, b, H0, count, grain_dims, material, centre, seed):
    """Loose grains on the board around the foot of the heap, thinning out with distance."""
    rng = np.random.default_rng(seed)
    ang = rng.uniform(0, 2 * math.pi, count * 3)
    d = 1.0 + rng.exponential(0.12, count * 3)           # most within ~15% of the foot
    keep = d < 1.6
    ang, d = ang[keep][:count], d[keep][:count]
    pts = np.stack([np.cos(ang) * a * d, np.sin(ang) * b * d, np.full(len(d), grain_dims[2] * 0.45)], 1)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(pts))
    mesh.vertices.foreach_set("co", pts.ravel())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = centre
    bpy.data.collections["SUBJECT"].objects.link(obj)
    ng = bpy.data.node_groups.new(name + "Nodes", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    cube = N.new("GeometryNodeMeshCube")
    cube.inputs["Size"].default_value = grain_dims
    inst = N.new("GeometryNodeInstanceOnPoints")
    rrot = N.new("FunctionNodeRandomValue")
    rrot.data_type = "FLOAT_VECTOR"
    _sock(rrot.inputs, "Max").default_value = (6.283, 6.283, 6.283)
    rsc = N.new("FunctionNodeRandomValue")
    rsc.data_type = "FLOAT"
    _sock(rsc.inputs, "Min").default_value = 0.6
    _sock(rsc.inputs, "Max").default_value = 1.2
    rcol = N.new("FunctionNodeRandomValue")
    rcol.data_type = "FLOAT"
    _sock(rcol.inputs, "Seed").default_value = seed + 5
    store = N.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "INSTANCE"
    store.inputs["Name"].default_value = "gcol"
    setm = N.new("GeometryNodeSetMaterial")
    setm.inputs["Material"].default_value = material
    L.new(gin.outputs[0], inst.inputs["Points"])
    L.new(cube.outputs["Mesh"], inst.inputs["Instance"])
    L.new(_sock(rrot.outputs, "Value"), inst.inputs["Rotation"])
    L.new(_sock(rsc.outputs, "Value"), inst.inputs["Scale"])
    L.new(inst.outputs["Instances"], store.inputs["Geometry"])
    L.new(_sock(rcol.outputs, "Value"), _sock(store.inputs, "Value"))
    L.new(store.outputs["Geometry"], setm.inputs["Geometry"])
    L.new(setm.outputs["Geometry"], gout.inputs[0])
    obj.modifiers.new("Grains", "NODES").node_group = ng
    return obj


def heap_lighting(scene, target, on=True):
    """Powder rounds: a low warm light from the right rakes across the heap so every grain
    throws a tiny shadow, and the top and fill lights are turned down so the left side of
    the heap falls into soft shadow. on=False puts the normal lighting back."""
    from mathutils import Vector
    lights = bpy.data.objects
    if on:
        if "HeapSide" not in lights:
            ld = bpy.data.lights.new("HeapSide", "AREA")
            ld.shape = "DISK"
            ld.size = 0.12
            ld.energy = 5.0
            ld.color = (1.0, 0.88, 0.76)
            o = bpy.data.objects.new("HeapSide", ld)
            scene.collection.objects.link(o)
        o = lights["HeapSide"]
        o.location = Vector(target) + Vector((0.34, -0.06, 0.11))     # right, slightly in front, low (~18 deg)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(target) + Vector((0, 0, 0.015)) - o.location).to_track_quat("-Z", "Y")
        o.hide_render = False
        for nm, k in (("TopSoftbox", 0.45), ("FillLight", 0.5)):
            if nm in lights:
                lt = lights[nm].data
                lt["normal_energy"] = lt.get("normal_energy", lt.energy)
                lt.energy = lt["normal_energy"] * k
    else:
        if "HeapSide" in lights:
            lights["HeapSide"].hide_render = True
        for nm in ("TopSoftbox", "FillLight"):
            if nm in lights and "normal_energy" in lights[nm].data:
                lights[nm].data.energy = lights[nm].data["normal_energy"]


def light_mix(scene, target, t):
    """Blend between the normal lighting (t = 0) and the powder lighting (t = 1), so the
    end of the last round can ease back to round 1's lighting for a seamless loop."""
    if t <= 0:
        heap_lighting(scene, target, False)
        return
    heap_lighting(scene, target, True)
    lights = bpy.data.objects
    lights["HeapSide"].data.energy = 5.0 * t
    for nm, k in (("TopSoftbox", 0.45), ("FillLight", 0.5)):
        if nm in lights:
            lt = lights[nm].data
            lt.energy = lt["normal_energy"] * (1 - (1 - k) * t)


def render_heap(scene, recipe, rd, size, out_dir, preview=False, samples=None, seed=11):
    """Builds round rd's final heap and renders one still: heap_round<N>.png."""
    look = look_for(rd, recipe)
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
    centre = (recipe.get("camera", {}).get("aim_x_cm", 0) / 100, 0, 0)   # where the pile ends up
    heap.location = centre
    bpy.data.collections["SUBJECT"].objects.link(heap)
    mesh.materials.append(powder_material(f"Powder{rd['round']}", recipe, grain, look))
    if look["loose_per_mm2"] > 0:
        gm = powder_material(f"Grains{rd['round']}", recipe, grain, look, use_instancer=True)
        dims = (cell[2] / 1000, cell[1] / 1000, cell[0] / 1000)
        per_m2 = look["loose_per_mm2"] / (dims[0] * dims[1] * 1e6) * 1e6 / 4
        scatter_grains(heap, dims, per_m2, gm, seed)
    # loose grains around the foot. Round 6's single grains are smaller than a pixel,
    # so its loose bits are little clumps of powder (at least 0.35 mm)
    lg = max(grain, 0.00035)
    loose = scatter_around(f"Loose{rd['round']}", a, b, H0, look["around"], (lg, lg, lg),
                           powder_material(f"LooseMat{rd['round']}", recipe, grain, look, use_instancer=True),
                           centre, seed + 3)
    heap_lighting(scene, centre, True)
    hidden = []
    for o in scene.objects:                                       # only the heap, board and lights
        if o.name.startswith("Round") or o.name in ("Knife", "KnifeHandle"):
            if not o.hide_render:
                hidden.append(o)
                o.hide_render = True
    r = scene.render
    r.resolution_percentage = 50 if preview else 100
    scene.eevee.taa_render_samples = samples or (8 if preview else 24)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.filepath = os.path.join(out_dir, f"heap_round{rd['round']}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[powder] round {rd['round']} heap: {a * 200:.1f} x {b * 200:.1f} cm, {H0 * 100:.1f} cm high, "
          f"grain {grain * 1000:.2f} mm -> {r.filepath}", flush=True)
    for o in hidden:
        o.hide_render = False
    heap_lighting(scene, centre, False)
    bpy.data.objects.remove(heap)
    bpy.data.objects.remove(loose)
