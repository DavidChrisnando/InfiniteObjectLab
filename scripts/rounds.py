"""
Makes the six-round video (10, 25, 50, 100, 250, 1,000 cuts) (see rounds_plan.py and DECISIONS.md, 21 Nov 2026).

How to run (Claude normally does this):
    /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend \
        --python scripts/rounds.py -- recipes/queue/test_0003_rounds.json --rounds 1,2

Options after the recipe path:
    --rounds 1,2       which rounds to build and render (rounds 1 to 3 use real cut pieces)
    --heaps 4,5,6      also render a still of each listed round's final heap (powder.py)
    --preview          half size, 8 samples
    --samples N        override the render quality
    --frames A-B       only render these frames of the selected rounds (1 = first frame)
    --stills F,F,...   render only these frames as PNG stills (no video)
    --out DIR          output folder (default output/previews/<recipe name>)
    --no-render        build, plan and check only
    --keep-frames      keep the PNG frames after the MP4 is made

How a round is drawn:
  * One mesh holds every cube of the round, cut in advance from the bar with flat
    planes (bisect + filled cap faces, like slicer.py). Before a plane is cut, the
    cubes on both sides sit exactly together and their surface shading is continuous
    (custom normals taken from the bar's exact shape), so the bar looks whole.
  * Cut lines are drawn by the soap's surface material: a thin groove appears on
    each plane the moment the knife cuts it (values set per frame from the plan).
  * Cut order: vertical lengthwise cuts (lines on the top), horizontal cuts, then
    cross cuts from the right end leftward.
  * Rows fall as they are freed: the moment a cross cut frees a row of cubes, the
    knife tips it over to the right and it tumbles onto the pile, so the heap grows
    behind the knife. The last cut frees the last two rows; both fall onto the pile.
    No push or explosion: just gravity. Blender's rigid-body physics runs ONCE before
    rendering; the result is stored (output/cache) and replayed, so every render of
    the same recipe is identical and re-renders skip the simulation.
"""

import bpy
import bmesh
import sys
import os
import json
import math
import time
import shutil
import argparse
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import objects      # noqa: E402
import materials    # noqa: E402
import rounds_plan  # noqa: E402
import finish       # noqa: E402
import powder_round  # noqa: E402

PROJECT = os.path.dirname(HERE)
T0 = time.perf_counter()
FPS = 30

# knife orientations (the knife's own blade runs along its Y, edge at its z = 0)
Q_CROSS = Quaternion()                                            # blade along Y: cuts x = const
Q_VERT = Quaternion((0, 0, 1), math.radians(-90))                 # blade along X: cuts y = const
# Horizontal cuts: the blade lies flat, parallel to the board, along the bar's length, and
# slides in sideways from behind the bar, edge first, until the edge just comes out of the
# front face. Its tip and heel stick out of the bar's two ends, so the camera sees the
# blade's length going through the soap, and it never covers the front of the bar.
# (Second version, after the round 6 test clip: from the right end, handle away, the
# blade was seen end-on and looked like an upright blade standing beside the bar.)
Q_HORIZ = Quaternion((1, 0, 0), math.radians(-90)) @ Q_VERT       # blade flat along X, edge facing -Y: cuts z = const
KNIFE_X_ALONG = -0.017   # knife centre when the blade runs along X: keeps the curved tip off the bar
# The finale's scrape (22 Nov 2026): the blade lies on its side, edge on the board, body
# leaning back over the cleared board, and pushes the ridge into the cone. It lies as flat as
# the handle allows (the handle is thicker than the blade): set by scrape_tilt() from the mesh.
SCRAPE = {"tilt_deg": 60.0, "lift": 0.0}
# The knife's pose at the start of each round (23 Nov 2026, sphere family): instead of waiting
# upright right above the object (on a close camera it read as a flat black bar across the
# top of frame 0), it hovers a little higher with its blade tipped back, so its silver face
# catches the top light, then eases into position for the first cut. Recipe:
# camera "knife_start": {"tilt_deg": -40, "yaw_deg": 15, "lift_cm": 2}. Off when not set.
KNIFE_START = {}
V5_KNIFE_Z1 = 0.8        # v5: the blade's edge on frame 1, as a share of the object's height
LOOP_KNIFE = {}          # v5: the frame the knife starts dropping back in, at the loop's end
V5_SPOT = {"on": False}
# v5 from #039 (1 Dec 2026, chat Claude's notes: never more than about 6 s where the object looks
# the same; the 50 and 10K rounds held about 14 s with only the knife and counter moving). Recipe
# "score_open": {"color": [r, g, b], "width_x": 2.2}: each cut line opens to about 2.2 times its
# width and shows the inside colour instead of a dark groove, and the 10K scored band takes the
# inside colour too, so every cut visibly changes the object. Off unless the recipe asks for it.
SCORE_OPEN = {"on": False, "color": None, "width_x": 2.2, "band_cover": 0.8}
# 3 Dec 2026 (the Dubai bar went solid pistachio from the 250 round): "band_cover" sets how strongly
# the 10K scored band shows the inside colour (default 0.8); lower keeps the outside colour showing
FLAT_MARKS = {"on": False}  # v5: marks of the flat cuts on a round skin (recipe "flat_cut_marks")  # v5 with the standard spotlight: the powder rounds keep the spot only


def scrape_tilt(knife):
    """The flattest tilt (degrees from upright, at most 78) at which the handle stays at least
    0.8 mm above the board while the blade rests on it. Tilted, the blade rests on its bevel
    face, not the very edge, so the knife is lifted by "lift" until its lowest point just
    touches the board. Returns (degrees, lift)."""
    B = np.array([v.co[:] for v in knife.data.vertices])
    Hd = np.array([(ch.matrix_local @ Vector(v.co))[:] for ch in knife.children if ch.type == "MESH"
                   for v in ch.data.vertices])
    rot_z = lambda P, t: P[:, 0] * math.sin(t) + P[:, 2] * math.cos(t)   # rotated -t about the blade's length
    for deg in range(78, 20, -1):
        t = math.radians(deg)
        lift = max(0.0, -rot_z(B, t).min())
        if len(Hd) == 0 or rot_z(Hd, t).min() + lift >= 0.0008:
            return float(deg), lift
    return 20.0, max(0.0, -rot_z(B, math.radians(20)).min())


def q_scrape():
    return Quaternion((0, 1, 0), -math.radians(SCRAPE["tilt_deg"]))


# ---------------------------------------------------------------- pieces
def _cut(bm, co, no, keep_positive):
    """Cuts the mesh with a plane, keeps one side, fills the opening with a flat inside face."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co,
                           plane_no=no, clear_inner=keep_positive, clear_outer=not keep_positive)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
            f.material_index = 1
            f.smooth = False


def _islands(bm):
    """The separate solid bits of a cut cell, as bmeshes (the cell itself if it is one bit)."""
    bm.faces.ensure_lookup_table()
    seen, groups = set(), []
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        stack, group = [f0], []
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            group.append(f.index)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        groups.append(set(group))
    if len(groups) == 1:
        return [bm]
    parts = []
    for g in groups:
        part = bm.copy()
        part.faces.ensure_lookup_table()
        bmesh.ops.delete(part, geom=[f for f in part.faces if f.index not in g], context="FACES")
        parts.append(part)
    return parts


def _flecks_setup(rounds, size, roundness, coll, recipe):
    """Review 3 (28 Nov 2026): with every knife stroke, tiny red flecks of flesh and a few juice
    droplets fly off the blade where it meets the strawberry, arc out and fall (about half a second).
    Per stroke: where the blade enters the skin, and a fixed random spray (same on every render)."""
    import powder_round
    import powder
    X, W, H = size
    rng = np.random.default_rng(23)
    crng = np.random.default_rng(29)                  # fleck colours: own stream, positions unchanged
    # 28 Nov 2026 (v5 template): the fleck and juice colours come from the recipe's "flecks"
    # {"colors": [[r,g,b], ...], "juice": [r,g,b] or null}; without it, the flecks take the powder
    # colours and there is no juice (it was hard-wired to strawberry red before)
    fs = recipe.get("flecks") or {}
    f_cols = [tuple(c) for c in (fs.get("colors") or powder._layer_colors(recipe))]
    juice = fs.get("juice") if "flecks" in recipe else None
    # 29 Nov 2026 (David): the spray was too much. "particles" matches it to the object:
    #   "juice":  juicy objects, a light spray, about half the strawberry amount, in flecks.juice
    #   "crumbs": soft or crumbly food, a few small crumbs on some strokes only, no juice
    #   "none":   hard or solid objects, nothing flies off
    # Without the field (videos made before 29 Nov) it is the old full spray.
    mode = recipe.get("particles")
    if mode not in (None, "juice", "crumbs", "none"):
        raise ValueError(f'"particles" is {mode!r}: use "juice", "crumbs" or "none"')
    if mode == "none":
        return None
    if mode == "juice" and not juice:
        raise ValueError('"particles": "juice" needs a juice colour in the recipe: "flecks": {"juice": [r, g, b]}')
    if mode == "crumbs":
        juice = None
    ev = []
    for rd in rounds:
        if rd.get("cut_in_frame0") and rd["cuts"] == 1:
            pass
        seen = set()
        for c in rd["cut_list"]:
            if c["frame"] in seen or ("burst" in rd and c["frame"] >= rd["burst"]):
                continue
            seen.add(c["frame"])
            fast = rd["mean_interval"] < 2
            n_f, n_d = (5, 2) if fast else (14, 5)
            if mode == "juice":
                n_f, n_d = (2, 2) if fast else (5, 4)        # about half the strawberry's 7 / 19
            elif mode == "crumbs":
                if rng.random() > 0.35:                       # crumbs on about a third of the strokes
                    continue
                n_f, n_d = (2, 0) if fast else (3, 0)
            if not juice:
                n_f, n_d = n_f + n_d, 0
            pts = []
            for _ in range(n_f + n_d):
                if c["kind"] == "X":
                    y = rng.uniform(-W * 0.3, W * 0.3)
                    p = (c["pos"], y, (soap_top(c["pos"], y, size, roundness) or H * 0.9))
                elif c["kind"] == "V":
                    x = rng.uniform(-X * 0.3, X * 0.3)
                    p = (x, c["pos"], (soap_top(x, c["pos"], size, roundness) or H * 0.9))
                else:
                    x = rng.uniform(-X * 0.3, X * 0.3)
                    p = (x, -bar_half_width(c["pos"], size, roundness), c["pos"])
                pts.append(p)
            P = np.array(pts, dtype=float)
            out = P - np.array([0, 0, H * 0.4])
            out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
            V = out * rng.uniform(0.12, 0.4, (len(P), 1)) + np.array([0, 0, 1]) * rng.uniform(0.15, 0.45, (len(P), 1))
            ev.append({"f": c["frame"], "p": P, "v": V, "drop": np.arange(len(P)) >= n_f,
                       "rot": rng.uniform(0, 6.28, (len(P), 3)), "spin": rng.normal(0, 20, (len(P), 3)),
                       "sc": rng.uniform(0.6, 1.3, len(P)) * (0.7 if mode == "crumbs" else 1.0),
                       "gc": (crng.integers(0, len(f_cols), len(P)) + 0.5) / len(f_cols)})
    fm = materials.simple("FleckFlesh", f_cols[0], 0.5)
    if len(f_cols) > 1:                               # one colour per fleck, from the gcol attribute
        nt = fm.node_tree
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_type = "INSTANCER"
        at.attribute_name = "gcol"
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        els = ramp.color_ramp.elements
        els[0].position, els[0].color = 0.0, (*f_cols[0], 1)
        els[1].position, els[1].color = 1 / len(f_cols), (*f_cols[1], 1)
        for i, c in enumerate(f_cols[2:], start=2):
            els.new(i / len(f_cols)).color = (*c, 1)
        nt.links.new(at.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], materials._bsdf(fm).inputs["Base Color"])
    dm = materials.simple("JuiceDrop", tuple(juice or (0.35, 0.005, 0.012)), 0.08)
    try:
        bd = materials._bsdf(dm)
        bd.inputs["Coat Weight"].default_value = 0.6
    except Exception:
        pass
    fo = powder_round._points_object("Flecks", 0.0012, fm, coll, shape="grain")
    do = powder_round._points_object("JuiceDrops", 0.0009, dm, coll, shape="grain")
    return {"ev": ev, "fo": fo, "do": do}


FLECK_LIFE = 16


def _flecks_set(fl, f):
    import powder_round
    out = {True: [], False: []}
    for e in fl["ev"]:
        a = f - e["f"]
        if a < 0 or a > FLECK_LIFE:
            continue
        t = a / 30.0
        P = e["p"] + e["v"] * t + np.array([0, 0, -4.9]) * t * t
        P[:, 2] = np.maximum(P[:, 2], 0.00035)
        sc = e["sc"] * (1.0 if a < FLECK_LIFE - 4 else (FLECK_LIFE - a) / 4.0)
        rot = e["rot"] + e["spin"] * t
        for drop in (True, False):
            m = e["drop"] == drop
            out[drop].append((P[m], rot[m], sc[m], e["gc"][m]))
    for drop, obj in ((False, fl["fo"]), (True, fl["do"])):
        parts = out[drop]
        if parts:
            P = np.concatenate([p for p, _, _, _ in parts])
            R = np.concatenate([r for _, r, _, _ in parts])
            S = np.concatenate([s for _, _, s, _ in parts])
            G = np.concatenate([g for _, _, _, g in parts])
            powder_round._set_points(obj, P, R, S, G)
        else:
            powder_round._set_points(obj, [], [], [], [])


def _v5_camera_breathing(scene, cam, aim, rounds, k=0.92):
    """Review 3: a slow push-in through every round's cutting (the camera moves 8% closer along the
    same line of sight), easing back out as the round collapses, so a hold is never a still picture."""
    import animate
    for rd in rounds:
        if rd.get("cut_in_frame0") or rd.get("order") == "cross_led":
            continue                # (v6.2 10K round: the finale camera's pull back moves it instead)
        # in until 60% of the cutting, back out by the last cuts (at the far end of the object the
        # closer framing lost the blade: first review-3 test)
        last = rd["cut_list"][-1]["frame"]
        a = rd["start"] + 6
        b = a + int(0.6 * (last - a))
        out_f = max(b + 20, last - 25)
        scene.frame_set(a)
        c0, a0 = cam.location.copy(), aim.location.copy()
        for ob in (cam, aim):
            ob.keyframe_insert("location", frame=a)
        cam.location = a0 + (c0 - a0) * k
        cam.keyframe_insert("location", frame=b)
        aim.location = a0
        aim.keyframe_insert("location", frame=b)
        cam.location, aim.location = c0, a0
        cam.keyframe_insert("location", frame=out_f)
        aim.keyframe_insert("location", frame=out_f)
    for ob in (cam, aim):
        for fcv in animate._fcurves(ob.animation_data.action):
            for kp in fcv.keyframe_points:
                kp.interpolation = "SINE"
                kp.easing = "EASE_IN_OUT"
    scene.frame_set(1)


def _board_look(g):
    """v5 review (28 Nov 2026): a crisper board. The template's wood stretches its grain 30x along
    the board, which read as motion blur in still frames; "grain_stretch" sets that, "fibre_mix"
    how much the fine fibres show, "bump" their relief."""
    o = bpy.data.objects.get("Board")
    if not o:
        return
    for slot in o.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "MAPPING" and abs(n.inputs["Scale"].default_value[1] - 30.0) < 1e-3:
                n.inputs["Scale"].default_value[1] = g.get("grain_stretch", 30.0)
            if n.type == "MIX" and n.blend_type == "MULTIPLY" and abs(n.inputs["Factor"].default_value - 0.25) < 1e-3 \
                    and n.data_type == "RGBA" and n.inputs[7].is_linked:
                n.inputs["Factor"].default_value = g.get("fibre_mix", 0.25)
            if n.type == "BUMP" and abs(n.inputs["Strength"].default_value - 0.08) < 1e-3:
                n.inputs["Strength"].default_value = g.get("bump", 0.08)
            if n.type == "MAPPING" and abs(n.inputs["Scale"].default_value[0] - 0.05) < 1e-4:
                # the fibres: 5 cm long streaks read as a smear; short ones read as wood
                n.inputs["Scale"].default_value[0] = g.get("fibre_stretch", 0.05)
        nt = m.node_tree
        if g.get("crisp", True):
            _crisp_wood(nt, g)
        if g.get("tone"):
            # 3 Dec 2026 (bright pizza: beige on beige): "tone": [r, g, b] multiplies the wood's colour,
            # so a pale object stands out on a darker board
            b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
            mul.inputs["Factor"].default_value = 1.0
            mul.inputs[7].default_value = (*g["tone"], 1)
            if b.inputs["Base Color"].is_linked:
                nt.links.new(b.inputs["Base Color"].links[0].from_socket, mul.inputs[6])
            else:
                mul.inputs[6].default_value = b.inputs["Base Color"].default_value
            nt.links.new(mul.outputs[2], b.inputs["Base Color"])
        for n in nt.nodes:
            # the fibres were coloured noise (pink/green tints in the wood): grey from now on
            if n.type == "MIX" and n.data_type == "RGBA" and n.inputs[7].is_linked:
                src = n.inputs[7].links[0].from_node
                if src.type == "TEX_NOISE" and g.get("grey_fibres", True):
                    nt.links.new(src.outputs["Fac"], n.inputs[7])


def _crisp_wood(nt, g):
    """Review 2 (28 Nov 2026): the template's wood is only soft, broad noise, so the board read as
    blurred in still frames. This adds what a real board has at close range: thin, sharp, slightly
    wavy grain lines (about 1.5 mm apart) and a fine pore speckle, on the colour and the bump."""
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    warp = nt.nodes.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value = 18.0
    warp.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], warp.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"                       # lines run along the board's length (X)
    wave.wave_profile = "SAW"
    wave.inputs["Scale"].default_value = g.get("line_scale", 180.0)
    wave.inputs["Distortion"].default_value = 1.5
    wave.inputs["Detail"].default_value = 2.0
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    nt.links.new(mp.outputs["Vector"], add.inputs[0])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 0.0015
    nt.links.new(warp.outputs["Color"], sc.inputs[0])
    nt.links.new(sc.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], wave.inputs["Vector"])
    line = nt.nodes.new("ShaderNodeMapRange")            # a thin dark line at the end of each band
    line.inputs["From Min"].default_value, line.inputs["From Max"].default_value = 0.82, 1.0
    line.inputs["To Min"].default_value, line.inputs["To Max"].default_value = 0.0, 1.0
    nt.links.new(wave.outputs["Fac"], line.inputs["Value"])
    pore = nt.nodes.new("ShaderNodeTexNoise")
    pore.inputs["Scale"].default_value = 2600.0
    pore.inputs["Detail"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], pore.inputs["Vector"])
    shade = nt.nodes.new("ShaderNodeMath")
    shade.operation = "MULTIPLY_ADD"                     # 1 - 0.35 x line
    shade.inputs[1].default_value = -g.get("line_dark", 0.35)
    shade.inputs[2].default_value = 1.0
    nt.links.new(line.outputs[0], shade.inputs[0])
    pz = nt.nodes.new("ShaderNodeMapRange")
    pz.inputs["To Min"].default_value, pz.inputs["To Max"].default_value = 0.94, 1.04
    nt.links.new(pore.outputs["Fac"], pz.inputs["Value"])
    tot = nt.nodes.new("ShaderNodeMath")
    tot.operation = "MULTIPLY"
    nt.links.new(shade.outputs[0], tot.inputs[0])
    nt.links.new(pz.outputs[0], tot.inputs[1])
    bc = b.inputs["Base Color"]
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    if bc.is_linked:
        nt.links.new(bc.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = bc.default_value[:]
    nt.links.new(tot.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], bc)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = g.get("line_bump", 0.12)
    bump.inputs["Distance"].default_value = 0.0003
    hsum = nt.nodes.new("ShaderNodeMath")
    hsum.operation = "ADD"
    nt.links.new(line.outputs[0], hsum.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "MULTIPLY"
    pw.inputs[1].default_value = 0.12                    # the pores: barely any relief
    nt.links.new(pore.outputs["Fac"], pw.inputs[0])
    nt.links.new(pw.outputs[0], hsum.inputs[1])
    nt.links.new(hsum.outputs[0], bump.inputs["Height"])
    bump.invert = True
    nrm = b.inputs["Normal"]
    if nrm.is_linked:
        nt.links.new(nrm.links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], nrm)


def build_pieces(bar_mesh, rd, size):
    """Every cube of the round as arrays. Returns a list of dicts: verts (n,3), faces, mats, slab, iy, iz."""
    X, W, H = size
    h, v, c = rd["h"], rd["v"], rd["cross"]
    # Planes are nudged 2 micrometres off their exact place: a plane that runs exactly
    # through a row of the bar mesh's own vertices makes broken caps that show as a
    # zigzag seam on the skin (seen in test #0003, round 2, half-way up the front).
    EPS = 2e-6
    ys = [-W / 2 + W * i / (v + 1) + EPS for i in range(v + 2)]
    zs = [H * j / (h + 1) + EPS for j in range(h + 2)]
    xs = [X / 2 - X * k / (c + 1) + EPS for k in range(c + 2)]       # right to left
    base = bmesh.new()
    base.from_mesh(bar_mesh)
    pieces = []
    for iy in range(v + 1):
        for iz in range(h + 1):
            st = base.copy()
            if iy > 0:
                _cut(st, (0, ys[iy], 0), (0, 1, 0), True)
            if iy < v and st.faces:
                _cut(st, (0, ys[iy + 1], 0), (0, 1, 0), False)
            if iz > 0 and st.faces:
                _cut(st, (0, 0, zs[iz]), (0, 0, 1), True)
            if iz < h and st.faces:
                _cut(st, (0, 0, zs[iz + 1]), (0, 0, 1), False)
            if not st.faces:
                st.free()
                continue
            for k in range(c + 1):
                cb = st.copy()
                if k > 0:
                    _cut(cb, (xs[k], 0, 0), (1, 0, 0), False)
                if k < c and cb.faces:
                    _cut(cb, (xs[k + 1], 0, 0), (1, 0, 0), True)
                if cb.faces and cb.calc_volume() > 1e-12:
                    # a cell can hold separate bits (e.g. two chocolate squares' tops with a
                    # groove of air between them): each becomes its own piece, or the bits
                    # would fall as one lump joined by an invisible bridge (22 Nov 2026)
                    cell = []
                    for part in _islands(cb):
                        part.verts.index_update()
                        vol = part.calc_volume()
                        if vol > 1e-12:
                            cell.append({
                                "verts": np.array([vv.co[:] for vv in part.verts]),
                                "faces": [[vv.index for vv in f.verts] for f in part.faces],
                                "mats": [f.material_index for f in part.faces],
                                "slab": k, "iy": iy, "iz": iz, "vol": vol})
                        if part is not cb:
                            part.free()
                    if "burst" in rd and len(cell) > 1:
                        # v5: small bits in the same cell as a big piece (the strawberry's calyx leaves
                        # on its half) stay on that piece: one half, not a half plus loose leaves
                        cell.sort(key=lambda q: -q["vol"])
                        big = [q for q in cell if q["vol"] >= 0.2 * cell[0]["vol"]]
                        for q in cell[len(big):]:
                            tgt = min(big, key=lambda b: np.linalg.norm(b["verts"].mean(0) - q["verts"].mean(0)))
                            off = len(tgt["verts"])
                            tgt["verts"] = np.vstack([tgt["verts"], q["verts"]])
                            tgt["faces"] = tgt["faces"] + [[i + off for i in f] for f in q["faces"]]
                            tgt["mats"] = tgt["mats"] + q["mats"]
                        cell = big
                    pieces += cell
                cb.free()
            st.free()
    base.free()
    return pieces


def join_pieces(name, pieces, size, roundness, outer_mat, inside_mat, collection):
    """One mesh object with all pieces; custom normals from the bar's exact shape on the skin."""
    verts, faces, mats, pid = [], [], [], []
    off = 0
    for i, p in enumerate(pieces):
        verts.append(p["verts"])
        faces += [[off + j for j in f] for f in p["faces"]]
        mats += p["mats"]
        pid.append(np.full(len(p["verts"]), i))
        off += len(p["verts"])
    V = np.concatenate(verts)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(V.tolist(), [], faces)
    mesh.materials.append(outer_mat)
    mesh.materials.append(inside_mat)
    mesh.polygons.foreach_set("material_index", mats)
    mesh.polygons.foreach_set("use_smooth", [m == 0 for m in mats])
    rest = mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    rest.data.foreach_set("vector", V.ravel())
    skin_normals(mesh, V, mats, size, roundness)
    # rest normal (14 Dec 2026, scans.py): real image textures project from three sides by the normal at rest,
    # so they stay pinned to each piece as it tumbles (the shading normal turns with the piece)
    rn = np.zeros(len(V) * 3, dtype=np.float32)
    mesh.vertex_normals.foreach_get("vector", rn)
    mesh.attributes.new("rest_n", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rn)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj, V, np.concatenate(pid)


FLAT_SKIN = {"on": False}      # set from the recipe in main(): True for objects.MESH_SHAPES


def skin_normals(mesh, V, mats, size, roundness):
    """Custom normals: the skin (material 0) uses the true shape's normal, so seams between
    uncut pieces vanish and the rounded bar shades perfectly smoothly. Cut faces stay flat."""
    if FLAT_SKIN.get("fn") is not None:
        # cookie-cutter shapes: the exact normal of the round rim / flat caps at every skin point
        nl = len(mesh.loops)
        lv = np.zeros(nl, dtype=np.int64)
        mesh.loops.foreach_get("vertex_index", lv)
        ls = np.zeros(len(mesh.polygons), dtype=np.int64)
        lt = np.zeros(len(mesh.polygons), dtype=np.int64)
        mesh.polygons.foreach_get("loop_start", ls)
        mesh.polygons.foreach_get("loop_total", lt)
        pn = np.zeros(len(mesh.polygons) * 3)
        mesh.polygons.foreach_get("normal", pn)
        pn = pn.reshape(-1, 3)
        order = np.argsort(ls)
        lmat = np.repeat(np.array(mats)[order], lt[order])
        lpn = np.repeat(pn[order], lt[order], axis=0)
        vn = FLAT_SKIN["fn"](V)
        normals = np.where((lmat == 0)[:, None], vn[lv], lpn)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.normals_split_custom_set(normals.tolist())
        return
    if FLAT_SKIN["on"] and FLAT_SKIN.get("kd") is None:
        # modelled shapes (chocolate slab...): their own faces carry the detail, so the
        # skin keeps the mesh's flat face normals (no formula smoothing over the bevels)
        mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
        return
    if FLAT_SKIN["on"]:
        # organic modelled shapes (lime, onion): every skin point takes the smooth normal of
        # the nearest point on the uncut object, so pieces shade exactly like the whole fruit;
        # cut faces stay flat
        nl = len(mesh.loops)
        lv = np.zeros(nl, dtype=np.int64)
        mesh.loops.foreach_get("vertex_index", lv)
        ls = np.zeros(len(mesh.polygons), dtype=np.int64)
        lt = np.zeros(len(mesh.polygons), dtype=np.int64)
        mesh.polygons.foreach_get("loop_start", ls)
        mesh.polygons.foreach_get("loop_total", lt)
        pn = np.zeros(len(mesh.polygons) * 3)
        mesh.polygons.foreach_get("normal", pn)
        pn = pn.reshape(-1, 3)
        order = np.argsort(ls)
        lmat = np.repeat(np.array(mats)[order], lt[order])
        lpn = np.repeat(pn[order], lt[order], axis=0)
        kd, N = FLAT_SKIN["kd"], FLAT_SKIN["normals"]
        vn = np.array([N[kd.find(V[i])[1]] for i in range(len(V))])
        normals = np.where((lmat == 0)[:, None], vn[lv], lpn)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.normals_split_custom_set(normals.tolist())
        return
    X, W, H = size
    half = np.array([X / 2, W / 2, H / 2])
    n = 2.0 / roundness
    nl = len(mesh.loops)
    lv = np.zeros(nl, dtype=np.int64)
    mesh.loops.foreach_get("vertex_index", lv)
    ls = np.zeros(len(mesh.polygons), dtype=np.int64)
    lt = np.zeros(len(mesh.polygons), dtype=np.int64)
    mesh.polygons.foreach_get("loop_start", ls)
    mesh.polygons.foreach_get("loop_total", lt)
    pn = np.zeros(len(mesh.polygons) * 3)
    mesh.polygons.foreach_get("normal", pn)
    pn = pn.reshape(-1, 3)
    order = np.argsort(ls)
    lmat = np.repeat(np.array(mats)[order], lt[order])
    lpn = np.repeat(pn[order], lt[order], axis=0)
    q = (V[lv] - np.array([0, 0, H / 2])) / half
    g = np.sign(q) * np.abs(q) ** (n - 1) / half
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-12
    normals = np.where((lmat == 0)[:, None], g, lpn)
    mesh.normals_split_custom_set(normals.tolist())


# ---------------------------------------------------------------- surface cut lines
# Round objects (lime, onion, orange): horizontal cut planes draw nothing on the outer skin.
# On a curved skin they showed as contour rings like wood grain (23 Nov 2026, your call); they
# only belong on a box's flat side faces. Set in main from the object's shape.
ROUND_SKIN = {"on": False}


def lines_material(name, outer_spec, rd, size):
    """Soap skin with thin grooves on every plane cut so far (Kh, Kv, Kc set per frame)."""
    X, W, H = size
    mat = materials.outer_from_recipe(name, outer_spec)
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    # a grainy material (kinetic sand) already drives colour, bumps and sparkle: keep them
    def _src(sock):
        return sock.links[0].from_socket if sock.is_linked else None
    base_src, normal_src, glow_src = _src(b.inputs["Base Color"]), _src(b.inputs["Normal"]), \
        _src(b.inputs["Emission Strength"])
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    cell = min(rd["cell_mm"]) / 1000
    # half-width of a cut line: at least about half a pixel (0.09 mm at our framing), so
    # the 250-cut round's lines still show
    w = max(0.00009, min(0.00016, 0.08 * cell))
    w_line = w * (SCORE_OPEN["width_x"] if SCORE_OPEN["on"] and "burst" in rd else 1.0)
    strength = min(1.0, max(0.85, (cell / 0.0012) ** 0.5))
    # When planes are closer than about 3 pixels (the 1,000-cut round), single lines would
    # shimmer, so the area the knife has already scored is drawn as one even, darker,
    # matte band instead. It grows across the top and up the sides with every cut, so the
    # bar never looks untouched (feedback on test #0003).
    fine = cell < 0.0005
    COVER = 0.45                                     # how strongly the scored band shows (seams and groove: full)
    if SCORE_OPEN["on"] and "burst" in rd:
        COVER = SCORE_OPEN["band_cover"]             # score_open: the band shows the inside colour clearly

    def M(op, a, bval=None):
        node = nt.nodes.new("ShaderNodeMath")
        node.operation = op
        for idx, val in enumerate((a, bval)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                node.inputs[idx].default_value = val
            else:
                nt.links.new(val, node.inputs[idx])
        return node.outputs[0]

    def lineshape(d, width):
        """1 on a line (d = distance from it), fading to 0 at the given half-width."""
        node = nt.nodes.new("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        node.inputs["From Min"].default_value = width * 0.35
        node.inputs["From Max"].default_value = width
        node.inputs["To Min"].default_value = 1.0
        node.inputs["To Max"].default_value = 0.0
        nt.links.new(d, node.inputs["Value"])
        return node.outputs[0]

    flashes = []
    lights = []                                      # horizontal cuts: subtle lighter-pink lines (round 6 clip v3)
    wf = max(w, 0.00012)                             # the bright flash line: at least about 1 pixel wide
    drawn = rd.get("look") in ("grains", "fine", "powder")     # the bar never tumbles: normals can be trusted
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nsep.inputs[0])
    # side faces only (not the top, not its rounded edge): where horizontal planes may show.
    # On the rounded top edge they drew concentric rings (round 6 clip v2).
    side_mr = nt.nodes.new("ShaderNodeMapRange")
    side_mr.inputs["From Min"].default_value = 0.25
    side_mr.inputs["From Max"].default_value = 0.45
    side_mr.inputs["To Min"].default_value = 1.0
    side_mr.inputs["To Max"].default_value = 0.0
    nt.links.new(M("ABSOLUTE", nsep.outputs["Z"]), side_mr.inputs["Value"])
    side = side_mr.outputs[0]
    # round objects: lengthwise cut lines only on the top of the skin, where the blade goes in
    # (on the front-facing skin of a lime they drew concentric rings; 23 Nov 2026)
    top_mr = nt.nodes.new("ShaderNodeMapRange")
    top_mr.inputs["From Min"].default_value = 0.45
    top_mr.inputs["From Max"].default_value = 0.7
    top_mr.inputs["To Min"].default_value = 0.0
    top_mr.inputs["To Max"].default_value = 1.0
    nt.links.new(nsep.outputs["Z"], top_mr.inputs["Value"])
    top = top_mr.outputs[0]
    if fine:
        # fine scoring texture (grooves too small to see one by one)
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 2500.0
        tex.inputs["Detail"].default_value = 2.0
        nt.links.new(attr.outputs["Vector"], tex.inputs["Vector"])
        grain = M("ADD", M("MULTIPLY", tex.outputs["Fac"], 0.8), 0.6)   # about 0.6 to 1.4
    masks = []
    # horizontal planes are counted from the top down: the knife cuts the top layer first
    for axis, origin, sign, step, key in (("Z", H, -1, H / (rd["h"] + 1), "Kh"),
                                          ("Y", -W / 2, 1, W / (rd["v"] + 1), "Kv"),
                                          ("X", X / 2, -1, X / (rd["cross"] + 1), "Kc")):
        k = nt.nodes.new("ShaderNodeValue")
        k.name = key
        k.outputs[0].default_value = 0
        coord = sep.outputs[axis]
        rel = M("MULTIPLY", M("SUBTRACT", coord, origin), sign)       # distance from the first edge
        t = M("DIVIDE", rel, step)
        idx = M("ROUND", t)
        dist = M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t, idx), step))
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = w_line * 0.35
        mr.inputs["From Max"].default_value = w_line
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        nt.links.new(dist, mr.inputs["Value"])
        cut_yet = M("LESS_THAN", idx, M("ADD", k.outputs[0], 0.5))
        inside = M("GREATER_THAN", idx, 0.5)
        light_axis = None
        if axis == "Z" and ROUND_SKIN["on"] and FLAT_MARKS["on"] and "burst" in rd:
            # v5 review 3 (28 Nov 2026): the flat cuts leave marks too, on the sides only (where the
            # camera sees them; on the top they drew rings), the same line as the vertical cuts
            if fine:
                t6 = M("DIVIDE", t, 6.0)
                line = lineshape(M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t6, M("ROUND", t6)), 6.0 * step)), 0.0001)
            else:
                line = mr.outputs[0]
            line = M("MULTIPLY", line, side)
            groove_m = None
        elif axis == "Z" and ROUND_SKIN["on"]:
            line = M("MULTIPLY", inside, 0.0)              # no horizontal seams on a round skin
            groove_m = None
        elif axis == "Z" and fine:
            # horizontal seams in the finest round: thin, slightly lighter pink lines on the
            # sides every 6 planes, no dark band (round 6 clip v3)
            t6 = M("DIVIDE", t, 6.0)
            seam = lineshape(M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t6, M("ROUND", t6)), 6.0 * step)), 0.00008)
            light_axis = M("MULTIPLY", M("MULTIPLY", M("MULTIPLY", seam, side), cut_yet), inside)
            line = M("MULTIPLY", inside, 0.0)
            groove_m = None
        elif fine:
            # only on faces the planes cross: a plane parallel to a face leaves no mark on it
            mr2 = nt.nodes.new("ShaderNodeMapRange")
            mr2.inputs["From Min"].default_value = 0.55
            mr2.inputs["From Max"].default_value = 0.85
            mr2.inputs["To Min"].default_value = 1.0
            mr2.inputs["To Max"].default_value = 0.0
            nt.links.new(M("ABSOLUTE", nsep.outputs[axis]), mr2.inputs["Value"])
            perp = mr2.outputs[0]
            band = M("MULTIPLY", M("MULTIPLY", perp, grain), COVER)
            # darker seams every 6 planes (about 1 mm apart, a few pixels): the band reads as
            # scored lines, not a stain (feedback on video #1)
            t6 = M("DIVIDE", t, 6.0)
            seam = lineshape(M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t6, M("ROUND", t6)), 6.0 * step)), 0.0001)
            # a dark groove on the newest plane, where the knife is going in
            groove = M("MULTIPLY", lineshape(M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t, k.outputs[0]), step)), 0.00011),
                       M("GREATER_THAN", k.outputs[0], 0.5))
            groove_m = M("MULTIPLY", M("MULTIPLY", groove, perp), inside)
            line = M("MAXIMUM", band, M("MULTIPLY", seam, perp))
        else:
            line = mr.outputs[0]
            if axis == "Z" and drawn:
                line = M("MULTIPLY", line, side)
            groove_m = None
        m_axis = M("MULTIPLY", M("MULTIPLY", line, cut_yet), inside)
        if groove_m is not None:
            m_axis = M("MAXIMUM", m_axis, groove_m)
        if axis == "Y" and ROUND_SKIN["on"]:
            m_axis = M("MULTIPLY", m_axis, top)
        masks.append(m_axis)
        # flash: a thin bright line on the plane(s) the knife has just cut, fading over
        # 3 frames (1, 0.55, 0.25). Set per frame: <key>_lo, <key>_hi (planes), <key>_flash.
        lo, hi, fs = (nt.nodes.new("ShaderNodeValue") for _ in range(3))
        lo.name, hi.name, fs.name = f"{key}_lo", f"{key}_hi", f"{key}_flash"
        for nd in (lo, hi, fs):
            nd.outputs[0].default_value = 0
        in_range = M("MULTIPLY", M("GREATER_THAN", idx, M("SUBTRACT", lo.outputs[0], 0.5)),
                     M("LESS_THAN", idx, M("ADD", hi.outputs[0], 0.5)))
        fl = M("MULTIPLY", M("MULTIPLY", lineshape(dist, wf), in_range), fs.outputs[0])
        if axis == "Z":
            # a horizontal stroke's hit is a soft lighter-pink line on the sides, not a white one
            # (none at all on a round skin)
            lights.append(M("MULTIPLY", fl, 0.0 if ROUND_SKIN["on"] else side))
            if light_axis is not None:
                lights.append(light_axis)
            flashes.append(M("MULTIPLY", fl, 0.0))
        else:
            flashes.append(fl)
    mask = M("MINIMUM", M("MULTIPLY", M("MAXIMUM", M("MAXIMUM", masks[0], masks[1]), masks[2]), strength), 1.0)
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[6].default_value = (*outer_spec["color"], 1)
    if base_src is not None:
        nt.links.new(base_src, col.inputs[6])
    col.inputs[7].default_value = (outer_spec["color"][0] * 0.35, outer_spec["color"][1] * 0.3,
                                   outer_spec["color"][2] * 0.32, 1)
    v5 = "burst" in rd
    if v5 and base_src is not None:
        # v5: the scored area darkens whatever colour is there (the strawberry's leaves stay green;
        # the fixed dark red of v4 turned them red-brown)
        dk = nt.nodes.new("ShaderNodeMix")
        dk.data_type = "RGBA"
        dk.blend_type = "MULTIPLY"
        dk.inputs["Factor"].default_value = 1.0
        nt.links.new(base_src, dk.inputs[6])
        dk.inputs[7].default_value = (0.4, 0.38, 0.38, 1)
        nt.links.new(dk.outputs[2], col.inputs[7])
    if v5 and SCORE_OPEN["on"] and SCORE_OPEN["color"] == "outer" and base_src is not None:
        # score_open "color": "outer" (2 Dec 2026, the striped gummy bear): the inside is the same
        # stripes as the skin, so the opened line keeps each stripe's own colour, a little shaded
        dk.inputs[7].default_value = (0.8, 0.8, 0.8, 1)
    elif v5 and SCORE_OPEN["on"]:
        # score_open: the opened line shows the inside, slightly shaded (it is a narrow gap)
        ic = SCORE_OPEN["color"]
        if col.inputs[7].is_linked:
            nt.links.remove(col.inputs[7].links[0])
        col.inputs[7].default_value = (ic[0] * 0.85, ic[1] * 0.85, ic[2] * 0.85, 1)
    nt.links.new(mask, col.inputs["Factor"])
    light = lights[0] if len(lights) == 1 else M("MAXIMUM", lights[0], lights[1])
    col2 = nt.nodes.new("ShaderNodeMix")
    col2.data_type = "RGBA"
    nt.links.new(col.outputs[2], col2.inputs[6])
    c0 = outer_spec["color"]
    col2.inputs[7].default_value = (c0[0] * 0.55 + 0.45, c0[1] * 0.55 + 0.45, c0[2] * 0.55 + 0.45, 1)
    nt.links.new(M("MULTIPLY", M("MINIMUM", light, 1.0), 0.6), col2.inputs["Factor"])
    final_col = col2.outputs[2]
    sand = None
    if v5 and rd.get("look") == "powder":
        # v5 finale (28 Nov 2026): "holds its shape like kinetic sand while it's sliced". As the
        # 10,000 cuts add up, the whole skin turns into packed sand of itself: matte, speckled with
        # lighter and darker grains at the real cell size, so the slump that follows reads as sand
        sk = nt.nodes.new("ShaderNodeValue")
        sk.name = "SandK"
        sk.outputs[0].default_value = 0.0
        stex = nt.nodes.new("ShaderNodeTexNoise")
        stex.inputs["Scale"].default_value = 1.0 / 0.00035
        stex.inputs["Detail"].default_value = 1.0
        nt.links.new(attr.outputs["Vector"], stex.inputs["Vector"])
        ctex = nt.nodes.new("ShaderNodeTexNoise")            # the soft clumps of packed sand
        ctex.inputs["Scale"].default_value = 1.0 / 0.003
        ctex.inputs["Detail"].default_value = 2.0
        nt.links.new(attr.outputs["Vector"], ctex.inputs["Vector"])
        speck = M("ADD", M("MULTIPLY", M("SUBTRACT", stex.outputs["Fac"], 0.5), 1.6),
                  M("MULTIPLY", M("SUBTRACT", ctex.outputs["Fac"], 0.5), 0.6))
        light = M("ADD", 1.12, speck)                        # about 0.6 to 1.6 x the skin's colour
        sc_ = nt.nodes.new("ShaderNodeMix")
        sc_.data_type = "RGBA"
        sc_.blend_type = "MULTIPLY"
        sc_.inputs["Factor"].default_value = 1.0
        nt.links.new(col2.outputs[2], sc_.inputs[6])
        cc = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(light, cc.inputs[i])
        nt.links.new(cc.outputs[0], sc_.inputs[7])
        sand = M("MINIMUM", 1.0, M("MULTIPLY", sk.outputs[0], M("ADD", 0.85, M("MULTIPLY", ctex.outputs["Fac"], 0.3))))
        smix = nt.nodes.new("ShaderNodeMix")
        smix.data_type = "RGBA"
        nt.links.new(col2.outputs[2], smix.inputs[6])
        nt.links.new(sc_.outputs[2], smix.inputs[7])
        nt.links.new(sand, smix.inputs["Factor"])
        final_col = smix.outputs[2]
    nt.links.new(final_col, b.inputs["Base Color"])
    # scored soap is matte: the grooves break up the gloss, so the cut area reads even
    # where the light reflects off the top
    if sand is not None:
        mask = M("MAXIMUM", mask, sand)                      # sand is matte, with no coat
    if mat.get("papaya4"):                                   # pilot4 (PR #2): keep its textured roughness
        r_ = _src(b.inputs["Roughness"])
        nt.links.new(M("ADD", r_, M("MULTIPLY", mask, M("SUBTRACT", .90, r_))), b.inputs["Roughness"])
    else:
        base_rough = b.inputs["Roughness"].default_value
        nt.links.new(M("ADD", M("MULTIPLY", mask, 0.9 - base_rough), base_rough), b.inputs["Roughness"])
    base_coat = b.inputs["Coat Weight"].default_value
    nt.links.new(M("MULTIPLY", M("SUBTRACT", 1.0, mask), base_coat), b.inputs["Coat Weight"])
    flash = M("MAXIMUM", M("MAXIMUM", flashes[0], flashes[1]), flashes[2])
    b.inputs["Emission Color"].default_value = (1.0, 0.97, 0.92, 1)
    # v5 10K round (review 3, 28 Nov 2026): one stroke there cuts up to ~80 planes, so the flash on
    # them was a solid bright white band (seen at the tip in the hold): no flash in that round,
    # the skin stays matte red; the scored lines and the newest groove still show every cut
    glow = M("MULTIPLY", flash, 0.0 if ("burst" in rd and fine) else 4.0)
    if glow_src is not None:
        glow = M("ADD", glow, glow_src)
    nt.links.new(glow, b.inputs["Emission Strength"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(mask, bump.inputs["Height"])
    if normal_src is not None:
        nt.links.new(normal_src, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


def crumbly_edges(mat, rd, size, cfg):
    """Granular materials (kinetic sand, 22 Nov 2026): along the edges of every cut face the
    sand breaks up, a ragged border of missing grains, so cube edges look crumbly and uneven
    instead of machined. Feeds the grain shader's "GrainPitsExtra" node (materials.add_grain).
    Only on the inside material, so the uncut bar's skin never shows the grid."""
    nt = mat.node_tree
    extra = nt.nodes.get("GrainPitsExtra")
    if extra is None:
        return
    X, W, H = size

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
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rest"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(attr.outputs["Vector"], sep.inputs[0])
    ds = []
    for axis, origin, sign, step in (("Z", H, -1, H / (rd["h"] + 1)), ("Y", -W / 2, 1, W / (rd["v"] + 1)),
                                     ("X", X / 2, -1, X / (rd["cross"] + 1))):
        t = M("DIVIDE", M("MULTIPLY", M("SUBTRACT", sep.outputs[axis], origin), sign), step)
        ds.append(M("ABSOLUTE", M("MULTIPLY", M("SUBTRACT", t, M("ROUND", t)), step)))
    dmin = M("MINIMUM", M("MINIMUM", ds[0], ds[1]), ds[2])
    dmax = M("MAXIMUM", M("MAXIMUM", ds[0], ds[1]), ds[2])
    second = M("SUBTRACT", M("SUBTRACT", M("ADD", M("ADD", ds[0], ds[1]), ds[2]), dmin), dmax)
    cell = min(rd["cell_mm"]) / 1000
    e = cfg.get("edge", 0.09) * cell                     # how far in from the edge it crumbles
    zone = nt.nodes.new("ShaderNodeMapRange")
    zone.inputs["From Min"].default_value, zone.inputs["From Max"].default_value = 0.0, e
    zone.inputs["To Min"].default_value, zone.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(second, zone.inputs["Value"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0 / max(0.0004, 0.5 * e)
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(attr.outputs["Vector"], noise.inputs["Vector"])
    ragged = M("GREATER_THAN", M("ADD", M("MULTIPLY", zone.outputs["Result"], 0.55), noise.outputs["Fac"]), 0.9)
    nt.links.new(M("MULTIPLY", ragged, cfg.get("strength", 0.6)), extra.inputs[1])     # lighter than a hole


FLASH_FADE = (1.0, 0.55, 0.25)       # brightness of the stroke flash 0, 1 and 2 frames after the cut
KIND_KEY = {"H": "Kh", "V": "Kv", "X": "Kc"}


def set_cut_lines(nodes, rd, f):
    """Per frame: how many planes of each kind are cut (the lines), and the fading flash
    on the plane(s) of the latest knife stroke."""
    past = [c for c in rd["cut_list"] if c["frame"] <= f]
    if "SandK" in nodes:                     # v5 finale: how sandy the skin is (cuts done, eased)
        u = len(past) / max(1, len(rd["cut_list"]))
        nodes["SandK"].outputs[0].default_value = min(1.0, u * 1.4) ** 0.8
    for kind, key in KIND_KEY.items():
        nodes[key].outputs[0].default_value = sum(1 for c in past if c["kind"] == kind)
        nodes[f"{key}_flash"].outputs[0].default_value = 0.0
    if past:
        fs = past[-1]["frame"]
        if f - fs < len(FLASH_FADE):
            same = [c for c in past if c["frame"] == fs]
            if any(c["kind"] == "X" for c in same):          # v6.2 cross-led strokes: flash the cross cut
                same = [c for c in same if c["kind"] == "X"]
            key = KIND_KEY[same[0]["kind"]]
            nodes[f"{key}_lo"].outputs[0].default_value = min(c["i"] for c in same)
            nodes[f"{key}_hi"].outputs[0].default_value = max(c["i"] for c in same)
            nodes[f"{key}_flash"].outputs[0].default_value = FLASH_FADE[f - fs]


# ---------------------------------------------------------------- knife
def bar_half_width(z, size, roundness):
    """How far the soap reaches toward the front at height z (the rounded box's profile)."""
    X, W, H = size
    if SHAPE["sil"]:
        # cookie: the front-most point of the outline at that height (the feet), cached
        import silhouette
        key = round(z, 6)
        if key not in _SIL_FRONT:
            _SIL_FRONT[key] = silhouette.front_y(z, H)
        return _SIL_FRONT[key]
    n = 2.0 / roundness
    u = min(1.0, abs(z - H / 2) / (H / 2))
    w = rounds_plan.taper_w(max(-1.0, min(1.0, (z - H / 2) / (H / 2))), SHAPE["taper"])
    return W / 2 * w * max(0.0, 1 - u ** _nz(n)) ** (1 / n)


BLADE_BODY = 0.036       # the flat blade's width behind its edge (34 mm) plus a little
BLADE_HALF = 0.001       # half the blade's thickness (it is 2 mm thick at the spine)


# The knife's model of the object (24 Nov 2026, cylinder family): |x/a|^nx + |y/b|^n + |z'/c|^n <= 1
# with n = 2 / roundness and nx = 2 / roundness_x. Without "roundness_x" nx = n (every shape
# before the cucumber). A lying cylinder (cucumber): roundness 1.0 = a round cross-section,
# roundness_x about 0.3 = a long straight body whose ends round off and taper.
SHAPE = {"nx": None, "egg": None, "nz": None, "sil": False, "taper": None}   # "taper": cone family (11 Dec 2026)   # "sil": cookie-cutter family (silhouette.py, gingerbread 30 Nov 2026)
_SIL_FRONT = {}   # "nz": the height axis's own exponent (layer-stack family)   # "egg": taper k (rounds_plan.egg_taper), egg family


def _nx(n):
    return SHAPE["nx"] or n


def _nz(n):
    """The height axis's exponent: its own for the layer-stack family (a round cake with a flat
    top and bottom, 26 Nov 2026), otherwise the same n as the width axis (every shape before)."""
    return SHAPE["nz"] or n


def soap_top(x, y, size, roundness):
    """Height of the soap's (rounded) top surface above the point (x, y); None off the bar."""
    X, W, H = size
    if SHAPE["sil"]:
        import silhouette
        t = float(silhouette.top(x, y, H))
        return t if t > 0 else None
    n = 2.0 / roundness
    if SHAPE["taper"]:
        zt = rounds_plan.taper_top(x / (X / 2), y / (W / 2), SHAPE["taper"], _nx(n), n, _nz(n))
        return None if zt != zt else H / 2 + H / 2 * zt
    f = rounds_plan.egg_taper(max(-1.0, min(1.0, x / (X / 2))), SHAPE["egg"], _nx(n))
    inner = 1 - abs(x / (X / 2)) ** _nx(n) - abs(y / (W / 2 * f)) ** n
    if inner <= 0:
        return None
    return H / 2 + H / 2 * f * inner ** (1 / _nz(n))


# The flat blade is 2 mm thick, so for the planes in the top and bottom few millimetres it
# is drawn a little further inside the soap (it would poke out of the top, or into the
# board). The map is strictly increasing, so the plane can still be read back exactly from
# the knife's height (knife_contacts). Round 6 clip v4.
FLAT_TOP_MM, FLAT_BOTTOM_MM, FLAT_SQUEEZE = 4.5, 4.0, 0.5


def flat_draw_z(z, H):
    zc, zb = H - FLAT_TOP_MM / 1000, FLAT_BOTTOM_MM / 1000
    if z > zc:
        return zc + (z - zc) * FLAT_SQUEEZE
    if z < zb:
        return zb - (zb - z) * FLAT_SQUEEZE
    return z


def flat_plane_z(zd, H):
    """The inverse of flat_draw_z: which plane height a drawn knife height stands for."""
    zc, zb = H - FLAT_TOP_MM / 1000, FLAT_BOTTOM_MM / 1000
    if zd > zc:
        return zc + (zd - zc) / FLAT_SQUEEZE
    if zd < zb:
        return zb - (zb - zd) / FLAT_SQUEEZE
    return zd


LW_SMEAR = 1.5     # v6.2 squeezed lengthwise/flat passes: knife strokes per frame


def knife_keys(knife, rounds, size, roundness=0.3):
    """Keys the knife for every cut of every round. Returns the contact test for each cut."""
    X, W, H = size
    # flat cut: the first stroke comes in from just behind the bar; each stroke ends with the
    # edge just out of the soap's front at that height; between strokes the blade stays
    # inside the soap at its cut height (only the tip and heel show at the two ends), so it
    # never passes visibly over the bar (round 6 clip v3)
    y_in = W / 2 + 0.004
    zd = lambda z: flat_draw_z(z, H)
    y_out = lambda z: -bar_half_width(zd(z), size, roundness) - 0.001
    # (23 Nov 2026) every flat stroke is 4 mm long. The old "keep the whole blade inside"
    # limit put the back position in FRONT of the out position on a round object's narrow top
    # and bottom slices (the stroke ran backwards: the lime's counter missed 63 flat cuts), and
    # a shorter 2 mm stroke crossed the edge a frame early. On soap and chocolate the stroke was
    # always 4 mm already, so their knife moves are unchanged. On a narrow slice the blade's
    # back pokes out behind, as a real one would.
    y_back = lambda z: y_out(z) + 0.004
    # lengthwise strokes in the very fast rounds: between strokes the edge comes up to the
    # soap's real (rounded) top at that plane, never above it
    v_top = lambda y: (soap_top(KNIFE_X_ALONG * 0, y, size, roundness) or H * 0.5) - 0.0003
    keys = []                         # (frame, loc, quat, interpolation, easing)

    def add(f, loc, q, interp="QUAD", ease="EASE_IN", must=False):
        """must=True for cut frames: those can never move. Optional in-between keys that
        would collide with an earlier key are simply dropped."""
        if keys and f <= keys[-1][0]:
            if must:
                raise RuntimeError(f"knife keys overlap at frame {f}: cuts are too close together")
            return
        keys.append((f, Vector(loc), q.copy(), interp, ease))

    for rd in rounds:
        # one knife stroke per frame that has cuts: in the fast rounds a stroke passes
        # through several planes at once, so the stroke goes to the last of them
        cuts = []
        for c in rd["cut_list"]:
            if cuts and cuts[-1]["frame"] == c["frame"]:
                cuts[-1] = c
            else:
                cuts.append(c)
        clear = max(0.006, min(0.03, rd["mean_interval"] * 0.0016))
        z_up = H + clear
        # very fast rounds (250 and 1,000 cuts): between lengthwise strokes the edge only comes
        # up to the top surface, so the blade never floats above the bar (round 6 clip v4)
        fast_v = rd["mean_interval"] < 2
        lead = max(2, round(0.5 * rd["mean_interval"]))

        def ready(c):
            if c["kind"] == "H":
                return (KNIFE_X_ALONG, y_back(c["pos"]), zd(c["pos"])), Q_HORIZ
            if c["kind"] == "V":
                return (KNIFE_X_ALONG, c["pos"], v_top(c["pos"]) if fast_v else z_up), Q_VERT
            return (c["pos"], 0.0, z_up), Q_CROSS

        def contact(c):
            if c["kind"] == "H":
                return (KNIFE_X_ALONG, y_out(c["pos"]), zd(c["pos"])), Q_HORIZ
            if c["kind"] == "V":
                return (KNIFE_X_ALONG, c["pos"], 0.0), Q_VERT
            return (c["pos"], 0.0, 0.0), Q_CROSS

        def out_of_slit(c):
            """Knife pulled straight back out of the cut it just made."""
            loc, q = contact(c)
            if c["kind"] == "H":
                return (loc[0], y_back(c["pos"]), loc[2]), q
            if c["kind"] == "V" and fast_v:
                return (loc[0], loc[1], v_top(c["pos"])), q
            return (loc[0], loc[1], z_up), q

        loc, q = ready(cuts[0])
        if rd.get("cut_in_frame0"):
            # v5 (28 Nov 2026): no static opening. On frame 1 the blade is already coming down
            # into the object, fast (motion-blurred), and the first cut lands on frame 3
            cl, cq = contact(cuts[0])
            if rd.get("park_frames"):
                # 14 Dec 2026 (chat Claude 21:00, point 1): frame 0 shows the knife parked upright above
                # the object, sharp and still, then it comes down into the first cut
                add(rd["start"], (cl[0], cl[1], V5_KNIFE_Z1 * H), cq, "CONSTANT")
                add(rd["start"] + rd["park_frames"], (cl[0], cl[1], V5_KNIFE_Z1 * H), cq, "QUAD", "EASE_IN")
            else:
                add(rd["start"], (cl[0], cl[1], V5_KNIFE_Z1 * H), cq, "QUAD", "EASE_OUT")
        elif KNIFE_START.get("tilt_deg") and rd.get("order") != "cross_led" and rd is not rounds[0]:
            # (v6.2 cross-led: straight in, no hover. 12 Dec 2026: never on the video's first round, where
            # the tilted hovering blade filled frame 0 of the v7_26s test; it waits upright over cut 1)
            ks = KNIFE_START
            hq = (Quaternion((0, 0, 1), math.radians(ks.get("yaw_deg", 0)))
                  @ Quaternion((1, 0, 0), math.radians(ks["tilt_deg"])) @ q)
            hloc = (loc[0], loc[1], max(loc[2], H) + ks.get("lift_cm", 2.0) / 100)
            add(rd["start"], hloc, hq, "CONSTANT")               # hovering, face to the light
            add(rd["start"] + 2, hloc, hq, "SINE", "EASE_IN_OUT")
            add(cuts[0]["frame"] - lead, loc, q)                 # ready for cut 1
        else:
            add(rd["start"], loc, q, "CONSTANT")                 # waiting, ready for cut 1
            add(cuts[0]["frame"] - lead, loc, q)
        for k, c in enumerate(cuts):
            loc, q = contact(c)
            add(c["frame"], loc, q, "QUAD", "EASE_OUT", must=True)
            if k + 1 == len(cuts):
                break
            nxt = cuts[k + 1]
            gap = nxt["frame"] - c["frame"]
            oloc, oq = out_of_slit(c)
            nloc, nq = ready(nxt)
            if c["kind"] == "V" and nxt["kind"] == "H":
                # into the flat pass without ever going over the bar (round 6 clip v4): the
                # upright blade slides out of its last slit along its own length to the right,
                # out of frame; turns flat out of shot; and slides back in from the right at
                # the top layer's height, already inside the soap for the first stroke
                OUT_X = 0.30                                     # the whole knife is out of frame here
                add(c["frame"] + 3, (OUT_X, c["pos"], 0.0), Q_VERT, "SINE", "EASE_IN")
                add(c["frame"] + 4, (OUT_X, nloc[1], nloc[2]), nq, "SINE", "EASE_OUT")
                # the first flat stroke speeds up into the cut, so the edge leaves the soap on
                # the cut's own frame (easing out, slow rounds finished it a frame early)
                add(nxt["frame"] - lead, nloc, nq, "QUAD", "EASE_IN")
                if "burst" in rd and lead > 1:
                    # v5 (review 3, slower 10 round): one frame before the cut the edge is still just
                    # inside the front of the object, so the stroke can't finish a frame early
                    cl, _ = contact(nxt)
                    add(nxt["frame"] - 1, (cl[0], cl[1] + 0.003, cl[2]), nq, "LINEAR")
                continue
            if nxt["kind"] != c["kind"]:                         # turn the knife round, clear of the bar
                add(c["frame"] + 2, oloc, oq, "SINE", "EASE_IN_OUT")
                if c["kind"] == "H":                             # back out behind the bar, up, then stand upright
                    keys.pop()                                   # (replaces the pull-back just added)
                    add(c["frame"] + 2, (oloc[0], y_in + 0.004, oloc[2]), oq, "SINE", "EASE_IN_OUT")
                    add(c["frame"] + 4, (oloc[0], y_in + 0.006, H + 0.02), oq, "SINE", "EASE_IN_OUT")
                    mid = (c["frame"] + 4 + nxt["frame"] - lead) // 2
                    add(mid, (max(nloc[0], X / 2) + 0.01, y_in + 0.01, H + 0.03), nq, "SINE", "EASE_IN_OUT")
                add(nxt["frame"] - lead, nloc, nq)
            if rd.get("lengthwise_s") and c["kind"] == nxt["kind"] and c["kind"] in "VH" and gap <= 2:
                # v6.2 squeezed lengthwise and flat passes: in-between strokes (sub-frame), moving
                # from this plane to the next, so a stroke a frame reads as a fast blurred smear
                m = max(1, round(LW_SMEAR * gap))
                for j in range(1, 2 * m):
                    w = j / (2 * m)
                    t = c["frame"] + gap * w
                    pos = c["pos"] + (nxt["pos"] - c["pos"]) * w
                    if c["kind"] == "V":
                        z = (v_top(pos) if fast_v else z_up) if j % 2 else 0.0
                        add(t, (KNIFE_X_ALONG, pos, z), Q_VERT, "SINE", "EASE_IN_OUT")
                    else:
                        yy = y_back(pos) if j % 2 else y_out(pos)
                        add(t, (KNIFE_X_ALONG, yy, zd(pos)), Q_HORIZ, "SINE", "EASE_IN_OUT")
                continue
            if rd.get("smear") and c["kind"] == nxt["kind"] == "X":
                # v6.2 (6 Dec 2026): the 10K knife at least 3x the 250 round's speed. "smear" strokes
                # per frame: extra down-and-up strokes at in-between (sub-frame) times, moving along
                # from this plane to the next; with a long shutter they blur into one smear per frame
                m = max(1, round(rd["smear"] * gap))
                for j in range(1, 2 * m):
                    t = c["frame"] + gap * j / (2 * m)
                    x = c["pos"] + (nxt["pos"] - c["pos"]) * j / (2 * m)
                    z = z_up if j % 2 else 0.0
                    if not j % 2 and abs(t - round(t)) < 1e-6:
                        # 10 Dec 2026 (60 s test, 1K round: 2-frame strokes, smear 1): an in-between
                        # down stroke on a whole frame sat on the board halfway between two planes,
                        # and knife_contacts counted the next cut a frame early (507 cuts, qc
                        # COUNTER FAIL). Keep it a quarter step later, between frames
                        t += gap / (4 * m)
                        x = c["pos"] + (nxt["pos"] - c["pos"]) * (t - c["frame"]) / gap
                    add(t, (x, 0.0, z), Q_CROSS, "SINE", "EASE_IN_OUT")
                continue
            elif gap >= 4:
                add(c["frame"] + max(1, round(0.35 * gap)), oloc, oq, "SINE", "EASE_IN_OUT")
                add(c["frame"] + max(2, round(0.6 * gap)), nloc, nq)
            elif gap >= 2:
                add(c["frame"] + 1, nloc, nq)
        # after the last cut the knife lifts just clear and slides away to the left, out of
        # shot. (Lifting straight up took the handle behind the CUTS number: test #0003.)
        last = cuts[-1]
        loc, q = contact(last)
        sc = rd.get("scrape")
        if sc and "x0" in sc:
            # the finale (22 Nov 2026): lift just clear, lay the blade on its side at the ridge's
            # left end, push slowly right to gather the ridge into the cone (powder_round.py
            # moves the powder with this same curve), then pull back, lift and slide away left
            down, done, gone = rounds_plan.scrape_frames(rd)
            qs = q_scrape()
            add(last["frame"] + 5, (loc[0], 0.0, H + 0.012), q, "SINE", "EASE_IN_OUT")
            add(down - 4, (sc["x0"], 0.0, SCRAPE["lift"] + 0.006), qs, "SINE", "EASE_IN_OUT")
            add(down, (sc["x0"], 0.0, SCRAPE["lift"]), qs, "SINE", "EASE_IN_OUT", must=True)
            add(done, (sc["x1"], 0.0, SCRAPE["lift"]), qs, "SINE", "EASE_IN_OUT", must=True)
            add(done + 6, (sc["x1"] - 0.012, 0.0, 0.014), qs, "SINE", "EASE_IN_OUT")
            add(gone, (sc["x1"] - 0.32, 0.0, 0.04), qs, "SINE", "EASE_IN")
            add(gone + 1, (sc["x1"] - 0.32, 0.0, 0.35), qs, "CONSTANT")
            continue
        add(last["frame"] + 5, (loc[0] - 0.02, loc[1], H + 0.015), q, "SINE", "EASE_IN_OUT")
        add(last["frame"] + 20, (loc[0] - 0.32, loc[1], H + 0.03), q, "SINE", "EASE_IN")
        add(last["frame"] + 21, (loc[0] - 0.32, loc[1], 0.35), q, "CONSTANT")   # out of shot until the next round
        if rd.get("loop_start") and rounds[0].get("cut_in_frame0"):
            # the loop's last frames: the knife drops back in from above, at the same speed it has
            # on frame 1, so the last frame runs straight into frame 1 (STRATEGY.md part 1.3)
            c0 = rounds[0]["cut_list"][0]
            z1 = V5_KNIFE_Z1 * H
            v = z1 / 1.0                     # QUAD ease-out over 2 frames starts at z1 per frame
            E = rd["end"]
            n_in = int(math.ceil((0.35 - z1) / v))
            add(E - n_in - 1, (loc[0] - 0.32, loc[1], 0.35), q, "CONSTANT")
            add(E - n_in, (c0["pos"], 0.0, z1 + v * (n_in + 1)), Q_CROSS, "LINEAR")
            add(E, (c0["pos"], 0.0, z1 + v), Q_CROSS, "LINEAR")
            LOOP_KNIFE["from"] = E - n_in

    knife.rotation_mode = "QUATERNION"
    knife.animation_data_clear()
    for f, loc, q, _, _ in keys:
        knife.location = loc
        knife.rotation_quaternion = q
        knife.keyframe_insert("location", frame=f)
        knife.keyframe_insert("rotation_quaternion", frame=f)
    import animate
    by_frame = {k[0]: k for k in keys}
    for fc in animate._fcurves(knife.animation_data.action):
        for kp in fc.keyframe_points:
            k = by_frame.get(int(round(kp.co.x)))
            if k:
                kp.interpolation = k[3]
                if k[3] != "CONSTANT":
                    kp.easing = k[4]
    return keys


def flat_pass_gaps(knife, rounds, size, frames=None, roundness=0.3):
    """For qc (round 6 clip v4). On every frame of each horizontal pass (from the frame after
    the last lengthwise cut to the last horizontal cut), and on any extra frames asked for,
    compares the knife with the soap's real, rounded top surface:
      * a gap: even the knife's lowest point (relative to the soap below it) is above the
        soap, and that point is over the bar's top area (within 3 mm of full height): it
        floats. (A blade arriving beside the bar's rounded end at cut height is not.)
      * with the flat blade, any part of it above the soap's top face (where the top is
        within 1.5 mm of full height). Where the soap curves down at its ends and edges, the
        blade coming out through the side is how a flat cut looks, so that is allowed.
    Returns [(frame, mm)] for the frames that fail (empty = never)."""
    X, W, H = size
    n = 2.0 / roundness
    objs = [knife] + [o for o in knife.children_recursive if o.type == "MESH"]
    local = [(o, np.array([v.co[:] for v in o.data.vertices])) for o in objs if o.type == "MESH"]
    check = set(frames or [])
    for rd in rounds:
        vs = [c["frame"] for c in rd["cut_list"] if c["kind"] == "V"]
        hs = [c["frame"] for c in rd["cut_list"] if c["kind"] == "H"]
        if vs and hs and rd.get("order") != "cross_led":     # v6.2 cross-led: no flat pass
            check.update(range(max(vs) + 1, max(hs) + 1))
    sc = bpy.context.scene
    out = []
    for f in sorted(check):
        sc.frame_set(f)
        flat = abs(knife.rotation_quaternion[1]) > 0.3
        rel, tops, on_top = [], [], []
        for o, V in local:
            M = np.array(o.matrix_world)
            P = V @ M[:3, :3].T + M[:3, 3]
            if SHAPE["sil"]:
                import silhouette
                tall = silhouette.top(P[:, 0], P[:, 1], H)
                over = tall > 0
            elif SHAPE["taper"]:
                tall = H / 2 + H / 2 * rounds_plan.taper_top(P[:, 0] / (X / 2), P[:, 1] / (W / 2), SHAPE["taper"],
                                                              _nx(n), n, _nz(n))
                over = ~np.isnan(tall)
            else:
                ft = rounds_plan.egg_taper(np.clip(P[:, 0] / (X / 2), -1, 1), SHAPE["egg"], _nx(n))
                inner = 1 - np.abs(P[:, 0] / (X / 2)) ** _nx(n) - np.abs(P[:, 1] / (W / 2 * ft)) ** n
                over = inner > 0
            if over.any():
                top = tall[over] if (SHAPE["sil"] or SHAPE["taper"]) else H / 2 + H / 2 * ft[over] * inner[over] ** (1 / _nz(n))
                above = P[over, 2] - top                 # height above the soap's top there
                rel.append(above)
                tops.append(top)
                on_top.append(above[top > H - 0.0015])
        if not rel:
            continue
        rel, tops, on_top = np.concatenate(rel), np.concatenate(tops), np.concatenate(on_top)
        i = int(np.argmin(rel))
        if rel[i] > 0.0003 and tops[i] > H - 0.003:
            out.append((f, round(float(rel[i]) * 1000, 1)))
        elif flat and on_top.size and on_top.max() > 0.0003:
            out.append((f, round(float(on_top.max()) * 1000, 1)))
    return out


def scrape_gaps(knife, rounds, scene):
    """For qc (22 Nov 2026): during the ending scrape no part of the knife (handle included)
    goes into the board, and while it pushes its edge stays on the board. Returns
    [(frame, what)]."""
    pts = [(knife, np.array([v.co[:] + (1.0,) for v in knife.data.vertices]))]
    pts += [(ch, np.array([v.co[:] + (1.0,) for v in ch.data.vertices])) for ch in knife.children if ch.type == "MESH"]
    bad = []
    for rd in rounds:
        sf = rounds_plan.scrape_frames(rd)
        if not sf or "x0" not in rd["scrape"]:
            continue
        down, done, _ = sf
        for f in range(down - 4, done + 7):
            scene.frame_set(f)
            low = min((np.array(o.matrix_world) @ V.T)[2].min() for o, V in pts)
            edge = (np.array(knife.matrix_world) @ pts[0][1].T)[2].min()
            if low < -0.001:
                bad.append((f, f"{-low * 1000:.1f} mm into the board"))
            elif down <= f <= done and edge > 0.001:
                bad.append((f, f"edge {edge * 1000:.1f} mm above the board while scraping"))
    return bad


def handle_gaps(knife, rounds, size, detail=None):
    """qc (22 Nov 2026): the knife's handle must never be over or inside the object. When the
    knife lies along the bar (lengthwise and flat passes) its handle starts about 50 mm from the
    centre, so an object longer than about 9.4 cm had the handle passing through its end.
    Checks every frame of those passes. Returns the frames that fail (empty = never)."""
    X, W, H = size
    parts = [o for o in knife.children_recursive if o.type == "MESH"]
    local = [(o, np.array([v.co[:] for v in o.data.vertices])) for o in parts]
    frames = set()
    for rd in rounds:
        lw = [c["frame"] for c in rd["cut_list"] if c["kind"] in ("V", "H")]
        if lw:
            frames.update(range(rd["start"], max(lw) + 6))
    sc = bpy.context.scene
    bad = []
    for f in sorted(frames):
        sc.frame_set(f)
        for o, V in local:
            M = np.array(o.matrix_world)
            P = V @ M[:3, :3].T + M[:3, 3]
            hit = (np.abs(P[:, 0]) < X / 2) & (np.abs(P[:, 1]) < W / 2) & (P[:, 2] < H + 0.001)
            if detail is not None and hit.any():
                # television (30 Nov 2026): above the body there are only thin rabbit ears, so
                # there a point counts only when it is within 2.5 mm of the ears themselves
                body_h, kd = detail
                hi = hit & (P[:, 2] > body_h + 0.001)
                for i in np.nonzero(hi)[0]:
                    if kd.find(P[i])[2] >= 0.0025:
                        hit[i] = False
            if hit.any():
                bad.append(f)
                break
    return bad


def frame_gaps(knife, rounds, scene, size):
    """qc framing rule (22 Nov 2026, your call: framed like a hand-held shot): on every cut
    frame the cut point is in the picture; on cross cuts the whole blade is too; when the
    knife lies along the object (lengthwise and flat cuts) the part of the blade over the
    object is. The handle may crop at the frame edge. 1% margin.
    Returns the frames that fail (empty = never)."""
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    X, W, H = size
    V = np.array([v.co[:] for v in knife.data.vertices])[::5]       # the blade only (the handle is a child)

    def visible(P):
        return all(0.01 <= q.x <= 0.99 and 0.01 <= q.y <= 0.99 and q.z > 0
                   for q in (world_to_camera_view(scene, scene.camera, Vector(p)) for p in P))
    bad = []
    for rd in rounds:
        for c in rd["cut_list"]:
            scene.frame_set(c["frame"])
            M = np.array(knife.matrix_world)
            P = V @ M[:3, :3].T + M[:3, 3]
            if c["kind"] != "X":
                P = P[(np.abs(P[:, 0]) < X / 2) & (np.abs(P[:, 1]) < W / 2)]      # the blade over the object
            # the cut point: where the cut plane meets the object, at the knife's height
            k = {"V": (0.0, c["pos"]), "H": (0.0, 0.0), "X": (c["pos"], 0.0)}[c["kind"]]
            z = c["pos"] if c["kind"] == "H" else 0.0
            if not visible(list(P) + [(k[0], k[1], z)]):
                bad.append(c["frame"])
    return sorted(set(bad))


def knife_contacts(knife, rounds, size, roundness=0.3):
    """Independent check: on which frames does the knife complete a cut? (edge reaches the
    board, or, for horizontal cuts, comes out of the far side)."""
    import animate
    X, W, H = size
    fcs = {(fc.data_path, fc.array_index): fc for fc in animate._fcurves(knife.animation_data.action)}
    x, z, y = fcs[("location", 0)], fcs[("location", 2)], fcs[("location", 1)]
    qw, qx, qy, qz = (fcs[("rotation_quaternion", i)] for i in (0, 1, 2, 3))
    hits = []
    for rd in rounds:
        # In the fast rounds one stroke can pass through several planes. How many is read
        # from where the knife is (which plane its edge is at), never from the cut log.
        done = {"V": 0, "H": 0, "X": 0}
        led = rd.get("order") == "cross_led"
        for f in range(rd["start"], rd["end"] + 1):
            horiz = abs(qx.evaluate(f)) > 0.3          # flat blade
            along_x = abs(qz.evaluate(f)) > 0.3        # blade turned to run along the bar
            kind = None
            sub = led or rd.get("lengthwise_s")      # v6.2: strokes between frames too
            if horiz:
                zf = z.evaluate(f)
                edge_out = -bar_half_width(zf, size, roundness)
                y_was = (max(y.evaluate(f - d) for d in (0.1, 0.25, 0.4, 0.6, 0.75, 0.9, 1.0)) if sub
                         else y.evaluate(f - 1))
                # cone family (11 Dec 2026, Christmas tree try 1): near the board the rounded base edge
                # narrows again, so the last strokes of a smear frame slide inward and end just past the
                # edge without crossing it since the last frame (10 bottom planes missed). For the cone a
                # blade standing past the edge at a new plane completes it (n counts only new planes).
                crossed = edge_out < y_was or (SHAPE["taper"] and sub)
                if y.evaluate(f) <= edge_out and crossed and abs(qx.evaluate(f - 1)) > 0.3:
                    # the plane the knife stands for (see flat_draw_z), counted from the top
                    kind, plane = "H", (H - flat_plane_z(zf, H)) / (H / (rd["h"] + 1))
            elif abs(qy.evaluate(f)) > 0.15:
                pass                                   # the blade lies on its side: the ending scrape, not a cut
            elif z.evaluate(f) <= 1e-6 < (max(z.evaluate(f - d) for d in (0.1, 0.25, 0.4, 0.6, 0.75, 0.9, 1.0))
                                           if sub else z.evaluate(f - 1)):
                # (v6.2 smear: the knife makes extra strokes between frames, so it is down on every
                # frame; a stroke counts when the edge was up at some time since the last frame)
                if along_x:
                    kind, plane = "V", (y.evaluate(f) + W / 2) / (W / (rd["v"] + 1))
                else:
                    kind, plane = "X", (X / 2 - x.evaluate(f)) / (X / (rd["cross"] + 1))
            if kind:
                n = int(round(plane)) - done[kind]
                done[kind] += n
                if led and kind == "X":
                    # cross-led: each stroke also dices its end (rounds_plan.cross_led_share)
                    for kd, tot in (("V", rd["v"]), ("H", rd["h"])):
                        m = rounds_plan.cross_led_share(tot, done["X"], rd["cross"]) - done[kd]
                        done[kd] += m
                        n += m
                hits += [f] * n
    return hits


# ---------------------------------------------------------------- rows fall as they are freed
SIM_VERSION = 6        # bump when the simulation code changes, so old cached results are not reused
# Recipe round settings for the falling (all optional):
#   friction         grip of cubes and board (default 1.0; higher = cubes stop where they land)
#   tip              "gentle": rows are tipped just past their balance point and gravity does
#                    the rest, so a row leans onto the pile instead of shoving it outward
#                    (taller, tighter heap). Default: tipped further (round 1's chunky fall).
#   sim_cube_m       size the smallest cube is scaled to for the physics (default 0.05 m)
#   substeps         physics steps per frame (default 10)
#   angular_damping  how quickly tumbling stops (default 0.8)
# Round 2's heap: friction 3 + 20 substeps made it twice as tall and 20% tighter (measured
# 21 Nov 2026); the substeps matter most, because small fast cubes need finer physics steps
# to stack instead of sliding apart.
#   tip "slide"      flat pieces: the row slides "slide_cells" of a cell along the board and
#                    stays upright (chocolate squares, 22 Nov 2026)
SIM_KEYS = ("friction", "tip", "sim_cube_m", "substeps", "angular_damping", "slide_cells",
            "halves_restitution", "halves_angular_damping", "halves_linear_damping",
            "halves_friction", "halves_settle_frames", "halves_travel")


def _release_plan(rd, pieces):
    """For every piece: the frame its row is freed, and which way the row tips (+1 right, -1 left)."""
    cross = [c for c in rd["cut_list"] if c["kind"] == "X"]
    C = rd["cross"]
    out = []
    if rd.get("wave"):
        # "+hold" (11 Dec 2026): the collapse runs as one wave from the knife's side across the object
        # (the nearest cubes go first), with a little stagger so it slumps rather than marches
        rng = np.random.default_rng(13 + rd["round"])
        xs = np.array([p["verts"][:, 0].mean() for p in pieces])
        zs = np.array([p["verts"][:, 2].mean() for p in pieces])
        d = np.abs(xs - rd.get("wave_x", xs.max()))
        d = d / max(d.max(), 1e-9)
        top = zs / max(zs.max(), 1e-9)
        nw = rd.get("wave_frames", 36)
        fr = rd["burst"] + np.round(nw * d * 0.92 + 3 * (1 - top) * (1 - d) + rng.uniform(0, 3, len(pieces))).astype(int)
        return [(int(f), 1 if x >= 0 else -1) for f, x in zip(fr, xs)]
    if rd.get("release") in ("halves", "burst"):
        # v5 (28 Nov 2026): nothing falls during the cutting; everything goes at the burst,
        # each piece tipping away from the middle (the right half to the right, the left to the left)
        return [(rd["burst"], 1 if p["verts"][:, 0].mean() >= 0 else -1) for p in pieces]
    Cr = len(cross)
    for p in pieces:
        k = p["slab"]
        if Cr != C:
            # a coarser visual grid (the 250 round's 80-cut cubes, 4 Dec 2026 "fall as you cut"): a visual
            # row is freed by the first real cut at or past its left face
            i = min(Cr, -(-(k + 1) * (Cr + 1) // (C + 1)))
            out.append((cross[i - 1]["frame"], 1))
        elif k < C:
            out.append((cross[k]["frame"], 1))
        else:                                   # the last cut frees the last two rows: both fall onto the pile
            out.append((cross[C - 1]["frame"], 1))
    return out


def fall_cache_key(pieces, rd, size, seed=7, with_shape=True):
    """Name of a round's cached falling. It covers everything the physics sees: the exact
    shape of every cube (so a different bar shape, size or roundness is simulated again),
    the timing of the cross cuts measured from the first one, how long the round runs on
    after it, and the physics settings. Not part of it: colours, materials, camera,
    lighting, the round's number and the lengthwise passes before the first cross cut
    (nothing falls then). So videos that only change those reuse the falling and skip the
    simulation (21 Nov 2026: the 10-, 50- and 100-cut rounds kept theirs in the new six-round video)."""
    import hashlib
    F0 = rd["fall_start"]
    rel_plan = {"v": SIM_VERSION, "size": size, "vhc": (rd["v"], rd["h"], rd["cross"]),
                "cross": [c["frame"] - F0 for c in rd["cut_list"] if c["kind"] == "X"],
                "after": rd["end"] - F0,
                "friction": rd.get("friction", 1.0), "seed": seed, "n": len(pieces)}
    extra = {k: rd[k] for k in SIM_KEYS if k in rd and k != "friction"}
    if extra:
        rel_plan["extra"] = extra
    if rd.get("wave"):
        rel_plan["wave"] = [rd.get("wave_frames"), round(rd.get("wave_x", 0), 6), "w2"]
    if rd.get("release") in ("halves", "burst"):
        rel_plan["release"] = [rd["release"], rd["burst"] - F0, V5_BURST_VERSION,
                               rd.get("restitution", 0.0), rd.get("top_first", 0), rd.get("burst_push", 1.0)]
        if rd.get("clear_core"):
            rel_plan["release"].append(rd["clear_core"])
        if rd["release"] == "halves" and RB_HALVES:
            rel_plan["release"].append("rb5")
        for k in ("halves_lean_deg", "halves_push_mm", "halves_rb_push_mm"):      # television 30 Nov; rb push 19 Dec 2026
            if k in rd:
                rel_plan["release"].append([k, rd[k]])
    if with_shape:
        geo = hashlib.sha1()
        for p in pieces:
            # Blender lists a cut cube's corners in a different order on each run (same
            # shape), so the corners are sorted first: to 1 micrometre, order ignored
            v = np.round(p["verts"], 6) + 0.0             # + 0.0 turns -0.0 into 0.0
            geo.update(v[np.lexsort(v.T[::-1])].astype(np.float64).tobytes())
        rel_plan["shape"] = geo.hexdigest()
    return hashlib.sha1(json.dumps(rel_plan, sort_keys=True).encode()).hexdigest()[:16]


V5_BURST_VERSION = 3
RB_HALVES = True      # 11 Dec 2026: round-1 halves fall under real rigid-body physics (see _v5_release_keys)


def _v5_release_keys(o, p, c, rd, sf, side, rng, S, size):
    """v5 (28 Nov 2026) kinematic start of the fall, then gravity. Every piece is held in place
    until the burst frame sf (simulation frames), then moved for a few frames and let go:
      "halves" (the 1-cut round): each half slides a little away from the cut and tips outward,
               so its cut face turns up toward the camera, then falls over onto its back.
      "burst"  (10 and 50 cuts): the whole cut object loosens in one go: every cube moves out
               from the middle (more at the top), with a small random tumble, and the heap
               collapses under gravity. Never through the board: each pose is lifted just enough."""
    X, W, H = size
    V = p["verts"] - c
    if rd["release"] == "halves" and RB_HALVES and not rd.get("halves_flat", H < 0.35 * min(X, W)):
        # 11 Dec 2026 (chat Claude 09:50, David: "the fall physics is so AI"): a real rigid-body fall.
        # The knife only nudges each half just past its balance point (a few frames), then lets go and
        # gravity does the rest: it tips away from the knife, lands on its back, rocks and settles.
        # The two halves differ a little (start frame, extra lean, a slight spin)
        sf += int(rng.integers(0, 4))
        low = V[:, 2] < V[:, 2].min() + 0.12 * H
        px = (c[0] + (V[low, 0].max() if side > 0 else V[low, 0].min()))
        bal = math.atan2(side * (px - c[0]), max(c[2], 1e-4))
        lean = max(bal, 0.0) + math.radians(5 + 5 * rng.random())
        yaw = math.radians(rng.normal(0, 5))
        T = 6 + int(rng.integers(0, 3))
        pivot = np.array([px, c[1], 0.0])
        rb = o.rigid_body
        rb.kinematic = True
        o.location = c * S
        o.rotation_quaternion = Quaternion()
        for k in ("location", "rotation_quaternion", "rigid_body.kinematic"):
            o.keyframe_insert(k, frame=1)
        if sf > 1:
            o.keyframe_insert("location", frame=sf)
            o.keyframe_insert("rotation_quaternion", frame=sf)
        for j in range(1, T + 1):
            u = (j / T) ** 2
            q = Quaternion((0, 0, 1), yaw * u) @ Quaternion((0, 1, 0), side * lean * u)
            R = np.array(q.to_matrix())
            # 19 Dec 2026 (chat Claude 02:45): "halves_rb_push_mm" parts round halves far enough that each falls
            # onto its dome, cut face up, instead of the two propping each other at 45 degrees (default 1.5 mm, as before)
            cc = pivot + R @ (c - pivot) + np.array([side * rd.get("halves_rb_push_mm", 1.5) / 1000 * u, 0, 0])
            zmin = (V @ R.T + cc)[:, 2].min()
            if zmin < 0.0002:
                cc = cc + np.array([0, 0, 0.0002 - zmin])
            o.location = cc * S
            o.rotation_quaternion = q
            o.keyframe_insert("location", frame=sf + j)
            o.keyframe_insert("rotation_quaternion", frame=sf + j)
        rb.kinematic = False
        o.keyframe_insert("rigid_body.kinematic", frame=sf + T + 1)
        return
    if rd["release"] == "halves":
        # (first test: let go after the tip, the round halves rolled 3 cm and out of the pool.)
        # The halves are moved all the way, never let go: they part 2.5 mm and lean back 38
        # degrees (a small overshoot, then settle), so both cut faces turn up to the camera
        T = 22                                  # review 3: fall apart, bounce and wobble to rest
        # television (30 Nov 2026 notes): a tall object leaning 38 degrees swung its top 4 cm out
        # of the frame; "halves_lean_deg" and "halves_push_mm" in the recipe's round 1 override
        lean = math.radians(rd.get("halves_lean_deg", 38) + 3 * rng.random())
        push = np.array([side * rd.get("halves_push_mm", 3.5) / 1000, 0.0, 0.0])
        pivot = np.array([c[0], c[1], 0.0])
        axis, kick = (0, 1, 0), side
        flat = rd.get("halves_flat", H < 0.35 * min(X, W))
        if flat:
            # v6.2 (6 Dec 2026, chat Claude addendum 1): a flat object's halves stay flat on the
            # board and slide apart (about 1.5 cm in all), with a tiny wobble round the upright
            # axis. No tipping, no standing on edge, nothing ever moves up
            lean = math.radians(1.2 + 0.8 * rng.random())
            push = np.array([side * rd.get("halves_push_mm", 7.5) / 1000, 0.0, 0.0])
            axis, kick = (0, 0, 1), side
    else:
        flat = False
        T = 4
        top = c[2] / H
        # (first test, 0.20 + 0.16 x height: the cubes skated out into a flat carpet across the
        # pool. Half that keeps a heap where the object stood)
        e = (0.07 + 0.09 * top + 0.03 * rng.random()) * rd.get("burst_push", 1.0)
        sf += int(round(rd.get("top_first", 0) * (1 - top)))   # the top layers go first
        push = np.array([c[0] * e, c[1] * e * 1.15, 0.004 * top])
        cc_ = rd.get("clear_core")
        if cc_:
            # 28 Nov 2026 (jam donut v3): a filled object's core lands on top of the heap. The
            # cubes above the core are pushed out sideways (they slide off its top) and the core
            # cubes get no push, so they sink straight down and stay together in the middle
            at = np.array(cc_["at"])
            d = math.hypot(c[0] - at[0], c[1] - at[1])
            if d < cc_["r"]:
                if c[2] > at[2] + cc_.get("half_z", 0.0):
                    if d > 1e-4:
                        ux, uy = (c[0] - at[0]) / d, (c[1] - at[1]) / d
                    else:
                        th = 2 * math.pi * rng.random()
                        ux, uy = math.cos(th), math.sin(th)
                    # (v3b, a fixed 1.4 cm push: the cubes near the middle still landed on the
                    # jam and sprinkled it with sugar.) Each is pushed out past the core's edge
                    k = max(cc_.get("push", 0.012), cc_["r"] + cc_.get("margin", 0.0) - d)
                    k *= 0.9 + 0.2 * rng.random()
                    push = np.array([ux * k, uy * k, 0.002])
                elif abs(c[2] - at[2]) <= cc_.get("half_z", 0.0):
                    push = np.array([0.0, 0.0, 0.0])
        pivot = c.copy()
        ang = math.radians(4 + 10 * rng.random())
        a = rng.normal(0, 1, 3)
        a[2] *= 0.3
        axis, kick = tuple(a / (np.linalg.norm(a) or 1)), 1
        lean = ang
    rb = o.rigid_body
    rb.kinematic = True
    o.location = c * S
    o.rotation_quaternion = Quaternion()
    o.keyframe_insert("location", frame=1)
    o.keyframe_insert("rotation_quaternion", frame=1)
    o.keyframe_insert("rigid_body.kinematic", frame=1)
    if sf > 1:
        o.keyframe_insert("location", frame=sf)
        o.keyframe_insert("rotation_quaternion", frame=sf)
    for j in range(1, T + 1):
        u = (j / T) ** 1.5
        wob = None
        if flat:
            # slides out fast and slows to a stop (friction), the yaw wobbling out as it settles
            u = 1 - (1 - j / T) ** 3 if j < T else 1.0
            tt = j / 30.0
            wob = math.exp(-tt * 6) * math.sin(tt * 2 * math.pi * 3.0)
        elif rd["release"] == "halves":
            # falls over fast (7 frames, accelerating like gravity), lands, bounces back up a
            # little and wobbles out over the next 15 frames
            fall = 7
            if j <= fall:
                u = (j / fall) ** 2
            else:
                tt = (j - fall) / 30.0
                u = 1 - 0.14 * math.exp(-tt * 7) * math.cos(tt * 2 * math.pi * 3.2)
            u = u if j < T else 1.0
        q = Quaternion(axis, kick * lean * (wob if wob is not None else u))
        R = np.array(q.to_matrix())
        cc = pivot + R @ (c - pivot) + push * u
        zmin = (V @ R.T + cc)[:, 2].min()
        if flat:
            pass                                # a yaw never changes the height: it stays on the board
        elif zmin < 0.0002:                     # never into the board
            cc = cc + np.array([0, 0, 0.0002 - zmin])
        o.location = cc * S
        o.rotation_quaternion = q
        o.keyframe_insert("location", frame=sf + j)
        o.keyframe_insert("rotation_quaternion", frame=sf + j)
    if rd["release"] == "halves" and not RB_HALVES:   # (old pose-held halves, before 11 Dec)
        return
    rb.kinematic = False
    o.keyframe_insert("rigid_body.kinematic", frame=sf + T + 1)


def _frame_halves(scene, cam, aim, rd, b, margin=0.05):
    """11 Dec 2026: with the real rigid-body fall, a rounded half rolls out on its back about one
    rolling radius (the mango halves end about 11 cm apart), past the close v6.2 framing. The camera
    eases back along its line of sight just enough to keep both halves in frame, then eases in again
    by the start of the next round (the object is whole again). Same angle; frames that already fit
    are left alone."""
    from bpy_extras.object_utils import world_to_camera_view
    import animate
    F0, E = rd["fall_start"], rd["end"]
    pos, rot = b["pos"], b["rot"]
    Vs = [p["verts"] - c for p, c in zip(b["pieces"], b["centres"])]
    # a few points per half are enough: its convex hull's extreme points
    pts = [V[np.unique(np.concatenate([np.argsort(V @ d)[-3:] for d in
            np.vstack([np.eye(3), -np.eye(3), np.array([[1, 1, 0], [1, -1, 0], [-1, 1, 0], [-1, -1, 0]]) / 1.414])]))]
           for V in Vs]
    need = {}
    for f in range(F0, E + 1):
        scene.frame_set(f)
        c, a = np.array(cam.location), np.array(aim.location)
        k = 1.0
        for i, P in enumerate(pts):
            W = P @ rot[i, f - F0].T + pos[i, f - F0]
            for w in W:
                q = world_to_camera_view(scene, cam, Vector(w.tolist()))
                for v in (q.x, q.y):
                    off = abs(v - 0.5)
                    if off > 0.5 - margin:
                        # moving back along the line of sight shrinks offsets about in proportion to depth
                        k = max(k, off / (0.5 - margin))
        need[f] = (k, c, a)
    kmax = max(v[0] for v in need.values())
    if kmax <= 1.001:
        return
    # chat Claude 11 Dec 20:15: at most a slight 1.1x ease (x1.9 left the halves tiny at the cover moment)
    kmax = min(kmax, rd.get("halves_camera_max", 1.1))
    # one smooth ease: out from the cut to the widest point needed, held, back in by the next round. Every
    # frame of the window is keyed as the camera's own path (pull back and all) scaled about the aim, so the
    # planned moves are kept (12 Dec 2026: deleting the keys in between lost the v6.2 pull back's first key)
    fs = sorted(need)
    f_peak = next(f for f in fs if need[f][0] >= kmax * 0.85)
    f_out0 = max(F0, f_peak - 10)
    f_hold = max(fs)
    f_in = E + 14
    orig = {}
    for f in range(f_out0, f_in + 1):
        scene.frame_set(f)
        orig[f] = (np.array(cam.location), np.array(aim.location))

    def ease(u):
        u = min(1.0, max(0.0, u))
        return u * u * (3 - 2 * u)
    for f in range(f_out0, f_in + 1):
        if f <= f_peak:
            k = 1 + (kmax - 1) * ease((f - f_out0) / max(1, f_peak - f_out0))
        elif f <= f_hold:
            k = kmax
        else:
            k = 1 + (kmax - 1) * (1 - ease((f - f_hold) / max(1, f_in - f_hold)))
        c, a = orig[f]
        cam.location = Vector((a + (c - a) * k).tolist())
        cam.keyframe_insert("location", frame=f)
    scene.frame_set(1)
    print(f"[rounds] round 1: the camera eases back x{kmax:.2f} (frames {f_out0} to {f_in}) to keep both "
          f"falling halves in frame", flush=True)


def _settle_halves(pos, rot, pieces, centres, rd):
    """11 Dec 2026. Bullet has no rolling resistance, so a rounded half lands and then rocks on its
    back for the rest of the round (+-30 degrees, test on the mango). A real one is soft and grips the
    board: it rocks once or twice and stops. So the physics is kept up to the landing and the first
    rock, and after that each half's swing about its resting pose dies away (time constant
    "halves_settle_frames", default 7), keeping the sim's own rhythm. Every pose is put back on the
    board (lowest point at z = 0): nothing hovers, nothing sinks."""
    tau = rd.get("halves_settle_frames", 7.0)
    F = pos.shape[1]
    for i, p in enumerate(pieces):
        V = p["verts"] - centres[i]
        z = pos[i, :, 2]
        drop = z[0] - z
        moving = np.nonzero(drop > 0.001)[0]
        if not len(moving):
            continue
        f0 = moving[0]
        land = next((f for f in range(f0 + 1, F) if z[f] >= z[f - 1] - 1e-5), f0 + 6)
        if land >= F - 2:
            continue
        qs = [Matrix(rot[i, f].tolist()).to_quaternion() for f in range(F)]
        # resting pose: the average pose over the rest of the round (the rocking swings round it)
        acc = np.zeros(4)
        for q in qs[land:]:
            v = np.array(q)
            acc += v if np.dot(v, np.array(qs[land])) >= 0 else -v
        q_rest = Quaternion(acc / np.linalg.norm(acc))
        x_rest = pos[i, land:, :2].mean(axis=0)
        for f in range(land, F):
            env = math.exp(-(f - land) / tau)
            q = q_rest.slerp(qs[f], env)
            R = np.array(q.to_matrix())
            xy = x_rest + (pos[i, f, :2] - x_rest) * env
            zmin = (V @ R.T)[:, 2].min()
            rot[i, f] = R
            pos[i, f] = (xy[0], xy[1], -zmin)
    # 11 Dec 20:15 (chat Claude): "the halves should tip over and settle close to where they stood, within
    # about half the object's width ... they shouldn't slide apart; the camera stays put". A free half
    # rolls out about one rolling radius (mango: 3.3 cm each way), so the physics' tipping and rocking
    # are kept and only the sideways travel is scaled down, so each half ends at most "halves_travel"
    # (a share of the object's width, default 0.1) from where it stood: a cut, wet half grips the board
    allv = np.vstack([p["verts"] for p in pieces])
    Xw = float(np.ptp(allv[:, 0]))
    for i in range(len(pieces)):
        start = pos[i, 0, :2].copy()
        d = pos[i, -1, :2] - start
        dmax = rd.get("halves_travel", 0.1) * Xw
        k = min(1.0, dmax / max(float(np.linalg.norm(d)), 1e-9))
        pos[i, :, :2] = start + (pos[i, :, :2] - start) * k


def simulate_fall(pieces, centres, rd, size, cache_dir, seed=7):
    """Runs rigid-body physics once, from the first cross cut to the end of the round.
    Every cube waits in place (held by the animation) until its row is freed. The knife
    then tips the row over in a few frames and lets go, and gravity does the rest.
    Returns (pos (P, F, 3), rot (P, F, 3, 3)) per frame from rd["fall_start"]."""
    X, W, H = size
    F0 = rd["fall_start"]
    frames = rd["end"] - F0 + 1
    key = fall_cache_key(pieces, rd, size, seed)
    os.makedirs(cache_dir, exist_ok=True)
    cache = os.path.join(cache_dir, f"fall_{key}.npz")
    if os.path.exists(cache):
        d = np.load(cache)
        print(f"[rounds] round {rd['round']}: falling cubes loaded from the cache", flush=True)
        return d["pos"], d["rot"]

    S = rd.get("sim_cube_m", 0.05) / min(rd["cell_mm"]) * 1000   # simulate scaled up: smallest cube ~5 cm
    sim = bpy.context.scene
    saved = (sim.frame_start, sim.frame_end, tuple(sim.gravity))
    tmp = bpy.data.collections.new("SimTemp")
    sim.collection.children.link(tmp)
    sim.frame_start, sim.frame_end = 1, frames
    sim.gravity = (0, 0, -9.81 * S)
    with bpy.context.temp_override(scene=sim):
        bpy.ops.rigidbody.world_add()
    w = sim.rigidbody_world
    w.point_cache.frame_start, w.point_cache.frame_end = 1, frames
    w.substeps_per_frame = rd.get("substeps", 10)
    w.solver_iterations = 15
    w.collection = bpy.data.collections.new("SimBodies")
    gm = bpy.data.meshes.new("SimGround")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(gm)
    bm.free()
    ground = bpy.data.objects.new("SimGround", gm)
    ground.scale = (2.0 * S, 2.0 * S, 0.1 * S)
    ground.location = (0, 0, -0.05 * S)
    tmp.objects.link(ground)

    dx = X / (rd["cross"] + 1)
    xs = [X / 2 - dx * k for k in range(rd["cross"] + 2)]
    tip_base = math.atan2(dx, H)                   # a whole row would balance up to this lean
    T = max(2, min(4, round(0.6 * rd["mean_interval"])))   # frames the knife spends tipping a row
    if rd.get("tip") == "slide":
        T = 6                                       # a quick nudge, not a fling
    release = _release_plan(rd, pieces)
    rng = np.random.default_rng(seed)
    objs = []
    t = time.perf_counter()
    for i, p in enumerate(pieces):
        m = bpy.data.meshes.new(f"sim{i}")
        # collision shape 3% smaller than the cube: cubes that touch exactly would
        # otherwise start "overlapping" and the physics would fling them apart
        shrink = 0.995 if rd.get("release") == "halves" else 0.97   # big halves: no visible sinking
        m.from_pydata(((p["verts"] - centres[i]) * S * shrink).tolist(), [], p["faces"])
        o = bpy.data.objects.new(f"sim{i}", m)
        o.rotation_mode = "QUATERNION"
        tmp.objects.link(o)
        objs.append(o)
    with bpy.context.temp_override(scene=sim, selected_objects=[ground], active_object=ground, object=ground):
        bpy.ops.rigidbody.objects_add(type="PASSIVE")
    with bpy.context.temp_override(scene=sim, selected_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.rigidbody.objects_add(type="ACTIVE")
    ground.rigid_body.friction = rd.get("friction", 1.0)
    halves_rb = rd.get("release") == "halves" and RB_HALVES
    if halves_rb:
        ground.rigid_body.restitution = 0.5      # a small bounce as each half lands (Bullet multiplies the two)
    for i, (o, p) in enumerate(zip(objs, pieces)):
        rb = o.rigid_body
        rb.collision_shape = "CONVEX_HULL"
        rb.friction = rd.get("friction", 1.0)     # grippy: cubes pile up instead of skating away
        rb.restitution = rd.get("restitution", 0.0)
        rb.linear_damping = 0.5
        rb.angular_damping = rd.get("angular_damping", 0.8)   # rounded end pieces would otherwise roll away
        if halves_rb:
            rb.restitution = rd.get("halves_restitution", 0.35)
            rb.angular_damping = rd.get("halves_angular_damping", 0.5)   # rocks a little, then settles
            rb.linear_damping = rd.get("halves_linear_damping", 0.5)
            # a cut, wet half slips a little on the board instead of rolling all the way out
            rb.friction = rd.get("halves_friction", rb.friction)
        rb.use_margin = True
        rb.collision_margin = 0.0008 * S / 20
        rb.mass = 1.0
        rb.use_deactivation = True             # settled cubes go to sleep: faster, and no creeping
        # held in place (animated) until the row is freed, then tipped over by the knife
        fr, side = release[i]
        sf = fr - F0 + 1                       # simulation frame of the release
        c = centres[i]
        pivot = np.array([xs[p["slab"]], c[1], 0.0])
        top = p["iz"] / max(1, rd["h"])        # 0 bottom layer .. 1 top layer
        slide = 0.0
        if rd.get("tip") == "slide":           # flat pieces (chocolate squares): the row is pushed
            lean = math.radians(1.5 * rng.random())     # along the board and stays upright
            # rows freed earlier end up further out, so every row gets its own gap, and the
            # columns fan out a little: a bar broken into loose squares
            slide = rd.get("slide_cells", 0.25) * X / (rd["cross"] + 1) * (rd["cross"] + 1 - min(p["slab"], rd["cross"]))
        elif rd.get("tip") == "gentle":        # just past the balance point: the row leans onto the pile
            lean = tip_base + math.radians(2.5 + 2 * rng.random() + 1.5 * top)
        else:
            lean = tip_base + math.radians(5 + 4 * rng.random() + 5 * top)
        if rd.get("release") in ("halves", "burst"):
            _v5_release_keys(o, p, c, rd, fr - F0 + 1, side, rng, S, size)
            continue
        wob = (math.radians(rng.normal(0, 3)), math.radians(rng.normal(0, 3)))
        fan = (p["iy"] - rd["v"] / 2) * (0.25 if rd.get("tip") == "slide" else 0.05) * (W / (rd["v"] + 1))
        rb.kinematic = True
        o.location = c * S
        o.rotation_quaternion = Quaternion()
        o.keyframe_insert("location", frame=1)
        o.keyframe_insert("rotation_quaternion", frame=1)
        o.keyframe_insert("rigid_body.kinematic", frame=1)
        if sf > 1:
            o.keyframe_insert("location", frame=sf)
            o.keyframe_insert("rotation_quaternion", frame=sf)
        for j in range(1, T + 1):
            u = (j / T) ** 2                   # the row starts slowly and speeds up as it tips
            q = (Quaternion((0, 1, 0), side * lean * u) @ Quaternion((1, 0, 0), wob[0] * u)
                 @ Quaternion((0, 0, 1), wob[1] * u))
            R = np.array(q.to_matrix())
            loc = pivot + R @ (c - pivot) + np.array([slide * u, fan * u, 0])
            o.location = loc * S
            o.rotation_quaternion = q
            o.keyframe_insert("location", frame=sf + j)
            o.keyframe_insert("rotation_quaternion", frame=sf + j)
        rb.kinematic = False                   # let go: gravity takes over
        o.keyframe_insert("rigid_body.kinematic", frame=sf + T + 1)
    print(f"[rounds] round {rd['round']}: {len(objs)} cubes set up for falling in "
          f"{time.perf_counter() - t:.0f} s (each row tipped over {T} frames)", flush=True)
    P = len(objs)
    pos = np.zeros((P, frames, 3), dtype=np.float32)
    rot = np.zeros((P, frames, 3, 3), dtype=np.float32)
    t = time.perf_counter()
    vl = sim.view_layers[0]
    for fr in range(1, frames + 1):
        with bpy.context.temp_override(scene=sim, view_layer=vl):
            sim.frame_set(fr)
        for i, o in enumerate(objs):
            mw = o.matrix_world
            pos[i, fr - 1] = np.array(mw.translation) / S
            rot[i, fr - 1] = np.array(mw.to_3x3())
    print(f"[rounds] round {rd['round']}: falling of {P} cubes simulated in "
          f"{time.perf_counter() - t:.0f} s ({frames} frames)", flush=True)
    if halves_rb:
        _settle_halves(pos, rot, pieces, centres, rd)
    np.savez(cache, pos=pos, rot=rot)             # save first: tidying 30,000 objects takes a while
    # tidy away in one go (removing objects one by one is very slow with tens of thousands)
    meshes = [o.data for o in objs + [ground]]
    bpy.data.batch_remove(objs + [ground])
    bpy.data.batch_remove(meshes)
    with bpy.context.temp_override(scene=sim):
        bpy.ops.rigidbody.world_remove()
    bpy.data.collections.remove(tmp)
    sim.frame_start, sim.frame_end = saved[0], saved[1]
    sim.gravity = saved[2]
    return pos, rot


def _circular_blade(knife, recipe):
    """RPM mechanic (12 Dec 2026, chat Claude's 10:40 note, point 4): a deli-slicer style machine instead of
    the hand knife. A big circular blade in the knife's own plane (local Y-Z), centred one radius above the
    knife's edge line, so the disc's lowest point is exactly where the knife's edge would be: every cut,
    the counter and the checks keep working. A motor housing sits beside the blade on its axle, a hub in
    the middle; the disc spins (its brushed rings make the speed read as a blur). The hand knife is hidden."""
    import bmesh
    bc = recipe.get("blade_spec", {})
    R = bc.get("radius", 0.06)
    for o in [knife] + list(knife.children):
        o.hide_render = True
        o.hide_viewport = True

    def mat(name, color, metal, rough):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        return m

    def part(name, build, material, loc, rot=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        build(bm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(material)
        ob.parent = knife
        ob.location = loc
        ob.rotation_euler = rot
        for f in ob.data.polygons:
            f.use_smooth = True
        return ob
    steel = mat("BladeSteel", bc.get("steel", [0.8, 0.81, 0.83]), 1.0, 0.18)
    # brushed rings: the roughness varies with the radius, so the spinning disc shows circular streaks
    nt = steel.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    M = lambda *a: _materials_M(nt, *a)
    rr = M("POWER", M("ADD", M("MULTIPLY", sep.outputs["Y"], sep.outputs["Y"]), M("MULTIPLY", sep.outputs["Z"], sep.outputs["Z"])), 0.5)
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.wave_type = "RINGS"
    wav.inputs["Scale"].default_value = 1.0
    wav.inputs["Distortion"].default_value = 0.0
    nt.links.new(M("MULTIPLY", rr, 900.0), wav.inputs["Vector"])
    nt.links.new(M("ADD", 0.12, M("MULTIPLY", wav.outputs["Fac"], 0.18)), b.inputs["Roughness"])
    housing = mat("SlicerHousing", bc.get("housing", [0.86, 0.85, 0.8]), 0.0, 0.25)
    dark = mat("SlicerHub", [0.08, 0.08, 0.09], 0.6, 0.35)
    red = mat("SlicerDial", [0.75, 0.04, 0.03], 0.0, 0.3)
    disc = part("SlicerBlade", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=128, radius1=R, radius2=R,
                                                                 depth=bc.get("thickness", 0.0016)),
                steel, (0.0, 0.0, R), (0.0, math.radians(90), 0.0))
    part("SlicerHub", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.016, radius2=0.016,
                                                       depth=0.012), dark, (-0.006, 0.0, R), (0.0, math.radians(90), 0.0))
    side = bc.get("housing_side", -1)
    # 12 Dec stills 1: a housing as big as the blade hid the fruit at frame 0; "housing_scale" shrinks it to a
    # motor block round the hub and "housing_lift" raises it above the disc's centre (both 1 / 0 = as before)
    hs, hl = bc.get("housing_scale", 1.0), bc.get("housing_lift", 0.0)
    part("SlicerHousing", lambda bm: bmesh.ops.create_cube(bm, size=1.0), housing,
         (side * (0.01 + 0.025 * hs), 0.0, R * (1.05 + hl))).scale = (0.05 * hs, R * 1.7 * hs, R * 1.5 * hs)
    part("SlicerDial", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.008, radius2=0.008,
                                                        depth=0.004), red,
         (side * (0.011 + 0.05 * hs), 0.03 * hs, R * (1.05 + hl + 0.4 * hs)), (0.0, math.radians(90), 0.0))
    # (no spin keys: the disc and its brushed rings are round, so turning it changes nothing on screen;
    # the speed reads from the slices and the counter)
    print(f"[rounds] circular blade: {2 * R * 100:.0f} cm disc with motor housing in place of the knife", flush=True)


def _materials_M(nt, *a):
    return materials._M(nt, *a)


def _png_complete(path):
    """True if a saved frame is whole: a PNG ends with an IEND block, so a file cut off by a
    crash or restart doesn't have one. Half-written frames are deleted so they get rendered again."""
    if not os.path.isfile(path):
        return False
    try:
        with open(path, "rb") as fh:
            head = fh.read(8)
            fh.seek(-12, 2)
            ok = head == b"\x89PNG\r\n\x1a\n" and b"IEND" in fh.read()
    except OSError:
        ok = False
    if not ok:
        os.remove(path)
        print(f"[render] resume: deleted half-written frame {os.path.basename(path)}", flush=True)
    return ok


# ---------------------------------------------------------------- main
def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe")
    ap.add_argument("--rounds", default="1,2")
    ap.add_argument("--heaps", default="")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--samples", type=int)
    ap.add_argument("--frames")
    ap.add_argument("--stills")
    ap.add_argument("--out")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--keep-frames", action="store_true")
    # --resume: after a crash or restart, keep the frames already saved and render only the rest
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args(argv)

    recipe = json.load(open(args.recipe))
    import realism_profiles                # reusable realism presets (21 Dec 2026): opt-in "realism_profile"
    realism_profiles.apply(recipe)
    name = os.path.splitext(os.path.basename(args.recipe))[0]
    out_dir = os.path.abspath(args.out or os.path.join(PROJECT, "output", "previews", name))
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    size = tuple(recipe["object"]["size"])
    roundness = recipe["object"].get("roundness", 0.3)
    materials.prepare_papaya4(recipe, size)        # papaya pilot4 (PR #2): opt-in, "papaya4": true only
    SHAPE["nx"] = 2.0 / recipe["object"]["roundness_x"] if recipe["object"].get("roundness_x") else None
    SHAPE["egg"] = recipe["object"].get("egg")
    SHAPE["taper"] = recipe["object"].get("taper_z")
    SHAPE["nz"] = 2.0 / recipe["object"]["roundness_z"] if recipe["object"].get("roundness_z") else None
    import silhouette as _silmod
    SHAPE["sil"] = recipe["object"].get("shape") in _silmod.SHAPES
    if SHAPE["sil"]:
        _silmod.use(recipe["object"]["shape"])
    FLAT_SKIN["fn"] = None
    if SHAPE["sil"]:
        import silhouette
        _H = recipe["object"]["size"][2]

        def _sil_normals(V, H=_H):
            # the rim is a half circle round the inset outline (depth R = H / 2): the normal points
            # from that circle's centre line out to the point; on the flat caps straight up or down
            # (gummy bear, 1 Dec 2026: a half ellipse reaching "rim_r" in, H / 2 high)
            R = H / 2
            Rr = silhouette.ACTIVE.get("rim_r", R)
            d = -silhouette.sdf(V[:, 0], V[:, 1])
            gx, gy = silhouette.grad(V[:, 0], V[:, 1])
            out = np.clip(Rr - d, 0.0, None) / (Rr * Rr)
            N = np.column_stack([gx * out, gy * out, (V[:, 2] - H / 2) / (R * R)])
            cap = d >= Rr - 1e-6
            N[cap] = np.column_stack([np.zeros(cap.sum()), np.zeros(cap.sum()), np.sign(V[cap, 2] - H / 2)])
            return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
        FLAT_SKIN["fn"] = _sil_normals
    FLAT_SKIN["on"] = recipe["object"].get("shape") in objects.MESH_SHAPES
    ROUND_SKIN["on"] = recipe["object"].get("shape") in objects.SMOOTH_MESH_SHAPES
    FLAT_MARKS["on"] = bool(recipe.get("flat_cut_marks"))
    so = recipe.get("score_open")
    SCORE_OPEN["on"] = bool(so)
    if so:
        layers = recipe["material"].get("inside", {}).get("layers") or []
        default = (layers[1] if len(layers) > 1 else layers[0])["color"] if layers else \
            recipe["material"].get("powder_colors", [[0.8, 0.8, 0.8]])[0]
        SCORE_OPEN["color"] = (so.get("color") if isinstance(so, dict) else None) or default
        SCORE_OPEN["width_x"] = (so.get("width_x") if isinstance(so, dict) else None) or 2.2
        SCORE_OPEN["band_cover"] = (so.get("band_cover") if isinstance(so, dict) else None) or 0.8
    X, W, H = size
    plan = rounds_plan.plan(recipe, FPS)
    wanted = [int(r) for r in args.rounds.split(",") if r]
    rounds = [rd for rd in plan if rd["round"] in wanted]
    # camera: fixed, about 45 degrees looking down, close
    cs = recipe.get("camera", {})
    cam, aim = bpy.data.objects["Camera"], bpy.data.objects["CameraAim"]
    yaw, elev = math.radians(cs.get("yaw_deg", 12)), math.radians(cs.get("elevation_deg", 45))
    dist = cs.get("width_cm", 17) / 100 / (36 * (1080 / 1920) / cam.data.lens)
    aim.location = (cs.get("aim_x_cm", 0) / 100, 0, cs.get("aim_z_cm", 1.2) / 100)
    cam.location = (aim.location.x + dist * math.cos(elev) * math.sin(yaw),
                    aim.location.y - dist * math.cos(elev) * math.cos(yaw),
                    aim.location.z + dist * math.sin(elev))
    cam.animation_data_clear()
    aim.animation_data_clear()
    pb = cs.get("pull_back")
    if pb:
        # the one slow planned camera move (CLAUDE.md section 5), 22 Nov 2026: the video opens
        # close (the object fills most of the frame on frame 0, the thumbnail), then eases back
        # along the same line of sight, before anything falls, so the heaps fit for the rest of
        # the video. Same angle and lighting throughout.
        f0, f1 = pb["frames"]
        d1 = pb["to_width_cm"] / 100 / (36 * (1080 / 1920) / cam.data.lens)
        # optional pan in the same move (23 Nov 2026): camera and aim slide together along x, so
        # the angle never changes; round objects' heaps lie right of centre (pieces tip right)
        pan = pb.get("to_aim_x_cm", cs.get("aim_x_cm", 0)) / 100 - aim.location.x
        start, ax0 = cam.location.copy(), aim.location.x
        for f, dd, px in ((f0, dist, 0.0), (f1, d1, pan)):
            cam.location = (ax0 + px + dd * math.cos(elev) * math.sin(yaw),
                            aim.location.y - dd * math.cos(elev) * math.cos(yaw),
                            aim.location.z + dd * math.sin(elev))
            cam.keyframe_insert("location", frame=f)
            if pan:
                aim.location.x = ax0 + px
                aim.keyframe_insert("location", frame=f)
        import animate
        for ob in (cam, aim):
            if ob.animation_data and ob.animation_data.action:
                for fc in animate._fcurves(ob.animation_data.action):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "SINE"
                        kp.easing = "EASE_IN_OUT"
        cam.location, aim.location.x = start, ax0

    if not rounds:                      # heaps only (e.g. --rounds "" --heaps 4,5,6)
        import powder
        for rn in [int(x) for x in args.heaps.split(",") if x]:
            rd = next(x for x in plan if x["round"] == rn)
            powder.render_heap(scene, recipe, rd, size, out_dir, args.preview, args.samples)
        return

    # play the selected rounds back to back from frame 1
    prev_end = 0
    for rd in rounds:
        d = rd["start"] - (prev_end + 1)
        for c in rd["cut_list"]:
            c["frame"] -= d
        rd["start"] -= d
        rd["end"] -= d
        rd["collapse_start"] -= d
        rd["fall_start"] -= d
        for key in ("burst", "loop_start"):          # v5
            if key in rd:
                rd[key] -= d
        prev_end = rd["end"]
    total_frames = rounds[-1]["end"]
    scene.frame_start, scene.frame_end = 1, total_frames

    # the bar (one shared mesh, never shown itself) and the materials
    bar = objects.build(recipe["object"], "Bar")
    BV = np.array([v.co[:] for v in bar.data.vertices])
    reach = (2 * np.abs(BV[:, 0]).max(), 2 * np.abs(BV[:, 1]).max(), BV[:, 2].max())   # real extent, details included
    FLAT_SKIN["kd"] = None
    if recipe["object"].get("shape") in getattr(objects, "SMOOTH_MESH_SHAPES", ()):
        from mathutils.kdtree import KDTree
        kd = KDTree(len(BV))
        for i, co in enumerate(BV):
            kd.insert(co, i)
        kd.balance()
        FLAT_SKIN["kd"] = kd
        FLAT_SKIN["normals"] = np.array([v.normal[:] for v in bar.data.vertices])
    coll = bpy.data.collections["SUBJECT"]
    inside_half = (X / 2 * recipe["material"]["inside"].get("along_x", 3.0), W / 2, H / 2)
    built = {}
    powder_rounds = {}
    import powder
    import powder_round
    for rd in rounds:
        t = time.perf_counter()
        if rd["look"] in powder.LOOKS:         # grain and powder rounds: drawn, not real cubes
            powder_rounds[rd["round"]] = powder_round.PowderRound(scene, recipe, rd, size, coll,
                                                                  lines_material, skin_normals,
                                                                  set_cut_lines=set_cut_lines)
            print(f"[rounds] round {rd['round']}: bar, heap and grains set up in "
                  f"{time.perf_counter() - t:.0f} s", flush=True)
            continue
        # v5 review 3: a round can show coarser cubes than it cuts (the 250 round: 250 knife cuts and
        # their count, cubes on an 80-cut grid so they read on a phone); pieces and physics use that grid
        rdv = {**rd, **rd["visual"]} if rd.get("visual") else rd
        pieces = build_pieces(bar.data, rdv, size)
        outer = lines_material(f"R{rd['round']}_Skin", recipe["material"]["outer"], rd, size)
        inside = materials.inside_from_recipe(f"R{rd['round']}_Inside", recipe["material"]["inside"],
                                              inside_half, (0, 0, H / 2))
        crumbly = recipe["material"].get("crumbly")
        if crumbly:
            crumbly_edges(inside, rd, size, crumbly)
        obj, rest, pid = join_pieces(f"Round{rd['round']}", pieces, size, roundness, outer, inside, coll)
        centres = np.array([p["verts"].mean(axis=0) for p in pieces])
        n_real = len(pieces)
        print(f"[rounds] round {rd['round']}: {n_real} real pieces built in "
              f"{time.perf_counter() - t:.0f} s (plan says {rd['cubes_final']})", flush=True)
        if n_real != rd["cubes_final"] and not rd.get("visual"):
            # the plan's count comes from the exact shape; the mesh is a close approximation.
            # The counter must match what is on screen, so the real pieces win.
            print(f"[rounds] note: round {rd['round']} counter uses the {n_real} real pieces", flush=True)
            per_slab = [sum(1 for p in pieces if p["slab"] == k) for k in range(rd["cross"] + 1)]
            rd["slab_cubes"] = per_slab
            rd["cubes_after_cross"] = [sum(per_slab[:i]) + (per_slab[-1] if i == rd["cross"] else 0)
                                       for i in range(1, rd["cross"] + 1)]
            rd["cubes_final"] = n_real
        if not rd.get("visual"):
            rd["real_pieces"] = n_real
        else:
            rd["shown_pieces"] = n_real
        pos, rot = simulate_fall(pieces, centres, rdv, size, os.path.join(PROJECT, "output", "cache"))
        built[rd["round"]] = {"obj": obj, "rest": rest, "pid": pid, "pieces": pieces,
                              "centres": centres, "pos": pos, "rot": rot}
        cr = recipe["material"].get("crumbs")
        if cr:
            # granular materials (kinetic sand): as each row lands, a few tiny crumbs break
            # off and lie on the board around its cubes (22 Nov 2026)
            rng = np.random.default_rng(5 + rd["round"])
            rel = _release_plan(rd, pieces)
            cell = min(rd["cell_mm"]) / 1000
            grain = cell * cr.get("size", 0.2)
            P, F = [], []
            for i in np.nonzero(rng.random(len(pieces)) < cr.get("share", 0.08))[0]:
                for _ in range(cr.get("per_cube", 2)):
                    a, d = rng.uniform(0, 2 * math.pi), cell * rng.uniform(0.55, 1.15)
                    P.append((pos[i, -1, 0] + d * math.cos(a), pos[i, -1, 1] + d * math.sin(a), grain * 0.45))
                    F.append(rel[i][0] + 8)                       # about when its row has landed
            n = len(P)
            cmat = powder.powder_material(f"CrumbMat{rd['round']}", recipe, grain, powder.look_for(rd, recipe),
                                          use_instancer=True)
            cobj = powder_round._points_object(f"Crumbs{rd['round']}", grain, cmat, coll, shape="grain")
            built[rd["round"]]["crumbs"] = (cobj, np.array(P), np.array(F), rng.uniform(0, 6.28, (n, 3)),
                                            rng.uniform(0.6, 1.3, n), rng.random(n))
        if crumbly:
            # once a cube has landed, its corners settle a little out of true (over 6 frames,
            # so nothing pops): soft sand, not machined blocks
            rng2 = np.random.default_rng(9 + rd["round"])
            cell = min(rd["cell_mm"]) / 1000
            # a smooth, gentle warp per cube (a few long waves across it), never point by point:
            # moving each point on its own made rounded faces spiky (first try)
            rel0 = (rest - centres[pid]) / cell
            npc = len(pieces)
            jit = np.zeros_like(rest)
            for _ in range(3):
                w = rng2.normal(0, 2.2, (npc, 3, 3))           # wave directions, per cube and axis
                ph = rng2.uniform(0, 2 * math.pi, (npc, 3))
                amp = rng2.normal(0, crumbly.get("jitter", 0.045) * cell / 1.7, (npc, 3))
                arg = np.einsum("nj,naj->na", rel0, w[pid]) + ph[pid]
                jit += amp[pid] * np.sin(arg)
            land = np.array([r[0] for r in _release_plan(rd, pieces)], dtype=float) + 4
            built[rd["round"]]["jit"] = (jit, land)
            print(f"[rounds] round {rd['round']}: {n} crumbs", flush=True)
    bpy.data.objects.remove(bar)

    knife = bpy.data.objects["Knife"]
    if recipe.get("blade") == "circular":
        _circular_blade(knife, recipe)
    SCRAPE["tilt_deg"], SCRAPE["lift"] = scrape_tilt(knife)
    KNIFE_START.clear()
    KNIFE_START.update(recipe.get("camera", {}).get("knife_start", {}))
    # SCHEDULE.md quality bar (28 Nov 2026): on frame 0 the knife's edge rests on the object,
    # sharp (no motion blur), instead of a blurred blade coming down over it ("frame0_rest")
    global V5_KNIFE_Z1
    V5_KNIFE_Z1 = recipe.get("frame0_rest", {}).get("z", 0.97) if recipe.get("frame0_rest") else 0.8
    knife_keys(knife, rounds, size, roundness)
    V5_SPOT["on"] = (str(recipe.get("template", "v4")).startswith(("v5", "v6"))
                     and recipe.get("lighting", {}).get("style") == "spot")
    import realism                         # photoreal pass (12 Dec 2026, chat Claude 23:20), recipes with "realism"
    realism.tune_lighting(recipe)
    if recipe.get("lighting"):            # lighting test variants only (26 Nov 2026, lighting.py)
        import lighting
        lighting.apply(scene, recipe["lighting"], size, first_cut=rounds[0]["cut_list"][0]["frame"],
                       cam_width_cm=recipe.get("camera", {}).get("width_cm"))
    if recipe.get("board"):
        _board_look(recipe["board"])
    realism.apply(scene, recipe)
    import scans                           # real photo-scanned textures (14 Dec 2026, chat Claude 23:30)
    scans.apply(scene, recipe)
    if recipe.get("papaya4") is True and recipe.get("p4_light"):
        materials.papaya4_lights(recipe["p4_light"])   # papaya w1 (20 Dec): opt-in light colour / strength
    if recipe.get("light_tweaks"):                     # the same for any object (21 Dec, realism profiles)
        materials.papaya4_lights(recipe["light_tweaks"])
    fc_cam = recipe.get("finale_camera")
    # the LAST powder round (9 Dec 2026: the 60 s test has a 1,000 powder round before the 10K finale)
    fin = next((r for r in reversed(rounds) if r.get("look") == "powder" and "burst" in r), None)
    if fc_cam and fin and cam.animation_data and cam.animation_data.action:
        # v5 review (28 Nov 2026): the camera eases in closer for the slump, along the same line of
        # sight, then the loop (below) takes it back out to the frame-1 framing
        import animate
        b0 = fin["burst"]
        f_in0 = max(fin["start"], b0 - 12)          # (v6.2: never before the round starts)
        f_in1 = f_in0 + round(fc_cam.get("in_s", 1.0) * FPS)
        for ob in (cam, aim):
            scene.frame_set(f_in0)
            ob.keyframe_insert("location", frame=f_in0)
        scene.frame_set(f_in0)
        d_now = (cam.location - aim.location).length
        d_new = fc_cam["width_cm"] / 100 / (36 * (1080 / 1920) / cam.data.lens)
        a_new = aim.location.copy()
        a_new.z = fc_cam.get("aim_z_cm", a_new.z * 100) / 100
        a_new.x = fc_cam.get("aim_x_cm", 0.0) / 100
        dirv = (cam.location - aim.location).normalized()
        aim.location = a_new
        cam.location = a_new + dirv * d_new
        cam.keyframe_insert("location", frame=f_in1)
        aim.keyframe_insert("location", frame=f_in1)
        for ob in (cam, aim):
            for fcv in animate._fcurves(ob.animation_data.action):
                for kp in fcv.keyframe_points:
                    kp.interpolation = "SINE"
                    kp.easing = "EASE_IN_OUT"
        scene.frame_set(1)
    flecks = _flecks_setup(rounds, size, roundness, coll, recipe) if str(recipe.get("template", "v4")).startswith(("v5", "v6")) else None
    if str(recipe.get("template", "v4")).startswith(("v5", "v6")) and cam.animation_data and cam.animation_data.action:
        _v5_camera_breathing(scene, cam, aim, rounds)
    r1 = rounds[0] if rounds else None
    if (r1 and r1.get("release") == "halves" and RB_HALVES and r1["round"] in built
            and cam.animation_data and cam.animation_data.action):
        _frame_halves(scene, cam, aim, r1, built[r1["round"]])
    loop_rd = rounds[-1] if rounds[-1].get("loop_start") and rounds[0].get("cut_in_frame0") else None
    if loop_rd:
        # v5 loop: the camera eases back in to its frame-1 framing as the object reassembles, and the
        # knife's shadow goes off again as it drops back in (frame 1 has none), so the seam matches
        E, ls = loop_rd["end"], loop_rd["loop_start"]
        for ob in (cam, aim):
            ad = ob.animation_data
            if not (ad and ad.action):
                continue
            scene.frame_set(ls + 8)
            ob.keyframe_insert("location", frame=ls + 8)
            scene.frame_set(1)
            ob.keyframe_insert("location", frame=E - 12)
            import animate
            for fc in animate._fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "SINE"
                    kp.easing = "EASE_IN_OUT"
        scene.frame_set(1)
        if LOOP_KNIFE.get("from"):
            import animate
            for o in bpy.data.objects:
                if o.name.startswith("Knife") and o.animation_data and o.animation_data.action:
                    o.visible_shadow = False
                    o.keyframe_insert("visible_shadow", frame=LOOP_KNIFE["from"])
                    for fc in animate._fcurves(o.animation_data.action):
                        if fc.data_path == "visible_shadow":
                            for kp in fc.keyframe_points:
                                kp.interpolation = "CONSTANT"
    hits = knife_contacts(knife, rounds, size, roundness)
    # v6.2 squeezed lengthwise and flat passes (7 Dec 2026, geode qc): the in-between sub-frame
    # strokes can finish a flat or lengthwise cut a frame before or after its planned frame on a
    # round object. There the knife is a blur, so the plan follows the knife: such a cut moves to
    # the frame the knife really finishes it (one frame at most, order kept), and the counter, the
    # cut log and the sound all come from the moved frame. Anything bigger still stops the run.
    _all = [(rd, c) for rd in rounds for c in rd["cut_list"]]
    if len(hits) == len(_all):
        moved = 0
        for i, ((rd, c), h) in enumerate(zip(_all, hits)):
            if (h != c["frame"] and abs(h - c["frame"]) == 1 and rd.get("lengthwise_s")
                    and c["kind"] in "VH" and rd["start"] <= h <= rd["end"]):
                c["frame"] = h
                moved += 1
        for rd in rounds:
            fr = [c["frame"] for c in rd["cut_list"]]
            if fr != sorted(fr):
                raise RuntimeError(f"round {rd['round']}: moving squeezed-pass cuts to the knife broke their order")
        if moved:
            print(f"[rounds] squeezed passes: {moved} flat/lengthwise cuts moved 1 frame to where the knife finishes them",
                  flush=True)

    # cut log + what the counter shows on every frame
    rows = []
    for f in range(1, total_frames + 1):
        rd = next(r for r in rounds if r["start"] <= f <= r["end"])
        cuts, cubes = rounds_plan.counts_at(rd, f)
        tr = rd["round"] - 1
        if loop_rd and f >= loop_rd["loop_start"] + loop_rd["loop_frames"] - 10:
            tr = 0                                   # the loop's last frames: back to round 1, as on frame 1
        bounce = 1.0
        if rd.get("finale") in ("explode", "pour"):
            # review 3: CUBES lands on its final count with a small scale-bounce (up 18%, settles)
            land = rd["burst"] + rd["burst_frames"] - 1
            a = f - land
            if 0 <= a <= 10 and not (rd.get("loop_start") and f >= rd["loop_start"]):
                bounce = round(1 + 0.18 * math.sin(math.pi * min(1.0, a / 4)) * math.exp(-a / 5)
                               - (0.04 * math.sin(math.pi * (a - 4) / 6) if a > 4 else 0), 3)
        rows.append({"frame": f, "round": rd["round"], "tracker": tr, "cuts": cuts, "cubes": cubes, "cubes_scale": bounce,
                     # RPM mechanic (12 Dec 2026): the top number shows the round's blade speed, not its cuts
                     "cuts_text": f"{rd['rpm']:,}" if rd.get("rpm") else f"{cuts:,}",
                     "cubes_text": rounds_plan.cubes_text(cubes)})
    log = {"recipe": name, "fps": FPS, "rounds": rounds, "knife_hits": hits}
    json.dump(log, open(os.path.join(out_dir, "cutlog.json"), "w"))
    json.dump(rows, open(os.path.join(out_dir, "counter.json"), "w"))

    last_round = plan[-1]["round"]

    def set_frame(f):
        scene.frame_set(f)
        cur = next(r for r in rounds if r["start"] <= f <= r["end"])
        # fast rounds: the knife is motion-blurred (several cuts a second)
        scene.render.use_motion_blur = cur["mean_interval"] < 4
        # very fast rounds (250 and 1,000): a short shutter, so every frame shows a crisp
        # knife in a new place instead of a pale smear (feedback on video #1)
        scene.render.motion_blur_shutter = 0.5 if cur["mean_interval"] >= 2 else 0.1
        lw_end = max((c["frame"] for c in cur["cut_list"] if c["kind"] in "VH"), default=0) if cur.get("lengthwise_s") else 0
        if (cur.get("smear") and cur["start"] <= f <= cur["cut_list"][-1]["frame"] + 3) or f <= lw_end + 2:
            # v6.2: the 10K knife smear: a full-frame shutter over several sub-frame steps, so the
            # extra strokes between frames overlap into one motion-blurred sweep
            scene.render.use_motion_blur = True
            scene.render.motion_blur_shutter = 1.0
            scene.eevee.motion_blur_steps = 6
        elif hasattr(scene.eevee, "motion_blur_steps"):
            scene.eevee.motion_blur_steps = 1
        if loop_rd and (f <= 3 or f >= LOOP_KNIFE.get("from", total_frames + 1)):
            scene.render.use_motion_blur = True         # v5: the knife is moving fast at the seam
            scene.render.motion_blur_shutter = 0.5
        if recipe.get("frame0_rest") and f == 1:
            scene.render.use_motion_blur = False        # frame 0: a sharp knife on a sharp object
        seam = bool(loop_rd and f >= loop_rd["loop_start"] + loop_rd["loop_frames"] - 10)
        if flecks:
            _flecks_set(flecks, f)
        for rn, pr in powder_rounds.items():
            rd = next(r for r in rounds if r["round"] == rn)
            if rd["start"] <= f <= rd["end"] and not seam:
                pr.set(f)
            else:
                pr.hide(True)
        # lighting: the low side light only in the powder rounds. At the very end of the
        # video it eases back to round 1's lighting, so the loop to the start is seamless.
        if cur["round"] in powder_rounds and V5_SPOT["on"]:
            # v5 under the standard spotlight: no low side light on the heap (it lit the whole
            # board outside the pool); the spot alone, the same in every round
            powder.heap_lighting(scene, (0, 0, 0), False)
        elif cur["round"] in powder_rounds:
            t = 1.0
            if cur["round"] == last_round:
                u = min(1.0, (cur["end"] - f) / 30)
                t = u * u * (3 - 2 * u)
            target = (powder_rounds[cur["round"]].light_x, 0, 0)
            powder.light_mix(scene, target, t)
        else:
            powder.heap_lighting(scene, (0, 0, 0), False)
        for rn, b in built.items():
            rd = next(r for r in rounds if r["round"] == rn)
            on = rd["start"] <= f <= rd["end"]
            ff = f
            if seam and rn == rounds[0]["round"]:
                # the loop's last frames show round 1's own object, whole, exactly as on frame 1
                on, ff = True, rd["start"]
            elif seam:
                # ... and nothing else: the v5_cubes finale's heap has flown back together by now
                # (28 Nov 2026: it kept showing, fallen, under the donut in the last 10 frames)
                on = False
            b["obj"].hide_render = b["obj"].hide_viewport = not on
            if "crumbs" in b:
                cobj, P, F, crot, csc, ccol = b["crumbs"]
                vis = (F <= f) if on else np.zeros(len(F), bool)
                powder_round._set_points(cobj, P[vis], crot[vis], csc[vis], ccol[vis])
            if not on:
                continue
            rel = b["rest"] - b["centres"][b["pid"]]
            ls = rd.get("loop_start")
            if ls and ls <= ff and not seam:
                # v5_cubes loop: the cubes' fall plays backwards, so the heap flies back together
                # into the whole object (eased, ending exactly at the rest shape)
                k = min(1.0, (ff - ls + 1) / max(1, rd["loop_frames"] - 10))
                k = k * k * (3 - 2 * k)
                i = int(round((1 - k) * (ls - 1 - rd["fall_start"])))
                R = b["rot"][:, i][b["pid"]]
                co = b["rest"] if i <= 0 else np.einsum("nij,nj->ni", R, rel) + b["pos"][:, i][b["pid"]]
                ff = rd["start"]                                 # and the cut lines are gone
            elif ff < rd["fall_start"]:
                co = b["rest"]
                if "burst" in rd and not seam:
                    j = powder_round.jiggle_amount(rd, f)     # review 3: a small jiggle with every stroke
                    if j:
                        co = co * np.array([1 + j / 2, 1 + j / 2, 1 - j])
            else:
                i = f - rd["fall_start"]
                R = b["rot"][:, i][b["pid"]]
                if "jit" in b:
                    jit, land = b["jit"]
                    k = np.clip((f - land[b["pid"]]) / 6.0, 0, 1)
                    rel = rel + jit * k[:, None]
                co = np.einsum("nij,nj->ni", R, rel) + b["pos"][:, i][b["pid"]]
            set_cut_lines(b["obj"].data.materials[0].node_tree.nodes, rd, ff)
            b["obj"].data.vertices.foreach_set("co", co.ravel())
            b["obj"].data.update()
        if recipe.get("papaya4") is True and recipe.get("p4_dof"):    # pilot4 (PR #2): halving focus only
            materials.papaya4_focus(cam, built.get(cur["round"]), f, cur)

    # ---- checks before rendering
    planned = [c["frame"] for rd in rounds for c in rd["cut_list"]]
    problems = []
    if hits != planned:
        problems.append(f"knife completes {len(hits)} cuts; the plan has {len(planned)}"
                        + (f"; first difference near frame {next((a for a, b in zip(hits, planned) if a != b), '?')}"
                           if len(hits) == len(planned) else ""))
    for rd in rounds:
        if len(rd["cut_list"]) != rd["cuts"]:
            problems.append(f"round {rd['round']} has {len(rd['cut_list'])} cuts, not {rd['cuts']}")
    # the knife never floats above the bar: every frame of the flat passes, plus every frame
    # of a test clip up to its round's cross pass (that pass keeps its lift between strokes)
    extra = range(int(args.frames.split("-")[0]), int(args.frames.split("-")[1]) + 1) if args.frames else None
    gaps = flat_pass_gaps(knife, rounds, size, frames=extra, roundness=roundness)
    def up_to_last_flat_cut(f):
        # the flat pass always; a test clip's lengthwise pass only in the very fast rounds,
        # where the edge comes up only to the top between strokes. In slower rounds the knife
        # lifts between lengthwise strokes like a real hand (23 Nov 2026: the lime's round 1
        # clip was stopped for that, while the full video's check, rightly, allowed it)
        r = next(r for r in rounds if r["start"] <= f <= r["end"])
        if r.get("order") == "cross_led":
            return False
        hs = [c["frame"] for c in r["cut_list"] if c["kind"] == "H"]
        vs = [c["frame"] for c in r["cut_list"] if c["kind"] == "V"]
        if not hs or f > max(hs):
            return False
        return f > max(vs or [0]) or r["mean_interval"] < 2
    gaps = [(f, g) for f, g in gaps if up_to_last_flat_cut(f)]
    print("[rounds] knife height check: " + ("the blade is never above the bar's top on any checked frame"
          if not gaps else f"the blade is above the bar on {len(gaps)} frames, first {gaps[:5]} (frame, mm)"), flush=True)
    # knife position problems get their own list: they go into the qc report, and any of them
    # stops the run before rendering (no point rendering a video that will fail)
    knife_problems = []
    if gaps:
        knife_problems.append(f"knife floats above the object on {len(gaps)} frames (first {gaps[0][0]})")
    detail = None
    if recipe["object"].get("shape") == "television":
        from mathutils.kdtree import KDTree
        up = BV[BV[:, 2] > H + 0.0005]
        kd_e = KDTree(len(up))
        for i, co in enumerate(up):
            kd_e.insert(co, i)
        kd_e.balance()
        detail = (H, kd_e)
    hbad = handle_gaps(knife, rounds, reach, detail)  # the object's real reach (onion neck, lime nubs)
    print("[rounds] knife handle check: " + ("the handle never touches or overhangs the object"
          if not hbad else f"the handle is over or in the object on {len(hbad)} frames, first {hbad[:5]}"), flush=True)
    if hbad:
        knife_problems.append(f"knife handle over or in the object on {len(hbad)} frames (first {hbad[0]})")
    fbad = frame_gaps(knife, rounds, scene, size)
    print("[rounds] knife framing check: " + ("the cut point and the blade stay in frame on every cut"
          if not fbad else f"the blade or cut point leaves the frame on {len(fbad)} cut frames, first {fbad[:5]}"), flush=True)
    if fbad:
        knife_problems.append(f"blade or cut point out of frame on {len(fbad)} cut frames (first {fbad[0]})")
    sbad = scrape_gaps(knife, rounds, scene)
    if any(rounds_plan.scrape_frames(rd) for rd in rounds):
        print("[rounds] knife scrape check: " + (f"the blade lies {SCRAPE['tilt_deg']:.0f} degrees from upright, "
              "edge on the board, nothing in the board" if not sbad else f"problems on {len(sbad)} frames, first {sbad[:3]}"),
              flush=True)
    if sbad:
        knife_problems.append(f"scrape: {sbad[0][1]} on {len(sbad)} frames (first {sbad[0][0]})")
    # the powder stays where it falls: it may only move during the ending scrape (22 Nov 2026)
    powder_check = {"checked": 0, "problems": []}
    for rn, pr in powder_rounds.items():
        bad = pr.stay_problems()
        powder_check["checked"] += 1
        if bad:
            powder_check["problems"].append(f"round {rn}: the powder moves on {len(bad)} frames outside the "
                                            f"scrape (first {bad[0]})")
    if powder_rounds:
        print("[rounds] powder check: " + ("the powder only grows where it falls and moves only during the scrape"
              if not powder_check["problems"] else "; ".join(powder_check["problems"])), flush=True)
    all_problems = problems + knife_problems
    print("[rounds] checks: " + ("knife and plan agree on all "
                                 f"{len(planned)} cuts" if not all_problems else "; ".join(all_problems)), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"), compress=True)
    if knife_problems and not args.no_render:
        raise SystemExit("[rounds] STOPPED before rendering: " + "; ".join(knife_problems)
                         + ". Nothing was rendered. Usually the object is too big for the knife's path "
                         "(keep it under about 9.4 cm long) or its height model ('roundness') doesn't match "
                         "the mesh. Fix the recipe, then run again. scene.blend is saved for inspection.")

    if args.heaps:
        import powder
        for r in [int(x) for x in args.heaps.split(",")]:
            rd = next(x for x in plan if x["round"] == r)
            powder.render_heap(scene, recipe, rd, size, out_dir, args.preview, args.samples)

    if args.no_render or (args.heaps and not args.rounds):
        return
    r = scene.render
    r.resolution_percentage = 50 if args.preview else 100
    # 24 samples: no visible difference from 32 (checked 21 Nov 2026), about 25% faster
    scene.eevee.taa_render_samples = args.samples or (8 if args.preview else 24)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    # light compression: level 90 took 4.4 s per frame to save, level 15 almost nothing.
    # Level 50 saves just as fast and makes frames about 12% smaller (measured 23 Nov 2026:
    # 1.67 MB vs 1.9 MB), which matters for the disk rule (a full video's frames peak at about 4 GB).
    r.image_settings.compression = 50
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    if args.stills:
        # a frame number ending in "c" (e.g. 150c) is a close-up: the camera moves in on the
        # bar's freshest cross-cut face at that frame (material previews, 22 Nov 2026)
        home = (cam.location.copy(), aim.location.copy(), cam.data.lens)
        cam_action = cam.animation_data.action if cam.animation_data else None
        aim_action = aim.animation_data.action if aim.animation_data else None
        for item in args.stills.split(","):
            close = item.endswith("c")
            top = item.endswith("t")     # "1t": close-up of the top of the object (stem, navel), same view direction
            end = item.endswith("e")     # "1e": close-up of the +X end (stem end of a lying fruit)
            f = int(item.rstrip("cte"))
            cam.location, aim.location, cam.data.lens = home[0].copy(), home[1].copy(), home[2]
            if cam.animation_data:                 # a planned pull-back: the close-up holds still
                cam.animation_data.action = cam_action if not close else None
            if aim.animation_data:
                aim.animation_data.action = aim_action if not close else None
            if close:
                done = [c for rd in rounds for c in rd["cut_list"] if c["kind"] == "X" and c["frame"] <= f
                        and rd["start"] <= f <= rd["end"]]
                fx = done[-1]["pos"] if done else X / 2
                # aim just past the cut face, at the freed cubes' side, from the front right
                ax, az = fx + 0.006, H * 0.35
                aim.location = (ax, 0, az)
                d, cy, ce = 0.14, math.radians(40), math.radians(30)
                cam.location = (ax + d * math.cos(ce) * math.sin(cy), -d * math.cos(ce) * math.cos(cy),
                                az + d * math.sin(ce))
            if top or end:
                if cam.animation_data:
                    cam.animation_data.action = None
                if aim.animation_data:
                    aim.animation_data.action = None
                ax, az = (0.0, H * 0.97) if top else (X / 2, H / 2)
                aim.location = (ax, 0.0, az)
                d, cy, ce = (0.075, math.radians(12), math.radians(45)) if top else (0.08, math.radians(60), math.radians(25))
                cam.location = (ax + d * math.cos(ce) * math.sin(cy), -d * math.cos(ce) * math.cos(cy), az + d * math.sin(ce))
            bpy.context.view_layer.update()
            set_frame(f)
            if os.environ.get("STILL_HOOK"):
                # opt-in hero-still hook (19 Dec 2026, papaya photoreal gate): the hook renders its own
                # A/B/Cycles stills of this exact settled frame; nothing else in the pipeline changes
                import importlib
                importlib.import_module(os.environ["STILL_HOOK"]).run(scene, f, out_dir, recipe)
                continue
            r.filepath = os.path.join(out_dir, f"still_{f:04d}{'c' if close else 't' if top else 'e' if end else ''}.png")
            bpy.ops.render.render(write_still=True)
        cam.location, aim.location, cam.data.lens = home
        if cam.animation_data:
            cam.animation_data.action = cam_action
        if aim.animation_data:
            aim.animation_data.action = aim_action
        print(f"[rounds] stills saved in {out_dir}", flush=True)
        return
    a, b = (1, total_frames)
    if args.frames:
        a, b = (int(x) for x in args.frames.split("-"))
    t = time.perf_counter()
    done = 0
    if args.resume:
        kept = [f for f in range(a, b + 1) if _png_complete(os.path.join(frames_dir, f"f_{f:04d}.png"))]
        print(f"[render] resume: {len(kept)} complete frames kept, {b - a + 1 - len(kept)} to render", flush=True)
        kept = set(kept)
    for f in range(a, b + 1):
        path = os.path.join(frames_dir, f"f_{f:04d}.png")
        if args.resume and f in kept:
            continue
        set_frame(f)
        r.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 30 == 0:
            el = time.perf_counter() - t
            print(f"[render] {f - a + 1}/{b - a + 1} frames ({done} this run), {el / done:.2f} s per frame", flush=True)
    render_s = time.perf_counter() - t
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    w_px = round(1080 * r.resolution_percentage / 100)
    h_px = round(1920 * r.resolution_percentage / 100)
    audio_log = finish.make_video_counter(frames_dir, a, b, FPS, w_px, h_px, rows, mp4,
                                          audio=(rounds, recipe.get("sound_profile", "soft"),
                                                 recipe.get("flat_cut_sound")),
                                          overlay=({"tracker": recipe.get("tracker"),
                                                    "requested_by": recipe.get("requested_by"),
                                                    "light_bg": recipe.get("overlay_light_bg", False),
                                                    "counter_labels": recipe.get("counter_labels"),
                                                    "clean": recipe.get("clean", False),
                                                    "end_card": recipe.get("end_card", False),
                                                    "freeze_card_frames": (round(recipe["freeze_s"] * FPS)
                                                                           if recipe.get("freeze_s") else None),
                                                    "end_card_requested_by": recipe.get("end_card_requested_by"),
                                                    "next_object": recipe.get("next_object")}
                                                   if str(recipe.get("template", "v4")).startswith(("v5", "v6")) else None))
    if recipe.get("overlay_layer"):           # seedance test (12 Dec 2026): the overlay alone, transparent
        ov = {"tracker": recipe.get("tracker"), "light_bg": recipe.get("overlay_light_bg", False),
              "counter_labels": recipe.get("counter_labels"), "clean": False}
        finish.make_video_counter(frames_dir, a, b, FPS, w_px, h_px, rows, mp4, overlay=ov,
                                  alpha_dir=os.path.join(out_dir, "overlay"))
    if audio_log and audio_log.get("soundtrack") and os.path.exists(audio_log["soundtrack"]):
        import audio_mix                       # 28 Nov 2026: the mp4 itself under -1 dBTP after AAC
        audio_log["delivery_trim_db"] = audio_mix.fit_delivered(mp4, audio_log["soundtrack"])
        print(f"[audio] mp4 true peak trim: {audio_log['delivery_trim_db']} dB", flush=True)
    json.dump(audio_log, open(os.path.join(out_dir, "audio_log.json"), "w"), indent=1)

    # ---- qc for this test (frames must be checked before they are deleted)
    import qc_rounds
    report = qc_rounds.check(out_dir, rounds, rows, hits, frames_dir, a, b, mp4, full=not args.preview,
                             audio_log=audio_log, whole_video=len(rounds) == len(plan),
                             knife_problems=knife_problems,
                             powder=powder_check if powder_rounds else {"checked": 0, "problems": []})
    timing = {"render_s": round(render_s, 1), "s_per_frame": round(render_s / max(done, 1), 2),
              "frames": b - a + 1, "frames_rendered_this_run": done, "samples": scene.eevee.taa_render_samples,
              "total_s": round(time.perf_counter() - T0, 1), "qc_passed": report["passed"]}
    json.dump(timing, open(os.path.join(out_dir, "timing.json"), "w"), indent=2)
    print(f"[rounds] timing: {timing}", flush=True)
    if not args.keep_frames:
        shutil.rmtree(frames_dir)
        print("[rounds] frame images deleted; the MP4 is kept", flush=True)
    return {"passed": report["passed"], "out_dir": out_dir, "mp4": mp4, "name": name}


if __name__ == "__main__":
    main()
