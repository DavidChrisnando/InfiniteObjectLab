"""
Timeline: turns the planned "story" (all 1,000 strokes at a natural cutting pace,
several minutes long) into a 62 to 65 second video built around milestones.

  At each milestone (for example 1, 10, 50, 200, 500, 1,000; set per recipe):
      real-time cutting (5 to 8 s), counter panel shows the milestone as a stage label.
  Between milestones:
      a visible FAST-FORWARD. Speed rises smoothly from normal to its peak and back,
      so there are no jumps, and the counter rolls through every number.
  After the last stroke:
      a real-time reveal of the finished pile (4 to 6 s).

Output: for every video frame, which story frame to render, plus what the panel
says (mode and label). The counter numbers come from the cut log, per video frame.

Recipe settings (under "timeline"):
    milestones        e.g. [1, 10, 50, 200, 500, 1000]  (the last must equal the target)
    total_s           video length to aim for (62 to 65; default 63)
    realtime_s        seconds of real time at each milestone (5 to 8; default 6)
    lead_in_s         how many of those seconds come before the milestone stroke (default 2)
    reveal_s          seconds of reveal at the end (4 to 6; default 5)
"""

import math


def build(stroke_frames, story_end, fps, t):
    milestones = t.get("milestones", [1, 10, 50, 200, 500, 1000])
    total = round(t.get("total_s", 63) * fps)
    R = round(t.get("realtime_s", 6) * fps)
    lead = round(t.get("lead_in_s", 2) * fps)
    reveal = round(t.get("reveal_s", 5) * fps)
    if milestones[-1] != len(stroke_frames):
        raise ValueError(f"The last milestone ({milestones[-1]}) must equal the number of strokes "
                         f"({len(stroke_frames)}).")
    if not 62 * fps <= total <= 65 * fps:
        raise ValueError("timeline.total_s must be between 62 and 65 seconds.")

    # 1. real-time windows in story frames (merged where they overlap)
    windows = []
    for i, m in enumerate(milestones):
        s = stroke_frames[m - 1]
        if i == 0:
            a = 1                                   # the video starts at the very beginning
        elif i == len(milestones) - 1:
            a = s - (R - fps)                       # last stroke lands 1 s before the reveal starts
        else:
            a = max(1, s - lead)
        b = a + R
        if i == len(milestones) - 1:
            b = s + fps + reveal                    # final window runs straight into the reveal
        b = min(b, story_end)
        if windows and a <= windows[-1][1]:
            windows[-1] = (windows[-1][0], max(b, windows[-1][1]), windows[-1][2] + [m])
        else:
            windows.append((a, b, [m]))
    real_frames = sum(b - a for a, b, _ in windows)

    # 2. fast-forward budgets: whatever time is left, shared by how much story each gap covers
    gaps = [(windows[k][1], windows[k + 1][0]) for k in range(len(windows) - 1)]
    budget = total - real_frames
    if gaps and budget < 30 * len(gaps):
        raise ValueError(f"Not enough time left for fast-forwards ({budget} frames). "
                         f"Use fewer milestones or a shorter realtime_s.")
    weights = [math.sqrt(max(1, b - a)) for a, b in gaps]
    shares = [max(30, round(budget * w / sum(weights))) for w in weights] if gaps else []
    if shares:
        shares[-1] += budget - sum(shares)          # make the total exact

    # 3. walk through, video frame by video frame
    frames = []                                     # [(story_frame, mode, label, speed)]
    stage_total = len(milestones)
    for k, (a, b, ms) in enumerate(windows):
        label_m = ms[-1] if len(ms) == 1 else None
        for s in range(a, b):
            # which milestone is "current": the latest one reached, or the next one coming
            cur = next((m for m in ms if stroke_frames[m - 1] >= s), ms[-1]) if label_m is None else label_m
            stage = milestones.index(cur) + 1
            frames.append((s, "real", f"STAGE {stage}/{stage_total} · {cur:,} CUTS", 1.0))
        if k < len(gaps):
            g0, g1 = gaps[k]
            L, D = g1 - g0, shares[k]
            if L <= D:                              # gap shorter than its time: just play it
                for s in range(g0, g1):
                    frames.append((s, "real", frames[-1][2], 1.0))
                continue
            V = 2 * (L - D) / D + 1                 # peak speed, so the total story length fits
            for i in range(D):
                x = i
                pos = x + (V - 1) * (x / 2 - D * math.sin(2 * math.pi * x / D) / (4 * math.pi))
                speed = 1 + (V - 1) * math.sin(math.pi * x / D) ** 2
                frames.append((g0 + int(round(pos)), "ff", f"FAST-FORWARD ×{round(V)}", speed))
    # make sure story frames never go backwards
    out, last = [], 0
    for s, mode, label, speed in frames:
        s = max(s, last + 1) if mode == "ff" else max(s, last)
        out.append((min(s, story_end), mode, label, speed))
        last = s
    return out[:total] if len(out) >= total else out


def counter_at(story_frame, stroke_frames, piece_events):
    """CUTS and PIECES at a story frame, straight from the cut log."""
    import bisect
    cuts = bisect.bisect_right(stroke_frames, story_frame)
    pieces = 1 + sum(n for f, n in piece_events if f <= story_frame)
    return cuts, pieces
