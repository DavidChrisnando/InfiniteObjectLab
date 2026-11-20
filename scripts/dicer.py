"""
Dicer, Stage 2: dices the settled pile of slices where it lies, up to exactly
1,000 knife strokes in total. Everything is planned before rendering.

COUNTING RULE (see DECISIONS.md): 1 CUT = 1 knife stroke. CUTS goes up on the frame
the blade reaches the board. PIECES = the exact number of pieces on screen: a stroke
through several pieces splits each of them, a stroke that lands in an existing gap
splits nothing. The animation never has more than one stroke per frame.

This file plans the "story": the cutting at a natural pace (several minutes long).
timeline.py later picks which moments the 1-minute video shows in real time and
which it fast-forwards through.

Stroke types, in order:
  1. STRIPS: the knife turns 90 degrees and draws along the whole pile (a pull cut),
     front to back. The blade severs the slices one after another as its heel passes.
  2. CHOPS: the knife turns back and chops across the pile, in passes that alternate
     direction. Each pass halves the spacing until pieces reach `min_spacing_mm`;
     after that the knife keeps chopping through the gaps (more strokes, no new pieces),
     until the total reaches the target exactly.
After every split, everything on the far side of the blade eases away together by a
fraction of a millimetre, so the cuts show and pieces never pass through each other.

Recipe settings (under "dice"):
    target            total strokes at the end, including slicing (default 1000)
    strip_cuts        lengthwise strokes (default 8)
    strip_frames      frames for the knife to draw along the pile (default 22)
    chop_interval     frames between chops at the natural pace (default 7)
    first_spacing_mm  spacing of the first chop pass (default 24)
    min_spacing_mm    smallest spacing between chops (default 3)
    gap_mm            how far pieces separate after a lengthwise cut (default 0.8)
    chop_gap_mm       how far pieces separate after a chop (default: same as gap_mm).
                      Keep it small: every chop line adds it to the pile's length.
"""

import bpy
import bmesh
import math

MARGIN = 0.0004   # the blade must be at least 0.4 mm inside a piece to split it


class P:
    """One piece. Mesh is in pile coordinates; (ox, oy) is how far it has moved since."""
    __slots__ = ("obj", "mesh", "xmin", "xmax", "ymin", "ymax", "ox", "oy", "keys", "birth")

    def __init__(self, obj, birth, ox=0.0, oy=0.0):
        self.obj, self.mesh, self.birth = obj, obj.data, birth
        xs = [v.co.x for v in obj.data.vertices]
        ys = [v.co.y for v in obj.data.vertices]
        self.xmin, self.xmax, self.ymin, self.ymax = min(xs), max(xs), min(ys), max(ys)
        self.ox, self.oy = ox, oy
        self.keys = [(birth, ox, oy)]

    def crosses(self, axis, world_value):
        lo, hi = (self.xmin, self.xmax) if axis == 0 else (self.ymin, self.ymax)
        v = world_value - (self.ox if axis == 0 else self.oy)
        return lo + MARGIN < v < hi - MARGIN


def _half(mesh, axis, value, keep_positive, name):
    """One side of a plane cut, with the opening filled by a solid inside face."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    co, no = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    co[axis], no[axis] = value, 1.0
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                           clear_inner=keep_positive, clear_outer=not keep_positive)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
            f.material_index = 1
            f.smooth = False
            for e in f.edges:
                e.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mesh.materials:
        out.materials.append(m)
    return out


class Dicer:
    def __init__(self, collection):
        self.coll = collection
        self.live, self.dead = [], []
        self.made = 0
        self.piece_events = {}   # frame -> pieces added on that frame

    def add_from_stage1(self, objs, swap_frame):
        for o in objs:
            me = o.data.copy()
            me.transform(o.matrix_world)
            n = bpy.data.objects.new(f"D_{len(self.live):04d}", me)
            self.coll.objects.link(n)
            self.live.append(P(n, swap_frame))

    def split(self, p, axis, world_value, frame):
        v = world_value - (p.ox if axis == 0 else p.oy)
        kids = []
        for positive in (False, True):
            self.made += 1
            me = _half(p.mesh, axis, v, positive, f"D_{self.made:05d}")
            o = bpy.data.objects.new(me.name, me)
            self.coll.objects.link(o)
            o.location = (p.ox, p.oy, 0.0)
            kids.append(P(o, frame, p.ox, p.oy))
        self.live.remove(p)
        self.dead.append((p, frame))
        self.live.extend(kids)
        self.piece_events[frame] = self.piece_events.get(frame, 0) + 1
        return kids

    def shift(self, pieces, dx, dy, frame, ease):
        for p in pieces:
            p.keys.append((frame, p.ox, p.oy))
            p.ox += dx
            p.oy += dy
            p.keys.append((frame + ease, p.ox, p.oy))

    def write_keys(self):
        for p, death in self.dead:
            _visibility(p.obj, p.birth, death)
            _offset_keys(p.obj, [k for k in p.keys if k[0] <= death])
        for p in self.live:
            _visibility(p.obj, p.birth, None)
            _offset_keys(p.obj, p.keys)


def _visibility(obj, start, end):
    for f, hidden in [(0, True), (start, False)] + ([(end, True)] if end is not None else []):
        obj.hide_render = obj.hide_viewport = hidden
        obj.keyframe_insert("hide_render", frame=f)
        obj.keyframe_insert("hide_viewport", frame=f)


def _offset_keys(obj, keys):
    for f, ox, oy in sorted(keys):
        obj.location = (ox, oy, 0.0)
        obj.keyframe_insert("location", frame=f)


def _chop_positions(xmin, xmax, first, smallest):
    """Chop passes: each pass adds positions halfway between the previous ones,
    until the spacing reaches `smallest`. Returns (list of passes, all positions)."""
    passes, used = [], set()
    n = max(1, round((xmax - xmin) / first))
    spacing = (xmax - xmin) / (n + 1)
    level = [round(xmin + spacing * (k + 1), 6) for k in range(n)]
    passes.append(level)
    used.update(level)
    while spacing / 2 >= smallest:
        spacing /= 2
        new = [round(xmin + spacing * k, 6) for k in range(1, int((xmax - xmin) / spacing) + 1)]
        new = [x for x in new if x not in used and xmin + 0.001 < x < xmax - 0.001]
        if not new:
            break
        passes.append(new)
        used.update(new)
    return passes, sorted(used)


# ----------------------------------------------------------------------------
def plan(scene, pile_objs, knife, collection, start_frame, pile_top, d, strokes_before):
    """Runs Stage 2. Returns the strokes, the piece events and a few facts for framing.
    Knife keys are added directly. strokes_before: knife strokes made in Stage 1."""
    target = d.get("target", 1000)
    gap = d.get("gap_mm", 0.8) / 1000.0
    dz = Dicer(collection)
    scene.frame_set(start_frame)
    dz.add_from_stage1(pile_objs, start_frame)
    for o in pile_objs:                      # hide the Stage 1 copies from the swap frame
        o.hide_render = o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=start_frame)
        o.keyframe_insert("hide_viewport", frame=start_frame)

    xmin, xmax = min(p.xmin for p in dz.live), max(p.xmax for p in dz.live)
    ymin, ymax = min(p.ymin for p in dz.live), max(p.ymax for p in dz.live)
    heel = max(v.co.y for v in knife.data.vertices)   # heel distance from the knife's origin
    lift = pile_top + 0.012
    y_home = knife.location.y
    keys = [(start_frame - 4, knife.location.x, y_home, pile_top + 0.45, 0.0)]  # (frame, x, y, z, rot_z)
    strokes = []

    # ---- 1. strips: pull cuts along the pile, front to back ----
    n = d.get("strip_cuts", 8)
    T = d.get("strip_frames", 22)
    f = start_frame + 16
    keys.append((f - 10, xmin - heel - 0.01, ymin, pile_top + 0.20, -math.pi / 2))
    for i in range(n):
        y = ymin + (i + 1) * (ymax - ymin) / (n + 1) + i * gap
        heel_start, heel_end = xmin - 0.006, xmax + 0.006
        x0, x1 = heel_start - heel, heel_end - heel
        down = f + 6
        keys += [(f, x0, y, lift, -math.pi / 2), (down, x0, y, 0.0, -math.pi / 2),
                 (down + T, x1, y, 0.0, -math.pi / 2), (down + T + 6, x1, y, lift, -math.pi / 2)]
        strokes.append((down, "strip"))
        for p in sorted([p for p in dz.live if p.crosses(1, y)], key=lambda q: q.xmax + q.ox):
            heel_at = (p.xmax + p.ox + MARGIN - heel_start) / (heel_end - heel_start)
            cut_frame = down + max(1, math.ceil(heel_at * T))
            lo, hi = dz.split(p, 1, y, cut_frame)
            dz.shift([hi], 0.0, gap, cut_frame, 4)
        f = down + T + 6 + 4
    y_chop = y_home + n * gap / 2
    keys.append((f + 10, xmax, y_chop, lift + 0.01, 0.0))      # turn back across the pile, above it
    f += 14

    # ---- 2. chops: passes that alternate direction, then chopping through the gaps ----
    passes, all_x = _chop_positions(xmin, xmax, d.get("first_spacing_mm", 24) / 1000.0,
                                     d.get("min_spacing_mm", 3) / 1000.0)
    remaining = target - strokes_before - len(strokes)
    if remaining <= 0:
        raise ValueError("Slicing and strips already use up the target; lower strip_cuts or the slice count.")
    # The knife sweeps back and forth across the pile. It starts with the coarse chop
    # lines; finer lines join the sweep at evenly spaced moments, so new pieces keep
    # appearing all the way to the end. Strokes on lines already cut go through the
    # gaps (they count as cuts, but make no new pieces).
    fine = [x for level in passes[1:] for x in level]
    active = set(passes[0])
    join_at = {round((i + 1) * remaining / (len(fine) + 1)): x for i, x in enumerate(fine)}
    flat, pass_starts = [], [0]
    direction, pos = -1, xmax + 1.0                       # first sweep right to left
    for j in range(remaining):
        if j in join_at:
            active.add(join_at[j])
        ahead = sorted([x for x in active if (x - pos) * direction > 1e-9], key=lambda x: (x - pos) * direction)
        if not ahead:                                     # end of the pile: turn around
            direction = -direction
            pass_starts.append(j)
            ahead = sorted([x for x in active if (x - pos) * direction > 1e-9], key=lambda x: (x - pos) * direction)
        pos = ahead[0]
        flat.append(pos)
    interval = d.get("chop_interval", 7)
    chop_gap = d.get("chop_gap_mm", d.get("gap_mm", 0.8)) / 1000.0
    chop_frames, chops = [], []
    for idx, x in enumerate(flat):
        f += interval
        if idx == 0:
            keys.append((f - 5, x, y_chop, lift + 0.01, 0.0))
        crossed = [p for p in dz.live if p.crosses(0, x)]
        right_side = [p for p in dz.live if p not in crossed and p.xmin + p.ox >= x - MARGIN]
        new_right = [dz.split(p, 0, x, f)[1] for p in crossed]
        if crossed:
            dz.shift(right_side + new_right, chop_gap, 0.0, f, 4)
        keys.append((f, x, y_chop, 0.0, 0.0))
        strokes.append((f, "chop"))
        chop_frames.append(f)
        chops.append((f, x))
    dz.write_keys()
    _knife_keys(knife, keys, chop_frames, pile_top)
    live_x = [(p.xmin + p.ox, p.xmax + p.ox) for p in dz.live]
    return {
        "strokes": strokes,
        "piece_events": dz.piece_events,
        "chop_pass_start_frames": [chop_frames[i] for i in pass_starts],
        "final_extent_x": [min(a for a, _ in live_x), max(b for _, b in live_x)],
        "pieces_final": len(dz.live),
        "objects_made": dz.made,
        "last_stroke_frame": strokes[-1][0],
        "chops": chops,
        "strips_end_frame": chops[0][0] if chops else strokes[-1][0],
    }


def _knife_keys(knife, keys, chop_frames, pile_top):
    """Knife keys for Stage 2. Chops get the same accelerating down-stroke as Stage 1."""
    chop_set = set(chop_frames)
    chop_keys = sorted(k for k in keys if k[0] in chop_set)
    extra = []
    for (f0, x0, y0, _, r0), (f1, x1, *_r) in zip(chop_keys[:-1], chop_keys[1:]):
        T = f1 - f0
        up = pile_top + 0.004 + min(0.015, 0.002 * T)
        extra += [(f0 + T * 0.35, x0, y0, None, r0), (f0 + T * 0.45, None, None, up, r0),
                  (f0 + T * 0.6, x1, y0, None, r0)]
    if chop_keys:
        extra.append((chop_keys[-1][0] + 14, None, None, pile_top + 0.45, 0.0))   # final lift, out of shot
    for f, x, y, z, rz in keys + extra:
        for i, val in ((0, x), (1, y), (2, z)):
            if val is not None:
                knife.location[i] = val
                knife.keyframe_insert("location", index=i, frame=f)
        knife.rotation_euler.z = rz
        knife.keyframe_insert("rotation_euler", index=2, frame=f)
    start = min(k[0] for k in keys)
    import animate
    for fc in animate._fcurves(knife.animation_data.action):
        for kp in fc.keyframe_points:
            if kp.co.x < start - 1:
                continue
            if fc.data_path == "location" and fc.array_index == 2 and kp.co.y > 0.0001:
                kp.interpolation = "QUAD"       # top of a stroke: fall into the cut, accelerating
                kp.easing = "EASE_IN"
            elif fc.data_path == "location" and fc.array_index in (0, 1):
                kp.interpolation = "LINEAR"     # the pull cut moves at a steady speed (cut frames rely on it)
