"""
Plans the rounds of a video (six rounds of 10, 25, 50, 100, 250, 1,000 cuts since 21 Nov 2026, see DECISIONS.md). Pure maths, no Blender, so it
can be checked on its own:  python3 scripts/rounds_plan.py recipes/queue/test_0003_rounds.json

Every round starts with a fresh, whole bar. CUTS and CUBES start at 0.
Cut order (DECISIONS.md, 21 Nov 2026, after test #0003):
  1. Vertical lengthwise cuts from above: lines appear on the top surface.
  2. Horizontal cuts through the bar, from the top layer down to the board.
     After passes 1 and 2 the bar is long sticks, which are not cubes, so CUBES stays 0.
  3. Vertical cross cuts, from the right end leftward. Each frees one row of cubes,
     which tumbles onto the pile straight away, so CUBES jumps and the heap grows
     behind the knife. The last cross cut frees the last two rows.
Then a short hold on the finished heap.

The grid: v vertical lengthwise planes, h horizontal planes, c cross planes, with
v + h + c = the round's cuts. The split is chosen so every piece is as close to a
real cube as possible (round 1: 3 + 1 + 6 gives chunky cubes, not flat slabs).

CUBES counts the grid cells that contain soap. The soap is a rounded box,
|x/a|^n + |y/b|^n + |(z - c)/c|^n <= 1 with n = 2 / roundness. For a box-shaped
cell the closest point to the centre can be found axis by axis, so we know exactly
which cells contain soap. (Rounds built from real pieces also count the pieces;
the two must agree, and rounds.py checks that.)
"""

import json
import math
import sys


def choose_split(N, X, W, H):
    """Split N cuts into (v, h, c) so the cells are as close to cubes as possible.
    Every pass gets at least one cut."""
    if N > 2000:
        # v5's 10,000-cut finale (28 Nov 2026): the search below is N^2; for big N the best split
        # is simply proportional to the sides (cell = (X + W + H) / (N + 3) on every axis)
        k = (N + 3) / (X + W + H)
        c, v = max(1, round(k * X) - 1), max(1, round(k * W) - 1)
        return v, N - v - c, c
    best = None
    for v in range(1, N - 1):
        for h in range(1, N - v):
            c = N - v - h
            if c < 1:
                continue
            d = (math.log(X / (c + 1)), math.log(W / (v + 1)), math.log(H / (h + 1)))
            score = max(d) - min(d)                    # 0 = perfect cubes
            if best is None or score < best[0]:
                best = (score, v, h, c)
    return best[1:]


def _axis_min(a, b, n):
    if a <= 0 <= b:
        return 0.0
    return min(abs(a), abs(b)) ** n


_EGG_M = {}


def egg_m(k, nx=2.0):
    """The normaliser of egg_taper: the widest (1 + k u) * profile(u), so the widest cross-section is
    exactly W and H. profile = sqrt(1 - u^2) for round shapes (exact formula, as before) and
    sqrt(1 - |u|^nx) for the cylinder family (carrot, 25 Nov 2026), found numerically."""
    if abs(nx - 2.0) < 1e-12:
        us = (-1 + math.sqrt(1 + 8 * k * k)) / (4 * k)
        return (1 + k * us) * math.sqrt(1 - us * us)
    key = (round(k, 9), round(nx, 9))
    if key not in _EGG_M:
        best = 0.0
        for i in range(200001):
            u = -1 + i / 100000
            best = max(best, (1 + k * u) * max(0.0, 1 - abs(u) ** nx) ** 0.5)
        _EGG_M[key] = best
    return _EGG_M[key]


def egg_taper(u, k, nx=2.0):
    """Egg family (24 Nov 2026): the cross-section's size at u (-1..1 along X) as a share of a
    plain ellipsoid's, (1 + k u) / m. k < 0 makes the +X end the narrow one. m is chosen so the
    widest cross-section is exactly the recipe's W and H (the grid and the cube box are unchanged).
    k = 0 (or None): 1 everywhere, every shape before the egg."""
    if not k:
        return 1.0 if not hasattr(u, "shape") else u * 0 + 1.0
    return (1 + k * u) / egg_m(k, nx)


def taper_w(zn, t):
    """Cone family (11 Dec 2026, the Christmas tree): the width share at height zn (-1 at the board,
    1 at the top). The model is |x/(a w)|^nx + |y/(b w)|^n + |z'/c|^nz <= 1 with w = 1 - t (zn + 1) / 2,
    so t = 0.9 narrows the top to a tenth of the base. t = 0 (or None): 1 everywhere."""
    if not t:
        return 1.0 if not hasattr(zn, "shape") else zn * 0 + 1.0
    import numpy as np
    if isinstance(t, dict):
        # tiered tree (11 Dec 2026, tree try 3): {"t": taper, "tiers": k, "depth": d, "p": p, "from": z0,
        # "pot_top": zp, "pot_w": wp, "trunk_w": wt}. Below zp a narrow pot, from zp to z0 a trunk; above,
        # the cone split into k tiers: each tier is widest at its bottom, narrows by d over the share p
        # of its height, then flares back out underneath the next tier (its overhanging branches)
        arr = np.asarray(zn, float)
        z0 = t.get("from", -1.0)
        u = np.clip((arr - z0) / (1 - z0), 0.0, 1.0)
        if t.get("profile"):
            # any outline (12 Dec 2026, the matryoshka): [[u, w], ...] from the base (u 0) to the top (u 1),
            # straight lines between the points (materials.py draws the same with a vector-handle Float Curve)
            pu, pw = zip(*t["profile"])
            base = np.maximum(np.interp(u, pu, pw), 0.02)
        elif t.get("dome"):
            # snow globe (12 Dec 2026): above the base a round glass dome, a sphere of width share "dome"
            # whose bottom is cut off by the base ("dome_cut": how far below its equator)
            a = t.get("dome_cut", 0.3)
            q = u * (1 + a) - a
            base = t["dome"] * np.sqrt(np.maximum(1 - q * q, 0.0004))
        else:
            base = np.maximum(1 - t["t"] * u, 0.02)
        k, d, pp = t.get("tiers", 0), t.get("depth", 0.0), t.get("p", 0.8)
        if k:
            f = np.mod(u * k, 1.0)
            base = base * (1 - d * np.minimum(f, pp) + d * pp / (1 - pp) * np.maximum(f - pp, 0.0))
        if "pot_top" in t:
            base = np.where(arr < z0, t.get("trunk_w", 0.12), base)
            base = np.where(arr < t["pot_top"], t.get("pot_w", 0.4), base)
        return base if hasattr(zn, "shape") else float(base)
    return np.maximum(1 - t * (np.asarray(zn) + 1) / 2, 0.02) if hasattr(zn, "shape") else max(1 - t * (zn + 1) / 2, 0.02)


def taper_top(xn, yn, t, nx, n, nz, steps=64):
    """Cone family: the top surface's height zn (-1..1) above the points (xn, yn) (in units of the half
    sizes), NaN off the object. The inside at fixed (x, y) is one height interval; its top is found on a
    grid of heights, then refined by bisection. Works on numpy arrays and on plain numbers."""
    import numpy as np
    scalar = not hasattr(xn, "shape")
    xa, ya = np.atleast_1d(np.abs(np.asarray(xn, float))), np.atleast_1d(np.abs(np.asarray(yn, float)))
    g = lambda z: (xa / taper_w(z, t)) ** nx + (ya / taper_w(z, t)) ** n + np.abs(z) ** nz
    zs = np.linspace(-1, 1, steps + 1)
    best = np.full(xa.shape, np.nan)
    for z in zs:                                   # highest grid height still inside
        zz = np.full(xa.shape, z)
        best = np.where(g(zz) <= 1, z, best)
    ok = ~np.isnan(best)
    lo, hi = np.where(ok, best, 0.0), np.minimum(np.where(ok, best, 0.0) + 2 / steps, 1.0)
    for _ in range(30):
        mid = (lo + hi) / 2
        inside = g(mid) <= 1
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    out = np.where(ok, lo, np.nan)
    return float(out[0]) if scalar else out


def slab_cell_counts(size, roundness, h, v, c, roundness_x=None, egg=None, roundness_z=None, taper=None):
    """Cells containing soap in each cross slab, slab 0 = right end (+x). roundness_x (cylinder
    family, 24 Nov 2026) gives the long axis its own exponent; without it all axes share n."""
    X, W, H = size
    n = 2.0 / roundness
    nx = 2.0 / roundness_x if roundness_x else n
    ys = [-1 + 2 * i / (v + 1) for i in range(v + 2)]          # in units of the half-size
    zs = [-1 + 2 * j / (h + 1) for j in range(h + 2)]
    nz = 2.0 / roundness_z if roundness_z else n               # layer-stack family: flat top and bottom
    if taper:
        return _slab_counts_taper(n, nx, nz, ys, zs, c, taper)
    if (v + 1) * (h + 1) > 2_000_000:
        return _slab_counts_np(n, nx, nz, ys, zs, c, egg)
    yz = [(_axis_min(ys[i], ys[i + 1], n), _axis_min(zs[j], zs[j + 1], nz))
          for i in range(v + 1) for j in range(h + 1)]
    counts = []
    for k in range(c + 1):
        x_hi, x_lo = 1 - 2 * k / (c + 1), 1 - 2 * (k + 1) / (c + 1)
        mx = _axis_min(x_lo, x_hi, nx)
        fs = max(egg_taper(x_lo, egg, nx), egg_taper(x_hi, egg, nx)) ** n   # egg: widest point of the slab
        counts.append(sum(1 for my, mz in yz if mx + (my + mz) / fs < 1))
    return counts


def _slab_counts_taper(n, nx, nz, ys, zs, c, t):
    """slab_cell_counts for the cone family (11 Dec 2026): a cell counts when
    mx / w^nx + my / w^n + mz < 1, w taken at the cell's lowest (widest) height. Per height row
    it is the number of my values below (1 - mz - mx / w^nx) w^n, found in one sorted array."""
    import numpy as np
    ys, zs = np.array(ys), np.array(zs)

    def amin(a, b, e):
        out = np.minimum(np.abs(a), np.abs(b)) ** e
        out[(a <= 0) & (b >= 0)] = 0.0
        return out
    my = np.sort(amin(ys[:-1], ys[1:], n))
    mz = amin(zs[:-1], zs[1:], nz)
    w = taper_w(zs[:-1], t)
    counts = []
    for k in range(c + 1):
        x_hi, x_lo = 1 - 2 * k / (c + 1), 1 - 2 * (k + 1) / (c + 1)
        mx = _axis_min(x_lo, x_hi, nx)
        lim = (1 - mz - mx / w ** nx) * w ** n
        counts.append(int(np.searchsorted(my, np.where(lim > 0, lim, -1.0), side="left").sum()))
    return counts


def _slab_counts_np(n, nx, nz, ys, zs, c, egg):
    """slab_cell_counts for very fine grids (v5's 10,000 cuts: about 3,000 x 3,000 cells per slab),
    exact and the same rule, vectorised: a cell counts when mx + (my + mz) / fs < 1, so per slab it
    is the number of (my + mz) values below (1 - mx) * fs, found in one sorted array."""
    import numpy as np
    ys, zs = np.array(ys), np.array(zs)

    def amin(a, b, e):
        out = np.minimum(np.abs(a), np.abs(b)) ** e
        out[(a <= 0) & (b >= 0)] = 0.0
        return out
    my = amin(ys[:-1], ys[1:], n)
    mz = amin(zs[:-1], zs[1:], nz)
    T = np.sort((my[:, None] + mz[None, :]).ravel())
    counts = []
    for k in range(c + 1):
        x_hi, x_lo = 1 - 2 * k / (c + 1), 1 - 2 * (k + 1) / (c + 1)
        mx = _axis_min(x_lo, x_hi, nx)
        fs = max(egg_taper(x_lo, egg, nx), egg_taper(x_hi, egg, nx)) ** n
        lim = (1 - mx) * fs
        counts.append(int(np.searchsorted(T, lim, side="left")) if lim > 0 else 0)
    return counts


def cut_frames(n_cuts, mean, start, gaps_extra, even=False):
    """Frames of n cuts. Intervals shrink steadily from 1.35x to 0.65x the mean (the
    round speeds up). gaps_extra[k] adds a pause before cut k (knife turns around).
    Several cuts may share a frame in very fast rounds. "even" (+hold rounds, 12 Dec 2026):
    one steady rhythm, so CUTS climbs evenly with time."""
    fr, t = [], float(start)
    for k in range(n_cuts):
        if k:
            u = k / max(1, n_cuts - 1)
            t += mean * (1.0 if even else 1.35 - 0.7 * u) + gaps_extra.get(k, 0)
        fr.append(int(round(t)))
    return fr


LW_TURN_VH = 5     # v6.2 squeezed passes: frames for the knife to turn from upright to flat (out of frame)
LW_TURN_X = 10     # ... and from the flat pass round into the cross pass


def cross_led_share(n, x_done, C):
    """v6.2 cross-led rounds: lengthwise (or flat) cuts done once x_done of C cross cuts are done."""
    return round(n * x_done / C)


def plan(recipe, fps=30):
    obj = recipe["object"]
    X, W, H = obj["size"]
    rounds_spec = recipe["rounds"]
    # v6 (1 Dec 2026, short format test) is v5's "hold, then collapse" with shorter rounds and a
    # pour finale instead of the explosion; everything v5 does applies to it
    v5 = str(recipe.get("template", "v4")).startswith(("v5", "v6"))
    out, frame = [], 1
    for r, rs in enumerate(rounds_spec, start=1):
        N, D = rs["cuts"], rs["seconds"]
        # a round can fix its own split, e.g. a chocolate bar's round 1 cuts exactly along its
        # grooves: "split": [3, 0, 7] = 3 lengthwise, no horizontal, 7 cross -> 32 squares
        v, h, C = rs["split"] if "split" in rs else choose_split(N, X, W, H)
        if v + h + C != N:
            raise SystemExit(f"round {r}: split {rs['split']} adds up to {v + h + C} cuts, not {N}")
        L = v + h
        total = round(D * fps)
        collapse = round(rs.get("collapse_s", 1.4) * fps)
        hold = round(rs.get("hold_s", 0.6) * fps)
        # knife turn-around pauses: vertical -> horizontal -> cross
        mean_guess = (total - collapse - hold) / (N + 1.35)
        # at least 10 frames: the knife needs that long to turn round safely, clear of the bar
        pause = max(10, min(14, round(1.6 * mean_guess)))
        window = total - collapse - hold - 2 * pause
        mean = window / (N - 1 + 1.35 + 0.35)        # lead-in before the first cut ~1.35 x mean
        lead = max(6, round(1.35 * mean))
        if rs.get("cut_in_frame0"):            # v5 (28 Nov 2026): the first cut is already happening on frame 1
            lead = 2
        cross_led = rs.get("order") == "cross_led"
        lw = None
        if cross_led:
            # v6.2 (6 Dec 2026, chat Claude): the knife only makes cross strokes, so slabs come off
            # (and fall as dust) from the very first stroke. No turn-around pauses.
            pause = 0
            window = total - collapse - hold
            mean = window / (N - 1 + 1.35 + 0.35)
            lead = 2 if rs.get("cut_in_frame0") else max(6, round(1.35 * mean))
            lead = rs.get("lead_frames", lead)          # 14 Dec 21:00 note: the knife parked upright on frame 0
        hs = rs.get("hold_share")
        frames = cut_frames(N, mean, frame + lead, {} if cross_led else {v: pause, v + h: pause}, even=bool(hs))
        if cross_led and rs.get("x_strokes"):
            # 14 Dec 2026 (chat Claude 21:00, point 1): the 10 round's opening with no flat knife: one
            # cross stroke per cross cut, each also making its share of the lengthwise and flat cuts
            mx = window / max(1, C - 1 + 1.35 + 0.35)
            fx = cut_frames(C, mx, frame + lead, {})
            frames = fx + [fx[-1]] * (N - C)
        lw = None if hs else rs.get("lengthwise_s")     # +hold: no squeezed burst of cuts at the start
        if lw and not cross_led and L > 0 and C > 0:
            # v6.2 (6 Dec 2026, chat Claude's review): the lengthwise and flat passes squeezed into
            # about the first "lengthwise_s" seconds as a fast blurred smear (rounds.knife_keys adds
            # in-between strokes), so rows start falling behind the knife after about a second; the
            # time freed goes to the cross pass, where the cubes fall
            pV = LW_TURN_VH if (v and h) else 0
            pX = LW_TURN_X
            Lf = round(lw * fps)
            lead = 2 if rs.get("cut_in_frame0") else 6          # straight in: no slow lead-in
            lead = rs.get("lead_frames", lead)                   # seedance test (12 Dec): 0.5 s before the first cut
            meanL = max(0.05, (Lf - lead - pV - pX) / L)
            fr, t = [], float(frame + lead)
            for k in range(L):
                if k:
                    t += meanL + (pV if k == v else 0)
                fr.append(int(round(t)))
            x0 = fr[-1] + pX
            cut_end = frame + total - collapse - hold
            mean = max(1.0, (cut_end - x0) / max(1, C - 1 + 0.35))
            frames = fr + cut_frames(C, mean, x0, {})
            pause = pX
        # The knife needs 2 frames per stroke (down, then up and over to the next plane).
        # Cuts closer than that are done in the same stroke as the one before: the fast
        # rounds then show a motion-blurred knife cutting several planes per frame.
        # v6.2: "stroke_frames" 1 lets the 10K round make a stroke every frame (rounds.knife_keys
        # adds extra in-between strokes, so the knife reads as a motion-blurred smear).
        sfr = rs.get("stroke_frames", 2)
        contact = None
        for k in range(N):
            sp = 1 if (lw and not cross_led and k < L) else sfr      # (squeezed passes: a stroke every frame)
            if contact is not None and frames[k] < contact + sp and (cross_led or k not in (v, v + h)):
                frames[k] = contact
            else:
                contact = frames[k]
        if cross_led:
            # deal the lengthwise and flat cuts out over the strokes in proportion, each stroke
            # ending with its cross cuts: every stroke dices its end of the object and cuts it off
            strokes = sorted(set(frames))
            G = len(strokes)
            if C < G:
                raise SystemExit(f"round {r}: \"order\": \"cross_led\" needs at least one cross cut per stroke "
                                 f"({C} cross cuts, {G} strokes)")
            seq = []
            for g, f in enumerate(strokes):
                xa, xb = round(C * g / G), round(C * (g + 1) / G)
                # the lengthwise and flat cuts done by the end of a stroke follow its cross cuts
                # (rounds.knife_contacts reads the same rule back from the knife's position)
                for kind, n in (("V", v), ("H", h)):
                    seq += [(f, kind)] * (cross_led_share(n, xb, C) - cross_led_share(n, xa, C))
                seq += [(f, "X")] * (xb - xa)
            frames = [f for f, _ in seq]
            kinds = [kd for _, kd in seq]
        # Optional: slower lengthwise passes. "lengthwise_extra_s" spreads extra time over the
        # vertical and horizontal passes only (and the turn before the cross pass), so their
        # cut lines build up where you can see them. The cross pass, where cubes fall, keeps
        # its exact timing, so its cached physics is still valid.
        extra = round(rs.get("lengthwise_extra_s", 0) * fps)
        if extra:
            f0, fL = frames[0], frames[L]          # shift by time, so cuts sharing a stroke stay together
            frames = [f + (round(extra * (f - f0) / (fL - f0)) if k <= L else extra)
                      for k, f in enumerate(frames)]
        dx, dy, dz = X / (C + 1), W / (v + 1), H / (h + 1)
        cuts = []
        if cross_led:
            cnt = {"V": 0, "H": 0, "X": 0}
            for f, kd in zip(frames, kinds):
                cnt[kd] += 1
                i = cnt[kd]
                pos = {"V": -W / 2 + dy * i, "H": H - dz * i, "X": X / 2 - dx * i}[kd]
                cuts.append({"frame": f, "kind": kd, "i": i, "pos": round(pos, 6)})
        for k, f in enumerate([] if cross_led else frames):
            if k < v:
                cuts.append({"frame": f, "kind": "V", "i": k + 1, "pos": round(-W / 2 + dy * (k + 1), 6)})
            elif k < v + h:
                i = k - v + 1
                # from the top layer down to the board (round 6 clip v3); i counts from the top
                cuts.append({"frame": f, "kind": "H", "i": i, "pos": round(H - dz * i, 6)})
            else:
                i = k - h - v + 1
                cuts.append({"frame": f, "kind": "X", "i": i, "pos": round(X / 2 - dx * i, 6)})
        import silhouette
        if obj.get("shape") in silhouette.SHAPES:     # cookie-cutter family (30 Nov 2026): the exact outline
            silhouette.use(obj["shape"])
            slabs = silhouette.slab_counts((X, W, H), h, v, C)
        else:
            slabs = slab_cell_counts((X, W, H), obj.get("roundness", 0.3), h, v, C, obj.get("roundness_x"), obj.get("egg"),
                                     obj.get("roundness_z"), obj.get("taper_z"))
        cubes_after = []                               # CUBES after each cross cut
        for i in range(1, C + 1):
            cubes_after.append(sum(slabs[:i]) + (slabs[C] if i == C else 0))
        last = frames[-1]
        end = frame + total - 1 + extra
        if last + collapse + hold > end:               # rounding: never cut into the collapse
            end = last + collapse + hold
        # the finale's ending (22 Nov 2026): after the last cut the knife lies flat and makes
        # one slow scrape that gathers the powder ridge into the cone, then lifts away for the
        # usual hold. Default for the last round when it is a powder round; "scrape_s": 0 turns it off.
        # 24 Nov 2026 (your call): NO scrape by default any more. The video ends 1 s after the
        # last cut has settled ("end_hold_s", default 1.0): last cut + collapse + 1 s, the powder
        # left as the ridge where it fell, no cone and no scrape sound. A recipe can still ask for
        # the old ending with "scrape_s" on its last round.
        look = rs.get("look", "cubes")
        scrape_s = rs.get("scrape_s", 0)
        scrape = None
        if scrape_s:
            push = round(scrape_s * fps)
            scrape = {"pre": SCRAPE_PRE, "push": push, "post": SCRAPE_POST}
            end = max(end, last + SCRAPE_PRE + push + SCRAPE_POST + hold)
        elif r == len(rounds_spec) and not v5:
            end = last + collapse + round(rs.get("end_hold_s", 1.0) * fps)
        v5_keys = {}
        if hs:
            # "+hold" try 2 (12 Dec 2026, chat Claude 11 Dec 20:15, from Cut Count's Turkey): in TIME, not
            # cuts. The first "hold_share" (55%) of the round's time the object stands whole, CUBES 0, cut
            # lines building, the knife at a steady rhythm. The rest is the collapse: it starts on the knife
            # side and spreads across, the far side standing until about half a second before the end, and
            # CUBES climbs the whole time, reaching the round's total on the last cut.
            burst = frame + round(hs * (last - frame))
            nw = max(2, last - burst)
            kc = next((c for c in cuts if c["frame"] >= burst and c["kind"] == "X"), cuts[-1])
            xk = kc["pos"] if kc["kind"] == "X" else X / 2
            v5_keys = {"burst": burst, "burst_frames": nw, "wave_frames": max(1, nw - 15), "wave": True,
                       "wave_x": xk, "release": "burst"}
            if rs.get("follow"):
                v5_keys["follow"] = True
        # "fall as you cut" (4 Dec 2026, chat Claude, #039 test): "release": "rows" turns a v5/v6 cube
        # round back into v4's rows-fall-as-freed (no hold, no burst), so a pile grows beside the
        # shrinking object while it is cut
        if v5 and rs.get("release") != "rows" and not hs:
            # v5 "hold, then collapse" (STRATEGY.md, 28 Nov 2026): the object keeps its shape through
            # every cut of the round; one burst a few frames after the last cut (the knife lifting
            # away) collapses it all at once. CUBES stays 0 until then and counts up over the burst.
            burst = last + rs.get("burst_delay", 6)
            nb = max(1, round(rs.get("burst_s", 0.3) * fps))
            end = max(frame + total - 1, burst + nb + hold)
            v5_keys = {"burst": burst, "burst_frames": nb, "release": rs.get("release", "burst")}
            if rs.get("follow"):
                # "follow" (10K drop finale, 4 Dec 2026): the round keeps its length, but the powder lets
                # go slab by slab as the knife frees it (powder_round), from the first cross cut on;
                # CUBES climbs over the cross pass and lands as the last slab settles
                fb = min(c["frame"] for c in cuts if c["kind"] == "X") if cross_led else frames[L]
                v5_keys.update({"burst": fb, "burst_frames": max(1, burst + nb - fb), "follow": True})
            if rs.get("loop_s"):
                # the loop (62-66 s): the heap reassembles into the whole object and the knife comes
                # back down into its frame-1 pose, so the last frame leads straight into frame 1
                v5_keys["loop_start"] = end + 1
                v5_keys["loop_frames"] = round(rs["loop_s"] * fps)
                end += v5_keys["loop_frames"]
        visual = None
        if rs.get("visual_cuts"):
            vv, vh, vc = choose_split(rs["visual_cuts"], X, W, H)
            visual = {"v": vv, "h": vh, "cross": vc,
                      "cell_mm": [round(X / (vc + 1) * 1000, 3), round(W / (vv + 1) * 1000, 3), round(H / (vh + 1) * 1000, 3)]}
        out.append({"round": r, "cuts": N, "lengthwise": L, "cross": C, "h": h, "v": v, "visual": visual,
                    "cell_mm": [round(dx * 1000, 3), round(dy * 1000, 3), round(dz * 1000, 3)],
                    "start": frame, "end": end, "cut_list": cuts,
                    "collapse_start": last + 2, "collapse_frames": collapse,
                    "fall_start": v5_keys.get("burst", min((c["frame"] for c in cuts if c["kind"] == "X"), default=frames[min(L, N - 1)])),   # rows (v5: everything) start falling
                    "slab_cubes": slabs, "cubes_after_cross": cubes_after,
                    "cubes_final": cubes_after[-1], "mean_interval": round(mean, 2), "pause": pause,
                    "look": rs.get("look", "cubes"), "scrape": scrape, **v5_keys,
                    # falling settings, if the recipe sets any (see rounds.simulate_fall)
                    **{k: rs[k] for k in ("friction", "tip", "sim_cube_m", "substeps", "angular_damping", "slide_cells",
                                          "cut_in_frame0", "visual_cuts", "restitution", "top_first", "burst_push", "clear_core",
                                          "finale", "static_hiss", "crunch", "halves_lean_deg", "halves_push_mm",
                                          "order", "stroke_frames", "smear", "heap", "halves_flat", "lengthwise_s",
                                          "halves_restitution", "halves_angular_damping", "halves_linear_damping",
                                          "halves_friction", "halves_settle_frames", "burst_push",
                                          "halves_travel", "halves_camera_max", "hold_time", "wave_s", "rpm", "park_frames") if k in rs}})
        frame = end + 1
    return out


# the ending scrape, in frames after the last cut: lift and lay the knife flat, push, lift away
SCRAPE_S = 1.4          # the push itself: slow
SCRAPE_PRE = 16         # last cut -> knife flat on the board at the ridge's left end
SCRAPE_POST = 18        # end of the push -> knife out of shot


def scrape_frames(rd):
    """(down, done, gone) for a round that ends with the scrape, else None: the knife lands
    flat on the board, finishes its push, and has left the shot. Counted from the last cut,
    so it stays right when rounds are shifted for a test clip."""
    s = rd.get("scrape")
    if not s:
        return None
    down = rd["cut_list"][-1]["frame"] + s["pre"]
    return down, down + s["push"], down + s["push"] + s["post"]


def scrape_ease(u):
    """Where the push is at u (0..1) of its time: Blender's SINE ease-in-out, the same curve
    the knife's keyframes use, so the powder moves exactly with the blade."""
    u = min(1.0, max(0.0, u))
    return (1 - math.cos(math.pi * u)) / 2


def burst_share(rd, f):
    """v5: how far the collapse is at frame f (0 before the burst, 1 once it is over)."""
    if f < rd["burst"]:
        return 0.0
    return min(1.0, (f - rd["burst"] + 1) / rd["burst_frames"])


def counts_at(rd, f):
    """(CUTS, CUBES) shown at frame f of round rd."""
    cuts = sum(1 for c in rd["cut_list"] if c["frame"] <= f)
    if "burst" in rd:
        # v5: CUBES stays 0 while the object holds its shape, then counts up over the collapse
        # (an exact jump for a few big pieces; a fast climb, on a log scale, for millions/billions)
        u = burst_share(rd, f)
        n = rd["cubes_final"]
        ls = rd.get("loop_start")
        if ls and f >= ls:
            # the loop: the heap reassembles, CUTS is back to 0 and CUBES counts back down to 0
            k = min(1.0, (f - ls + 1) / max(1, rd["loop_frames"] - 10))
            cuts = 0
            u = 1 - k
        if u <= 0:
            return cuts, 0
        if u >= 1:
            return cuts, n
        if rd.get("wave"):
            # +hold try 2: shaped like Cut Count's Turkey 10K round (about 4% of the total 30% into the
            # collapse, 37% at 60%, 79% at 85%), reaching the total on the last cut
            return cuts, max(1, int(round(n * u ** 2.2)))
        if n < 1000:
            return cuts, n
        return cuts, int(round(10 ** (u * math.log10(n))))
    crosses = cuts - rd["lengthwise"]
    cubes = rd["cubes_after_cross"][crosses - 1] if crosses > 0 else 0
    return cuts, cubes


def cubes_text(n):
    """CUBES is exact while small, then shown with the approximately sign."""
    if n < 10000:
        return f"{n:,}"
    if n >= 1_000_000_000:                 # v5 finale: "≈12.4 BILLION" fits the frame, 12 digits don't
        b = n / 1e9
        return f"≈{b:.1f} BILLION" if b < 100 else f"≈{b:,.0f} BILLION"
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
        print(f"round {rd['round']}: {rd['cuts']} cuts = {rd['v']} vertical + {rd['h']} horizontal + "
              f"{rd['cross']} cross; cells {rd['cell_mm']} mm; CUBES {cubes_text(rd['cubes_final'])} "
              f"({rd['cubes_final']}); {span:.1f} s; cuts from {(f[0] - rd['start']) / 30:.2f} s, "
              f"{rd['cuts'] / ((f[-1] - f[0]) / 30):.1f} cuts/s, max per frame "
              f"{max(f.count(x) for x in set(f))}")
    print(f"total {total:.1f} s")
