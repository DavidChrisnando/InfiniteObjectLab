"""
Plans the six-round video (DECISIONS.md, 21 Nov 2026). Pure maths, no Blender, so it
can be checked on its own:  python3 scripts/rounds_plan.py recipes/queue/test_0003_rounds.json

Every round starts with a fresh, whole bar. CUTS and CUBES start at 0.
  1. Lengthwise cuts (the first two thirds): horizontal cuts from the front, then
     vertical cuts from above. The bar keeps its shape and shows thin cut lines.
     They make long sticks, which are not cubes, so CUBES stays 0.
  2. Cross cuts (the last third), from the right end leftward. Each cross cut frees
     one slab of cubes, so CUBES jumps. The last cross cut frees the last two slabs.
  3. The cut bar collapses into a heap (a pre-planned settle), then a short hold.

The grid: h horizontal planes, v vertical lengthwise planes, c cross planes.
h and v are chosen so the sticks' cross-sections are as square as possible.

CUBES counts the grid cells that contain soap. The soap is a rounded box,
|x/a|^n + |y/b|^n + |(z - c)/c|^n <= 1 with n = 2 / roundness. For a box-shaped
cell the closest point to the centre can be found axis by axis, so we know exactly
which cells contain soap. (Rounds built from real pieces also count the pieces;
the two must agree, and rounds.py checks that.)
"""

import json
import math
import sys


def choose_hv(L, W, H):
    """Split L lengthwise cuts into h horizontal + v vertical so cells are near-square."""
    return min(((h, L - h) for h in range(L + 1)),
               key=lambda hv: abs(H / (hv[0] + 1) - W / (hv[1] + 1)))


def _axis_min(a, b, n):
    if a <= 0 <= b:
        return 0.0
    return min(abs(a), abs(b)) ** n


def slab_cell_counts(size, roundness, h, v, c):
    """Cells containing soap in each cross slab, slab 0 = right end (+x)."""
    X, W, H = size
    n = 2.0 / roundness
    ys = [-1 + 2 * i / (v + 1) for i in range(v + 2)]          # in units of the half-size
    zs = [-1 + 2 * j / (h + 1) for j in range(h + 2)]
    yz = [(_axis_min(ys[i], ys[i + 1], n), _axis_min(zs[j], zs[j + 1], n))
          for i in range(v + 1) for j in range(h + 1)]
    counts = []
    for k in range(c + 1):
        x_hi, x_lo = 1 - 2 * k / (c + 1), 1 - 2 * (k + 1) / (c + 1)
        mx = _axis_min(x_lo, x_hi, n)
        counts.append(sum(1 for my, mz in yz if mx + my + mz < 1))
    return counts


def cut_frames(n_cuts, mean, start, gaps_extra):
    """Frames of n cuts. Intervals shrink steadily from 1.35x to 0.65x the mean (the
    round speeds up). gaps_extra[k] adds a pause before cut k (knife turns around).
    Several cuts may share a frame in very fast rounds."""
    fr, t = [], float(start)
    for k in range(n_cuts):
        if k:
            u = k / max(1, n_cuts - 1)
            t += mean * (1.35 - 0.7 * u) + gaps_extra.get(k, 0)
        fr.append(int(round(t)))
    return fr


def plan(recipe, fps=30):
    obj = recipe["object"]
    X, W, H = obj["size"]
    rounds_spec = recipe["rounds"]
    out, frame = [], 1
    for r, rs in enumerate(rounds_spec, start=1):
        N, D = rs["cuts"], rs["seconds"]
        L = round(2 * N / 3)
        C = N - L
        h, v = choose_hv(L, W, H)
        total = round(D * fps)
        collapse = round(rs.get("collapse_s", 1.4) * fps)
        hold = round(rs.get("hold_s", 0.6) * fps)
        # knife turn-around pauses: horizontal -> vertical -> cross
        mean_guess = (total - collapse - hold) / (N + 1.35)
        pause = max(4, min(14, round(1.6 * mean_guess)))
        window = total - collapse - hold - 2 * pause
        mean = window / (N - 1 + 1.35 + 0.35)        # lead-in before the first cut ~1.35 x mean
        lead = max(6, round(1.35 * mean))
        frames = cut_frames(N, mean, frame + lead, {h: pause, h + v: pause} if h else {h + v: pause})
        dx, dy, dz = X / (C + 1), W / (v + 1), H / (h + 1)
        cuts = []
        for k, f in enumerate(frames):
            if k < h:
                cuts.append({"frame": f, "kind": "H", "i": k + 1, "pos": round(dz * (k + 1), 6)})
            elif k < h + v:
                i = k - h + 1
                cuts.append({"frame": f, "kind": "V", "i": i, "pos": round(-W / 2 + dy * i, 6)})
            else:
                i = k - h - v + 1
                cuts.append({"frame": f, "kind": "X", "i": i, "pos": round(X / 2 - dx * i, 6)})
        slabs = slab_cell_counts((X, W, H), obj.get("roundness", 0.3), h, v, C)
        cubes_after = []                               # CUBES after each cross cut
        for i in range(1, C + 1):
            cubes_after.append(sum(slabs[:i]) + (slabs[C] if i == C else 0))
        last = frames[-1]
        end = frame + total - 1
        if last + collapse + hold > end:               # rounding: never cut into the collapse
            end = last + collapse + hold
        out.append({"round": r, "cuts": N, "lengthwise": L, "cross": C, "h": h, "v": v,
                    "cell_mm": [round(dx * 1000, 3), round(dy * 1000, 3), round(dz * 1000, 3)],
                    "start": frame, "end": end, "cut_list": cuts,
                    "collapse_start": last + 2, "collapse_frames": collapse,
                    "slab_cubes": slabs, "cubes_after_cross": cubes_after,
                    "cubes_final": cubes_after[-1], "mean_interval": round(mean, 2), "pause": pause,
                    # collapse settings, if the recipe sets any (see rounds.py)
                    **{k: rs[k] for k in ("burst", "gather", "jostle", "tilt_deg", "loosen", "friction") if k in rs}})
        frame = end + 1
    return out


def counts_at(rd, f):
    """(CUTS, CUBES) shown at frame f of round rd."""
    cuts = sum(1 for c in rd["cut_list"] if c["frame"] <= f)
    crosses = cuts - rd["lengthwise"]
    cubes = rd["cubes_after_cross"][crosses - 1] if crosses > 0 else 0
    return cuts, cubes


def cubes_text(n):
    """CUBES is exact while small, then shown with the approximately sign."""
    if n < 10000:
        return f"{n:,}"
    digits = int(math.floor(math.log10(n))) + 1
    rounded = int(round(n, -(digits - 2)))         # two significant figures
    return f"≈{rounded:,}"


if __name__ == "__main__":
    rec = json.load(open(sys.argv[1]))
    total = 0
    for rd in plan(rec):
        f = [c["frame"] for c in rd["cut_list"]]
        span = (rd["end"] - rd["start"] + 1) / 30
        total += span
        print(f"round {rd['round']}: {rd['cuts']} cuts = {rd['h']} horizontal + {rd['v']} vertical + "
              f"{rd['cross']} cross; cells {rd['cell_mm']} mm; CUBES {cubes_text(rd['cubes_final'])} "
              f"({rd['cubes_final']}); {span:.1f} s; cuts from {(f[0] - rd['start']) / 30:.2f} s, "
              f"{rd['cuts'] / ((f[-1] - f[0]) / 30):.1f} cuts/s, max per frame "
              f"{max(f.count(x) for x in set(f))}")
    print(f"total {total:.1f} s")
