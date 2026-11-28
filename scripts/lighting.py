"""
Lighting test variants (26 Nov 2026, your briefs). Optional: only a recipe with a "lighting" block
uses it; every other video keeps the template's studio lighting unchanged.

    "lighting": {"style": "key_fill", ...}      realism v2: one strong small key from the upper left
                                                (hard contact shadow), a soft fill at about 20%,
                                                the template's other lights off
    "lighting": {"style": "spot", "tilt_deg": 0, "rim": 0.0, "haze": 0.0, ...}
                                                surgery lamp: one cool-white spot straight down
                                                (tilt from the upper left), a soft-edged pool about
                                                1.5 x the object's width, near-black elsewhere,
                                                optional faint rim from behind and volumetric haze
Called by rounds.py after the scene is built and before anything renders.
"""
import bpy
import math
from mathutils import Vector

TEMPLATE_LIGHTS = ("KeyLight", "FillLight", "RimLight", "TopSoftbox")


def _kelvin(k):
    """Rough RGB of a black body at k kelvin (enough for a lamp's tint)."""
    t = k / 100.0
    r = 1.0 if t <= 66 else min(1.0, 1.292936 * (t - 60) ** -0.1332)
    g = (0.39008 * math.log(t) - 0.63184) if t <= 66 else 1.129891 * (t - 60) ** -0.0755
    b = 1.0 if t >= 66 else (0.0 if t <= 19 else 0.543207 * math.log(t - 10) - 1.19625)
    return (max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)))


def _aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def _light(sc, name, kind, loc, target, energy, **kw):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    for k, v in kw.items():
        setattr(ld, k, v)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    sc.collection.objects.link(lo)
    _aim(lo, target)
    return lo


def _world(sc, strength):
    w = sc.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == "BACKGROUND":
                n.inputs[1].default_value = strength
    return w


def _darken(names, k):
    """Darken the board and backdrop materials (nothing outside the pool brighter than ~10% grey).
    k is one number (grey) or [r, g, b] (28 Nov 2026: a tint, each v5 object's own board or
    background tone)."""
    kr, kg, kb = (k, k, k) if isinstance(k, (int, float)) else tuple(k)
    for name in names:
        o = bpy.data.objects.get(name)
        if not o:
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    bc = n.inputs["Base Color"]
                    if bc.is_linked:
                        mix = m.node_tree.nodes.new("ShaderNodeMix")
                        mix.data_type = "RGBA"
                        mix.blend_type = "MULTIPLY"
                        mix.inputs["Factor"].default_value = 1.0
                        m.node_tree.links.new(bc.links[0].from_socket, mix.inputs[6])
                        mix.inputs[7].default_value = (kr, kg, kb, 1)
                        m.node_tree.links.new(mix.outputs[2], bc)
                    else:
                        c = bc.default_value
                        bc.default_value = (c[0] * kr, c[1] * kg, c[2] * kb, 1)


def _dim_knife(k):
    """Darken the knife's materials (base colour of its metal and edge) by k, so its reflections are
    dimmer and the fruit is the brightest thing on screen."""
    done = set()
    for o in bpy.data.objects:
        if not o.name.startswith("Knife"):
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    bc = n.inputs["Base Color"]
                    if bc.is_linked:
                        mix = m.node_tree.nodes.new("ShaderNodeMix")
                        mix.data_type = "RGBA"
                        mix.blend_type = "MULTIPLY"
                        mix.inputs["Factor"].default_value = 1.0
                        m.node_tree.links.new(bc.links[0].from_socket, mix.inputs[6])
                        mix.inputs[7].default_value = (k, k, k, 1)
                        m.node_tree.links.new(mix.outputs[2], bc)
                    else:
                        c = bc.default_value
                        bc.default_value = (c[0] * k, c[1] * k, c[2] * k, 1)
                    es = n.inputs.get("Emission Strength")
                    if es is not None and not es.is_linked:
                        es.default_value *= k


def knife_shadow_after(frame):
    """The knife casts no shadow until the given frame (26 Nov 2026, your call): with the light
    straight above, the knife waiting over the fruit before the first cut threw a hard shadow
    across it on frame 0 (the cover). From that frame on (the blade reaching the fruit on the
    first cut) its shadow is on again, for every cut."""
    for o in bpy.data.objects:
        if not o.name.startswith("Knife"):
            continue
        o.visible_shadow = False
        o.keyframe_insert("visible_shadow", frame=1)
        o.visible_shadow = True
        o.keyframe_insert("visible_shadow", frame=max(2, int(frame)))
        ad = o.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                if fc.data_path == "visible_shadow":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def apply(sc, spec, size, first_cut=None, cam_width_cm=None):
    X, W, H = size
    centre = Vector((0.0, 0.0, H / 2))
    for name in TEMPLATE_LIGHTS:
        o = bpy.data.objects.get(name)
        if o:
            o.hide_render = True
    style = spec.get("style", "key_fill")
    if style == "key_fill":
        _world(sc, spec.get("world", 0.08))
        # one strong, small key light from the upper left: crisp shape and a hard contact shadow
        _light(sc, "TestKey", "AREA", (-0.35, -0.3, 0.45), centre, spec.get("key", 14.0), size=spec.get("key_size", 0.04))
        # a soft fill from the right at about 20% of the key
        _light(sc, "TestFill", "AREA", (0.45, -0.35, 0.2), centre, spec.get("key", 14.0) * spec.get("fill", 0.2), size=1.0)
        return
    # the surgery-lamp spot: straight down (or tilted from the upper left), cool white
    tilt = math.radians(spec.get("tilt_deg", 0.0))
    h = spec.get("height", 0.55)
    ground = Vector((0.0, 0.0, 0.0))
    d = Vector((-math.sin(tilt) * 0.7071, -math.sin(tilt) * 0.7071, math.cos(tilt)))   # from upper left
    loc = ground + d * h
    if spec.get("pool_screen") and cam_width_cm:
        # v2c (26 Nov 2026): the pool's radius as a share of the frame-0 camera width, so it looks
        # the same size on screen for every object (matched to the approved 012 watermelon)
        pool_r = spec["pool_screen"] * cam_width_cm / 100
    else:
        pool_r = spec.get("pool", 1.5) * max(X, W) / 2            # the pool's radius on the board
    half = math.atan(pool_r / h)
    _light(sc, "Spot", "SPOT", tuple(loc), (0.0, 0.0, 0.0), spec.get("energy", 60.0),
           spot_size=2 * half / (1 - 0.5 * spec.get("blend", 0.3)), spot_blend=spec.get("blend", 0.3),
           color=_kelvin(spec.get("kelvin", 6000)), shadow_soft_size=spec.get("shadow_r", 0.004))
    if spec.get("rim", 0.0) > 0:
        _light(sc, "TestRim", "AREA", (0.05, 0.4, 0.22), centre, spec.get("energy", 60.0) * spec["rim"] * 0.15,
               size=0.3, color=_kelvin(spec.get("kelvin", 6000)))
    w = _world(sc, spec.get("world", 0.01))
    _darken(("Board",), spec.get("darken", 0.45))
    _darken(("Backdrop",), spec.get("darken_backdrop", spec.get("darken", 0.45)))   # the wall: just off black
    if "exposure" in spec:                 # standard spot (26 Nov 2026): +0.3 EV so the pool keeps detail
        sc.view_settings.exposure = spec["exposure"]
    if spec.get("knife_dim"):              # the blade is never brighter than the fruit
        _dim_knife(spec["knife_dim"])
    if spec.get("no_knife_shadow_before_first_cut", True) and first_cut:
        knife_shadow_after(first_cut - 1)
    if spec.get("haze", 0.0) > 0 and w and w.use_nodes:
        nt = w.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Density"].default_value = spec["haze"]
        vol.inputs["Anisotropy"].default_value = 0.3
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
        try:
            sc.eevee.volumetric_end = 1.5
            sc.eevee.volumetric_tile_size = "4"
        except Exception:
            pass
