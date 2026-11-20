"""
Animator: moves the knife, the pieces and the camera, and writes the CUT LOG.

The cut log is the single source of truth. The counter panel and the sounds
are both made from it later, so they can never disagree with the picture.

A cut happens on the frame the knife edge reaches the board (knife z = 0).
That frame is logged; the pieces swap on that same frame and the new slice
starts to tip over, never before the knife arrives.

THE PILE (planned before animating, nothing is simulated):
  Each slice tips away from the block, rolling on its bottom edge, and lands
  leaning on the slice before it. The first slice lies flat; the next ones
  lean progressively less, down to "lean_deg". When a new slice lands, the
  pile is nudged right just enough to make room, so pieces never pass through
  each other. After the last cut, the final end piece tips over too.
  The planner checks every frame for pieces overlapping and reports it.

Recipe settings used (under "cuts"):
    count             how many cuts in Stage 1
    first_cut_frame   frame of the first cut (30 or less: first second)
    slow_cuts         how many slow, readable cuts at the start
    slow_interval     frames between the slow cuts
    fast_start        frames between cuts right after the slow ones
    last_interval     frames between the very last cuts (fastest)
    lean_deg          how far settled slices lean (0 = upright, 90 = flat)
"""

import json
import math


# ----------------------------------------------------------------------------
# timing
# ----------------------------------------------------------------------------
def cut_frames(c):
    """Frame of every cut: a few slow cuts, then steadily faster to the end."""
    n = c["count"]
    slow = c.get("slow_cuts", 4)
    frames = [c["first_cut_frame"]]
    for k in range(1, n):
        if k < slow:
            interval = c.get("slow_interval", 20)
        else:
            t = (k - slow) / max(1, n - 1 - slow)          # 0 .. 1 over the fast section
            a, b = c.get("fast_start", 12), c.get("last_interval", 4)
            interval = a * (b / a) ** t                     # smooth exponential speed-up
        frames.append(frames[-1] + interval)
    return [round(f) for f in frames]


# ----------------------------------------------------------------------------
# 2D geometry (side view: X across, Z up). Pieces are treated as their outline
# seen from the side, which is enough to stop them passing through each other.
# ----------------------------------------------------------------------------
def _hull(points):
    pts = sorted(set((round(x, 6), round(z, 6)) for x, z in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _rot(poly, beta):
    """Tip the outline over to the right by beta radians around its origin."""
    c, s = math.cos(beta), math.sin(beta)
    return [(x * c + z * s, -x * s + z * c) for x, z in poly]


def _overlap(a, b, gap=0.0):
    """True if two convex outlines overlap (or are closer than gap)."""
    for poly in (a, b):
        for i in range(len(poly)):
            x1, z1 = poly[i]
            x2, z2 = poly[(i + 1) % len(poly)]
            nx, nz = z2 - z1, x1 - x2
            ln = math.hypot(nx, nz) or 1.0
            nx, nz = nx / ln, nz / ln
            pa = [x * nx + z * nz for x, z in a]
            pb = [x * nx + z * nz for x, z in b]
            if max(pa) + gap <= min(pb) or max(pb) + gap <= min(pa):
                return False
    return True


class Piece:
    def __init__(self, obj):
        self.obj = obj
        self.x0, self.z0 = obj.location.x, obj.location.z
        self.local = _hull([(v.co.x, v.co.z) for v in obj.data.vertices])

    def world(self, beta, x, z):
        return [(px + x, pz + z) for px, pz in _rot(self.local, beta)]

    def resting_z(self, beta):
        """Origin height that puts the tipped piece's lowest point on the board."""
        return -min(pz for _, pz in _rot(self.local, beta))


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def _key(obj, path, frame, value, index):
    getattr(obj, path)[index] = value
    obj.keyframe_insert(path, index=index, frame=frame)


def _set_visibility(obj, visible_from, visible_until=None):
    """Show obj from frame visible_from up to (not including) visible_until."""
    for f, hidden in [(0, True), (visible_from, False)] + \
                     ([(visible_until, True)] if visible_until else []):
        obj.hide_render = hidden
        obj.hide_viewport = hidden
        obj.keyframe_insert("hide_render", frame=f)
        obj.keyframe_insert("hide_viewport", frame=f)


def _ease_out(t):
    return 1 - (1 - t) ** 3


def _ease_in_out(t):
    return t * t * (3 - 2 * t)


def _fall_curve(t):
    """Tipping angle over time, 0..1: accelerates like gravity, lands, small rebound."""
    if t < 0.8:
        return (t / 0.8) ** 2
    if t < 0.9:
        return 1 - 0.06 * math.sin((t - 0.8) / 0.1 * math.pi / 2)   # bounce back a touch
    return 1 - 0.06 * math.cos((t - 0.9) / 0.1 * math.pi / 2)       # settle


def plan_pile(pieces, cut_xs, c):
    """Final pose (lean angle, x) of every piece and the pile shift after each landing."""
    lean = math.radians(c.get("lean_deg", 50))
    angles = [math.radians(90), math.radians(72), math.radians(60)]
    gap = 0.00015                      # 0.15 mm: touching, never overlapping
    block_gap = 0.0012                 # keep landed slices 1.2 mm clear of the block
    poses, polys = [], []
    for j, p in enumerate(pieces):
        beta = angles[j] if j < len(angles) else lean
        beta = max(beta, lean)
        if j == 0:
            x = p.x0
        else:
            # slide the piece left/right until it just touches the previous one
            prev = polys[-1]
            lo, hi = poses[-1][1] - 0.2, poses[-1][1]   # hi: same spot as the previous piece = certainly overlapping
            for _ in range(50):
                mid = (lo + hi) / 2
                if _overlap(p.world(beta, mid, p.resting_z(beta)), prev, gap):
                    hi = mid
                else:
                    lo = mid
            x = lo
        poses.append((beta, x))
        polys.append(p.world(beta, x, p.resting_z(beta)))
    # pile shift: after landing piece j, the pile (in its own frame) sits shift[j] to the right
    shifts, s = [], 0.0
    for j, p in enumerate(pieces):
        if j < len(cut_xs):
            left_edge = min(px for px, _ in polys[j])
            s = max(s, cut_xs[j] + block_gap - left_edge)
        shifts.append(s)
    return poses, shifts


def animate(scene, whole, knife, slices, remainders, cut_xs, c, top_z, end_hold_frames):
    frames = cut_frames(c)
    if frames[0] > 30:
        raise ValueError("first_cut_frame must be 30 or less so the first cut lands in the first second.")
    n = len(frames)

    # --- which piece is visible when ---
    _set_visibility(whole, 0, frames[0])
    for k in range(n):
        _set_visibility(slices[k], frames[k])
        _set_visibility(remainders[k], frames[k], frames[k + 1] if k + 1 < n else None)

    # --- plan the pile: every slice, then the last end piece ---
    falling = slices + [remainders[-1]]
    pieces = [Piece(o) for o in falling]
    poses, shifts = plan_pile(pieces, cut_xs, c)
    final_fall_start = frames[-1] + c.get("final_piece_delay", 8)
    starts = frames + [final_fall_start]
    durations = []
    for j in range(len(pieces)):
        if j + 1 < len(starts):
            durations.append(max(4, min(12, starts[j + 1] - starts[j])))
        else:
            durations.append(14)

    # pose of every piece at any frame (used for keys AND for the overlap check)
    def pose_at(j, f):
        p = pieces[j]
        beta_f, x_f = poses[j]
        start, dur = starts[j], durations[j]
        if f <= start:
            return 0.0, p.x0, p.z0
        # how far the pile has been pushed by later landings
        extra = 0.0
        for m in range(j + 1, len(pieces)):
            if f <= starts[m]:
                break
            t = min(1.0, (f - starts[m]) / durations[m])
            extra += (shifts[m] - shifts[m - 1]) * _ease_out(min(1.0, t / 0.6))
        t = min(1.0, (f - start) / dur)
        beta = beta_f * _fall_curve(t)
        x_target = x_f + shifts[j]
        x = p.x0 + (x_target - p.x0) * _ease_in_out(t) + extra
        # height: rolls on its lowest point; a piece that started slightly above
        # the board (rounded end) drops onto it smoothly
        z = p.resting_z(beta) + p.z0 * (1 - _ease_in_out(t))
        return beta, x, z

    last_frame = final_fall_start + durations[-1]
    end_frame = last_frame + end_hold_frames
    overlaps = 0
    for j, p in enumerate(pieces):
        o = p.obj
        o.rotation_mode = "XYZ"
        for f in range(starts[j], last_frame + 1):
            beta, x, z = pose_at(j, f)
            _key(o, "location", f, x, 0)
            _key(o, "location", f, z, 2)
            _key(o, "rotation_euler", f, beta, 1)
    # overlap check: every visible piece against its neighbour, every frame
    for f in range(starts[0], last_frame + 1):
        for j in range(1, len(pieces)):
            if f < starts[j]:
                break
            a = pieces[j].world(*pose_at(j, f))
            b = pieces[j - 1].world(*pose_at(j - 1, f))
            if _overlap(a, b, -0.0003):    # more than 0.3 mm of overlap counts as a problem
                overlaps += 1
    _linear_keys(falling)

    # --- knife: lift, move to the next cut position above the object, chop ---
    clearance = 0.006
    knife.location = (cut_xs[0], knife.location.y, top_z + 0.03)
    knife.keyframe_insert("location", frame=1)
    for k in range(n):
        f = frames[k]
        _key(knife, "location", f, cut_xs[k], 0)
        _key(knife, "location", f, 0.0, 2)          # edge touches the board: the cut
        if k + 1 < n:
            nxt = frames[k + 1]
            T = nxt - f
            lift = top_z + clearance + min(0.02, 0.003 * T)  # shorter strokes when cutting fast
            _key(knife, "location", f + T * 0.45, lift, 2)
            _key(knife, "location", f + T * 0.35, cut_xs[k], 0)   # stay in the gap until clear
            _key(knife, "location", f + T * 0.6, cut_xs[k + 1], 0)
    _key(knife, "location", frames[-1] + 14, top_z + 0.45, 2)     # final lift, right out of the shot
    for fc in _fcurves(knife.animation_data.action):
        if fc.data_path == "location" and fc.array_index == 2:
            for kp in fc.keyframe_points:
                if kp.co.y > 0.0001:          # top of a stroke: fall into the cut, accelerating
                    kp.interpolation = "QUAD"
                    kp.easing = "EASE_IN"

    scene.frame_start, scene.frame_end = 1, end_frame

    # final layout, for framing the camera
    final_polys = [pieces[j].world(*pose_at(j, last_frame)) for j in range(len(pieces))]
    xs = [x for poly in final_polys for x, _ in poly]
    cut_log = {
        "fps": scene.render.fps,
        "frame_end": end_frame,
        "stage": 1,
        "overlap_frames": overlaps,
        "final_extent_x": [min(xs), max(xs)],
        "pile_settled_frame": last_frame,
        "cuts": [
            {"cut": k + 1, "frame": frames[k], "time_s": round((frames[k] - 1) / scene.render.fps, 4),
             "pieces_after": k + 2, "x_m": cut_xs[k]}
            for k in range(n)
        ],
    }
    return cut_log


def animate_camera(scene, cam, aim, start_extent, end_extent, depth, top_z, cut_log, cut_xs, cam_spec, hold_frames):
    """Camera: follow the cut, then reveal. The viewing angle never changes
    (no orbit, the board never rotates); the camera only slides and pulls back.

      1. Opening: object centred with space on both sides.
      2. During the slow first cuts it eases over to follow the knife.
      3. While cutting it slides along with the cut point, staying tight,
         so the knife stays near the centre.
      4. Only after the last cut: one smooth pull-back to frame the settled pile.

    Recipe "camera" settings:
        yaw_deg        turned from straight-on (+ = from the right), whole video
        elevation_deg  how high the camera looks down from, whole video
        fill           share of the frame width the object fills at the start
        end_fill       share of the frame width the finished pile fills
        lookahead_mm   how far right of the knife to aim (toward the falling slices)
        pullback_frames  length of the final reveal move
    Returns the last frame of the video."""
    yaw = math.radians(cam_spec.get("yaw_deg", 18))
    elev = math.radians(cam_spec.get("elevation_deg", 35))
    width_per_metre = 36 * (1080 / 1920) / cam.data.lens    # frame width / camera distance

    def distance(extent, fill):
        w = (extent[1] - extent[0]) * math.cos(yaw) + depth * abs(math.sin(yaw))
        return w / (fill * width_per_metre)

    cuts = cut_log["cuts"]
    frames = [c["frame"] for c in cuts]
    first, last = frames[0], frames[-1]
    slow = min(cam_spec.get("follow_from_cut", 4), len(frames)) - 1
    ahead = cam_spec.get("lookahead_mm", 6) / 1000.0
    centre0 = (start_extent[0] + start_extent[1]) / 2
    d_tight = distance(start_extent, cam_spec.get("fill", 0.78))
    end_centre = (end_extent[0] + end_extent[1]) / 2
    d_end = distance(end_extent, cam_spec.get("end_fill", 1.0))
    pull_start = last + 6
    pull_end = pull_start + cam_spec.get("pullback_frames", 40)
    frame_end = max(pull_end, cut_log["pile_settled_frame"]) + hold_frames

    # the cut point over time (the knife's x), then smoothed so the camera glides
    def cut_point(f):
        if f <= frames[0]:
            return cut_xs[0]
        for k in range(1, len(frames)):
            if f <= frames[k]:
                t = (f - frames[k - 1]) / (frames[k] - frames[k - 1])
                return cut_xs[k - 1] + (cut_xs[k] - cut_xs[k - 1]) * t
        return cut_xs[-1]
    raw = {f: cut_point(f) + ahead for f in range(-30, frame_end + 31)}
    win = 20

    def smooth(f):
        return sum(raw[min(max(g, -30), frame_end + 30)] for g in range(f - win, f + win + 1)) / (2 * win + 1)

    for f in range(1, frame_end + 1):
        # 1-2: from centred on the object to following the knife, over the slow cuts
        w = 0.0 if f <= first else 1.0 if f >= frames[slow] else _ease_in_out((f - first) / (frames[slow] - first))
        x = centre0 + (smooth(f) - centre0) * w
        dist = d_tight
        # 4: the reveal
        if f > pull_start:
            e = _ease_in_out(min(1.0, (f - pull_start) / (pull_end - pull_start)))
            x_follow = centre0 + (smooth(pull_start) - centre0)
            x = x_follow + (end_centre - x_follow) * e
            dist = d_tight + (d_end - d_tight) * e
        target = (x, 0.0, top_z * 0.4)
        aim.location = target
        cam.location = (target[0] + dist * math.cos(elev) * math.sin(yaw),
                        target[1] - dist * math.cos(elev) * math.cos(yaw),
                        target[2] + dist * math.sin(elev))
        aim.keyframe_insert("location", frame=f)
        cam.keyframe_insert("location", frame=f)
    _linear_keys([cam, aim])
    scene.frame_end = frame_end
    return frame_end


def _linear_keys(objs):
    for o in objs:
        if o.animation_data and o.animation_data.action:
            for fc in _fcurves(o.animation_data.action):
                if fc.data_path in ("location", "rotation_euler"):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"


def _fcurves(action):
    """Blender 4.4+ keeps animation curves in 'layered' actions; older ones in action.fcurves."""
    if hasattr(action, "fcurves") and len(action.fcurves):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def save_cut_log(cut_log, path):
    with open(path, "w") as fh:
        json.dump(cut_log, fh, indent=2)
