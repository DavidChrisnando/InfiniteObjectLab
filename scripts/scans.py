"""
Real photo-scanned surfaces (14 Dec 2026, chat Claude's 23:30 note "REALISM, PRIORITY 1": change the method,
not the settings). Runs after realism.apply for recipes whose "realism" block has "scans".

    "realism": {"try": 3, ..., "scans": {"skin": "plastic" | "citrus", "hdri_light": 0.25,
                                         "buttons": true, "seam": true}}

What it does:
  1. Real CC0 scans (library/textures, ambientCG 2K: colour, roughness, displacement) on the skin, the knife
     (brushed steel) and the board (wood). Pinned to each piece's rest position and rest normal (rounds.py
     writes "rest" and "rest_n"), projected from three sides and blended, so the texture never swims while
     cubes tumble. The scan's colour only modulates the recipe's own colour (keeps the object's hue).
  2. A studio HDRI (library/hdri, Poly Haven) that lights and reflects at low strength under our key; the
     camera still sees the dark background.
  3. Geometry-like detail in the shading: raised buttons with dark gap lines round them, glossy buttons, a
     moulding seam round the rim (controller). Done as height (bump), so the dicing and cached physics are
     untouched.
  4. SSS kept clearly on for food (realism config handles flesh and skin SSS; "scans" raises the floor).
"""
import os
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "library", "textures")
HDRI = os.path.join(ROOT, "library", "hdri", "studio_small_09_2k.hdr")
SETS = {"plastic": "Plastic008", "steel": "Metal009", "wood": "Wood049", "pores": "Leather026"}
_MEAN = {}


# ---------------------------------------------------------------- helpers
def _bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k].default_value = v
    return n


def _math(nt, op, a, b=None):
    n = _n(nt, "ShaderNodeMath", _operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _vmath(nt, op, a, b=None, scale=None):
    n = _n(nt, "ShaderNodeVectorMath", _operation=op)
    nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (tuple, list)):
            n.inputs[1].default_value = b
        else:
            nt.links.new(b, n.inputs[1])
    if scale is not None:
        n.inputs["Scale"].default_value = scale
    return n.outputs["Vector"] if op not in ("LENGTH", "DOT_PRODUCT") else n.outputs["Value"]


def _range(nt, v, a0, a1, b0, b1, clamp=True):
    m = _n(nt, "ShaderNodeMapRange")
    m.clamp = clamp
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a0, a1
    m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = b0, b1
    nt.links.new(v, m.inputs["Value"])
    return m.outputs["Result"]


def _smooth(nt, v, a, b):
    m = _n(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a, b
    nt.links.new(v, m.inputs["Value"])
    return m.outputs["Result"]


def _image(set_name, kind):
    sid = SETS[set_name]
    path = os.path.join(TEX, sid, f"{sid}_2K-JPG_{kind}.jpg")
    img = bpy.data.images.load(path, check_existing=True)
    if kind != "Color":
        img.colorspace_settings.name = "Non-Color"
    return img


def _mean_lum(set_name):
    """Average brightness of a scan's colour map, so the scan modulates the recipe colour around 1.0."""
    if set_name not in _MEAN:
        import numpy as np
        img = _image(set_name, "Color")
        px = np.empty(len(img.pixels), dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(-1, 4)[::97, :3]
        _MEAN[set_name] = float(max(1e-3, (px @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).mean()))
    return _MEAN[set_name]


def _rest_pos(nt):
    """Rest position where the mesh has one (diced pieces), else the object coordinate."""
    a = _n(nt, "ShaderNodeAttribute", _attribute_name="rest")
    tc = _n(nt, "ShaderNodeTexCoord")
    has = _math(nt, "GREATER_THAN", _vmath(nt, "LENGTH", a.outputs["Vector"]), 1e-7)
    mix = _n(nt, "ShaderNodeMix", _data_type="VECTOR")
    nt.links.new(has, mix.inputs["Factor"])
    nt.links.new(tc.outputs["Object"], mix.inputs[4])
    nt.links.new(a.outputs["Vector"], mix.inputs[5])
    return mix.outputs[1]


def _rest_normal(nt):
    """Rest normal (rounds.py "rest_n") where present, else the object-space normal."""
    a = _n(nt, "ShaderNodeAttribute", _attribute_name="rest_n")
    geo = _n(nt, "ShaderNodeNewGeometry")
    vt = _n(nt, "ShaderNodeVectorTransform", _vector_type="NORMAL", _convert_from="WORLD", _convert_to="OBJECT")
    nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
    has = _math(nt, "GREATER_THAN", _vmath(nt, "LENGTH", a.outputs["Vector"]), 0.5)
    mix = _n(nt, "ShaderNodeMix", _data_type="VECTOR")
    nt.links.new(has, mix.inputs["Factor"])
    nt.links.new(vt.outputs["Vector"], mix.inputs[4])
    nt.links.new(a.outputs["Vector"], mix.inputs[5])
    return mix.outputs[1]


class Tri:
    """Three-sided projection of scan maps, blended by the rest normal (sharpness 4)."""

    def __init__(self, nt, tile_m, pos=None, nrm=None, axes="XYZ"):
        self.nt = nt
        pos = pos or _rest_pos(nt)
        nrm = nrm or _rest_normal(nt)
        p = _vmath(nt, "SCALE", pos, scale=1.0 / tile_m)
        sp = _n(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(p, sp.inputs[0])
        x, y, z = sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]
        self.uv = {}
        for ax, (u, v) in (("X", (y, z)), ("Y", (x, z)), ("Z", (x, y))):
            if ax not in axes:
                continue
            c = _n(nt, "ShaderNodeCombineXYZ")
            nt.links.new(u, c.inputs["X"]); nt.links.new(v, c.inputs["Y"])
            self.uv[ax] = c.outputs["Vector"]
        sn = _n(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(nrm, sn.inputs[0])
        w = {}
        for ax in self.uv:
            w[ax] = _math(nt, "POWER", _math(nt, "ABSOLUTE", sn.outputs[ax]), 4.0)
        tot = w[next(iter(w))]
        for ax in list(w)[1:]:
            tot = _math(nt, "ADD", tot, w[ax])
        tot = _math(nt, "MAXIMUM", tot, 1e-5)
        self.w = {ax: _math(nt, "DIVIDE", w[ax], tot) for ax in w}

    def sample(self, set_name, kind):
        nt, img = self.nt, _image(set_name, kind)
        acc = None
        for ax, uv in self.uv.items():
            t = _n(nt, "ShaderNodeTexImage", _interpolation="Cubic")
            t.image = img
            nt.links.new(uv, t.inputs["Vector"])
            sc = _vmath(nt, "SCALE", t.outputs["Color"])
            nt.links.new(self.w[ax], sc.node.inputs["Scale"])
            acc = sc if acc is None else _vmath(nt, "ADD", acc, sc)
        return acc                                   # a vector (r,g,b); use .x via separate for scalar maps

    def scalar(self, set_name, kind):
        sp = _n(self.nt, "ShaderNodeSeparateXYZ")
        self.nt.links.new(self.sample(set_name, kind), sp.inputs[0])
        return sp.outputs["X"]


def _source(nt, b, name):
    s = b.inputs[name]
    return s.links[0].from_socket if s.is_linked else None


def _modulate_colour(nt, b, tri, set_name, amount):
    """Base colour x (scan luminance / its mean), blended by amount: real-world blotches and grain, our hue."""
    col = tri.sample(set_name, "Color")
    bw = _n(nt, "ShaderNodeRGBToBW")
    nt.links.new(col, bw.inputs[0])
    rel = _math(nt, "DIVIDE", bw.outputs[0], _mean_lum(set_name))
    f = _range(nt, rel, 0.0, 2.0, 1.0 - amount, 1.0 + amount, clamp=False)
    mix = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    mix.inputs["Factor"].default_value = 1.0
    src = _source(nt, b, "Base Color")
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    cm = _n(nt, "ShaderNodeCombineXYZ")
    for ch in ("X", "Y", "Z"):
        nt.links.new(f, cm.inputs[ch])
    nt.links.new(cm.outputs["Vector"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])


def _roughness(nt, b, tri, set_name, lo, hi):
    """Scan roughness mapped to [lo, hi], multiplied with whatever already drives roughness (spots etc.)."""
    r = _range(nt, tri.scalar(set_name, "Roughness"), 0.0, 1.0, lo, hi)
    src = _source(nt, b, "Roughness")
    base = src if src else b.inputs["Roughness"].default_value
    # keep the recipe's relative pattern (a glossy button stays glossier), centred on the scan
    rel = _math(nt, "DIVIDE", base, max(1e-3, b.inputs["Roughness"].default_value) if not src else 0.45)
    out = _math(nt, "MULTIPLY", r, rel)
    nt.links.new(_math(nt, "MINIMUM", out, 1.0), b.inputs["Roughness"])


def _bump(nt, b, height, strength, dist, target="Normal"):
    bp = _n(nt, "ShaderNodeBump", Strength=strength, Distance=dist)
    nt.links.new(height, bp.inputs["Height"])
    s = b.inputs[target]
    if s.is_linked:
        nt.links.new(s.links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], s)


# ---------------------------------------------------------------- per surface
def plastic_skin(m, recipe, cfg):
    nt, b = m.node_tree, _bsdf(m)
    # try 2 (14 Dec): tile 6 cm, colour 18% and roughness 0.32-0.62 read as blotchy suede; ABS is even
    tri = Tri(nt, cfg.get("plastic_tile_m", 0.025))
    _modulate_colour(nt, b, tri, "plastic", cfg.get("plastic_colour", 0.04))
    _roughness(nt, b, tri, "plastic", cfg.get("plastic_rough", [0.44, 0.5])[0], cfg.get("plastic_rough", [0.44, 0.5])[1])
    _bump(nt, b, tri.scalar("plastic", "Displacement"), 0.18, 0.00015)
    # try 3 (14 Dec): a broad satin sheen over the whole shell read milky; ABS keeps a lower specular, no coat
    b.inputs["Coat Weight"].default_value = 0.0
    if not b.inputs["Specular IOR Level"].is_linked:
        b.inputs["Specular IOR Level"].default_value = cfg.get("plastic_spec", 0.32)
    if cfg.get("buttons", True):
        buttons(m, recipe, cfg)
    if cfg.get("seam", True):
        seam(m, recipe)


def buttons(m, recipe, cfg):
    """Each recipe spot becomes a raised, glossy button sitting in a dark gap (height via bump)."""
    nt, b = m.node_tree, _bsdf(m)
    spots = [s for s in recipe["material"]["outer"].get("spot", []) if "at" in s]
    if not spots:
        return
    H = recipe["object"]["size"][2]
    pos = _rest_pos(nt)
    sp = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(pos, sp.inputs[0])
    top = _smooth(nt, sp.outputs["Z"], H - 0.0025, H - 0.0008)          # only on the top face
    inside_all = gap_all = None
    for s in spots:
        (ax, ay, _), (hx, hy, _) = s["at"], s["half"]
        dx = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", sp.outputs["X"], ax), hx)
        dy = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", sp.outputs["Y"], ay), hy)
        if s.get("kind") == "box":
            d = _math(nt, "MAXIMUM", _math(nt, "ABSOLUTE", dx), _math(nt, "ABSOLUTE", dy))
        else:
            d = _vmath(nt, "LENGTH", _vec2(nt, dx, dy))
        ring = 0.12 * (0.004 / max(min(hx, hy), 1e-4))                   # gap about 0.45 mm whatever the size
        inside = _math(nt, "SUBTRACT", 1.0, _smooth(nt, d, 1.0 - ring * 0.6, 1.0))
        gap = _math(nt, "MULTIPLY", _smooth(nt, d, 1.0 - ring * 0.6, 1.0),
                    _math(nt, "SUBTRACT", 1.0, _smooth(nt, d, 1.0 + ring * 0.4, 1.0 + ring * 1.4)))
        inside_all = inside if inside_all is None else _math(nt, "MAXIMUM", inside_all, inside)
        gap_all = gap if gap_all is None else _math(nt, "MAXIMUM", gap_all, gap)
    inside_all = _math(nt, "MULTIPLY", inside_all, top)
    gap_all = _math(nt, "MULTIPLY", gap_all, top)
    # height: buttons up 0.7 mm, gap down 0.5 mm
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", inside_all, 1.0), _math(nt, "MULTIPLY", gap_all, 0.8))
    _bump(nt, b, h, 1.0, 0.0006)
    # gap: dark shadow line; buttons: glossy
    mix = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    nt.links.new(_math(nt, "MULTIPLY", gap_all, 0.85), mix.inputs["Factor"])
    src = _source(nt, b, "Base Color")
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (0.02, 0.02, 0.02, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    rsrc = _source(nt, b, "Roughness")
    rm = _n(nt, "ShaderNodeMix", _data_type="FLOAT")
    nt.links.new(_math(nt, "MULTIPLY", inside_all, 0.85), rm.inputs["Factor"])
    if rsrc:
        nt.links.new(rsrc, rm.inputs[2])
    else:
        rm.inputs[2].default_value = b.inputs["Roughness"].default_value
    rm.inputs[3].default_value = cfg.get("button_rough", 0.14)
    nt.links.new(rm.outputs[0], b.inputs["Roughness"])


def _vec2(nt, x, y):
    c = _n(nt, "ShaderNodeCombineXYZ")
    nt.links.new(x, c.inputs["X"]); nt.links.new(y, c.inputs["Y"])
    return c.outputs["Vector"]


def seam(m, recipe):
    """The moulding seam where the two shell halves meet: a fine groove round the rim at mid-height."""
    nt, b = m.node_tree, _bsdf(m)
    H = recipe["object"]["size"][2]
    sp = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(_rest_pos(nt), sp.inputs[0])
    sn = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(_rest_normal(nt), sn.inputs[0])
    side = _math(nt, "SUBTRACT", 1.0, _smooth(nt, _math(nt, "ABSOLUTE", sn.outputs["Z"]), 0.5, 0.8))
    dz = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", sp.outputs["Z"], H * 0.45))
    line = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, _smooth(nt, dz, 0.00012, 0.0003)), side)
    _bump(nt, b, _math(nt, "MULTIPLY", line, -1.0), 0.8, 0.0003)
    mix = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    nt.links.new(_math(nt, "MULTIPLY", line, 0.6), mix.inputs["Factor"])
    src = _source(nt, b, "Base Color")
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (0.05, 0.05, 0.05, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])


def citrus_skin(m, recipe, cfg):
    """Real pores: the pebbled-leather scan inverted into dimples, at citrus pore size, plus its roughness
    variation (waxy between pores, duller inside them)."""
    nt, b = m.node_tree, _bsdf(m)
    tri = Tri(nt, cfg.get("pore_tile_m", 0.022))
    h = tri.scalar("pores", "Displacement")
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, h), cfg.get("pore_bump", 0.6), 0.0004)
    # try 2 (14 Dec): the leather's colour and wide roughness range frosted the peel pale; pores only
    _roughness(nt, b, tri, "pores", 0.36, 0.5)


def wrinkled_skin(m, recipe, cfg):
    """A ripe passion fruit's skin (14 Dec 2026, chat Claude 21:00 point 4: frame 0 read as a pink speckled
    ball): the pebbled-leather scan NOT inverted, so it reads as raised wrinkles, at a larger tile, plus soft
    broad dents from a noise field, and a dull waxy roughness."""
    nt, b = m.node_tree, _bsdf(m)
    tri = Tri(nt, cfg.get("wrinkle_tile_m", 0.05))
    h = tri.scalar("pores", "Displacement")
    _bump(nt, b, h, cfg.get("wrinkle_bump", 0.85), 0.0012)
    nz = _n(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = cfg.get("dent_scale", 45.0)
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(_rest_pos(nt), nz.inputs["Vector"])
    _bump(nt, b, nz.outputs["Fac"], cfg.get("dent_bump", 0.5), 0.002)
    _roughness(nt, b, tri, "pores", 0.42, 0.62)


def photo_face(m, recipe, cfg):
    """A real photo on the cut faces (14 Dec 2026, chat Claude 11:20 point 2): projected flat along the cut axis
    from each piece's rest position, centred on the object's centre, so the halving shows the real slice. On
    faces cut along the other axes the same projection draws the photo out into streaks, which reads like a
    real fruit cut lengthwise (juice sacs running along the segments). The material's wet coat and SSS stay.
    cfg["photo"] = {"file": in library/textures/photos, "axis": "X", "r_frac": slice radius as a fraction of
    the image, "gain": brightness, "bump": juice-sac relief}"""
    ph = cfg["photo"]
    nt, b = m.node_tree, _bsdf(m)
    X, W, H = recipe["object"]["size"]
    half = {"X": X / 2, "Y": W / 2, "Z": H / 2}
    centre = {"X": 0.0, "Y": 0.0, "Z": H / 2}
    axis = ph.get("axis", "X")
    u_ax, v_ax = {"X": ("Y", "Z"), "Y": ("X", "Z"), "Z": ("X", "Y")}[axis]
    sp = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(_rest_pos(nt), sp.inputs[0])
    rf = ph.get("r_frac", 0.485)
    uv = []
    for ax in (u_ax, v_ax):
        d = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", sp.outputs[ax], centre[ax]), half[ax])   # -1..1 on the slice
        uv.append((d, _math(nt, "ADD", _math(nt, "MULTIPLY", d, rf), 0.5)))
    c = _n(nt, "ShaderNodeCombineXYZ")
    nt.links.new(uv[0][1], c.inputs["X"]); nt.links.new(uv[1][1], c.inputs["Y"])
    img = bpy.data.images.load(os.path.join(TEX, "photos", ph["file"]), check_existing=True)
    t = _n(nt, "ShaderNodeTexImage", _interpolation="Cubic", _extension="EXTEND")
    t.image = img
    nt.links.new(c.outputs["Vector"], t.inputs["Vector"])
    # only inside the slice's outline (the photo's own background never shows)
    r = _vmath(nt, "LENGTH", _vec2(nt, uv[0][0], uv[1][0]))
    inside = _math(nt, "SUBTRACT", 1.0, _smooth(nt, r, 1.02, 1.06))
    gain = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    gain.inputs["Factor"].default_value = 1.0
    nt.links.new(t.outputs["Color"], gain.inputs[6])
    g = ph.get("gain", 0.9)
    gain.inputs[7].default_value = (g, g, g, 1)
    mix = _n(nt, "ShaderNodeMix", _data_type="RGBA")
    nt.links.new(inside, mix.inputs["Factor"])
    src = _source(nt, b, "Base Color")
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    nt.links.new(gain.outputs[2], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    # the procedural segment walls drew thin white lines over the photo through the normal (first photo
    # test, 14 Dec): inside the slice the photo's own relief replaces them
    for tgt in ("Normal", "Coat Normal"):
        sock = b.inputs[tgt]
        if sock.is_linked:
            old = sock.links[0].from_socket
            nm = _n(nt, "ShaderNodeMix", _data_type="VECTOR")
            nt.links.new(inside, nm.inputs["Factor"])
            nt.links.new(old, nm.inputs[4])
            geo = _n(nt, "ShaderNodeNewGeometry")
            nt.links.new(geo.outputs["Normal"], nm.inputs[5])
            nt.links.new(nm.outputs[1], sock)
    # the procedural membranes also drive roughness and SSS (matte, opaque lines): inside the slice both take
    # the juicy flesh's values, so only the photo draws the membranes
    for name, val in (("Roughness", ph.get("rough", 0.3)), ("Subsurface Weight", ph.get("sss", 0.85))):
        sock = b.inputs[name]
        fm = _n(nt, "ShaderNodeMix", _data_type="FLOAT")
        nt.links.new(inside, fm.inputs["Factor"])
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket, fm.inputs[2])
        else:
            fm.inputs[2].default_value = sock.default_value
        fm.inputs[3].default_value = val
        nt.links.new(fm.outputs[0], sock)
    # the photo's own light and dark as a little relief: sacs stand up, membranes sink
    bw = _n(nt, "ShaderNodeRGBToBW")
    nt.links.new(t.outputs["Color"], bw.inputs[0])
    _bump(nt, b, _math(nt, "MULTIPLY", bw.outputs[0], inside), ph.get("bump", 0.25), 0.0003)


def knife_steel(cfg):
    for name in ("BladeSteel", "BladeEdge"):
        m = bpy.data.materials.get(name)
        b = m and _bsdf(m)
        if not b:
            continue
        nt = m.node_tree
        tc = _n(nt, "ShaderNodeTexCoord")
        geo = _n(nt, "ShaderNodeNewGeometry")
        vt = _n(nt, "ShaderNodeVectorTransform", _vector_type="NORMAL", _convert_from="WORLD", _convert_to="OBJECT")
        nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
        tri = Tri(nt, 0.12, pos=tc.outputs["Object"], nrm=vt.outputs["Vector"])
        r = _range(nt, tri.scalar("steel", "Roughness"), 0.0, 1.0, 0.06, 0.22)
        nt.links.new(r, b.inputs["Roughness"])
        _bump(nt, b, tri.scalar("steel", "Displacement"), 0.05, 0.00005)
        b.inputs["Metallic"].default_value = 1.0
        if not b.inputs["Base Color"].is_linked:
            b.inputs["Base Color"].default_value = (0.82, 0.82, 0.83, 1)


def board_wood(cfg):
    m = bpy.data.materials.get("BoardWood")
    b = m and _bsdf(m)
    if not b:
        return
    nt = m.node_tree
    tc = _n(nt, "ShaderNodeTexCoord")
    geo = _n(nt, "ShaderNodeNewGeometry")
    vt = _n(nt, "ShaderNodeVectorTransform", _vector_type="NORMAL", _convert_from="WORLD", _convert_to="OBJECT")
    nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
    tri = Tri(nt, cfg.get("wood_tile_m", 0.35), pos=tc.outputs["Object"], nrm=vt.outputs["Vector"])
    col = tri.sample("wood", "Color")
    # keep the recipe board's tone: blend the real grain over it (multiply-normalised) rather than replace it
    bw = _n(nt, "ShaderNodeRGBToBW")
    nt.links.new(col, bw.inputs[0])
    rel = _math(nt, "DIVIDE", bw.outputs[0], _mean_lum("wood"))
    mix = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MIX")
    mix.inputs["Factor"].default_value = cfg.get("wood_colour", 0.55)
    src = _source(nt, b, "Base Color")
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = b.inputs["Base Color"].default_value
    tone = _n(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    tone.inputs["Factor"].default_value = 1.0
    if src:
        nt.links.new(src, tone.inputs[6])
    else:
        tone.inputs[6].default_value = b.inputs["Base Color"].default_value
    cm = _n(nt, "ShaderNodeCombineXYZ")
    for ch in ("X", "Y", "Z"):
        nt.links.new(rel, cm.inputs[ch])
    nt.links.new(cm.outputs["Vector"], tone.inputs[7])
    nt.links.new(tone.outputs[2], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(_range(nt, tri.scalar("wood", "Roughness"), 0.0, 1.0, 0.45, 0.8), b.inputs["Roughness"])
    _bump(nt, b, tri.scalar("wood", "Displacement"), 0.3, 0.0004)


def world(scene, cfg):
    """The studio HDRI lights (low) and reflects (full) under the key; camera rays keep the dark world."""
    w = scene.world
    if not (w and w.use_nodes and os.path.exists(HDRI)):
        print(f"[scans] no world or no HDRI at {HDRI}", flush=True)
        return
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD" and n.is_active_output)
    cur = out.inputs["Surface"].links[0].from_socket
    # realism.world_hdri may have put a glossy-only mix in: take its dark input back as "the camera's world"
    if cur.node.type == "MIX_SHADER" and cur.node.inputs[1].is_linked:
        cur = cur.node.inputs[1].links[0].from_socket
    env = _n(nt, "ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI, check_existing=True)
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, cfg.get("hdri_rot", 2.2))
    tc = _n(nt, "ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    lp = _n(nt, "ShaderNodeLightPath")
    # strength: glossy rays see it strongly (reflections), diffuse rays weakly (soft fill)
    strength = _n(nt, "ShaderNodeMix", _data_type="FLOAT")
    nt.links.new(lp.outputs["Is Glossy Ray"], strength.inputs["Factor"])
    strength.inputs[2].default_value = cfg.get("hdri_light", 0.25)
    strength.inputs[3].default_value = cfg.get("hdri_reflect", 0.8)
    bg = _n(nt, "ShaderNodeBackground")
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(strength.outputs[0], bg.inputs["Strength"])
    mix = _n(nt, "ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(cur, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def apply(scene, recipe):
    r = recipe.get("realism") or {}
    # 14 Dec 2026 (chat Claude 11:20): the new look (scanned board, steel, plastic, studio HDRI) goes on every
    # new render without the rest of the unpassed realism pass: a top-level "scans" block does just that
    cfg = r.get("scans") or recipe.get("scans")
    if not cfg:
        return
    cfg = dict(cfg) if isinstance(cfg, dict) else {}
    kind = cfg.get("skin")
    n = 0
    for m in list(bpy.data.materials):
        if not (m.use_nodes and m.users and m.name.startswith("R")):
            continue
        part = m.name.split("_", 1)[-1]
        if part.startswith("Skin") and _bsdf(m):
            if kind == "plastic":
                plastic_skin(m, recipe, cfg); n += 1
            elif kind == "citrus":
                citrus_skin(m, recipe, cfg); n += 1
            elif kind == "wrinkled":
                wrinkled_skin(m, recipe, cfg); n += 1
        elif part.startswith("Inside") and _bsdf(m) and cfg.get("photo"):
            photo_face(m, recipe, cfg)
    knife_steel(cfg)
    board_wood(cfg)
    world(scene, cfg)
    # 19 Dec 2026 (papaya pilot): opt-in, hide the knife's softbox card from reflections; a cut face that
    # tips toward it mirrors it as a white disc. Default (missing key) leaves every other recipe unchanged.
    card = bpy.data.objects.get("ReflectionCard")
    if card is not None and cfg.get("card_glossy", True) is False:
        card.visible_glossy = False
    print(f"[scans] {kind}: {n} skins on real scans, steel, wood, HDRI {os.path.basename(HDRI)}", flush=True)
