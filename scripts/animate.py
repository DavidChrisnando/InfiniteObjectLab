"""
Animator: moves the knife and the pieces, and writes the CUT LOG.

The cut log is the single source of truth. The counter panel and the sounds
are both made from it later, so they can never disagree with the picture.

A cut happens on the frame the knife edge reaches the board (knife z = 0).
That frame is logged; the pieces swap and start to separate on that same frame,
never before the knife arrives.

Recipe settings used (under "cuts"):
    count                 how many cuts in Stage 1
    first_cut_frame       frame of the first cut (must be 30 or less: first second)
    first_interval        frames between the first cuts (slow, readable)
    last_interval         frames between the last cuts (fast)
    gap_mm                how far apart pieces settle, in millimetres
    settle_frames         how long a slice takes to ease into place
"""

import json
import math


def cut_frames(c):
    """Frame of every cut: starts slow, speeds up smoothly."""
    n = c["count"]
    frames = [float(c["first_cut_frame"])]
    a, b = c["first_interval"], c["last_interval"]
    for k in range(1, n):
        t = k / max(1, n - 1)
        # ease-in curve: stays slow a little, then accelerates
        interval = a + (b - a) * (1 - math.cos(t * math.pi / 2))
        frames.append(frames[-1] + interval)
    return [round(f) for f in frames]


def _key(obj, path, frame, value, index=-1, interp=None):
    if index >= 0:
        getattr(obj, path)[index] = value
        obj.keyframe_insert(path, index=index, frame=frame)
    else:
        setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)


def _set_visibility(obj, visible_from, visible_until=None):
    """Show obj from frame visible_from up to (not including) visible_until."""
    for f, hidden in [(0, True), (visible_from, False)] + \
                     ([(visible_until, True)] if visible_until else []):
        obj.hide_render = hidden
        obj.hide_viewport = hidden
        obj.keyframe_insert("hide_render", frame=f)
        obj.keyframe_insert("hide_viewport", frame=f)


def animate(scene, whole, knife, slices, remainders, cut_xs, c, top_z, end_hold_frames):
    frames = cut_frames(c)
    if frames[0] > 30:
        raise ValueError("first_cut_frame must be 30 or less so the first cut lands in the first second.")
    gap = c.get("gap_mm", 2.0) / 1000.0
    settle = c.get("settle_frames", 6)
    n = len(frames)

    # --- which piece is visible when ---
    _set_visibility(whole, 0, frames[0])
    for k in range(n):
        _set_visibility(slices[k], frames[k])
        _set_visibility(remainders[k], frames[k], frames[k + 1] if k + 1 < n else None)

    # --- piece layout: the newest cut opens a wide gap (shows the inside),
    #     older gaps relax to a small one, and the whole row stays centred ---
    gap_small = c.get("gap_settled_mm", 1.0) / 1000.0

    def layout(m):
        """x offset of every piece after m cuts: [slice 1, ..., slice m, remainder]."""
        gaps = [gap if i == m - 1 else gap_small for i in range(m)]
        total = sum(gaps)
        return [sum(gaps[:p]) - total / 2 for p in range(m + 1)]

    rem_offset = [layout(m)[-1] for m in range(n + 1)]   # where the uncut block sits after m cuts
    for m in range(1, n + 1):
        f0 = frames[m - 1]
        f1 = f0 + min(settle, (frames[m] - f0) if m < n else settle)
        before = layout(m - 1)
        before = before[:-1] + [before[-1], before[-1]]   # new slice + new remainder start where the old block was
        after = layout(m)
        pieces = slices[:m] + [remainders[m - 1]]
        for obj, a, b in zip(pieces, before, after):
            _key(obj, "location", f0, a, index=0)
            _key(obj, "location", f1, b, index=0)

    # --- knife: lift, move to the next cut position above the object, chop ---
    clearance = 0.006
    knife_x = [cut_xs[k] + rem_offset[k] for k in range(n)]   # cut k+1 happens on the block as it sits then
    cut_xs = knife_x
    knife.location = (cut_xs[0], 0, top_z + 0.04)
    knife.keyframe_insert("location", frame=1)
    for k in range(n):
        f = frames[k]
        _key(knife, "location", f, cut_xs[k], index=0)
        _key(knife, "location", f, 0.0, index=2)          # edge touches the board: the cut
        if k + 1 < n:
            nxt = frames[k + 1]
            T = nxt - f
            lift = top_z + clearance + min(0.03, 0.004 * T)  # shorter strokes when cutting fast
            up = f + T * 0.45
            _key(knife, "location", up, lift, index=2)
            _key(knife, "location", f + T * 0.35, cut_xs[k], index=0)  # stay in the gap until clear
            _key(knife, "location", f + T * 0.6, cut_xs[k + 1], index=0)
    last = frames[-1]
    _key(knife, "location", last + 18, top_z + 0.25, index=2)  # final lift, right out of the shot

    # knife down-strokes: accelerate into the cut instead of slowing down
    if knife.animation_data and knife.animation_data.action:
        for fc in _fcurves(knife.animation_data.action):
            if fc.data_path == "location" and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    if kp.co.y > 0.0001:          # top of a stroke: start falling with ease-in
                        kp.interpolation = "QUAD"
                        kp.easing = "EASE_IN"

    end_frame = last + settle + end_hold_frames
    scene.frame_start, scene.frame_end = 1, end_frame

    cut_log = {
        "fps": scene.render.fps,
        "frame_end": end_frame,
        "stage": 1,
        "cuts": [
            {"cut": k + 1, "frame": frames[k], "time_s": round((frames[k] - 1) / scene.render.fps, 4),
             "pieces_after": k + 2, "x_m": cut_xs[k]}
            for k in range(n)
        ],
    }
    return cut_log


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
