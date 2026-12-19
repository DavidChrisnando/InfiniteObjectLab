"""
Photoreal materials (12 Dec 2026, chat Claude's 23:20 note; David: "make it more realistic on all upcoming
videos"). Optional: only a recipe with a "realism" block uses it, so videos already rendered keep their look.

    "realism": {"kind": "fruit" | "baked" | "solid", ...overrides}

What it adds on top of the recipe's own materials (rules 1 to 7 of the note):
  1. skins (R<n>_Skin): colour drifting across the surface (light/dark and a little saturation), fine pores
     and a broader bumpy relief on top of any bump already there, roughness that varies; "baked": browned
     and charred patches.
  2. cut faces (R<n>_Inside): a thin wet clear coat (water-like, low roughness) over the flesh, so fresh cuts
     look juicy; the base roughness stays (a mirror-smooth base washed the colours out under the spot,
     upgrade try 1, 12 Dec); fine fibre/pore relief.
  3. subsurface scattering on skins and flesh ("fruit" and "baked": soft; "solid": none).
  5. knife: polished steel (lower roughness) reflecting a studio HDRI; board: fine knife marks in the wood.
  6. lighting: a warmer key (4,700 K), tilted a little from the upper left with a softer shadow, a stronger
     rim, and the HDRI for reflections (the camera still sees the dark background).
  7. dust and heap: grains keep their colours with a little sheen (powder.powder_material reads
     realism_powder()).
Called by rounds.py: tune_lighting() before lighting.apply, apply() after the board look.
"""
import os
import bpy

KINDS = {
    "fruit": {"color_var": 0.07, "sat_var": 0.08, "pore_mm": 0.35, "pore_bump": 0.12, "relief_mm": 3.0,
              "relief_bump": 0.06, "skin_sss": 0.12, "flesh_sss": 0.35, "wet": 0.35, "wet_rough": 0.32,
              "flesh_bump": 0.18, "browning": 0.0, "flesh_sat": 1.3, "flesh_val": 0.9},
    "baked": {"color_var": 0.14, "sat_var": 0.10, "pore_mm": 0.3, "pore_bump": 0.18, "relief_mm": 2.5,
              "relief_bump": 0.10, "skin_sss": 0.06, "flesh_sss": 0.15, "wet": 0.3, "wet_rough": 0.3,
              "flesh_bump": 0.2, "browning": 0.7, "flesh_sat": 1.15, "flesh_val": 0.95},
    "solid": {"color_var": 0.06, "sat_var": 0.06, "pore_mm": 0.25, "pore_bump": 0.06, "relief_mm": 4.0,
              "relief_bump": 0.03, "skin_sss": 0.0, "flesh_sss": 0.0, "wet": 0.0, "wet_rough": 0.3,
              "flesh_bump": 0.05, "browning": 0.0, "flesh_sat": 1.0, "flesh_val": 1.0},
}
LIGHT = {"kelvin": 5000, "tilt_deg": 0.0, "shadow_r": 0.008, "rim": 0.12, "hdri": "studio.exr",
         "hdri_strength": 0.04, "knife_rough": 0.14, "knife_marks": 0.6}
# try 3 (13 Dec 2026, chat Claude 08:35 point 2: "push much harder"): reflections-only HDRI at full strength,
# separate rim lights that never light the board or the wall (light linking), stronger wet gloss and SSS,
# and per-object detail ("detail": "pizza" | "mango" | "citrus") at a scale that reads at phone size
T3 = {"hdri_strength": 0.3, "rim2": 1.0, "wet": 0.4, "wet_rough": 0.12, "board_spec": 0.15, "flesh_sss": 0.6, "skin_sss": 0.2}


def config(recipe):
    r = recipe.get("realism") or {}
    cfg = dict(KINDS[r.get("kind", "fruit")])
    cfg.update(LIGHT)
    if r.get("try", 2) >= 3:
        cfg.update({k: (max(cfg.get(k, 0), v) if k in ("flesh_sss", "skin_sss", "wet") else v) for k, v in T3.items()})
    cfg.update({k: v for k, v in r.items() if k != "kind"})
    return cfg


def tune_lighting(recipe):
    """Rule 6, on the recipe's lighting block (before lighting.apply builds the lights)."""
    if not recipe.get("realism") or not recipe.get("lighting"):
        return
    c, L = config(recipe), recipe["lighting"]
    L["kelvin"] = c["kelvin"]
    L["tilt_deg"] = c["tilt_deg"]
    L["shadow_r"] = c["shadow_r"]
    L["rim"] = max(L.get("rim", 0.0), c["rim"])


def realism_powder(recipe):
    """Rule 7: (roughness, extra sheen, coat) for the dust and heap grains, or None."""
    if not recipe.get("realism"):
        return None
    return {"roughness": 0.55, "sheen": 0.18, "coat": 0.12}


# ---------------------------------------------------------------- node helpers
def _bsdf(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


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


def _coord(nt):
    """Each piece's own rest position (as materials.add_grain), so the texture stays on the piece as it
    tumbles; pieces without one fall back to object coordinates."""
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # rest is (0,0,0) where missing: add the object coordinate scaled to nothing then, so length decides
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(attr.outputs["Vector"], ln.inputs[0])
    has = _M(nt, "GREATER_THAN", ln.outputs["Value"], 1e-7)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "VECTOR"
    nt.links.new(has, mix.inputs["Factor"])
    nt.links.new(tc.outputs["Object"], mix.inputs[4])
    nt.links.new(attr.outputs["Vector"], mix.inputs[5])
    return mix.outputs[1]


def _noise(nt, vec, size_mm, detail=4.0, rough=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1000.0 / size_mm
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _range(nt, v, a0, a1, b0, b1):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a0, a1
    n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = b0, b1
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _base_src(nt, b):
    s = b.inputs["Base Color"]
    if s.is_linked:
        return s.links[0].from_socket
    rgb = nt.nodes.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = s.default_value[:]
    return rgb.outputs[0]


def _value_src(nt, b, name):
    s = b.inputs[name]
    if s.is_linked:
        return s.links[0].from_socket
    v = nt.nodes.new("ShaderNodeValue")
    v.outputs[0].default_value = s.default_value
    return v.outputs[0]


def _bump(nt, b, height, strength, dist, target="Normal"):
    """A bump stacked on top of whatever already drives the normal."""
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(height, bp.inputs["Height"])
    s = b.inputs[target]
    if s.is_linked:
        nt.links.new(s.links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], s)
    return bp.outputs["Normal"]


def _colour_drift(nt, b, vec, amount, sat_amount, size_mm, sat=1.0, val=1.0):
    """Rule 1: light/dark and saturation drifting across the surface (no single flat RGB)."""
    src = _base_src(nt, b)
    lum = _range(nt, _noise(nt, vec, size_mm, 3.0), 0.3, 0.7, 1 - amount, 1 + amount)
    fine = _range(nt, _noise(nt, vec, size_mm / 6, 2.0), 0.3, 0.7, 1 - amount * 0.5, 1 + amount * 0.5)
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    nt.links.new(src, hs.inputs["Color"])
    nt.links.new(_range(nt, _noise(nt, vec, size_mm * 1.7, 2.0), 0.3, 0.7, sat * (1 - sat_amount), sat * (1 + sat_amount)),
                 hs.inputs["Saturation"])
    nt.links.new(_M(nt, "MULTIPLY", _M(nt, "MULTIPLY", lum, fine), val), hs.inputs["Value"])
    nt.links.new(hs.outputs["Color"], b.inputs["Base Color"])


def _rough_drift(nt, b, vec, amount=0.15, size_mm=2.0):
    src = _value_src(nt, b, "Roughness")
    f = _range(nt, _noise(nt, vec, size_mm, 3.0), 0.3, 0.7, 1 - amount, 1 + amount)
    nt.links.new(_M(nt, "MINIMUM", 1.0, _M(nt, "MULTIPLY", src, f)), b.inputs["Roughness"])


def _browning(nt, b, vec, amount):
    """Baked things: browned patches and the odd charred spot."""
    src = b.inputs["Base Color"].links[0].from_socket
    patch = _range(nt, _noise(nt, vec, 4.0, 4.0, 0.6), 0.42, 0.62, 0.0, amount)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    nt.links.new(patch, mix.inputs["Factor"])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (0.45, 0.22, 0.08, 1)
    char = _range(nt, _noise(nt, vec, 2.2, 5.0, 0.7), 0.64, 0.72, 0.0, min(1.0, amount * 1.3))
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(char, mix2.inputs["Factor"])
    nt.links.new(mix.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (0.05, 0.022, 0.01, 1)
    nt.links.new(mix2.outputs[2], b.inputs["Base Color"])


def _sss(b, weight, scale=0.25):
    if weight <= 0:
        return
    s = b.inputs["Subsurface Weight"]
    if s.is_linked:
        return                          # already driven (juice cells): keep the recipe's own
    s.default_value = max(s.default_value, weight)
    c = b.inputs["Base Color"].default_value
    # light travels furthest in the flesh's own colour
    m = max(c[0], c[1], c[2], 1e-4)
    b.inputs["Subsurface Radius"].default_value = tuple(0.3 + 0.7 * (x / m) for x in c[:3])
    b.inputs["Subsurface Scale"].default_value = scale * 0.02


# ---------------------------------------------------------------- per material
def skin(mat, c):
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    vec = _coord(nt)
    _sss(b, c["skin_sss"], 0.2)
    _colour_drift(nt, b, vec, c["color_var"], c["sat_var"], 6.0)
    if c["browning"] > 0:
        _browning(nt, b, vec, c["browning"])
    _rough_drift(nt, b, vec)
    _bump(nt, b, _noise(nt, vec, c["relief_mm"], 4.0, 0.6), c["relief_bump"], c["relief_mm"] / 1000 * 0.3)
    _bump(nt, b, _noise(nt, vec, c["pore_mm"], 2.0, 0.5), c["pore_bump"], c["pore_mm"] / 1000 * 0.5)


def flesh(mat, c):
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    vec = _coord(nt)
    _sss(b, c["flesh_sss"], 0.3)
    _colour_drift(nt, b, vec, c["color_var"] * 0.9, c["sat_var"] * 0.7, 3.0, c["flesh_sat"], c["flesh_val"])
    _bump(nt, b, _noise(nt, vec, 0.25, 3.0, 0.6), c["flesh_bump"], 0.0002)
    if c["wet"] > 0:
        b.inputs["Coat Weight"].default_value = max(b.inputs["Coat Weight"].default_value, c["wet"])
        b.inputs["Coat Roughness"].default_value = c["wet_rough"]
        b.inputs["Coat IOR"].default_value = 1.33
        # the wet film has its own slight unevenness (juice beads), so the sheen breaks up
        _bump(nt, b, _noise(nt, vec, 1.2, 2.0, 0.5), 0.25, 0.0004, target="Coat Normal")


def knife(c):
    for name in ("BladeSteel", "BladeEdge"):
        m = bpy.data.materials.get(name)
        b = m and _bsdf(m)
        if b:
            b.inputs["Roughness"].default_value = min(b.inputs["Roughness"].default_value, c["knife_rough"])
            b.inputs["Anisotropic"].default_value = 0.5


def board_marks(c):
    """Fine knife marks across the board: thin cell edges stretched along the cutting direction."""
    m = bpy.data.materials.get("BoardWood")
    b = m and _bsdf(m)
    if not b or c["knife_marks"] <= 0:
        return
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 220.0, 6.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, 0.35)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], v.inputs["Vector"])
    line = _range(nt, v.outputs["Distance"], 0.0, 0.025, 1.0, 0.0)
    sparse = _range(nt, _noise(nt, tc.outputs["Object"], 18.0, 2.0), 0.5, 0.62, 0.0, 1.0)
    mark = _M(nt, "MULTIPLY", line, sparse)
    _bump(nt, b, _M(nt, "MULTIPLY", mark, -1.0), 0.25 * c["knife_marks"], 0.0003)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    nt.links.new(_M(nt, "MULTIPLY", mark, 0.35 * c["knife_marks"]), mix.inputs["Factor"])
    nt.links.new(_base_src(nt, b), mix.inputs[6])
    mix.inputs[7].default_value = (0.55, 0.5, 0.45, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])


def matte_set(c):
    """try 3b (13 Dec): the board and the wall reflected the HDRI as a grey-blue sheen and lifted the dark
    background; the wall goes fully matte and the board keeps only a faint specular."""
    if "board_spec" not in c:
        return
    for name, spec in (("Backdrop", 0.0), ("BoardWood", c["board_spec"])):
        m = bpy.data.materials.get(name)
        b = m and _bsdf(m)
        if b and not b.inputs["Specular IOR Level"].is_linked:
            b.inputs["Specular IOR Level"].default_value = min(b.inputs["Specular IOR Level"].default_value, spec)


def world_hdri(scene, c):
    """Rule 5/6: a studio HDRI that only reflections and soft ambient see; camera rays keep the dark world."""
    w = scene.world
    if not (w and w.use_nodes and c.get("hdri")):
        return
    path = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", c["hdri"])
    if not os.path.exists(path):
        print(f"[realism] no HDRI at {path}", flush=True)
        return
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    old = out.inputs["Surface"].links[0].from_socket
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path, check_existing=True)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = c["hdri_strength"]
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    # try 3 (13 Dec): only glossy rays see the HDRI (steel and wet cut faces reflect a studio), camera and
    # diffuse rays keep the dark world, so a strong HDRI no longer lifts the background or the board
    nt.links.new(lp.outputs["Is Glossy Ray"], mix.inputs["Fac"])
    nt.links.new(old, mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------- try 3: per-object detail
def _rest(nt):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "rest"
    return a.outputs["Vector"]


def _xyz(nt, vec):
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sp.inputs[0])
    return sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]


def _vor(nt, vec, size_mm, feature="F1", stretch=None, rand=1.0):
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = feature
    v.inputs["Scale"].default_value = 1000.0 / size_mm
    v.inputs["Randomness"].default_value = rand
    if stretch:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nt.links.new(vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    nt.links.new(vec, v.inputs["Vector"])
    return v


def _smooth(nt, v, a, b):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    nt.links.new(v, n.inputs["Value"])
    return n.outputs["Result"]


def _tint(nt, b, fac, color, blend="MIX"):
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", blend
    nt.links.new(fac, mix.inputs["Factor"])
    nt.links.new(_base_src(nt, b), mix.inputs[6])
    mix.inputs[7].default_value = (*color, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])


def _set_value(nt, b, name, fac, value):
    """Blend an input toward a value by fac (keeps whatever drives it now)."""
    src = _value_src(nt, b, name)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    nt.links.new(fac, mix.inputs["Factor"])
    nt.links.new(src, mix.inputs[2])
    mix.inputs[3].default_value = value
    nt.links.new(mix.outputs[0], b.inputs[name])


def pizza_skin(mat, recipe):
    """Cupped pepperoni with dark crisp rims and oil in the cups, bubbled cheese with browned tops,
    a crust rim with blisters and char. Shading relief (bump), strong enough to read at phone size."""
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    X, W, H = recipe["object"]["size"]
    vec = _rest(nt)
    x, y, z = _xyz(nt, vec)
    top = _smooth(nt, z, H - 0.0016, H - 0.0006)                 # the cheese top only
    spots = recipe["material"]["outer"].get("spot", [])
    spots = spots if isinstance(spots, list) else [spots]
    cup_h = rim_m = cup_m = None
    crust = None
    for g in spots:
        if g.get("kind") == "zring":
            rho = _M(nt, "SQRT", _M(nt, "ADD", _M(nt, "POWER", _M(nt, "SUBTRACT", x, g["at"][0]), 2),
                                    _M(nt, "POWER", _M(nt, "SUBTRACT", y, g["at"][1]), 2)))
            crust = _smooth(nt, rho, g["R"] - 1.6 * g["half"][0], g["R"] - 0.9 * g["half"][0])
            continue
        R = g["half"][0]
        d = _M(nt, "DIVIDE", _M(nt, "SQRT", _M(nt, "ADD", _M(nt, "POWER", _M(nt, "SUBTRACT", x, g["at"][0]), 2),
                                                  _M(nt, "POWER", _M(nt, "SUBTRACT", y, g["at"][1]), 2))), R)
        d = _M(nt, "ADD", d, _M(nt, "MULTIPLY", _M(nt, "SUBTRACT", _noise(nt, vec, 3.0, 2.0), 0.5), 0.18))
        inside = _smooth(nt, d, 1.02, 0.9)                          # 1 on the disc
        rim = _M(nt, "MULTIPLY", _smooth(nt, d, 0.62, 0.92), inside)   # the curled-up edge
        cup = _M(nt, "MULTIPLY", _smooth(nt, d, 0.7, 0.2), inside)     # the oily dip in the middle
        h = _M(nt, "SUBTRACT", _M(nt, "ADD", inside, _M(nt, "MULTIPLY", rim, 0.9)), _M(nt, "MULTIPLY", cup, 0.6))
        cup_h = h if cup_h is None else _M(nt, "MAXIMUM", cup_h, h)
        rim_m = rim if rim_m is None else _M(nt, "MAXIMUM", rim_m, rim)
        cup_m = cup if cup_m is None else _M(nt, "MAXIMUM", cup_m, cup)
    # cheese bubbles: domes ~3 mm across, browned on their tops
    vb = _vor(nt, vec, 3.2)
    dome = _smooth(nt, vb.outputs["Distance"], 0.5, 0.05)
    some = _smooth(nt, _noise(nt, vec, 9.0, 2.0), 0.45, 0.6)
    bubble = _M(nt, "MULTIPLY", _M(nt, "MULTIPLY", dome, some), top)
    if cup_h is not None:
        bubble = _M(nt, "MULTIPLY", bubble, _M(nt, "SUBTRACT", 1.0, _M(nt, "MINIMUM", 1.0, cup_h)))
    brown = _M(nt, "MULTIPLY", _smooth(nt, bubble, 0.45, 0.85), 0.75)
    _tint(nt, b, brown, (0.55, 0.24, 0.05), "MULTIPLY")
    height = _M(nt, "MULTIPLY", bubble, 0.8)
    if cup_h is not None:
        pep = _M(nt, "MULTIPLY", cup_h, top)
        height = _M(nt, "ADD", height, _M(nt, "MULTIPLY", pep, 1.2))
        _tint(nt, b, _M(nt, "MULTIPLY", _M(nt, "MULTIPLY", rim_m, top), 0.85), (0.09, 0.012, 0.006))
        # oil pooled in the cups (and a faint orange oil sheen on the cheese around them)
        _set_value(nt, b, "Roughness", _M(nt, "MULTIPLY", cup_m, top), 0.06)
        _set_value(nt, b, "Coat Weight", _M(nt, "MULTIPLY", cup_m, top), 0.9)
    if crust is not None:
        vc = _vor(nt, vec, 2.4)
        blister = _M(nt, "MULTIPLY", _smooth(nt, vc.outputs["Distance"], 0.55, 0.08), crust)
        char = _M(nt, "MULTIPLY", _smooth(nt, _noise(nt, vec, 1.6, 5.0, 0.7), 0.6, 0.7), blister)
        _tint(nt, b, _M(nt, "MULTIPLY", crust, _smooth(nt, _noise(nt, vec, 5.0, 3.0), 0.35, 0.65)), (0.35, 0.13, 0.03), "MULTIPLY")
        _tint(nt, b, _M(nt, "MULTIPLY", char, 0.9), (0.035, 0.015, 0.008))
        height = _M(nt, "ADD", height, _M(nt, "MULTIPLY", blister, 1.3))
        _set_value(nt, b, "Roughness", crust, 0.75)
    _bump(nt, b, height, 1.0, 0.0012)


def mango_skin(mat, recipe):
    """Waxy skin: a red blush over the top and the stem end, fine pale lenticel dots."""
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    X, W, H = recipe["object"]["size"]
    vec = _rest(nt)
    x, y, z = _xyz(nt, vec)
    blush = _M(nt, "MULTIPLY", _smooth(nt, _M(nt, "ADD", _M(nt, "DIVIDE", z, H), _M(nt, "DIVIDE", x, X * 1.4)), 0.55, 1.05),
               _range(nt, _noise(nt, vec, 14.0, 3.0), 0.3, 0.7, 0.55, 1.0))
    _tint(nt, b, blush, (0.6, 0.06, 0.04))
    v = _vor(nt, vec, 1.6)
    dot = _M(nt, "MULTIPLY", _smooth(nt, v.outputs["Distance"], 0.16, 0.06), 0.85)
    _tint(nt, b, dot, (0.95, 0.85, 0.45))
    _bump(nt, b, dot, 0.35, 0.00015)
    b.inputs["Coat Weight"].default_value = max(b.inputs["Coat Weight"].default_value, 0.45)
    b.inputs["Coat Roughness"].default_value = 0.18


def fibre_flesh(mat, recipe, along="X"):
    """Mango flesh: fine fibres running along the fruit; wet sheen breaks along them."""
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    vec = _rest(nt)
    st = {"X": (25.0, 1.0, 1.0), "Y": (1.0, 25.0, 1.0)}[along]
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1000.0 / 0.6
    n.inputs["Detail"].default_value = 3.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(1.0 / s for s in st)
    nt.links.new(vec, mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    f = n.outputs["Fac"]
    _tint(nt, b, _range(nt, f, 0.35, 0.65, 0.0, 0.35), (0.75, 0.3, 0.02), "MULTIPLY")
    _bump(nt, b, f, 0.35, 0.0002)


def citrus_skin(mat, recipe):
    """Dimpled peel: a pore in every ~0.9 mm cell, each with its own oil-gland glint."""
    nt, b = mat.node_tree, _bsdf(mat)
    if b is None:
        return
    vec = _rest(nt)
    v = _vor(nt, vec, 0.9)
    pit = _smooth(nt, v.outputs["Distance"], 0.32, 0.0)
    _bump(nt, b, _M(nt, "MULTIPLY", pit, -1.0), 0.6, 0.00025)
    _set_value(nt, b, "Roughness", _M(nt, "SUBTRACT", 1.0, pit), 0.22)
    b.inputs["Coat Weight"].default_value = max(b.inputs["Coat Weight"].default_value, 0.4)
    b.inputs["Coat Roughness"].default_value = 0.15


def rim_lights(scene, recipe, c):
    """Two rim lights behind the object, low, that light only the object: the board and the wall are
    excluded by light linking, so the object separates from the dark background without lifting it."""
    if c.get("rim2", 0) <= 0:
        return
    from mathutils import Vector
    X, W, H = recipe["object"]["size"]
    centre = Vector((0.0, 0.0, H / 2))
    excl = bpy.data.collections.new("RealismRimExclude")
    for name in ("Board", "Backdrop"):
        for o in bpy.data.objects:
            if o.name.startswith(name):
                excl.objects.link(o)
    for i, side in enumerate((-1, 1)):
        ld = bpy.data.lights.new(f"RealismRim{i}", "AREA")
        ld.energy = 6.0 * c["rim2"] * max(X, W) / 0.07
        ld.size = 0.08
        ld.color = (1.0, 0.9, 0.78)
        o = bpy.data.objects.new(f"RealismRim{i}", ld)
        scene.collection.objects.link(o)
        o.location = centre + Vector((0.18 * side, 0.32, 0.10))
        o.rotation_euler = (centre - o.location).to_track_quat("-Z", "Y").to_euler()
        try:
            o.light_linking.receiver_collection = excl
            for co in excl.collection_objects:
                co.light_linking.link_state = "EXCLUDE"
        except Exception as e:                                 # older Blender: no linking, keep it faint
            ld.energy *= 0.3
            print(f"[realism] no light linking ({e}); rim kept faint", flush=True)


def apply(scene, recipe):
    if not recipe.get("realism"):
        return
    c = config(recipe)
    n_skin = n_flesh = 0
    for m in list(bpy.data.materials):
        if not m.use_nodes or not m.users:
            continue
        if m.get("papaya4"):                # papaya pilot4 (PR #2) keeps its own graphs
            continue
        if m.name.startswith("R") and m.name.split("_", 1)[-1].startswith("Skin"):
            skin(m, c)
            n_skin += 1
        elif m.name.startswith("R") and m.name.split("_", 1)[-1].startswith("Inside"):
            flesh(m, c)
            n_flesh += 1
    det = recipe["realism"].get("detail")
    for m in list(bpy.data.materials):
        if not det or not m.use_nodes or not m.users or not m.name.startswith("R"):
            continue
        if m.get("papaya4"):
            continue
        part = m.name.split("_", 1)[-1]
        if det == "pizza" and part.startswith("Skin"):
            pizza_skin(m, recipe)
        elif det == "mango":
            if part.startswith("Skin"):
                mango_skin(m, recipe)
            elif part.startswith("Inside"):
                fibre_flesh(m, recipe)
        elif det == "citrus" and part.startswith("Skin"):
            citrus_skin(m, recipe)
    knife(c)
    board_marks(c)
    world_hdri(scene, c)
    matte_set(c)
    rim_lights(scene, recipe, c)
    print(f"[realism] {recipe['realism'].get('kind', 'fruit')}: {n_skin} skins, {n_flesh} cut faces, knife, "
          f"board marks, HDRI {c.get('hdri')}", flush=True)
