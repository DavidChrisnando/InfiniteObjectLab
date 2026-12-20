"""
Materials: outer and inside looks for objects, plus the fixed lab materials
(wood board, polished steel blade, bright cutting edge).

A recipe describes the OUTSIDE like this:
    {"color": [0.95, 0.42, 0.60], "roughness": 0.2, "coat": 0.6, "subsurface": 0.15}

and the INSIDE (what every cut reveals) as layers, from the skin inward:
    {"layers": [
        {"color": [0.95, 0.42, 0.60], "until": 0.88},   # outer shell
        {"color": [1.00, 0.95, 0.88], "until": 0.62},   # cream layer
        {"color": [0.30, 0.85, 0.72]}                   # core (everything deeper)
     ],
     "roughness": 0.45}
"until" is depth: 1.0 = the skin, 0.0 = the very centre. A plain inside with
no layers is just {"color": [...]}.
Colours are red, green, blue from 0 to 1.

Layers are measured in the object's ORIGINAL position (stored on every cut
piece as the "rest" attribute), so the rings line up across neighbouring
slices even after the pieces move.
"""

import bpy


def _bsdf(mat):
    return mat.node_tree.nodes.get("Principled BSDF")


def simple(name, color, roughness, metallic=0.0, coat=0.0):
    """A plain material: one colour, how rough or shiny, optional clear coat."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = _bsdf(mat)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = coat
    return mat


def emitter(name, color, strength):
    mat = simple(name, color, 1.0)
    b = _bsdf(mat)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return mat


def add_grain(mat, g):
    """A sandy surface for granular materials (kinetic sand, 22 Nov 2026), from the recipe:
        "grain": {"scale_mm": fine grain size, "coarse_mm": a coarser speckle that still shows
                  at phone size (default 2.5 x the grain), "bump": how rough it feels,
                  "color_var" / "coarse_var": light-dark variation grain to grain,
                  "pits": share of grains missing (small shadowed holes), "pit_depth": how
                  dark a hole is, "sparkle": how many grains glint (0..1),
                  "sparkle_strength": how bright they glint}
    Pinned to each piece's own "rest" position, so the grains stay put as cubes tumble.
    A node called "GrainPitsExtra" (Math, Maximum) lets the caller add more missing grains,
    e.g. along crumbly cube edges (rounds.crumbly_edges)."""
    nt = mat.node_tree
    b = _bsdf(mat)

    def M(op, x, y=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def mrange(v, a0, a1, b0, b1):
        n = nt.nodes.new("ShaderNodeMapRange")
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a0, a1
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = b0, b1
        nt.links.new(v, n.inputs["Value"])
        return n.outputs["Result"]

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    fine_mm = g.get("scale_mm", 0.25)
    scale = 1.0 / (fine_mm / 1000)
    vors = []
    for mm in (fine_mm, g.get("coarse_mm", fine_mm * 2.5)):
        v = nt.nodes.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 1.0 / (mm / 1000)
        if mm == fine_mm and "randomness" in g:      # strawberry v2d: seeds more evenly spaced
            v.inputs["Randomness"].default_value = g["randomness"]
        nt.links.new(attr.outputs["Vector"], v.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(v.outputs["Color"], sep.inputs[0])
        vors.append((v, sep))
    (vf, sf), (vc, sc) = vors
    var, cvar = g.get("color_var", 0.3), g.get("coarse_var", 0.22)
    # missing grains: a few grain cells are small dark holes
    pit = M("MULTIPLY", M("GREATER_THAN", sf.outputs[1], 1 - g.get("pits", 0.04)),
            mrange(vf.outputs["Distance"], 0.0, 0.45, 1.0, 0.0))
    extra = nt.nodes.new("ShaderNodeMath")
    extra.operation = "MAXIMUM"
    extra.name = "GrainPitsExtra"
    extra.inputs[1].default_value = 0.0
    nt.links.new(pit, extra.inputs[0])
    pits = extra.outputs[0]
    shade = M("MULTIPLY", mrange(sf.outputs[0], 0, 1, 1 - var, 1 + var), mrange(sc.outputs[0], 0, 1, 1 - cvar, 1 + cvar))
    shade = M("MULTIPLY", shade, M("SUBTRACT", 1.0, M("MULTIPLY", pits, g.get("pit_depth", 0.6))))
    pit_col = g.get("pit_color")      # strawberry (26 Nov 2026): the pits hold coloured seeds
    if g.get("seed_core"):
        # v2c: a dark sunken ring round a tiny seed in the middle of each pit
        shade = M("MULTIPLY", shade, M("SUBTRACT", 1.0, M("MULTIPLY", pits, g.get("pit_shadow", 0.35))))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[6].default_value = b.inputs["Base Color"].default_value[:]
    if b.inputs["Base Color"].is_linked:           # layered colours: multiply on top of them
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mul.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(shade, comb.inputs[i])
    nt.links.new(comb.outputs[0], mul.inputs[7])
    if pit_col:
        sm = nt.nodes.new("ShaderNodeMix")
        sm.data_type = "RGBA"
        nt.links.new(mul.outputs[2], sm.inputs[6])
        sm.inputs[7].default_value = (*pit_col, 1)
        fac = (M("MINIMUM", 1.0, M("MAXIMUM", 0.0, M("MULTIPLY", M("SUBTRACT", pits, g.get("seed_from", 0.55)), g.get("seed_sharp", 4.0))))
               if g.get("seed_core") else M("MINIMUM", 1.0, M("MULTIPLY", pits, 1.6)))
        nt.links.new(fac, sm.inputs["Factor"])
        nt.links.new(sm.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    # feel: little domes at both sizes, holes sunk in
    height = M("SUBTRACT", M("ADD", M("MULTIPLY", vf.outputs["Distance"], 0.6), M("MULTIPLY", vc.outputs["Distance"], 0.5)),
               M("MULTIPLY", pits, 0.9))
    if g.get("pit_bump_only"):         # v2c: only the pits are sunk; the skin between them stays smooth
        height = M("MULTIPLY", -1.0, M("MINIMUM", 1.0, M("MULTIPLY", pits, 1.5)))
        if g.get("seed_raise"):        # v2d: the seed sits up in a shallow dimple, not a hole
            seed = M("MINIMUM", 1.0, M("MAXIMUM", 0.0, M("MULTIPLY", M("SUBTRACT", pits, g.get("seed_from", 0.55)), g.get("seed_sharp", 4.0))))
            height = M("ADD", height, M("MULTIPLY", seed, g["seed_raise"]))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = g.get("bump", 0.6)
    bump.inputs["Distance"].default_value = 0.8 / scale
    # "dents" (orange v4.1, 24 Nov 2026): each grain cell is a small dent sunk into the surface
    # (citrus pores) instead of a little dome (sand, goosebumps)
    bump.invert = not g.get("dents", False)
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # tiny soft sparkle: the odd grain glints (a small glow, so it reads on a phone)
    if g.get("sparkle", 0) > 0:
        glint = M("MULTIPLY", M("GREATER_THAN", sc.outputs[1], 1 - 0.03 * g["sparkle"]),
                  mrange(vc.outputs["Distance"], 0.0, 0.3, 1.0, 0.0))
        glint = M("MULTIPLY", glint, M("SUBTRACT", 1.0, pits))
        b.inputs["Emission Color"].default_value = (1.0, 0.92, 1.0, 1)
        nt.links.new(M("MULTIPLY", glint, g.get("sparkle_strength", 1.2)), b.inputs["Emission Strength"])
    return mat


def outer_from_recipe(name, spec):
    if "_p4" in spec:                        # papaya pilot4 (PR #2): its own skin graph
        return papaya4(name, skin=True, **spec["_p4"])
    mat = simple(name, spec["color"], spec.get("roughness", 0.3),
                 spec.get("metallic", 0.0), spec.get("coat", 0.0))
    b = _bsdf(mat)
    # A soft clear coat: at Blender's default (0.03) the coat mirrored the overhead softbox
    # as a pale, hard-edged rectangle on top of the bar (feedback on test #0003).
    b.inputs["Coat Roughness"].default_value = spec.get("coat_roughness", 0.3)
    if spec.get("subsurface", 0) > 0:          # soft, slightly see-through look (soap, fruit)
        b.inputs["Subsurface Weight"].default_value = spec["subsurface"]
        b.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.004)
        b.inputs["Subsurface Scale"].default_value = 0.2
    if spec.get("z_bands"):
        add_zbands(mat, spec["z_bands"], spec.get("z_wobble"))     # layer cake: bands first, the grain goes on top
    if spec.get("cane_stripes"):
        add_cane_stripes(mat, spec["cane_stripes"])   # candy cane (30 Nov 2026)
    if spec.get("swirl"):
        add_swirl(mat, spec["swirl"])                 # peppermint swirl (4 Dec 2026)
    if spec.get("spiral"):
        add_spiral(mat, spec["spiral"])               # Swiss roll (4 Dec 2026)
    if spec.get("diamonds"):
        add_diamonds(mat, spec["diamonds"])           # pineapple skin (4 Dec 2026)
    if spec.get("axis_bands"):
        add_axis_bands(mat, spec["axis_bands"])       # gummy bear (1 Dec 2026)
    if spec.get("grain") and not spec.get("grain_after_spots"):
        add_grain(mat, spec["grain"])
    if spec.get("pressed_squares"):
        add_pressed_squares(mat, spec["pressed_squares"])
    if spec.get("stripes"):
        add_stripes(mat, spec["stripes"])
    if spec.get("sheen"):
        b.inputs["Sheen Weight"].default_value = spec["sheen"]
        if spec.get("sheen_tint"):        # fuzz colour (kiwi, 24 Nov 2026)
            b.inputs["Sheen Tint"].default_value = (*spec["sheen_tint"], 1)
        if "sheen_roughness" in spec:
            b.inputs["Sheen Roughness"].default_value = spec["sheen_roughness"]
    if "specular" in spec:      # base-layer reflection strength (0.5 = Blender default); lower keeps colours saturated
        b.inputs["Specular IOR Level"].default_value = spec["specular"]
    if spec.get("stem"):
        add_stem(mat, spec["stem"])
    if spec.get("mottle"):
        add_mottle(mat, spec["mottle"])
    if spec.get("fibres"):
        add_fibres(mat, spec["fibres"])
    if spec.get("scuffs"):
        add_scuffs(mat, spec["scuffs"])
    if spec.get("deepen_bottom"):
        add_deepen_bottom(mat, spec["deepen_bottom"])
    if spec.get("navel"):
        add_navel(mat, spec["navel"])
    if spec.get("spot"):
        add_spot(mat, spec["spot"])
    if spec.get("grain") and spec.get("grain_after_spots"):
        # 28 Nov 2026 (sugared donut): the grain goes over the colour patches, so the sugar
        # crystals cover the darker top too
        add_grain(mat, spec["grain"])
    if spec.get("holes"):
        add_holes(mat, spec["holes"])
    if spec.get("calyx_x"):
        add_calyx_x(mat, spec["calyx_x"])
    if spec.get("screen"):
        add_screen(mat, spec["screen"])      # television (30 Nov 2026): live static, last
    if spec.get("papaya_skin"):
        add_papaya_skin(mat, spec["papaya_skin"])   # papaya photoreal pilot (19 Dec 2026, CHATGPT_REVIEW.md)
    return mat


def add_deepen_bottom(mat, g):
    """The skin a little deeper (darker, more saturated) toward the bottom (orange v3, 24 Nov 2026).
        "deepen_bottom": {"height": H (m), "amount": 0.25 (darker at the board), "from": 0.6 (share
        of the height where it starts)}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    u = M("MINIMUM", 1.0, M("DIVIDE", sep.outputs["Z"], g["height"] * g.get("from", 0.6)))   # 0 at the board
    k = M("SUBTRACT", 1.0, M("MULTIPLY", M("SUBTRACT", 1.0, u), g.get("amount", 0.25)))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    comb = nt.nodes.new("ShaderNodeCombineColor")
    nt.links.new(k, comb.inputs[0])
    nt.links.new(M("POWER", k, 1.4), comb.inputs[1])            # green drops faster: deeper orange
    nt.links.new(M("POWER", k, 1.4), comb.inputs[2])
    nt.links.new(comb.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return mat


def add_navel(mat, g):
    """A small navel dimple on the skin (orange v3, 24 Nov 2026), shaded with a bump (the mesh,
    and so the cached physics, is unchanged).
        "navel": {"at": [x, y, z] (m, on the skin), "r_mm": 3.0, "depth_mm": 0.6}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    d = nt.nodes.new("ShaderNodeVectorMath")
    d.operation = "DISTANCE"
    d.inputs[1].default_value = g["at"]
    nt.links.new(attr.outputs["Vector"], d.inputs[0])
    r = g.get("r_mm", 3.0) / 1000
    q = M("DIVIDE", d.outputs["Value"], r)
    # a dimple with a slightly raised lip: -exp(-q^2) + 0.25 exp(-(q-1.2)^2 * 4)
    dip = M("MULTIPLY", -1.0, M("EXPONENT", M("MULTIPLY", -1.0, M("MULTIPLY", q, q))))
    lip = M("MULTIPLY", g.get("lip", 0.25), M("EXPONENT", M("MULTIPLY", -4.0, M("POWER", M("SUBTRACT", q, 1.2), 2.0))))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = g.get("depth_mm", 0.6) / 1000
    nt.links.new(M("ADD", dip, lip), bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if g.get("button_color"):
        # orange v4 (24 Nov 2026): a small dark stem button in the middle of the dimple
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = g.get("button_r", 0.45)
        mr.inputs["From Max"].default_value = g.get("button_r", 0.45) * 0.6
        qq = q
        if g.get("star"):
            # a star-shaped scar (kiwi v2): the distance is stretched between the points, so the
            # dark patch reaches out along "star" arms. Arms lie across the axis given by "axis".
            sp = nt.nodes.new("ShaderNodeSeparateXYZ")
            dv = nt.nodes.new("ShaderNodeVectorMath")
            dv.operation = "SUBTRACT"
            dv.inputs[1].default_value = g["at"]
            nt.links.new(attr.outputs["Vector"], dv.inputs[0])
            nt.links.new(dv.outputs[0], sp.inputs[0])
            a1, a2 = (("Y", "Z") if g.get("axis", "z") == "x" else ("X", "Y"))
            ang = M("ARCTAN2", sp.outputs[a2], sp.outputs[a1])
            arm = M("ABSOLUTE", M("COSINE", M("MULTIPLY", ang, g["star"] / 2)))
            qq = M("DIVIDE", q, M("ADD", 0.55, M("MULTIPLY", arm, 0.9)))
        nt.links.new(qq, mr.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        if b.inputs["Base Color"].is_linked:
            nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
        else:
            mix.inputs[6].default_value = b.inputs["Base Color"].default_value
        mix.inputs[7].default_value = (*g["button_color"], 1)
        nt.links.new(mr.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return mat


def add_mottle(mat, g):
    """Soft colour mottling (orange v4, 24 Nov 2026): large, gentle light-dark blotches over the
    skin, so it reads as a natural peel and not a plastic ball.
        "mottle": {"scale_mm": 9.0, "amount": 0.08, "detail": 3}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 1.0 / (g.get("scale_mm", 9.0) / 1000)
    noi.inputs["Detail"].default_value = g.get("detail", 3)
    nt.links.new(attr.outputs["Vector"], noi.inputs["Vector"])
    amt = g.get("amount", 0.08)
    k = M("ADD", 1.0 - amt, M("MULTIPLY", noi.outputs["Fac"], 2 * amt))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(k, comb.inputs[i])
    nt.links.new(comb.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return mat


def _spot_distance(nt, g, rel, q):
    """How far a point is into a spot, 1.0 on its edge (television, 30 Nov 2026: more shapes).
      "kind": "ellipsoid" (default)  length of (point - at) / half
              "box"     the largest of |x|, |y|, |z| of (point - at) / half: a soft-edged box
              "cone"    along Y (a CRT tube funnel): half = [x, y, z] at its front (-Y) end,
                        shrinking to "neck" (share of that size) at its back (+Y) end
              "ring"    a torus round the Y axis (a copper coil): "R" its radius (m), half[0]
                        the tube's radial half-thickness, half[1] its half-length along Y"""
    M = lambda *a: _M(nt, *a)
    kind = g.get("kind", "ellipsoid")
    if kind == "ellipsoid":
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(q, ln.inputs[0])
        return ln.outputs["Value"]
    if kind == "zring":
        # a band round the Z axis (pizza crust, 1 Dec 2026): "R" its radius (m) from "at",
        # half[0] the band's half-width, half[2] its half-height
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(rel, sp.inputs[0])
        rho = M("SQRT", M("ADD", M("MULTIPLY", sp.outputs["X"], sp.outputs["X"]),
                          M("MULTIPLY", sp.outputs["Y"], sp.outputs["Y"])))
        a = M("DIVIDE", M("SUBTRACT", rho, g["R"]), g["half"][0])
        b = M("DIVIDE", sp.outputs["Z"], g["half"][2])
        return M("MAXIMUM", M("ABSOLUTE", a), M("ABSOLUTE", b))
    if kind == "ring":
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(rel, sp.inputs[0])
        rho = M("SQRT", M("ADD", M("MULTIPLY", sp.outputs["X"], sp.outputs["X"]),
                          M("MULTIPLY", sp.outputs["Z"], sp.outputs["Z"])))
        a = M("DIVIDE", M("SUBTRACT", rho, g["R"]), g["half"][0])
        b = M("DIVIDE", sp.outputs["Y"], g["half"][1])
        return M("SQRT", M("ADD", M("MULTIPLY", a, a), M("MULTIPLY", b, b)))
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(q, sp.inputs[0])
    ax, ay, az = (M("ABSOLUTE", sp.outputs[k]) for k in ("X", "Y", "Z"))
    if kind == "box":
        return M("MAXIMUM", M("MAXIMUM", ax, ay), az)
    if kind == "cone":
        # t: 0 at the front end (y = -1), 1 at the back (y = +1); the cross-section shrinks with t
        t = M("MINIMUM", M("MAXIMUM", M("MULTIPLY", M("ADD", sp.outputs["Y"], 1.0), 0.5), 0.0), 1.0)
        sc = M("SUBTRACT", 1.0, M("MULTIPLY", t, 1.0 - g.get("neck", 0.25)))
        rx, rz = M("DIVIDE", sp.outputs["X"], sc), M("DIVIDE", sp.outputs["Z"], sc)
        radial = M("SQRT", M("ADD", M("MULTIPLY", rx, rx), M("MULTIPLY", rz, rz)))
        return M("MAXIMUM", radial, ay)
    raise ValueError(f"spot kind {kind!r}: use ellipsoid, box, cone, ring or zring")


def add_screen(mat, g):
    """A TV screen with live static (television, 30 Nov 2026). In the object's rest coordinates:
        "screen": {"at": [x, y, z], "half": [a, b, c] (a soft-edged box round the glass),
                   "dead": [r, g, b] (the glass when off), "pixel_mm": 0.45, "glow": 2.5,
                   "on_until": 33, "flash_frames": 3, "back_from": 1975, "end": 1982,
                   "roughness": 0.06}
    Grey static (one random grey per pixel cell, new every frame, with faint scanlines) glows from
    frame 1 until a few frames before "on_until", then a short white flash and black glass. From
    "back_from" to "end" (the end of the loop) the static is back on, so the loop joins frame 1."""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = g["at"]
    div = nt.nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = g["half"]
    nt.links.new(attr.outputs["Vector"], sub.inputs[0])
    nt.links.new(sub.outputs[0], div.inputs[0])
    d = _spot_distance(nt, {"kind": "box"}, sub.outputs[0], div.outputs[0])
    soft = g.get("soft", 0.03)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 1.0 + soft / 2
    mr.inputs["From Max"].default_value = 1.0 - soft / 2
    nt.links.new(d, mr.inputs["Value"])
    k = mr.outputs[0]
    # the frame-driven values: W (a new static pattern each frame), on (static), flash
    vals = {}
    for key in ("w", "on", "flash"):
        n = nt.nodes.new("ShaderNodeValue")
        n.name = n.label = f"screen_{key}"
        vals[key] = n
    pix = g.get("pixel_mm", 0.45) / 1000
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "DIVIDE"
    sc.inputs[1].default_value = (pix, pix, pix)
    nt.links.new(attr.outputs["Vector"], sc.inputs[0])
    fl = nt.nodes.new("ShaderNodeVectorMath")
    fl.operation = "FLOOR"
    nt.links.new(sc.outputs[0], fl.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "4D"
    nt.links.new(fl.outputs[0], wn.inputs["Vector"])
    nt.links.new(vals["w"].outputs[0], wn.inputs["W"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sp.inputs[0])
    scan = M("ADD", 0.78, M("MULTIPLY", 0.22, M("SINE", M("MULTIPLY", sp.outputs["Z"], 3.14159 / pix))))
    grey = M("MULTIPLY", M("POWER", wn.outputs["Value"], 1.4), scan)
    lit = M("ADD", M("MULTIPLY", grey, vals["on"].outputs[0]), M("MULTIPLY", vals["flash"].outputs[0], 3.2))
    # base colour: the dead glass, or the static's grey while it is on
    on_k = M("MULTIPLY", k, M("MINIMUM", M("ADD", vals["on"].outputs[0], vals["flash"].outputs[0]), 1.0))
    gcol = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(M("MULTIPLY", lit, 0.45), gcol.inputs[i])
    dead = nt.nodes.new("ShaderNodeMix")
    dead.data_type = "RGBA"
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, dead.inputs[6])
    else:
        dead.inputs[6].default_value = b.inputs["Base Color"].default_value
    dead.inputs[7].default_value = (*g.get("dead", (0.025, 0.035, 0.035)), 1)
    nt.links.new(k, dead.inputs["Factor"])
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    nt.links.new(dead.outputs[2], mixc.inputs[6])
    nt.links.new(gcol.outputs[0], mixc.inputs[7])
    nt.links.new(on_k, mixc.inputs["Factor"])
    nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
    ecol = nt.nodes.new("ShaderNodeCombineColor")
    em = M("MULTIPLY", lit, k)
    for i in range(3):
        nt.links.new(em, ecol.inputs[i])
    nt.links.new(ecol.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = g.get("glow", 2.5)
    rough = b.inputs["Roughness"]
    base_r = rough.links[0].from_socket if rough.is_linked else rough.default_value
    rm = nt.nodes.new("ShaderNodeMix")
    rm.data_type = "FLOAT"
    if isinstance(base_r, float):
        rm.inputs[2].default_value = base_r
    else:
        nt.links.new(base_r, rm.inputs[2])
    rm.inputs[3].default_value = g.get("roughness", 0.06)
    nt.links.new(k, rm.inputs[0])
    nt.links.new(rm.outputs[0], rough)
    # keyframes, all constant (no in-between values): the static changes every frame
    import bpy
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    try:
        until, nf = g["on_until"], g.get("flash_frames", 3)
        back, end = g.get("back_from"), g.get("end")

        def key(name, f, v):
            sock = vals[name].outputs[0]
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        frames = list(range(1, until + 2)) + (list(range(back, end + 2)) if back else [])
        for f in frames:
            key("w", f, (f * 7.31) % 1000)
        key("on", 1, 1.0); key("flash", 1, 0.0)
        key("on", until - nf + 1, 0.0); key("flash", until - nf + 1, 1.0)
        key("flash", until + 1, 0.0)
        if back:
            key("on", back, 1.0)
    finally:
        prefs.keyframe_new_interpolation_type = old
    # (v1 preview: Blender 5 ignored the preference above and eased between the keys, so the
    # static faded out from frame 1.) Every key is set to constant here, on the curves themselves
    ad = nt.animation_data
    try:
        curves = ad.action.fcurves
    except AttributeError:
        from bpy_extras import anim_utils
        curves = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return mat


def add_spot(mat, g):
    """A soft-edged ellipsoidal patch of another colour (24 Nov 2026), in the object's own rest
    coordinates (origin on the board under the object's centre, z up):
      outside: a watermelon's pale ground spot on its underside;
      inside: an egg's yolk, off-centre, matte and crumbly.
        "spot": {"at": [x, y, z] (m), "half": [a, b, c] (m), "color": [r, g, b],
                 "soft": 0.08 (edge width, share of the size), "wobble": 0.15 (uneven edge),
                 "roughness": 0.85 (optional), "crumb": {"mm": 0.5, "bump": 0.6} (optional)}
    A list of spots is allowed too."""
    if isinstance(g, list):
        for one in g:
            add_spot(mat, one)
        return mat
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = g["at"]
    div = nt.nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = g["half"]
    nt.links.new(attr.outputs["Vector"], sub.inputs[0])
    nt.links.new(sub.outputs[0], div.inputs[0])
    d = _spot_distance(nt, g, sub.outputs[0], div.outputs[0])
    if g.get("wobble"):
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = 1.0 / max(g["half"]) * 1.5
        noi.inputs["Detail"].default_value = 4
        nt.links.new(attr.outputs["Vector"], noi.inputs["Vector"])
        d = M("ADD", d, M("MULTIPLY", M("SUBTRACT", noi.outputs["Fac"], 0.5), 2 * g["wobble"]))
    # (11 Dec 2026) "soft": 0 made From Min equal From Max, and Blender's map range then gives 0: the spot
    # never showed (the disco ball's tiles, the piñata's sweets, the party popper's confetti). A crisp edge:
    soft = max(g.get("soft", 0.08), 0.004)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = 1.0 + soft / 2
    mr.inputs["From Max"].default_value = 1.0 - soft / 2
    nt.links.new(d, mr.inputs["Value"])
    k = mr.outputs[0]
    if g.get("smooth") and b.inputs["Normal"].is_linked:
        # 12 Dec 2026 (tree baubles): inside the patch the surface is smooth, without the bumps (needle
        # texture) laid down before it: the normal goes back to the true geometry's
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nm = nt.nodes.new("ShaderNodeMix")
        nm.data_type = "VECTOR"
        nt.links.new(k, nm.inputs["Factor"])
        nt.links.new(b.inputs["Normal"].links[0].from_socket, nm.inputs[4])
        nt.links.new(geo.outputs["Normal"], nm.inputs[5])
        nt.links.new(nm.outputs[1], b.inputs["Normal"])
    if g.get("emit"):
        # 12 Dec 2026 (tree lights): the patch glows in its own colour, "emit" = strength
        ec = nt.nodes.new("ShaderNodeMix")
        ec.data_type = "RGBA"
        nt.links.new(k, ec.inputs["Factor"])
        if b.inputs["Emission Color"].is_linked:
            nt.links.new(b.inputs["Emission Color"].links[0].from_socket, ec.inputs[6])
        else:
            ec.inputs[6].default_value = b.inputs["Emission Color"].default_value
        ec.inputs[7].default_value = (*g["color"], 1)
        nt.links.new(ec.outputs[2], b.inputs["Emission Color"])
        prev = (b.inputs["Emission Strength"].links[0].from_socket if b.inputs["Emission Strength"].is_linked
                else b.inputs["Emission Strength"].default_value)
        nt.links.new(M("ADD", prev, M("MULTIPLY", k, g["emit"])), b.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    color = (*g["color"], 1)
    if g.get("palette"):
        # candy filling (hollow chocolate Santa, 29 Nov 2026): the patch is packed with small
        # pieces, each one colour from the palette, with "color" (the chocolate) in the thin
        # gaps between them.  "palette": [[r,g,b], ...], "piece_mm": 3.0, "gap": 0.06
        pv = nt.nodes.new("ShaderNodeTexVoronoi")
        pv.inputs["Scale"].default_value = 1.0 / (g.get("piece_mm", 3.0) / 1000)
        pv.inputs["Randomness"].default_value = 0.9
        nt.links.new(attr.outputs["Vector"], pv.inputs["Vector"])
        psep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(pv.outputs["Color"], psep.inputs[0])
        pr = nt.nodes.new("ShaderNodeValToRGB")
        pr.color_ramp.interpolation = "CONSTANT"
        pals = g["palette"]
        pels = pr.color_ramp.elements
        pels[0].position, pels[0].color = 0.0, (*pals[0], 1)
        pels[1].position, pels[1].color = 1.0 / len(pals), (*pals[1 % len(pals)], 1)
        for i in range(2, len(pals)):
            pels.new(i / len(pals)).color = (*pals[i], 1)
        nt.links.new(psep.outputs[0], pr.inputs["Fac"])
        pe = nt.nodes.new("ShaderNodeTexVoronoi")
        pe.feature = "DISTANCE_TO_EDGE"
        pe.inputs["Scale"].default_value = pv.inputs["Scale"].default_value
        pe.inputs["Randomness"].default_value = 0.9
        nt.links.new(attr.outputs["Vector"], pe.inputs["Vector"])
        gap = M("LESS_THAN", pe.outputs["Distance"], g.get("gap", 0.06))
        pm = nt.nodes.new("ShaderNodeMix")
        pm.data_type = "RGBA"
        nt.links.new(gap, pm.inputs["Factor"])
        nt.links.new(pr.outputs["Color"], pm.inputs[6])
        pm.inputs[7].default_value = color
        nt.links.new(pm.outputs[2], mix.inputs[7])
        pb = nt.nodes.new("ShaderNodeBump")              # rounded pieces: high in the middle, low at the gaps
        pb.inputs["Distance"].default_value = g.get("piece_mm", 3.0) / 1000 * 0.3
        nt.links.new(pe.outputs["Distance"], pb.inputs["Height"])
        nt.links.new(M("MULTIPLY", k, g.get("bump", 0.5)), pb.inputs["Strength"])
        if b.inputs["Normal"].is_linked:
            nt.links.new(b.inputs["Normal"].links[0].from_socket, pb.inputs["Normal"])
        nt.links.new(pb.outputs["Normal"], b.inputs["Normal"])
    elif g.get("crumb"):
        # crumbly: small cells, each a little lighter or darker, with shadowed gaps between them
        cr = g["crumb"]
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 1.0 / (cr.get("mm", 0.5) / 1000)
        nt.links.new(attr.outputs["Vector"], vor.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vor.outputs["Color"], sep.inputs[0])
        shade = M("ADD", 1.0 - cr.get("var", 0.12), M("MULTIPLY", sep.outputs[0], 2 * cr.get("var", 0.12)))
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        mul.inputs[6].default_value = color
        comb = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(shade, comb.inputs[i])
        nt.links.new(comb.outputs[0], mul.inputs[7])
        nt.links.new(mul.outputs[2], mix.inputs[7])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = cr.get("mm", 0.5) / 1000 * 0.5
        nt.links.new(M("MULTIPLY", k, vor.outputs["Distance"]), bump.inputs["Height"])
        nt.links.new(M("MULTIPLY", k, cr.get("bump", 0.6)), bump.inputs["Strength"])
        if b.inputs["Normal"].is_linked:
            nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    else:
        mix.inputs[7].default_value = color
    nt.links.new(k, mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if "roughness" in g:
        rough = b.inputs["Roughness"]
        base_r = rough.links[0].from_socket if rough.is_linked else rough.default_value
        rm = nt.nodes.new("ShaderNodeMix")
        rm.data_type = "FLOAT"
        if isinstance(base_r, float):
            rm.inputs[2].default_value = base_r
        else:
            nt.links.new(base_r, rm.inputs[2])
        rm.inputs[3].default_value = g["roughness"]
        nt.links.new(k, rm.inputs[0])
        nt.links.new(rm.outputs[0], rough)
    if "metallic" in g:              # television (30 Nov 2026): chrome antennas
        met = b.inputs["Metallic"]
        base_m = met.links[0].from_socket if met.is_linked else met.default_value
        mm = nt.nodes.new("ShaderNodeMix")
        mm.data_type = "FLOAT"
        if isinstance(base_m, float):
            mm.inputs[2].default_value = base_m
        else:
            nt.links.new(base_m, mm.inputs[2])
        mm.inputs[3].default_value = g["metallic"]
        nt.links.new(k, mm.inputs[0])
        nt.links.new(mm.outputs[0], met)
    if "subsurface" in g:            # e.g. no see-through glow in an opaque yolk
        ss = b.inputs["Subsurface Weight"]
        base_s = ss.links[0].from_socket if ss.is_linked else ss.default_value
        sm = nt.nodes.new("ShaderNodeMix")
        sm.data_type = "FLOAT"
        if isinstance(base_s, float):
            sm.inputs[2].default_value = base_s
        else:
            nt.links.new(base_s, sm.inputs[2])
        sm.inputs[3].default_value = g["subsurface"]
        nt.links.new(k, sm.inputs[0])
        nt.links.new(sm.outputs[0], ss)
    return mat


def add_fibres(mat, g):
    """Short fuzzy fibres (kiwi v2, 24 Nov 2026), drawn in the shading only (no hair particles):
    a stretched noise, long along the fruit (X) and thin across it, used as a fine bump and a
    slight light-dark variation.
        "fibres": {"len_mm": 1.2, "w_mm": 0.12, "bump": 0.4, "var": 0.1}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    mp = nt.nodes.new("ShaderNodeMapping")
    L, Wd = g.get("len_mm", 1.2) / 1000, g.get("w_mm", 0.12) / 1000
    mp.inputs["Scale"].default_value = (1 / L, 1 / Wd, 1 / Wd)
    nt.links.new(attr.outputs["Vector"], mp.inputs["Vector"])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 1.0
    noi.inputs["Detail"].default_value = 2.0
    noi.inputs["Distortion"].default_value = 0.4
    nt.links.new(mp.outputs["Vector"], noi.inputs["Vector"])
    var = g.get("var", 0.1)
    k = M("ADD", 1.0 - var, M("MULTIPLY", noi.outputs["Fac"], 2 * var))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(k, comb.inputs[i])
    nt.links.new(comb.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = g.get("bump", 0.4)
    bump.inputs["Distance"].default_value = Wd * 0.5
    nt.links.new(noi.outputs["Fac"], bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def add_scuffs(mat, g):
    """Scuffed patches where the fuzz has rubbed off (kiwi v2, 24 Nov 2026): irregular patches,
    a little darker, with much less sheen.
        "scuffs": {"scale_mm": 10, "level": 0.6, "dark": 0.2, "sheen_cut": 0.8}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 1.0 / (g.get("scale_mm", 10) / 1000)
    noi.inputs["Detail"].default_value = 5.0
    noi.inputs["Roughness"].default_value = 0.6
    nt.links.new(attr.outputs["Vector"], noi.inputs["Vector"])
    t = g.get("level", 0.6)                    # noise level above which a patch shows (higher = fewer)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = t
    mr.inputs["From Max"].default_value = t + g.get("soft", 0.03)
    nt.links.new(noi.outputs["Fac"], mr.inputs["Value"])
    m = mr.outputs[0]
    k = M("SUBTRACT", 1.0, M("MULTIPLY", m, g.get("dark", 0.2)))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(k, comb.inputs[i])
    nt.links.new(comb.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    sw = b.inputs["Sheen Weight"].default_value
    nt.links.new(M("MULTIPLY", sw, M("SUBTRACT", 1.0, M("MULTIPLY", m, g.get("sheen_cut", 0.8)))), b.inputs["Sheen Weight"])
    return mat


def add_holes(mat, g):
    """Cheese holes (Swiss cheese, 25 Nov 2026), in the shading: round cavities of different sizes
    scattered through the block in rest space, so every face (outer skin and every cut face) that
    passes through one shows a round hole: darker inside, shaded like a hollow (lit on the far
    rim, shadowed on the near one), with a sunken bump so the rim catches the light.
        "holes": {"spacing_mm": 9, "r_min": 0.18, "r_max": 0.42 (shares of the spacing),
                  "share": 0.55 (share of cells with a hole), "dark": 0.45}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sp = g.get("spacing_mm", 9.0) / 1000
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1.0 / sp
    vor.inputs["Randomness"].default_value = 0.9
    nt.links.new(attr.outputs["Vector"], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    r0, r1 = g.get("r_min", 0.18), g.get("r_max", 0.42)
    rad = M("ADD", r0, M("MULTIPLY", M("POWER", sep.outputs[1], 1.6), r1 - r0))     # this cell's hole size
    keep = M("LESS_THAN", sep.outputs[2], g.get("share", 0.55))
    d = vor.outputs["Distance"]
    q = M("DIVIDE", d, rad)                               # 0 at the hole centre, 1 at its rim
    hole = M("MULTIPLY", keep, M("LESS_THAN", q, 1.0))
    # inside the hole: darker toward the middle (a hollow), with a soft rim
    shade = M("SUBTRACT", 1.0, M("MULTIPLY", hole, M("MULTIPLY", g.get("dark", 0.45), M("SUBTRACT", 1.0, M("MULTIPLY", q, q)))))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mul.inputs[6])
    else:
        mul.inputs[6].default_value = b.inputs["Base Color"].default_value
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(shade, comb.inputs[i])
    nt.links.new(comb.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    # a bowl-shaped dent: height = -(1 - q^2) inside the hole
    height = M("MULTIPLY", hole, M("SUBTRACT", M("MULTIPLY", q, q), 1.0))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = g.get("bump", 0.8)
    bump.inputs["Distance"].default_value = sp * 0.15
    nt.links.new(height, bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # holes are a touch shinier (the cut wall inside is smooth)
    rough = b.inputs["Roughness"]
    base_r = rough.links[0].from_socket if rough.is_linked else rough.default_value
    nt.links.new(M("SUBTRACT", base_r, M("MULTIPLY", hole, 0.12)), rough)
    return mat


def add_calyx_x(mat, g):
    """A leafy green calyx round the -X end of a lying fruit (strawberry, 26 Nov 2026), drawn with
    the same leaf pattern objects.py raises out of the skin: n pointed leaves reaching "reach"
    along the axis (in -1..1 units from the end), plus the whole end disc.
        "calyx_x": {"half_x": X/2, "centre_z": H/2, "n": 7, "reach": 0.38, "twist": 0.3,
                    "color": [r, g, b], "roughness": 0.6}"""
    import math as _m
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    sgn = -1.0 if g.get("end", -1) > 0 else 1.0                          # "end": +1 = the calyx is at +X
    u1 = M("ADD", 1.0, M("MULTIPLY", sgn, M("DIVIDE", sep.outputs["X"], g["half_x"])))   # 0 at the calyx end
    phi = M("ARCTAN2", M("SUBTRACT", sep.outputs["Z"], g["centre_z"]), sep.outputs["Y"])
    lobe = M("POWER", M("ADD", 0.5, M("MULTIPLY", 0.5, M("COSINE", M("ADD", M("MULTIPLY", phi, g.get("n", 7)), g.get("twist", 0.3))))), 3.0)
    # (mirroring x keeps phi: the leaf pattern is the same round the axis)
    tip = M("MULTIPLY", g.get("reach", 0.38), M("POWER", lobe, 0.5))
    leaf = M("MAXIMUM", M("LESS_THAN", u1, tip), M("LESS_THAN", u1, g.get("disc", 0.07)))
    if g.get("geo"):
        # v2c: the leaves are real geometry standing off the skin, so a point is leaf where it lies
        # outside the body's model (the egg taper), plus the small end disc and the stem
        import rounds_plan
        k = g["egg"]
        m = rounds_plan.egg_m(k)
        u = M("DIVIDE", sep.outputs["X"], g["half_x"])
        f = M("DIVIDE", M("ADD", 1.0, M("MULTIPLY", M("MINIMUM", M("MAXIMUM", u, -1.0), 1.0), k)), m)
        yy = M("DIVIDE", sep.outputs["Y"], M("MULTIPLY", f, g["half_y"]))
        zz = M("DIVIDE", M("SUBTRACT", sep.outputs["Z"], g["centre_z"]), M("MULTIPLY", f, g["half_z"]))
        rho = M("SQRT", M("ADD", M("ADD", M("MULTIPLY", u, u), M("MULTIPLY", yy, yy)), M("MULTIPLY", zz, zz)))
        leaf = M("MAXIMUM", M("GREATER_THAN", rho, g.get("thr", 1.004)), M("LESS_THAN", u1, g.get("disc", 0.07)))
        # no seed pits on the leaves: the skin's bump (grain) is faded out where it is leaf
        for n in list(nt.nodes):
            if n.type == "BUMP" and not n.inputs["Strength"].is_linked:
                st = n.inputs["Strength"].default_value
                nt.links.new(M("MULTIPLY", st, M("SUBTRACT", 1.0, leaf)), n.inputs["Strength"])
    if g.get("emit"):
        # 12 Dec 2026 (tree lights): the patch glows in its own colour, "emit" = strength
        ec = nt.nodes.new("ShaderNodeMix")
        ec.data_type = "RGBA"
        nt.links.new(k, ec.inputs["Factor"])
        if b.inputs["Emission Color"].is_linked:
            nt.links.new(b.inputs["Emission Color"].links[0].from_socket, ec.inputs[6])
        else:
            ec.inputs[6].default_value = b.inputs["Emission Color"].default_value
        ec.inputs[7].default_value = (*g["color"], 1)
        nt.links.new(ec.outputs[2], b.inputs["Emission Color"])
        prev = (b.inputs["Emission Strength"].links[0].from_socket if b.inputs["Emission Strength"].is_linked
                else b.inputs["Emission Strength"].default_value)
        nt.links.new(M("ADD", prev, M("MULTIPLY", k, g["emit"])), b.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (*g["color"], 1)
    nt.links.new(leaf, mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    rough = b.inputs["Roughness"]
    base_r = rough.links[0].from_socket if rough.is_linked else rough.default_value
    rm = nt.nodes.new("ShaderNodeMix")
    rm.data_type = "FLOAT"
    if isinstance(base_r, float):
        rm.inputs[2].default_value = base_r
    else:
        nt.links.new(base_r, rm.inputs[2])
    rm.inputs[3].default_value = g.get("roughness", 0.6)
    nt.links.new(leaf, rm.inputs[0])
    nt.links.new(rm.outputs[0], rough)
    cw = b.inputs["Coat Weight"]
    nt.links.new(M("MULTIPLY", cw.default_value, M("SUBTRACT", 1.0, leaf)), cw)    # leaves are matte
    return mat


def add_cane_stripes(mat, g):
    """Candy cane stripes (30 Nov 2026): bands that wind round the tube and run through the whole
    candy, so every cut face shows them too. The band position follows the cane's centreline
    (the stick, the half-circle hook, the tail; numbers from silhouette.CANDY_CANE), tilted by
    the height above the tube's middle so they spiral.
        "cane_stripes": {"pitch_mm": 10, "slant": 1.0, "share": 0.38, "red": [r,g,b],
                         "white": [r,g,b], "thin": {"color": [r,g,b], "at": 0.62, "w": 0.07},
                         "H": 0.012}"""
    import math
    import silhouette
    sp = silhouette.CANDY_CANE
    x0, x1, (cx, cy), R, xt = silhouette.cane_path(sp)
    dy = sp.get("dy", 0.0)
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    x = sep.outputs["X"]
    y = M("SUBTRACT", sep.outputs["Y"], dy)
    zc = M("SUBTRACT", sep.outputs["Z"], g.get("H", 0.012) / 2)
    # distance along the centreline: the stick is plain x; round the hook, x1 plus the arc; on
    # the tail, past the half circle and back toward -x
    phi = M("ARCTAN2", M("SUBTRACT", y, cy), M("SUBTRACT", x, cx))          # -pi/2 .. pi/2 on the hook
    s_hook = M("ADD", x1, M("MULTIPLY", R, M("ADD", phi, math.pi / 2)))
    s_tail = M("ADD", x1 + R * math.pi, M("SUBTRACT", x1, x))
    hook = M("GREATER_THAN", x, cx)
    tail = M("MULTIPLY", M("SUBTRACT", 1.0, hook), M("GREATER_THAN", y, cy))
    stick = M("SUBTRACT", M("SUBTRACT", 1.0, hook), tail)
    s = M("ADD", M("ADD", M("MULTIPLY", x, stick), M("MULTIPLY", s_hook, hook)), M("MULTIPLY", s_tail, tail))
    pitch = g.get("pitch_mm", 10.0) / 1000
    t = M("DIVIDE", M("ADD", s, M("MULTIPLY", zc, g.get("slant", 1.0))), pitch)
    f = M("FRACT", t)
    red = M("LESS_THAN", f, g.get("share", 0.38))
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*g.get("white", [0.9, 0.88, 0.85]), 1)
    mx.inputs[7].default_value = (*g.get("red", [0.7, 0.01, 0.02]), 1)
    nt.links.new(red, mx.inputs["Factor"])
    out = mx.outputs[2]
    th = g.get("thin")
    if th:
        thin = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", f, th.get("at", 0.62))), th.get("w", 0.07) / 2)
        mx2 = nt.nodes.new("ShaderNodeMix")
        mx2.data_type = "RGBA"
        nt.links.new(out, mx2.inputs[6])
        mx2.inputs[7].default_value = (*th.get("color", [0.7, 0.01, 0.02]), 1)
        nt.links.new(thin, mx2.inputs["Factor"])
        out = mx2.outputs[2]
    nt.links.new(out, b.inputs["Base Color"])
    return mat


def add_swirl(mat, g):
    """Peppermint swirl (4 Dec 2026, #049): red and white arms twisting out from the centre, the
    same all the way through the sweet, so every cut face shows the pinwheel too.
        "swirl": {"arms": 8, "twist": 60.0, "share": 0.5, "red": [r,g,b], "white": [r,g,b],
                  "centre": [x, y], "core_mm": 2.5}
    "twist" is how many radians an arm turns per metre out from the centre (60 = about 1/2 turn
    across a 7 cm sweet's radius); "core_mm" a plain white dot in the middle."""
    import math
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    cx, cy = g.get("centre", [0.0, 0.0])
    dx = M("SUBTRACT", sep.outputs["X"], cx)
    dy = M("SUBTRACT", sep.outputs["Y"], cy)
    r = M("SQRT", M("ADD", M("MULTIPLY", dx, dx), M("MULTIPLY", dy, dy)))
    ang = M("ARCTAN2", dy, dx)
    t = M("MULTIPLY", M("ADD", ang, M("MULTIPLY", r, g.get("twist", 60.0))), g.get("arms", 8) / (2 * math.pi))
    red = M("LESS_THAN", M("FRACT", t), g.get("share", 0.5))
    red = M("MULTIPLY", red, M("GREATER_THAN", r, g.get("core_mm", 2.5) / 1000))
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*g.get("white", [0.92, 0.9, 0.88]), 1)
    mx.inputs[7].default_value = (*g.get("red", [0.75, 0.01, 0.02]), 1)
    nt.links.new(red, mx.inputs["Factor"])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return mat


def add_spiral(mat, g):
    """Swiss roll (4 Dec 2026, #050): a cream spiral rolled up in the sponge, round the long (x)
    axis, the same all along the roll, so every cross cut shows the spiral. On the skin, "ends_mm"
    limits it to the two flat ends (the curved side stays plain baked sponge).
        "spiral": {"pitch_mm": 7, "share": 0.3, "cream": [r,g,b], "sponge": [r,g,b],
                   "centre": [y, z], "ends_mm": 2.0, "half_x": 0.0425}"""
    import math
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    cy, cz = g.get("centre", [0.0, 0.0225])
    dy = M("SUBTRACT", sep.outputs["Y"], cy)
    dz = M("SUBTRACT", sep.outputs["Z"], cz)
    r = M("SQRT", M("ADD", M("MULTIPLY", dy, dy), M("MULTIPLY", dz, dz)))
    ang = M("ARCTAN2", dz, dy)
    t = M("SUBTRACT", M("DIVIDE", r, g.get("pitch_mm", 7.0) / 1000), M("DIVIDE", ang, 2 * math.pi))
    cream = M("LESS_THAN", M("FRACT", t), g.get("share", 0.3))
    if g.get("ends_mm"):
        near_end = M("GREATER_THAN", M("ABSOLUTE", sep.outputs["X"]), g["half_x"] - g["ends_mm"] / 1000)
        cream = M("MULTIPLY", cream, near_end)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    old = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    if old is not None:
        nt.links.new(old, mx.inputs[6])
    else:
        mx.inputs[6].default_value = (*g.get("sponge", [0.85, 0.6, 0.3]), 1)
    mx.inputs[7].default_value = (*g.get("cream", [0.95, 0.92, 0.85]), 1)
    nt.links.new(cream, mx.inputs["Factor"])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return mat


def add_diamonds(mat, g):
    """Pineapple skin (4 Dec 2026, #055): a diamond grid of dark grooves wound round a body lying
    along x, with a darker 'eye' in the middle of every diamond and a lighter golden ridge.
        "diamonds": {"pitch_mm": 9, "line": 0.1, "eye": 0.22, "groove": [r,g,b], "eye_color": [r,g,b],
                     "centre": [y, z], "radius": 0.03, "until_x": 0.045}
    Only for |x| < "until_x" (the crown end keeps its own colours)."""
    import math
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    cy, cz = g.get("centre", [0.0, 0.03])
    arc = M("MULTIPLY", M("ARCTAN2", M("SUBTRACT", sep.outputs["Z"], cz), M("SUBTRACT", sep.outputs["Y"], cy)),
            g.get("radius", 0.03))                     # distance round the body (m)
    p = g.get("pitch_mm", 9.0) / 1000
    u = M("DIVIDE", M("ADD", sep.outputs["X"], arc), p)
    v = M("DIVIDE", M("SUBTRACT", sep.outputs["X"], arc), p)
    fu = M("ABSOLUTE", M("SUBTRACT", M("FRACT", u), 0.5))     # 0.5 on a groove, 0 mid-diamond
    fv = M("ABSOLUTE", M("SUBTRACT", M("FRACT", v), 0.5))
    groove = M("MAXIMUM", M("GREATER_THAN", fu, 0.5 - g.get("line", 0.1) / 2), M("GREATER_THAN", fv, 0.5 - g.get("line", 0.1) / 2))
    eye = M("LESS_THAN", M("ADD", fu, fv), g.get("eye", 0.22))
    on = M("LESS_THAN", M("ABSOLUTE", sep.outputs["X"]), g.get("until_x", 1.0))
    old = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    out = old
    for mask, col in ((groove, g.get("groove", [0.2, 0.1, 0.02])), (eye, g.get("eye_color", [0.3, 0.16, 0.04]))):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        if out is not None:
            nt.links.new(out, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.inputs["Base Color"].default_value
        mx.inputs[7].default_value = (*col, 1)
        nt.links.new(M("MULTIPLY", mask, on), mx.inputs["Factor"])
        out = mx.outputs[2]
    nt.links.new(out, b.inputs["Base Color"])
    return mat


def add_zbands(mat, g, wobble=None):
    """Horizontal colour bands by height (layer-stack family, 26 Nov 2026): a layer cake's sponge,
    cream and ganache layers, the same on its sides and on every cut face.
        "z_bands": [{"until_z": 0.012, "color": [r, g, b], "roughness": 0.6}, ..., {"color": ...}]
    Bands run from the bottom up; each "until_z" (m above the board) is that band's top; the last
    band has none and runs to the top."""
    nt = mat.node_tree
    b = _bsdf(mat)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    top = g[-2]["until_z"] * 1.5 if len(g) > 1 else 1.0      # the ramp's span (m), past the last edge
    span = nt.nodes.new("ShaderNodeMath")
    span.operation = "DIVIDE"
    span.inputs[1].default_value = top
    zin = sep.outputs["Z"]
    if wobble:
        # 19 Dec 2026 (club sandwich try2): wavy layer edges (lettuce ruffles, uneven slices) instead of ruler-straight
        # bands: the height used for the lookup is nudged by 3D noise, "z_wobble": {"mm": 1.2, "scale_mm": 7}
        wn = nt.nodes.new("ShaderNodeTexNoise")
        wn.inputs["Scale"].default_value = 1000.0 / wobble.get("scale_mm", 7.0)
        wn.inputs["Detail"].default_value = wobble.get("detail", 3.0)
        nt.links.new(attr.outputs["Vector"], wn.inputs["Vector"])
        zin = _M(nt, "ADD", zin, _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", wn.outputs["Fac"], 0.5), 2 * wobble.get("mm", 1.2) / 1000.0))
    nt.links.new(zin, span.inputs[0])
    keys = ["color", "roughness"] + (["color2"] if any("color2" in band for band in g) else [])
    pat = None
    if "color2" in keys:
        # 19 Dec 2026: a second colour per band (lettuce veins, bacon fat streaks, tomato seeds), mixed in by noise;
        # bands without "color2" use their own colour (no change). "pattern_mm" (all bands, from the first that has it)
        pm = next((band["pattern_mm"] for band in g if "pattern_mm" in band), 1.5)
        pn = nt.nodes.new("ShaderNodeTexNoise")
        pn.inputs["Scale"].default_value = 1000.0 / pm
        pn.inputs["Detail"].default_value = 4.0
        pn.inputs["Distortion"].default_value = 1.2
        nt.links.new(attr.outputs["Vector"], pn.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.45
        mr.inputs["From Max"].default_value = 0.62
        nt.links.new(pn.outputs["Fac"], mr.inputs["Value"])
        pat = mr.outputs[0]
    ramps = {}
    for key in keys:
        if key == "roughness" and not all("roughness" in band for band in g):
            continue
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        els = ramp.color_ramp.elements
        z0 = 0.0
        for i, band in enumerate(g):
            val = ((*band["color"], 1) if key == "color" else (*band.get("color2", band["color"]), 1) if key == "color2"
                   else (band["roughness"],) * 3 + (1,))
            if i == 0:
                els[0].position, els[0].color = 0.0, val
            elif i == 1:
                els[1].position, els[1].color = z0 / top, val
            else:
                e = els.new(z0 / top)
                e.color = val
            z0 = band.get("until_z", z0)
        nt.links.new(span.outputs[0], ramp.inputs["Fac"])
        ramps[key] = ramp
        if key == "color2":
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(pat, mx.inputs["Factor"])
            nt.links.new(ramps["color"].outputs["Color"], mx.inputs[6])
            nt.links.new(ramp.outputs["Color"], mx.inputs[7])
            nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        elif key == "color":
            nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        else:
            sepc = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(ramp.outputs["Color"], sepc.inputs[0])
            nt.links.new(sepc.outputs[0], b.inputs["Roughness"])
    return mat


def add_axis_bands(mat, g):
    """Colour bands along one axis, through the whole object (gummy bear, 1 Dec 2026): the same
    stripes on the outside and on every cut face, like add_zbands but along x or y.
        "axis_bands": {"axis": "Y", "from": -0.042, "bands": [{"until": -0.028, "color": [r, g, b]}, ...,
                       {"color": [r, g, b]}], "soft": 0.0006}
    "from" is where the first band starts (m), each "until" a band's far edge, the last band runs on.
    "soft" blurs each edge a little (m) so it reads as gel, not paint."""
    nt = mat.node_tree
    b = _bsdf(mat)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    bands = g["bands"]
    lo = g.get("from", 0.0)
    hi = bands[-2]["until"] + (bands[-2]["until"] - lo) * 0.5 if len(bands) > 1 else lo + 1.0
    span = hi - lo
    v = _M(nt, "DIVIDE", _M(nt, "SUBTRACT", sep.outputs[g.get("axis", "Y").upper()], lo), span)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    soft = g.get("soft", 0.0)
    ramp.color_ramp.interpolation = "EASE" if soft else "CONSTANT"
    els = ramp.color_ramp.elements
    pos = []
    edge = lo
    for i, band in enumerate(bands):
        c = (*band["color"], 1)
        if soft and i:
            pos.append(((edge + soft / 2 - lo) / span, c))
        else:
            pos.append((max(0.0, (edge - lo) / span), c))
        if "until" in band:
            nxt = band["until"]
            if soft:
                pos.append(((nxt - soft / 2 - lo) / span, c))
            edge = nxt
    els[0].position, els[0].color = pos[0]
    els[1].position, els[1].color = pos[1]
    for p_, c in pos[2:]:
        e = els.new(min(1.0, max(0.0, p_)))
        e.color = c
    nt.links.new(v, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return mat


def add_strands(mat, g):
    """Thin crunchy strands in a filling (Dubai chocolate bar, 1 Dec 2026: golden kataifi in green
    pistachio cream), drawn in the shading on cut faces: stretched noise along two directions,
    thresholded into thin streaks, only inside the core box (not in the chocolate shell).
        "strands": {"color": [r, g, b], "core_half": [hx, hy, hz], "core_centre": [x, y, z],
                    "len_mm": 6, "w_mm": 0.35, "share": 0.22, "roughness": 0.45}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    L, Wd = g.get("len_mm", 6.0) / 1000, g.get("w_mm", 0.35) / 1000
    lines = None
    for k, sc in enumerate(((1 / L, 1 / Wd, 1 / Wd), (1 / Wd, 1 / L, 1 / Wd), (1 / (0.7 * L), 1 / (0.7 * L), 1 / Wd))):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = sc
        mp.inputs["Location"].default_value = (0.37 * k, 1.3 * k, 0.71 * k)
        nt.links.new(attr.outputs["Vector"], mp.inputs["Vector"])
        noi = nt.nodes.new("ShaderNodeTexNoise")
        noi.inputs["Scale"].default_value = 1.0
        noi.inputs["Detail"].default_value = 1.0
        noi.inputs["Distortion"].default_value = 0.6
        nt.links.new(mp.outputs["Vector"], noi.inputs["Vector"])
        # a thin streak where the noise crosses its middle (a contour line, not a blob)
        band = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", noi.outputs["Fac"], 0.5)), g.get("share", 0.22) * 0.1)
        lines = band if lines is None else M("MAXIMUM", lines, band)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    hx, hy, hz = g["core_half"]
    cx, cy, cz = g.get("core_centre", (0, 0, hz))
    core = None
    for comp, c, h in (("X", cx, hx), ("Y", cy, hy), ("Z", cz, hz)):
        m = M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", sep.outputs[comp], c)), h)
        core = m if core is None else M("MULTIPLY", core, m)
    fac = M("MULTIPLY", lines, core)
    if g.get("emit"):
        # 12 Dec 2026 (tree lights): the patch glows in its own colour, "emit" = strength
        ec = nt.nodes.new("ShaderNodeMix")
        ec.data_type = "RGBA"
        nt.links.new(k, ec.inputs["Factor"])
        if b.inputs["Emission Color"].is_linked:
            nt.links.new(b.inputs["Emission Color"].links[0].from_socket, ec.inputs[6])
        else:
            ec.inputs[6].default_value = b.inputs["Emission Color"].default_value
        ec.inputs[7].default_value = (*g["color"], 1)
        nt.links.new(ec.outputs[2], b.inputs["Emission Color"])
        prev = (b.inputs["Emission Strength"].links[0].from_socket if b.inputs["Emission Strength"].is_linked
                else b.inputs["Emission Strength"].default_value)
        nt.links.new(M("ADD", prev, M("MULTIPLY", k, g["emit"])), b.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (*g.get("color", [0.8, 0.45, 0.08]), 1)
    nt.links.new(fac, mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if "roughness" in g:
        rm = nt.nodes.new("ShaderNodeMix")
        rm.data_type = "FLOAT"
        if b.inputs["Roughness"].is_linked:
            nt.links.new(b.inputs["Roughness"].links[0].from_socket, rm.inputs[2])
        else:
            rm.inputs[2].default_value = b.inputs["Roughness"].default_value
        rm.inputs[3].default_value = g["roughness"]
        nt.links.new(fac, rm.inputs[0])
        nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    return mat


def add_stem(mat, g):
    """A green stem patch at the +X end of a lying fruit (tomato, 23 Nov 2026): the skin turns
    to the stem colour, matte, from "from_x" (m, along the axis) outwards, with a soft edge.
        "stem": {"color": [r, g, b], "from_x": 0.031, "soft": 0.002, "roughness": 0.6}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    out = g.get("outside")
    if out:
        # calyx (upright tomato, 24 Nov 2026): green wherever the skin sits outside the body
        # ellipsoid, i.e. on the raised leaves and stem (objects.py), with a soft edge.
        #   "outside": {"half": [X/2, W/2, H/2], "centre": [0, 0, H/2], "from": 1.006, "to": 1.014}
        sub = nt.nodes.new("ShaderNodeVectorMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = out["centre"]
        div = nt.nodes.new("ShaderNodeVectorMath")
        div.operation = "DIVIDE"
        div.inputs[1].default_value = out["half"]
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(attr.outputs["Vector"], sub.inputs[0])
        nt.links.new(sub.outputs[0], div.inputs[0])
        nt.links.new(div.outputs[0], ln.inputs[0])
        mr.inputs["From Min"].default_value = out.get("from", 1.006)
        mr.inputs["From Max"].default_value = out.get("to", 1.014)
        nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    else:
        mr.inputs["From Min"].default_value = g["from_x"] - g.get("soft", 0.002)
        mr.inputs["From Max"].default_value = g["from_x"]
        nt.links.new(sep.outputs["X"], mr.inputs["Value"])
    k = mr.outputs[0]
    if g.get("axis_r"):
        # apple (25 Nov 2026): only a thin rod round the fruit's axis (the stem), not the whole end
        rad = M("SQRT", M("ADD", M("MULTIPLY", sep.outputs["Y"], sep.outputs["Y"]),
                         M("POWER", M("SUBTRACT", sep.outputs["Z"], g.get("axis_z", 0.0)), 2.0)))
        rr_ = nt.nodes.new("ShaderNodeMapRange")
        rr_.interpolation_type = "SMOOTHSTEP"
        rr_.inputs["From Min"].default_value = g["axis_r"] * 1.25
        rr_.inputs["From Max"].default_value = g["axis_r"]
        nt.links.new(rad, rr_.inputs["Value"])
        k = M("MULTIPLY", k, rr_.outputs[0])
    if g.get("emit"):
        # 12 Dec 2026 (tree lights): the patch glows in its own colour, "emit" = strength
        ec = nt.nodes.new("ShaderNodeMix")
        ec.data_type = "RGBA"
        nt.links.new(k, ec.inputs["Factor"])
        if b.inputs["Emission Color"].is_linked:
            nt.links.new(b.inputs["Emission Color"].links[0].from_socket, ec.inputs[6])
        else:
            ec.inputs[6].default_value = b.inputs["Emission Color"].default_value
        ec.inputs[7].default_value = (*g["color"], 1)
        nt.links.new(ec.outputs[2], b.inputs["Emission Color"])
        prev = (b.inputs["Emission Strength"].links[0].from_socket if b.inputs["Emission Strength"].is_linked
                else b.inputs["Emission Strength"].default_value)
        nt.links.new(M("ADD", prev, M("MULTIPLY", k, g["emit"])), b.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (*g["color"], 1)
    nt.links.new(k, mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    rough = b.inputs["Roughness"]
    base_r = rough.links[0].from_socket if rough.is_linked else rough.default_value
    nt.links.new(M("ADD", base_r, M("MULTIPLY", k, g.get("roughness", 0.6) - (rough.default_value if not rough.is_linked else 0.3))), rough)
    return mat


def add_pressed_squares(mat, p):
    """A chocolate bar's top (22 Nov 2026): a grid of pressed squares, each with a small
    bevel, thin darker grooves between them. Drawn as shading (colour + bump on both the
    base and the satin coat, so the coat catches soft highlights along every square's edge),
    pinned to each piece's "rest" position so a cut cube keeps its bit of the pattern.
        "pressed_squares": {"nx": squares along the bar, "ny": across, "size": [X, W] (m),
                            "top_z": bar height (m), "groove_mm", "bevel_mm", "depth_mm",
                            "groove_dark": how much darker the grooves are (0..1)}
    Only the top face gets it (it fades out over the top 1.5 mm of the sides)."""
    nt = mat.node_tree
    b = _bsdf(mat)

    def M(op, x, y=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    X, W = p["size"]
    top = p["top_z"]
    sx, sy = X / p.get("nx", 6), W / p.get("ny", 4)
    groove, bevel = p.get("groove_mm", 1.0) / 1000, p.get("bevel_mm", 1.2) / 1000
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])

    def edge_dist(coord, origin, step):
        u = M("FRACT", M("DIVIDE", M("SUBTRACT", coord, origin), step))
        return M("MULTIPLY", M("MINIMUM", u, M("SUBTRACT", 1.0, u)), step)     # metres to the nearest groove
    d = M("MINIMUM", edge_dist(sep.outputs["X"], -X / 2, sx), edge_dist(sep.outputs["Y"], -W / 2, sy))
    # 0 in the groove, rising over the bevel, 1 on the square's flat top
    h = M("MINIMUM", M("MAXIMUM", M("DIVIDE", M("SUBTRACT", d, groove / 2), bevel), 0.0), 1.0)
    h = M("MULTIPLY", M("MULTIPLY", h, h), M("SUBTRACT", 3.0, M("MULTIPLY", h, 2.0)))    # smooth shoulder
    on_top = nt.nodes.new("ShaderNodeMapRange")
    on_top.inputs["From Min"].default_value, on_top.inputs["From Max"].default_value = top - 0.0015, top - 0.0003
    nt.links.new(sep.outputs["Z"], on_top.inputs["Value"])
    w = on_top.outputs["Result"]
    height = M("MULTIPLY", h, w)
    # grooves a little darker (they get less light in real life)
    dark = M("SUBTRACT", 1.0, M("MULTIPLY", M("SUBTRACT", 1.0, height), M("MULTIPLY", w, p.get("groove_dark", 0.3))))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[6].default_value = b.inputs["Base Color"].default_value[:]
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mul.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(dark, comb.inputs[i])
    nt.links.new(comb.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = p.get("depth_mm", 1.2) / 1000
    nt.links.new(height, bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Coat Normal"])   # the satin coat follows the squares too
    return mat


def _M(nt, op, x, y=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((x, y)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def add_segments(mat, g, depth, centre):
    """Citrus segments (lime, 22 Nov 2026): around the fruit's stem axis (X), thin pale
    membranes run out from a small pale core to the pith, splitting the flesh into "count"
    wedges, and each wedge has a juice-vesicle texture (small elongated cells, lighter edges).
        "segments": {"count": 10, "membrane": [r, g, b], "membrane_w": 0.035 (share of a wedge),
                     "core": 0.14 (core radius, share of the fruit), "until": 0.86 (where the
                     pith starts), "vesicle_mm": 1.2, "vesicle_light": 0.25}"""
    import math
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    yy = sep.outputs["Y"]
    zz = M("SUBTRACT", sep.outputs["Z"], centre[2])
    if g.get("axis", "x") == "z":
        # upright fruit (tomato v3, 24 Nov 2026): chambers around the vertical stem axis
        ang = M("ARCTAN2", yy, M("SUBTRACT", sep.outputs["X"], centre[0]))
    else:
        ang = M("ARCTAN2", zz, yy)                              # -pi .. pi around the stem axis
    u = M("FRACT", M("DIVIDE", M("ADD", ang, math.pi), 2 * math.pi / g.get("count", 10)))
    edge = M("MINIMUM", u, M("SUBTRACT", 1.0, u))               # 0 on a membrane, 0.5 mid-wedge
    flesh = M("LESS_THAN", depth, g.get("until", 0.86))         # inside the pith ring
    memb = M("LESS_THAN", edge, g.get("membrane_w", 0.035))
    core = M("LESS_THAN", depth, g.get("core", 0.14))
    if g.get("soft"):
        # strawberry v5 (28 Nov 2026): soft, faint streaks that fade out toward the rim and a soft
        # lighter core (hard lines read as a clock face)
        def ramp(v, a, b, hi):
            n = nt.nodes.new("ShaderNodeMapRange")
            n.interpolation_type = "SMOOTHSTEP"
            n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
            n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = hi, 0.0
            nt.links.new(v, n.inputs["Value"])
            return n.outputs[0]
        fade = ramp(depth, 0.15, g.get("until", 0.86), 1.0)
        memb = M("MULTIPLY", ramp(edge, 0.0, g.get("membrane_w", 0.035), g.get("streak", 0.55)), fade)
        core = ramp(depth, g.get("core", 0.14) * 0.4, g.get("core", 0.14), g.get("core_light", 0.8))
    pale = M("MULTIPLY", flesh, M("MAXIMUM", memb, core))
    xm = None
    if g.get("x_half_m"):
        # apple (25 Nov 2026): the core star and seed pockets only reach part way along the axis
        # (a real core is shorter than the fruit), fading out over the last 20%
        xr = nt.nodes.new("ShaderNodeMapRange")
        xr.interpolation_type = "SMOOTHSTEP"
        xr.inputs["From Min"].default_value = g["x_half_m"]
        xr.inputs["From Max"].default_value = g["x_half_m"] * 0.8
        nt.links.new(M("ABSOLUTE", M("SUBTRACT", sep.outputs["X"], g.get("x_centre_m", 0.0))), xr.inputs["Value"])
        xm = xr.outputs[0]
        pale = M("MULTIPLY", pale, xm)
    # juice vesicles: elongated cells pointing out from the axis, lighter at their edges
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 1.0 / (g.get("vesicle_mm", 1.2) / 1000)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.5, 1.0, 1.0)          # stretched along the axis
    nt.links.new(attr.outputs["Vector"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    ves = M("MULTIPLY", M("MULTIPLY", M("LESS_THAN", vor.outputs["Distance"], 0.08), flesh), g.get("vesicle_light", 0.25))
    src = b.inputs["Base Color"].links[0].from_socket
    sc = g.get("sacs")
    if sc:
        # juice sacs (orange v3, 24 Nov 2026): long teardrop cells pointing out from the centre,
        # lighter in the middle and a little darker at their edges, no pale net between them.
        # Built in polar coordinates around the fruit's axis: radial length "len_mm", width "w_mm".
        #   "sacs": {"len_mm": 4.0, "w_mm": 1.3, "radius_mm": 35, "light": 0.35, "dark": 0.25, "vary": 0.12}
        R = sc.get("radius_mm", 35.0)
        rad = depth                                            # 0 at the centre, 1 at the skin
        # plain angle (not angle x radius: that sheared every radial line into a spiral). The
        # sacs fan out like real ones: about w_mm wide halfway out, narrower at the core.
        arc = M("MULTIPLY", ang, 0.5)
        ax = M("SUBTRACT", sep.outputs["Z"], centre[2]) if g.get("axis", "x") == "z" else sep.outputs["X"]
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(M("MULTIPLY", rad, R / sc.get("len_mm", 4.0)), comb.inputs[0])
        nt.links.new(M("MULTIPLY", arc, R / sc.get("w_mm", 1.3)), comb.inputs[1])
        nt.links.new(M("MULTIPLY", ax, 1000.0 / sc.get("w_mm", 1.3)), comb.inputs[2])
        sv2 = nt.nodes.new("ShaderNodeTexVoronoi")
        sv2.feature = "F1"
        sv2.inputs["Scale"].default_value = 1.0
        nt.links.new(comb.outputs[0], sv2.inputs["Vector"])
        sep2 = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(sv2.outputs["Color"], sep2.inputs[0])
        dd = sv2.outputs["Distance"]
        centre_l = M("SUBTRACT", 1.0, M("MINIMUM", 1.0, M("DIVIDE", dd, 0.5)))      # 1 mid-sac, 0 at the edge
        edge_d = M("MAXIMUM", 0.0, M("DIVIDE", M("SUBTRACT", dd, 0.38), 0.2))       # 0 inside, up to 1 at the edge
        shade = M("ADD", M("ADD", 1.0, M("MULTIPLY", centre_l, sc.get("light", 0.35))),
                  M("SUBTRACT", M("MULTIPLY", M("SUBTRACT", sep2.outputs[0], 0.5), 2 * sc.get("vary", 0.12)),
                    M("MULTIPLY", M("MINIMUM", edge_d, 1.0), sc.get("dark", 0.25))))
        k = M("ADD", 1.0, M("MULTIPLY", flesh, M("SUBTRACT", shade, 1.0)))         # only in the flesh
        kc = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(k, kc.inputs[i])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(src, mul.inputs[6])
        nt.links.new(kc.outputs[0], mul.inputs[7])
        src = mul.outputs[2]
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.blend_type = "SCREEN"
    nt.links.new(src, mix1.inputs[6])
    mix1.inputs[7].default_value = (1, 1, 0.9, 1)
    nt.links.new(ves, mix1.inputs["Factor"])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(mix1.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (*g.get("membrane", [0.75, 0.8, 0.55]), 1)
    nt.links.new(pale, mix2.inputs["Factor"])
    out = mix2.outputs[2]
    pk = g.get("pockets")
    if pk:
        # seed pockets (apple, 25 Nov 2026): one per wedge, in the middle of it, an almond-shaped
        # cavity (lighter, a little translucent) holding one dark brown seed.
        #   "pockets": {"from": 0.12, "to": 0.32, "w": 0.16, "color": [r,g,b],
        #               "seed_from": 0.15, "seed_to": 0.28, "seed_w": 0.08, "seed_color": [r,g,b]}
        mid = M("ABSOLUTE", M("SUBTRACT", edge, 0.5))          # 0 mid-wedge
        def almond(d0, d1, wd):
            t = M("DIVIDE", M("SUBTRACT", depth, d0), d1 - d0)  # 0..1 across the band
            inband = M("MULTIPLY", M("GREATER_THAN", t, 0.0), M("LESS_THAN", t, 1.0))
            half = M("MULTIPLY", wd, M("POWER", M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", t, M("SUBTRACT", 1.0, t)), 4.0), 0.0), 0.6))
            return M("MULTIPLY", inband, M("LESS_THAN", mid, half))
        pocket = almond(pk.get("from", 0.12), pk.get("to", 0.32), pk.get("w", 0.16))
        seed = almond(pk.get("seed_from", 0.15), pk.get("seed_to", 0.28), pk.get("seed_w", 0.08))
        if xm is not None:
            pocket, seed = M("MULTIPLY", pocket, xm), M("MULTIPLY", seed, xm)
        for mask, col in ((pocket, pk.get("color", [0.8, 0.75, 0.55])), (seed, pk.get("seed_color", [0.2, 0.1, 0.04]))):
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(out, mx.inputs[6])
            mx.inputs[7].default_value = (*col, 1)
            nt.links.new(mask, mx.inputs["Factor"])
            out = mx.outputs[2]
    sd = g.get("seeds")
    if sd:
        # seeds in the jelly (tomato, 23 Nov 2026): small pale oval dots scattered through each
        # chamber, away from the walls, the core and the outer flesh. Optional: only recipes
        # with "seeds" get them.
        #   "seeds": {"mm": 2.4 (spacing), "size": 0.28 (dot radius, share of the spacing),
        #             "share": 0.6 (share of spots that hold a seed), "color": [r, g, b],
        #             "from": 0.35, "to": 0.7 (depth band they sit in)}
        sv = nt.nodes.new("ShaderNodeTexVoronoi")
        sv.feature = "F1"
        sv.inputs["Scale"].default_value = 1.0 / (sd.get("mm", 2.4) / 1000)
        smp = nt.nodes.new("ShaderNodeMapping")
        smp.inputs["Scale"].default_value = ((1.0, 1.0, 0.6) if g.get("axis", "x") == "z"
                                             else (0.6, 1.0, 1.0))   # oval, longer along the axis
        nt.links.new(attr.outputs["Vector"], smp.inputs["Vector"])
        nt.links.new(smp.outputs["Vector"], sv.inputs["Vector"])
        sep_c = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(sv.outputs["Color"], sep_c.inputs[0])
        dot = M("LESS_THAN", sv.outputs["Distance"], sd.get("size", 0.28))
        keep = M("LESS_THAN", sep_c.outputs[0], sd.get("share", 0.6))
        band = M("MULTIPLY", M("GREATER_THAN", depth, sd.get("from", 0.35)),
                 M("LESS_THAN", depth, sd.get("to", 0.7)))
        jelly = M("MULTIPLY", flesh, M("SUBTRACT", 1.0, pale))
        seed = M("MULTIPLY", M("MULTIPLY", dot, keep), M("MULTIPLY", band, jelly))
        mix3 = nt.nodes.new("ShaderNodeMix")
        mix3.data_type = "RGBA"
        nt.links.new(out, mix3.inputs[6])
        mix3.inputs[7].default_value = (*sd.get("color", [0.85, 0.72, 0.4]), 1)
        nt.links.new(seed, mix3.inputs["Factor"])
        out = mix3.outputs[2]
    jl = g.get("jelly")
    if jl:
        # translucent jelly (tomato v3, 24 Nov 2026): the chambers (flesh minus walls and core)
        # get subsurface light and extra gloss, so they read as wet gel, not opaque paste.
        #   "jelly": {"subsurface": 0.6, "gloss": 0.25}
        jmask = M("MULTIPLY", flesh, M("SUBTRACT", 1.0, pale))
        base_ss = b.inputs["Subsurface Weight"].default_value       # flesh translucency, if any
        nt.links.new(M("MAXIMUM", base_ss, M("MULTIPLY", jmask, jl.get("subsurface", 0.6))), b.inputs["Subsurface Weight"])
        if not base_ss:
            b.inputs["Subsurface Radius"].default_value = (0.012, 0.005, 0.002)
        b.inputs["Subsurface Scale"].default_value = 0.3
        jgloss = jl.get("gloss", 0.25)
    else:
        jgloss = 0.0
    nt.links.new(out, b.inputs["Base Color"])
    # the flesh is juicy: glossier than pith and membranes
    nt.links.new(M("SUBTRACT", b.inputs["Roughness"].default_value,
                   M("MULTIPLY", M("SUBTRACT", flesh, pale), 0.3 + jgloss)),
                 b.inputs["Roughness"])
    return mat


def add_stripes(mat, g):
    """Fine lines running pole to pole along the stem axis (X), like an onion's papery skin:
    "count" lines around the fruit, wavy, some darker and some lighter.
        "stripes": {"count": 46, "width": 0.18, "dark": 0.35, "light": 0.2, "wave": 0.6}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    import math
    ang = M("ARCTAN2", M("SUBTRACT", sep.outputs["Z"], g.get("centre_z", 0.0)), sep.outputs["Y"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 40.0
    nt.links.new(attr.outputs["Vector"], noise.inputs["Vector"])
    t = M("ADD", M("MULTIPLY", ang, g.get("count", 46) / (2 * math.pi)), M("MULTIPLY", noise.outputs["Fac"], g.get("wave", 0.6)))
    f = M("FRACT", t)
    line = M("LESS_THAN", M("MINIMUM", f, M("SUBTRACT", 1.0, f)), g.get("width", 0.18) / 2)
    odd = M("GREATER_THAN", M("FRACT", M("MULTIPLY", M("FLOOR", t), 0.5)), 0.25)       # alternate dark / light lines
    k = M("ADD", 1.0, M("MULTIPLY", line, M("SUBTRACT", M("MULTIPLY", odd, g.get("light", 0.2) + g.get("dark", 0.35)), g.get("dark", 0.35))))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[6].default_value = b.inputs["Base Color"].default_value[:]
    if b.inputs["Base Color"].is_linked:
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, mul.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(k, comb.inputs[i])
    nt.links.new(comb.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(line, bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def inside_from_recipe(name, spec, half_size, centre):
    """Inside material, plus the opt-in "inclusions" (19 Dec 2026) on top of whatever _inside_base drew."""
    mat = _inside_base(name, spec, half_size, centre)
    if spec.get("inclusions") and "_p4" not in spec:
        add_inclusions(mat, spec["inclusions"])
    return mat


def _src(nt, sock):
    """What feeds a BSDF input: its linked socket, or a constant node holding its value."""
    if sock.is_linked:
        return sock.links[0].from_socket
    v = sock.default_value
    if hasattr(v, "__len__"):
        n = nt.nodes.new("ShaderNodeRGB")
        n.outputs[0].default_value = tuple(v)
    else:
        n = nt.nodes.new("ShaderNodeValue")
        n.outputs[0].default_value = v
    return n.outputs[0]


def add_inclusions(mat, g):
    """Dense random fruit bits all through a cake (Christmas pudding, 19 Dec 2026, chat Claude 21:00): one 3D
    Voronoi field in rest coordinates; the cells nearest their seed become a bit, coloured by the cell's random
    value from a palette with shares. Cheap (about 20 nodes), unlike hundreds of add_spot ellipsoids.
        "inclusions": {"mm": 3.2 (cell size), "fill": 0.42 (bit radius as a share of the cell),
                       "density": 0.7 (share of cells that hold a bit), "soft": 0.08,
                       "palette": [{"color": [r,g,b], "share": 0.5, "roughness": 0.4}, ...],
                       "stretch": [1, 1, 0.8] (squash the bits), "bump": 0.3}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    M = lambda *a: _M(nt, *a)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "MULTIPLY"
    st = g.get("stretch", [1, 1, 1])
    sc.inputs[1].default_value = [1000.0 / g.get("mm", 3.2) / s for s in st]
    nt.links.new(attr.outputs["Vector"], sc.inputs[0])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.voronoi_dimensions = "3D"
    vo.inputs["Scale"].default_value = 1.0
    vo.inputs["Randomness"].default_value = 1.0
    nt.links.new(sc.outputs[0], vo.inputs["Vector"])
    # a wobbly edge so the bits are not perfect balls
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.5
    nt.links.new(sc.outputs[0], no.inputs["Vector"])
    d = M("ADD", vo.outputs["Distance"], M("MULTIPLY", M("SUBTRACT", no.outputs["Fac"], 0.5), 0.25))
    fill, soft = g.get("fill", 0.42), g.get("soft", 0.08)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = fill + soft
    mr.inputs["From Max"].default_value = fill - soft
    nt.links.new(d, mr.inputs["Value"])
    # random per cell (0-1): cells above "density" hold no bit; the rest pick a palette colour by share
    rnd = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vo.outputs["Color"], rnd.inputs[0])
    r_on, r_pick = rnd.outputs[0], rnd.outputs[1]
    on = M("LESS_THAN", r_on, g.get("density", 0.7))
    k = M("MULTIPLY", mr.outputs[0], on)
    pal = g["palette"]
    tot = sum(p.get("share", 1) for p in pal)
    col = None
    rough = None
    acc = 0.0
    for p in pal:
        acc += p.get("share", 1) / tot
        if col is None:
            col_node = nt.nodes.new("ShaderNodeRGB")
            col_node.outputs[0].default_value = (*p["color"], 1)
            col, rough = col_node.outputs[0], p.get("roughness", 0.4)
            rough = M("ADD", float(rough), 0.0)
            continue
        sel = M("GREATER_THAN", r_pick, acc - p.get("share", 1) / tot)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(sel, mx.inputs["Factor"])
        nt.links.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*p["color"], 1)
        col = mx.outputs[2]
        rough = M("ADD", M("MULTIPLY", rough, M("SUBTRACT", 1.0, sel)), M("MULTIPLY", sel, p.get("roughness", 0.4)))
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    nt.links.new(k, base.inputs["Factor"])
    nt.links.new(_src(nt, b.inputs["Base Color"]), base.inputs[6])
    nt.links.new(col, base.inputs[7])
    nt.links.new(base.outputs[2], b.inputs["Base Color"])
    r0 = _src(nt, b.inputs["Roughness"])
    nt.links.new(M("ADD", M("MULTIPLY", r0, M("SUBTRACT", 1.0, k)), M("MULTIPLY", k, rough)), b.inputs["Roughness"])
    if g.get("bump"):
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = g["bump"]
        bp.inputs["Distance"].default_value = 0.0006
        nt.links.new(k, bp.inputs["Height"])
        if b.inputs["Normal"].is_linked:
            nt.links.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat


def _inside_base(name, spec, half_size, centre):
    """Inside material. With "layers", draws rounded rings that follow the object's shape."""
    if "_p4" in spec:                        # papaya pilot4 (PR #2): its own flesh/seed graph
        return papaya4(name, skin=False, **spec["_p4"])
    layers = spec.get("layers") or [{"color": spec["color"]}]
    mat = simple(name, layers[-1]["color"], spec.get("roughness", 0.45))
    if "specular" in spec:                   # v5 strawberry (28 Nov 2026): no glinting hotspot under the spot
        _bsdf(mat).inputs["Specular IOR Level"].default_value = spec["specular"]
    if spec.get("subsurface"):
        # translucent flesh all through (cucumber, 24 Nov 2026): light scatters inside it
        bb = _bsdf(mat)
        bb.inputs["Subsurface Weight"].default_value = spec["subsurface"]
        bb.inputs["Subsurface Radius"].default_value = (0.004, 0.006, 0.003)
        bb.inputs["Subsurface Scale"].default_value = 0.4
    if len(layers) == 1 or all(tuple(l["color"]) == tuple(layers[-1]["color"]) for l in layers):
        if spec.get("z_bands"):              # layer cake (26 Nov 2026)
            add_zbands(mat, spec["z_bands"], spec.get("z_wobble"))
        if spec.get("cane_stripes"):         # candy cane (30 Nov 2026): stripes all through
            add_cane_stripes(mat, spec["cane_stripes"])
        if spec.get("swirl"):                # peppermint swirl (4 Dec 2026): the pinwheel all through
            add_swirl(mat, spec["swirl"])
        if spec.get("spiral"):               # Swiss roll (4 Dec 2026): the cream spiral all through
            add_spiral(mat, spec["spiral"])
        if spec.get("axis_bands"):           # gummy bear (1 Dec 2026): stripes all through
            add_axis_bands(mat, spec["axis_bands"])
        if spec.get("grain"):                # one even colour all through (kinetic sand)
            add_grain(mat, spec["grain"])
        if spec.get("holes"):                # Swiss cheese (25 Nov 2026)
            add_holes(mat, spec["holes"])
        if spec.get("spot"):                 # pizza (1 Dec 2026): the crust's dough at the back
            add_spot(mat, spec["spot"])
        if spec.get("strands"):          # 4 Dec 2026: before, a one-colour inside silently dropped its strands
            add_strands(mat, spec["strands"])
        return mat
    nt = mat.node_tree
    b = _bsdf(mat)
    # depth = how far from the centre, 1.0 at the skin, using a rounded-box measure
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = centre
    div = nt.nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = half_size
    sq = nt.nodes.new("ShaderNodeVectorMath")
    sq.operation = "MULTIPLY"
    sq4 = nt.nodes.new("ShaderNodeVectorMath")
    sq4.operation = "MULTIPLY"
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (1, 1, 1)
    root = nt.nodes.new("ShaderNodeMath")
    root.operation = "POWER"
    root.inputs[1].default_value = 0.25
    nt.links.new(attr.outputs["Vector"], sub.inputs[0])
    nt.links.new(sub.outputs[0], div.inputs[0])
    nt.links.new(div.outputs[0], sq.inputs[0])
    nt.links.new(div.outputs[0], sq.inputs[1])
    if spec.get("egg"):
        # egg family (24 Nov 2026): the rings follow the egg's taper (rounds_plan.egg_taper),
        # so the shell stays one even thin ring from the blunt end to the narrow one
        import math as _m
        k = spec["egg"]
        import rounds_plan
        m = rounds_plan.egg_m(k, spec.get("egg_nx", 2.0))
        M = lambda *a: _M(nt, *a)
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(div.outputs[0], sp.inputs[0])
        ux = M("MULTIPLY", sp.outputs["X"], spec.get("along_x", 3.0))     # back to -1..1 along the object
        f = M("DIVIDE", M("ADD", 1.0, M("MULTIPLY", M("MINIMUM", M("MAXIMUM", ux, -1.0), 1.0), k)), m)
        cb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sp.outputs["X"], cb.inputs[0])
        nt.links.new(M("DIVIDE", sp.outputs["Y"], f), cb.inputs[1])
        nt.links.new(M("DIVIDE", sp.outputs["Z"], f), cb.inputs[2])
        nt.links.new(cb.outputs[0], sq.inputs[0])
        nt.links.new(cb.outputs[0], sq.inputs[1])
    if spec.get("taper_z"):
        # cone family (11 Dec 2026, the Christmas tree): the rings narrow with the cone
        # (rounds_plan.taper_w), so each layer keeps an even thickness up to the tip
        t = spec["taper_z"]
        M = lambda *a: _M(nt, *a)
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(div.outputs[0], sp.inputs[0])
        if isinstance(t, dict):
            # tiered tree (rounds_plan.taper_w, same formula): pot, trunk, then k tiers
            z0 = t.get("from", -1.0)
            u = M("MINIMUM", M("MAXIMUM", M("DIVIDE", M("SUBTRACT", sp.outputs["Z"], z0), 1 - z0), 0.0), 1.0)
            if t.get("profile"):
                fc = nt.nodes.new("ShaderNodeFloatCurve")
                fc.inputs["Factor"].default_value = 1.0
                nt.links.new(u, fc.inputs["Value"])
                cm = fc.mapping
                cm.use_clip = False
                cm.clip_min_y, cm.clip_max_y = 0.0, 2.0
                crv = cm.curves[0]
                pts = t["profile"]
                while len(crv.points) < len(pts):
                    crv.points.new(0.5, 0.5)
                for pt, (pu, pw) in zip(crv.points, pts):
                    pt.location = (pu, pw)
                    pt.handle_type = "VECTOR"
                cm.update()
                w = M("MAXIMUM", fc.outputs["Value"], 0.02)
            elif t.get("dome"):
                a = t.get("dome_cut", 0.3)
                q = M("SUBTRACT", M("MULTIPLY", u, 1 + a), a)
                w = M("MULTIPLY", M("POWER", M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", q, q)), 0.0004), 0.5), t["dome"])
            else:
                w = M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", u, t["t"])), 0.02)
            k, d, pp = t.get("tiers", 0), t.get("depth", 0.0), t.get("p", 0.8)
            if k:
                f = M("FRACT", M("MULTIPLY", u, k))
                m = M("ADD", M("SUBTRACT", 1.0, M("MULTIPLY", M("MINIMUM", f, pp), d)),
                      M("MULTIPLY", M("MAXIMUM", M("SUBTRACT", f, pp), 0.0), d * pp / (1 - pp)))
                w = M("MULTIPLY", w, m)
            if "pot_top" in t:
                below0 = M("LESS_THAN", sp.outputs["Z"], z0)
                w = M("ADD", M("MULTIPLY", w, M("SUBTRACT", 1.0, below0)), M("MULTIPLY", below0, t.get("trunk_w", 0.12)))
                belowp = M("LESS_THAN", sp.outputs["Z"], t["pot_top"])
                w = M("ADD", M("MULTIPLY", w, M("SUBTRACT", 1.0, belowp)), M("MULTIPLY", belowp, t.get("pot_w", 0.4)))
        else:
            w = M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", M("ADD", sp.outputs["Z"], 1.0), t / 2)), 0.02)
        cb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(M("DIVIDE", sp.outputs["X"], w), cb.inputs[0])
        nt.links.new(M("DIVIDE", sp.outputs["Y"], w), cb.inputs[1])
        nt.links.new(sp.outputs["Z"], cb.inputs[2])
        nt.links.new(cb.outputs[0], sq.inputs[0])
        nt.links.new(cb.outputs[0], sq.inputs[1])
    nt.links.new(sq.outputs[0], sq4.inputs[0])
    nt.links.new(sq.outputs[0], sq4.inputs[1])
    if spec.get("ring_power", 4) == 2:
        # rings that follow an egg or sphere (onion): plain distance, sqrt(x^2 + y^2 + z^2)
        nt.links.new(sq.outputs[0], dot.inputs[0])
        root.inputs[1].default_value = 0.5
    else:                                      # rounded-box rings (soap): (x^4 + y^4 + z^4)^0.25
        nt.links.new(sq4.outputs[0], dot.inputs[0])
    nt.links.new(dot.outputs["Value"], root.inputs[0])
    depth = root.outputs[0]
    if spec.get("ring_wobble"):
        # geode (28 Nov 2026): uneven bands instead of perfect target rings. Each entry adds noise
        # to the depth: a big slow one bends the bands, a fine one makes their edges jagged like
        # crystal points. [{"scale_mm": 14, "amount": 0.08}, {"scale_mm": 1.6, "amount": 0.03}]
        for w in spec["ring_wobble"]:
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = 1000.0 / w["scale_mm"]
            nz.inputs["Detail"].default_value = w.get("detail", 2.0)
            nt.links.new(attr.outputs["Vector"], nz.inputs["Vector"])
            depth = _M(nt, "ADD", depth, _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", nz.outputs["Fac"], 0.5), 2 * w["amount"]))
    # colour bands: sharp edges between layers
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    # sharp bands between layers; "blend": "linear" (avocado, 25 Nov 2026) fades them smoothly
    ramp.color_ramp.interpolation = "LINEAR" if spec.get("blend") == "linear" else "CONSTANT"
    els = ramp.color_ramp.elements
    # layers are listed skin-first; a layer with "until": 0.62 starts at depth 0.62 and goes outward
    ordered = list(reversed(layers))          # core first ... shell last
    els[0].position = 0.0
    els[0].color = (*ordered[0]["color"], 1)
    els[1].position = ordered[1]["until"]
    els[1].color = (*ordered[1]["color"], 1)
    for layer in ordered[2:]:
        e = els.new(layer["until"])
        e.color = (*layer["color"], 1)
    nt.links.new(depth, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if spec.get("segments"):
        add_segments(mat, spec["segments"], root.outputs[0], centre)
    if spec.get("grain"):
        # grain on top of the layer colours (22 Nov 2026): before, layered insides (chalk,
        # chocolate) silently got no grain and no crumbly edges, so cut faces read as foam
        add_grain(mat, spec["grain"])
    if spec.get("spot_over_holes"):
        # jam donut (28 Nov 2026): the jam fills the crumb's air holes, so it is drawn over them
        if spec.get("holes"):
            add_holes(mat, spec["holes"])
        if spec.get("spot"):
            add_spot(mat, spec["spot"])
        return mat
    if spec.get("spot"):
        add_spot(mat, spec["spot"])       # egg yolk (24 Nov 2026)
    if spec.get("holes"):
        add_holes(mat, spec["holes"])
    if spec.get("strands"):
        add_strands(mat, spec["strands"])  # Dubai chocolate bar: golden kataifi (1 Dec 2026)
    if spec.get("papaya_chamber"):
        add_papaya_inside(mat, spec["papaya_chamber"])   # papaya photoreal pilot (19 Dec 2026), last
    return mat


def wood():
    """Warm procedural end-grain-free wood for the chopping board: grain lines + fibres + slight bump."""
    mat = simple("BoardWood", (0.55, 0.36, 0.2), 0.45)
    nt = mat.node_tree
    b = _bsdf(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0, 30.0, 1.0)  # squash across the board = long grain streaks along X
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 2.0
    grain.inputs["Detail"].default_value = 12.0
    grain.inputs["Roughness"].default_value = 0.62
    grain.inputs["Distortion"].default_value = 0.3
    fibres = nt.nodes.new("ShaderNodeTexNoise")
    fibres.inputs["Scale"].default_value = 400.0
    fmap = nt.nodes.new("ShaderNodeMapping")
    fmap.inputs["Scale"].default_value = (0.05, 1.0, 1.0)     # long thin fibres along X
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.30, 0.16, 0.07, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.58, 0.37, 0.19, 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.25
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grain.inputs["Vector"])
    nt.links.new(grain.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(coord.outputs["Object"], fmap.inputs["Vector"])
    nt.links.new(fmap.outputs["Vector"], fibres.inputs["Vector"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(fibres.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(fibres.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def steel():
    """Darker brushed steel (21 Nov 2026): reads as solid metal, never as glass.
    Fine streaks along the blade's length vary the shine, like a brushed finish."""
    mat = simple("BladeSteel", (0.50, 0.51, 0.53), 0.30, metallic=1.0)
    nt = mat.node_tree
    b = _bsdf(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2500.0, 4.0, 2500.0)   # long streaks along the blade (its Y)
    streaks = nt.nodes.new("ShaderNodeTexNoise")
    streaks.inputs["Scale"].default_value = 1.0
    streaks.inputs["Detail"].default_value = 4.0
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.22
    rough.inputs["To Max"].default_value = 0.40
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.00005
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], streaks.inputs["Vector"])
    nt.links.new(streaks.outputs["Fac"], rough.inputs["Value"])
    nt.links.new(rough.outputs["Result"], b.inputs["Roughness"])
    nt.links.new(streaks.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def steel_edge():
    """The ground cutting edge: bright polished strip that catches the light."""
    return simple("BladeEdge", (0.98, 0.98, 1.0), 0.10, metallic=1.0)


def apply_outer_and_inside(obj, outer_spec, inside_spec):
    """Slot 0 = outside of the object, slot 1 = the inside shown on cut faces.
    Also stores every point's original position as the "rest" attribute."""
    vs = obj.data.vertices
    xs, ys, zs = [v.co.x for v in vs], [v.co.y for v in vs], [v.co.z for v in vs]
    centre = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2)
    # along_x stretches the layers lengthwise. 3.0 = the core runs the whole length
    # (like seaside rock), so even the first slices off the end show every layer.
    along = inside_spec.get("along_x", 3.0)
    half = ((max(xs) - min(xs)) / 2 * along, (max(ys) - min(ys)) / 2, (max(zs) - min(zs)) / 2)
    rest = obj.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    rest.data.foreach_set("vector", [c for v in vs for c in v.co])
    obj.data.materials.clear()
    obj.data.materials.append(outer_from_recipe(obj.name + "_Outer", outer_spec))
    obj.data.materials.append(inside_from_recipe(obj.name + "_Inside", inside_spec, half, centre))


# ---------------------------------------------------------------- papaya photoreal pilot (19 Dec 2026)
# ChatGPT's CHATGPT_REVIEW.md (PR #1), implemented by Claude Code. Opt-in only: recipes without "papaya_skin" /
# "papaya_chamber" never reach this code. Everything is in the pieces' own rest coordinates (the "rest" attribute,
# origin under the object's centre on the board, z up), so the pattern stays pinned to every falling piece.
# Shape model shared with the knife and the plan: an ellipsoid X x W x H whose cross-section shrinks along X by
# rounds_plan.egg_taper (k < 0: +X, the stem end, is the narrow one).

def _pp_rest(nt):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "rest"
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(a.outputs["Vector"], sp.inputs[0])
    return a.outputs["Vector"], sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]


def _pp_smooth(nt, v, a, b):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _pp_noise(nt, vec, size_mm, detail=3.0, rough=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1000.0 / size_mm
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _pp_mix(nt, fac, a, b):
    """RGBA mix: a where fac = 0, b where fac = 1 (a and b: sockets or colour tuples)."""
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    nt.links.new(fac, m.inputs["Factor"])
    for i, c in ((6, a), (7, b)):
        if isinstance(c, (tuple, list)):
            m.inputs[i].default_value = (*c, 1)
        else:
            nt.links.new(c, m.inputs[i])
    return m.outputs[2]


def _pp_fmix(nt, fac, a, b):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "FLOAT"
    nt.links.new(fac, m.inputs["Factor"])
    for i, c in ((2, a), (3, b)):
        if isinstance(c, (int, float)):
            m.inputs[i].default_value = c
        else:
            nt.links.new(c, m.inputs[i])
    return m.outputs[0]


def _pp_taper(nt, x, X, k):
    """egg_taper(u, k) = (1 + k u) / m as nodes, u = clamp(x / (X/2), -1, 1)."""
    import rounds_plan
    m = rounds_plan.egg_m(k) if k else 1.0
    u = _M(nt, "MINIMUM", _M(nt, "MAXIMUM", _M(nt, "DIVIDE", x, X / 2), -1.0), 1.0)
    return u, _M(nt, "DIVIDE", _M(nt, "ADD", _M(nt, "MULTIPLY", u, k or 0.0), 1.0), m)


def papaya_q_np(P, g):
    """NumPy twin of the shader's chamber field (for the 10K heap's grain colours): q < 0.82 seeds."""
    import numpy as np
    import rounds_plan
    X, W, H = g["size"]
    k = g.get("egg", 0.0)
    cx, cy, cz = g.get("centre", [-0.004, 0.0, H / 2])
    hx, hy, hz = g.get("half", [0.028, 0.010, 0.010])
    u = np.clip(P[:, 0] / (X / 2), -1, 1)
    f = np.maximum(rounds_plan.egg_taper(u, k) if k else np.ones(len(P)), 1e-3)
    return np.sqrt(((P[:, 0] - cx) / hx) ** 2 + ((P[:, 1] - cy) / (hy * f)) ** 2 + ((P[:, 2] - cz) / (hz * f)) ** 2)


def add_papaya_skin(mat, g):
    """Ripe papaya skin: warm yellow-orange, olive/lime green toward the +X stem end, the transition broken by
    6-14 mm mottling (no bands), fine low-contrast lenticel dots, a few tiny brown freckles, a faint stem scar.
        "papaya_skin": {"size": [X, W, H], "green": [..], "yellow_green": [..], "ripe": [..],
                        "green_from": 0.1, "green_to": 0.85, "scar_mm": 1.8}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    X, W, H = g["size"]
    vec, x, y, z = _pp_rest(nt)
    u = _M(nt, "DIVIDE", x, X / 2)                             # -1 blossom .. +1 stem
    mot = _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", _pp_noise(nt, vec, g.get("mottle_mm", 10.0), 3.0, 0.6), 0.5),
             g.get("mottle", 0.7))
    gu = _M(nt, "ADD", u, mot)                                 # the gradient, broken up by mottling
    col = _pp_mix(nt, _pp_smooth(nt, gu, g.get("ripe_to", -0.35), g.get("green_from", 0.15)),
                  tuple(g.get("ripe", [0.84, 0.44, 0.055])), tuple(g.get("yellow_green", [0.48, 0.48, 0.045])))
    col = _pp_mix(nt, _pp_smooth(nt, gu, g.get("green_from", 0.15), g.get("green_to", 0.85)),
                  col, tuple(g.get("green", [0.15, 0.30, 0.035])))
    # lenticels: a pale low-contrast dot in some ~1 mm cells
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 1000.0 / g.get("lenticel_mm", 1.1)
    nt.links.new(vec, v.inputs["Vector"])
    keep = _M(nt, "LESS_THAN", v.outputs["Color"], 0.35)      # only a share of the cells
    dot = _M(nt, "MULTIPLY", _pp_smooth(nt, v.outputs["Distance"], 0.18, 0.08), keep)
    col = _pp_mix(nt, _M(nt, "MULTIPLY", dot, 0.35), col, (0.9, 0.78, 0.45))
    # freckles: rare small brown specks
    v2 = nt.nodes.new("ShaderNodeTexVoronoi")
    v2.inputs["Scale"].default_value = 1000.0 / g.get("freckle_mm", 4.0)
    nt.links.new(vec, v2.inputs["Vector"])
    fr = _M(nt, "MULTIPLY", _pp_smooth(nt, v2.outputs["Distance"], 0.09, 0.04),
            _M(nt, "LESS_THAN", v2.outputs["Color"], 0.12))
    col = _pp_mix(nt, _M(nt, "MULTIPLY", fr, 0.6), col, (0.25, 0.12, 0.03))
    # stem scar: a small dark ring at the +X tip
    tip = _M(nt, "SQRT", _M(nt, "ADD", _M(nt, "ADD", _M(nt, "POWER", _M(nt, "SUBTRACT", x, X / 2), 2.0),
                                                   _M(nt, "POWER", y, 2.0)),
                                        _M(nt, "POWER", _M(nt, "SUBTRACT", z, H / 2), 2.0)))
    scar = _pp_smooth(nt, tip, g.get("scar_mm", 1.8) / 1000, g.get("scar_mm", 1.8) / 1000 * 0.5)
    col = _pp_mix(nt, _M(nt, "MULTIPLY", scar, 0.85), col, (0.18, 0.14, 0.05))
    nt.links.new(col, b.inputs["Base Color"])
    # roughness 0.36-0.50, drifting; a light coat
    r = _pp_noise(nt, vec, 3.0, 2.0, 0.5)
    rr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(r, rr.inputs["Value"])
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = g.get("rough", [0.36, 0.50])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = g.get("coat", 0.15)
    b.inputs["Coat Roughness"].default_value = g.get("coat_rough", 0.27)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.00012
    nt.links.new(_M(nt, "ADD", dot, _M(nt, "MULTIPLY", _pp_noise(nt, vec, 0.5, 2.0), 0.5)), bp.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        nt.links.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat


def add_papaya_inside(mat, g):
    """Cut faces: thin rind on the real tapered outline, orange flesh paler toward a seed chamber, a moist
    fibrous placenta ring, and small irregular glossy brown-black seeds (3D Voronoi) in muted tan membrane.
    An appearance model of a seed-filled chamber, not real depth.
        "papaya_chamber": {"size": [X, W, H], "egg": k, "centre": [cx, cy, cz], "half": [hx, hy, hz],
                           "seed_mm": 2.9, "seed_r": 0.38, "rind_mm": 0.8, "sss": 0.28, "sss_scale_m": 0.0015}"""
    nt = mat.node_tree
    b = _bsdf(mat)
    X, W, H = g["size"]
    k = g.get("egg", 0.0)
    cx, cy, cz = g.get("centre", [-0.004, 0.0, H / 2])
    hx, hy, hz = g.get("half", [0.028, 0.010, 0.010])
    vec, x, y, z = _pp_rest(nt)
    u, f = _pp_taper(nt, x, X, k)
    sq = lambda a: _M(nt, "POWER", a, 2.0)
    # the fruit's own normalised outline (1 on the skin) and the chamber field q (tapered with the fruit)
    d = _M(nt, "SQRT", _M(nt, "ADD", sq(u), _M(nt, "ADD", sq(_M(nt, "DIVIDE", y, _M(nt, "MULTIPLY", f, W / 2))),
                                                    sq(_M(nt, "DIVIDE", _M(nt, "SUBTRACT", z, H / 2), _M(nt, "MULTIPLY", f, H / 2))))))
    q = _M(nt, "SQRT", _M(nt, "ADD", sq(_M(nt, "DIVIDE", _M(nt, "SUBTRACT", x, cx), hx)),
                          _M(nt, "ADD", sq(_M(nt, "DIVIDE", _M(nt, "SUBTRACT", y, cy), _M(nt, "MULTIPLY", f, hy))),
                             sq(_M(nt, "DIVIDE", _M(nt, "SUBTRACT", z, cz), _M(nt, "MULTIPLY", f, hz))))))
    q = _M(nt, "ADD", q, _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", _pp_noise(nt, vec, 4.0, 2.0), 0.5), 0.1))   # +/-0.05
    # flesh: pale golden-orange by the chamber, deeper orange toward the rind; fine fibres chamber -> rind
    fl = _pp_mix(nt, _pp_smooth(nt, q, 1.1, 2.4), tuple(g.get("flesh_in", [0.98, 0.40, 0.07])),
                 tuple(g.get("flesh_out", [0.90, 0.25, 0.03])))
    fib = _pp_noise(nt, vec, 0.6, 3.0, 0.6)
    fl = _pp_mix(nt, _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", fib, 0.5), 0.25), fl, (0.78, 0.18, 0.025))
    # placenta ring (q 0.82-1.06): moist, lighter, fibrous orange
    plc = _M(nt, "SUBTRACT", 1.0, _pp_smooth(nt, q, 0.98, 1.08))
    col = _pp_mix(nt, plc, fl, tuple(g.get("placenta", [0.93, 0.52, 0.15])))
    # chamber (q < 0.82): muted tan membrane with seeds
    ch = _M(nt, "SUBTRACT", 1.0, _pp_smooth(nt, q, 0.78, 0.86))
    col = _pp_mix(nt, ch, col, tuple(g.get("membrane", [0.50, 0.20, 0.05])))
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 1000.0 / g.get("seed_mm", 2.9)
    v.inputs["Randomness"].default_value = 0.9
    nt.links.new(vec, v.inputs["Vector"])
    sr = g.get("seed_r", 0.38)
    seed_any = _pp_smooth(nt, _M(nt, "ADD", v.outputs["Distance"], _M(nt, "MULTIPLY", v.outputs["Color"], 0.12)),
                          sr, sr * 0.82)
    seed = _M(nt, "MULTIPLY", seed_any, ch)
    recess = _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", _pp_smooth(nt, v.outputs["Distance"], sr * 1.45, sr * 1.05), seed_any), ch)
    col = _pp_mix(nt, _M(nt, "MULTIPLY", recess, 0.6), col, (0.16, 0.05, 0.015))
    col = _pp_mix(nt, seed, col, tuple(g.get("seed", [0.012, 0.008, 0.005])))
    # thin rind on the real outline, ~rind_mm thick
    t = g.get("rind_mm", 0.8) / 1000 / (min(W, H) / 2)
    rind = _pp_smooth(nt, d, 1 - t * 1.4, 1 - t * 0.6)
    col = _pp_mix(nt, rind, col, tuple(g.get("rind", [0.30, 0.40, 0.04])))
    nt.links.new(col, b.inputs["Base Color"])
    rough = _pp_fmix(nt, ch, _pp_fmix(nt, _M(nt, "MULTIPLY", fib, 0.2), 0.36, 0.44), 0.30)
    nt.links.new(_pp_fmix(nt, seed, rough, g.get("seed_rough", 0.24)), b.inputs["Roughness"])
    # SSS in the flesh only (not seeds or membrane), at a millimetre scale (the realism pass keeps a linked weight)
    nt.links.new(_M(nt, "MULTIPLY", _M(nt, "SUBTRACT", 1.0, ch), g.get("sss", 0.28)), b.inputs["Subsurface Weight"])
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.2)
    b.inputs["Subsurface Scale"].default_value = g.get("sss_scale_m", 0.0015)
    # relief: seeds stand up slightly, a recess around each, fine flesh fibre
    h = _M(nt, "ADD", _M(nt, "SUBTRACT", _M(nt, "MULTIPLY", seed, 1.0), _M(nt, "MULTIPLY", recess, 0.6)),
           _M(nt, "MULTIPLY", fib, 0.15))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = g.get("bump", 0.35)
    bp.inputs["Distance"].default_value = 0.0003
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat

# ---------------------------------------------------------------- papaya pilot4 (19 Dec 2026)
# From ChatGPT's PR #2 (CHATGPT_REALISM_V2.md, sections 1 and 4), copied as given; opt-in with the
# recipe's top-level "papaya4": true (no other recipe reaches this code).

def prepare_papaya4(recipe, size):
    if recipe.get("papaya4") is not True:
        return
    m = recipe["material"]
    cfg = dict(size=tuple(size), egg=recipe["object"].get("egg"),
               fast=bool(recipe.get("p4_fast",False)))
    if recipe.get("p4_flesh"):
        cfg["flesh"] = dict(recipe["p4_flesh"])      # pilot5a glare fix (19 Dec 18:45), opt-in
    if recipe.get("p4_color"):
        cfg["color"] = dict(recipe["p4_color"])      # pilot5b flesh colour (20 Dec, ChatGPT), opt-in
    if recipe.get("p4_seeds"):
        cfg["seeds"] = dict(recipe["p4_seeds"])      # w1 (20 Dec): seed cell scale / gel size, opt-in
    if recipe.get("p4_seed_relief"):
        cfg["relief"] = dict(recipe["p4_seed_relief"])   # pilot7 C (20 Dec): render-only seed depth, opt-in
    if recipe.get("p4_cube_cavity"):
        cfg["cube_cav"] = dict(recipe["p4_cube_cavity"])   # 20 Dec chat Claude: seeds only on cavity cubes (rounds 2+)
    for key in ("outer","inside"):
        m[key]["_p4"] = cfg
    m["powder_colors"] = [[.088,.235,.014],[.98,.465,.027],
                          [.79,.092,.035],[1.,.285,.084],[.006,.004,.003]]
    m.setdefault("powder_look",{})["shares"] = [.06,.10,.35,.40,.09]
    if recipe.get("p4_heap_sat"):                    # w1 (20 Dec): heap colours more saturated, opt-in
        import colorsys
        k = float(recipe["p4_heap_sat"])
        out = []
        for c in m["powder_colors"]:
            h, s_, v = colorsys.rgb_to_hsv(*c)
            out.append(list(colorsys.hsv_to_rgb(h, min(1., s_ * k), v)))
        m["powder_colors"] = out


def papaya4(name, size, egg, skin=False, fast=False, flesh=None, color=None, seeds=None, cube_cav=None, relief=None):
    import bpy
    from rounds_plan import egg_taper
    X, W, H = map(float, size)
    k = float(egg or 0)
    f0 = egg_taper(0., k)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat["papaya4"] = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    def put(sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, sock)
        else:
            sock.default_value = v
    def node(kind, ins=(), **props):
        a = nt.nodes.new("ShaderNode" + kind)
        for key, v in props.items():
            setattr(a, key, v)
        for key, v in ins:
            put(a.inputs[key], v)
        return a.outputs
    def setb(key, v):
        put(b.inputs[key], v)
    def op(kind, a, c):
        return node("Math", [(0,a),(1,c)], operation=kind)[0]
    def mul(a,c): return op("MULTIPLY",a,c)
    def add(a,c): return op("ADD",a,c)
    def inv(a): return op("SUBTRACT",1.,a)
    def sq(a): return mul(a,a)
    def fade(a,lo,hi):
        return node("MapRange", [(0,a),(1,lo),(2,hi),(3,0.),(4,1.)],
                    interpolation_type="SMOOTHSTEP", clamp=True)[0]
    def vec(kind,a,c):
        return node("VectorMath", [(0,a),(1,c)], operation=kind)[0]
    def mix(t,a,c):
        return node("MixRGB", [(0,t),(1,a),(2,c)])[0]
    def noise(p,s,d=2):
        return node("TexNoise", [("Vector",p),("Scale",s),("Detail",d),
                    ("Roughness",.57),("Distortion",0.)],noise_dimensions="3D")
    def vor(p,s,feature="F1"):
        return node("TexVoronoi", [("Vector",p),("Scale",s),("Randomness",.86)],
                    voronoi_dimensions="3D",feature=feature,distance="EUCLIDEAN")["Distance"]
    def bump(h,strength,dist,prev=None):
        args = [("Height",h),("Strength",strength),("Distance",dist)]
        if prev is not None:
            args.append(("Normal",prev))
        return node("Bump",args)["Normal"]

    p = node("Attribute",attribute_name="rest")["Vector"]
    xyz = node("SeparateXYZ",[(0,p)])
    u = mul(xyz[0],2/X)
    setb("Metallic",0.)
    setb("Transmission Weight",0.)
    setb("IOR",1.43 if skin else 1.36)
    setb("Coat IOR",1.36 if skin else 1.335)
    setb("Subsurface Radius",(1.,.52,.24))
    setb("Subsurface Scale",.00038 if skin else .00165)
    setb("Sheen Weight",0.)
    if skin:
        cloud = noise(p,78,3)["Fac"]
        fine = noise(p,620,2)["Fac"]
        t = fade(add(u,mul(add(cloud,-.5),1.36)),-.58,.88)
        col = mix(t,(.98,.465,.027,1),(.088,.235,.014,1))
        col = mix(mul(.39,fade(cloud,.48,.74)),col,(.77,.59,.048,1))
        bruise = fade(noise(p,172,2)["Fac"],.66,.775)
        col = mix(mul(.68,bruise),col,(.235,.077,.012,1))
        spot = mul(inv(fade(vor(p,510),.085,.19)),fade(fine,.36,.56))
        col = mix(spot,col,(.064,.022,.006,1))
        pore = noise(p,2850,1)["Fac"] if not fast else fine
        normal = bump(add(fine,mul(-.45,spot)),.36,.00016)
        if not fast:
            normal = bump(pore,.28,.000052,normal)
        setb("Subsurface Weight",.085)
        setb("Roughness",add(.405,add(mul(.22,fine),mul(.09,bruise))))
        setb("Coat Weight",.065)
        setb("Coat Roughness",.36)
        setb("Specular IOR Level",.40)
    else:
        y = mul(xyz[1],2/W)
        z = mul(add(xyz[2],-H/2),2/H)
        f = mul(f0,add(1.,mul(u,k)))
        radial2 = op("DIVIDE",add(sq(y),sq(z)),sq(f))
        rim = fade(add(sq(u),radial2),.76,.995)
        cav = {"cav_x": .62, "cav_r": .45}
        if cube_cav and not name.startswith("R1_"):
            cav.update(cube_cav)          # rounds 2+: a smaller seed cavity, so outer cubes are plain flesh
        qa, qb = mul(u,1/cav["cav_x"]), mul(radial2,1/cav["cav_r"])
        qa.node.label, qb.node.label = "p4_cav_x", "p4_cav_r"     # cavity length / radius (1/share)
        q2 = add(sq(qa),qb)
        broad = noise(p,135,2)
        warp = vec("MULTIPLY",vec("SUBTRACT",broad["Color"],(.5,.5,.5)),
                   (.0015,.0015,.0015))
        w = vec("ADD",p,warp)
        chamber = inv(fade(add(q2,mul(add(broad["Fac"],-.5),.14)),.968,1.032))
        fibre = noise(vec("MULTIPLY",w,(.19,1.,2.35)),1020,1)["Fac"]
        wet = fade(fibre,.33,.68)
        # pilot5b (20 Dec): flesh colours from "p4_color" (defaults = PR #2 / pilot4); nodes carry labels so the
        # batch preview runner (papaya_variants.py) can set them in place without rebuilding the scene
        cc = color or {}
        rgba = lambda key, dflt: (*cc.get(key, dflt), 1)
        meat = mix(fade(broad["Fac"],.29,.71),rgba("dark",(.79,.092,.035)),rgba("bright",(1.,.285,.084)))
        meat.node.label = "p4_meat"
        meat = mix(mul(.26,wet),meat,rgba("fibre",(1.,.396,.135)))
        meat.node.label = "p4_fibre"
        rk = mul(cc.get("rim_mix",.74),rim)
        rk.node.label = "p4_rimk"
        meat = mix(rk,meat,rgba("rim",(1.,.55,.148)))
        meat.node.label = "p4_rim"
        sd = seeds or {}
        d = vor(w,sd.get("scale",355))
        d.node.label = "p4_seedvor"
        dome = inv(fade(d,.05,.635))
        if not fast:
            ge = vor(w,sd.get("scale",355),"DISTANCE_TO_EDGE")
            ge.node.label = "p4_seedvor"
            gap = fade(ge,.006,.06)
        else:
            gap = 1.
        gsz = fade(d,sd.get("gel_lo",.545),sd.get("gel_hi",.705))
        gsz.node.label = "p4_gelsize"
        gel = mul(chamber,mul(gap,inv(gsz)))
        core = mul(gel,inv(fade(d,.405,.575)))
        rel = relief or {}
        col = mix(chamber,meat,(.245,.045,.009,1))
        # pilot7 C (20 Dec 2026): render-only seed depth, opt-in "p4_seed_relief": {"ao": 0.6, "cav_dark": 0.5,
        # "bump": 1.0}. ao darkens the gel next to each seed's edge (a contact shadow); cav_dark darkens the cavity
        # floor between seeds. Both 0 by default (pilot6 unchanged); labels let the batch runner vary them.
        cav_k = mul(chamber,rel.get("cav_dark",0.))
        cav_k.node.label = "p4_cavdark"
        col = mix(cav_k,col,(.07,.012,.003,1))
        col = mix(gel,col,(.055,.032,.015,1))
        ao_src = inv(fade(d,.45,.70))          # strongest right at the seed, fading out through the gel
        ao_k = mul(mul(gel,ao_src),rel.get("ao",0.))
        ao_k.node.label = "p4_seedao"
        col = mix(ao_k,col,(.008,.005,.003,1))
        col = mix(core,col,(.0028,.0021,.0017,1))
        normal = bump(mul(fibre,inv(gel)),.32,.000093)
        normal = bump(add(mul(-.48,chamber),mul(dome,gel)),.57 * (relief or {}).get("bump",1.),.0011,normal)
        bnode = [n for n in nt.nodes if n.bl_idname == "ShaderNodeBump"][-1]
        bnode.label = "p4_seedbump"
        sss = add(.19,mul(.13,rim))
        sss.node.label = "p4_sss"
        setb("Subsurface Weight",mul(inv(gel),sss))
        fro = add((flesh or {}).get("rough",.215),mul(.175,wet))
        fro.node.label = "p4_frough"
        setb("Roughness",add(mul(inv(gel),fro),mul(.145,gel)))
        if flesh:
            # pilot5a: flesh gets its own low specular + soft coat (the white face-up half was the softbox
            # mirrored in the flesh); the seeds' gel keeps its own glossy coat, set separately
            fl = inv(gel)
            sc = flesh.get("seed_coat", .98)
            fc, fr, fs = mul(fl,flesh.get("coat",.08)), mul(fl,flesh.get("coat_rough",.38)), mul(fl,flesh.get("spec",.12))
            fc.node.label, fr.node.label, fs.node.label = "p4_fcoat", "p4_fcoatr", "p4_fspec"
            gc = mul(gel,sc)
            gc.node.label = "p4_scoat"
            setb("Coat Weight",add(fc,gc))
            setb("Coat Roughness",add(fr,mul(gel,.079)))
            setb("Specular IOR Level",add(fs,mul(gel,.48)))
        else:
            setb("Coat Weight",add(.17,mul(.81,gel)))
            setb("Coat Roughness",add(.185,mul(-.106,gel)))
            setb("Specular IOR Level",.48)
    setb("Normal",normal)
    setb("Coat Normal",normal)
    setb("Base Color",col)
    return mat


def papaya4_lights(cfg):
    """Papaya w1 (20 Dec 2026): light colour / strength from the recipe, after every light is built:
    "p4_light": {"Spot": {"color": [1, 0.9, 0.8]}, "FillLight": {"scale": 0.5}}"""
    import bpy
    for name, c in cfg.items():
        o = bpy.data.objects.get(name)
        if o is None or o.type != "LIGHT":
            print(f"[papaya4_lights] no light {name}", flush=True)
            continue
        if "color" in c:
            o.data.color = c["color"]
        if "scale" in c:
            o.data.energy *= c["scale"]


def papaya4_focus(cam, b, f, rd):
    import bpy
    import numpy as np
    from mathutils import Vector
    dof = cam.data.dof
    dof.use_dof = False
    if rd.get("release") != "halves" or b is None:
        return
    cut = rd["cut_list"][-1]["frame"]
    t = max(0., min(1., (f-cut)/6., (rd["end"]-f)/5.))
    if t <= 0:
        return
    obj = b["obj"]
    cap = np.abs(b["rest"][:,0]) < .00015
    if not cap.any():
        raise ValueError("Check the pilot cut plane before enabling DOF")
    bpy.context.view_layer.update()
    p = np.empty((len(obj.data.vertices),3),dtype=np.float32)
    obj.data.vertices.foreach_get("co",p.ravel())
    # Centre each cap separately to avoid favouring a denser half.
    centres = []
    for i in np.unique(b["pid"][cap]):
        v = p[cap & (b["pid"] == i)]
        centres.append((v.min(0)+v.max(0))*.5)
    target = obj.matrix_world @ Vector(np.mean(centres,axis=0).tolist())
    view = cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    dof.focus_object = None
    dof.focus_distance = max(.001,-(view.inverted() @ target).z)
    dof.aperture_blades = 7
    dof.aperture_ratio = 1.
    dof.aperture_fstop = 1./((1.-t)/64. + t/8.)
    dof.use_dof = True
