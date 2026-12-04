"""Cookie-cutter shapes (30 Nov 2026, gingerbread man): a flat cookie cut from a 2D outline,
with a round rim (a half circle all the way round the edge, like a baked cookie).

Plain numpy, no Blender, so the cut plan (rounds_plan), the knife, the qc checks and the powder
all use the same exact shape as the mesh (objects.py builds the mesh from these functions).

The outline is a 2D signed distance: sdf(x, y) < 0 inside, in metres, the cookie lying flat on
the board (z up), centred on the origin, its head toward +y (away from the camera, so it stands
upright on screen). A point (x, y, z) is inside the cookie when its depth inside the outline
d = -sdf(x, y) gives a half-height hh(d) = (H / 2) * sqrt(1 - (1 - d / R)^2) for d < R
(R = H / 2, the rim's radius) and H / 2 beyond, and |z - H / 2| <= hh.

Recipe: "object": {"shape": "gingerbread", "size": [X, W, H]}; X and W are the outline's
bounding box (filled in from the outline, checked), H the cookie's thickness.
"""
import numpy as np

# ---------------------------------------------------------------- the outline
# Gingerbread man, in metres. Head toward +y. Sizes chosen so the whole man is about 8.3 cm
# across the arms and 9.1 cm from head to feet.
GINGERBREAD = {
    "head": ((0.0, 0.0300), 0.0150),                        # circle: centre, radius
    "body": ((0.0, -0.0105), (0.0, 0.0120), 0.0170),        # capsule: a, b, radius
    "arms": ((-0.0140, 0.0085), (-0.0330, 0.0030), 0.0080),  # left arm; the right one is mirrored
    "legs": ((-0.0085, -0.0160), (-0.0175, -0.0370), 0.0088),
    "blend": 0.0035,                                        # smooth joins (neck, armpits, crotch)
    "dy": 0.0004,                                           # shift so the bounding box is centred
}


# Candy cane (30 Nov 2026): a tube lying flat, its outline as wide as the cookie is thick, so the
# round rim makes the cross-section a full circle. A straight stick along x, then a half-circle
# hook at the +x end curling toward +y, then a short tail back toward -x.
CANDY_CANE = {
    "kind": "cane",
    "stick": (-0.0373, 0.0247),      # x from .. to, at y = 0 (the hook starts at the right end)
    "hook_r": 0.0125,                # the hook's centreline radius
    "tail": 0.006,                   # straight tail after the hook, back toward -x
    "r": 0.0062,                     # tube radius: a hair over H / 2 (0.006), so the top keeps a thin flat strip
    "dy": -0.0125,                   # shift so the bounding box is centred
}

# Gummy bear (1 Dec 2026, #039): the same flat-outline family as the gingerbread man, plumper
# (a thick round rim makes it a soft pillow), with round ears, a round belly and short stubby
# limbs. Head toward +y. About 6.6 cm across the arms and 8.6 cm from ears to feet.
GUMMY_BEAR = {
    "head": ((0.0, 0.0255), 0.0148),
    "ears": ((-0.0115, 0.0372), 0.0068),                    # left ear; the right one is mirrored
    "body": ((0.0, -0.0145), (0.0, -0.0010), 0.0175),
    "arms": ((-0.0135, 0.0030), (-0.0250, 0.0055), 0.0070),
    "legs": ((-0.0105, -0.0290), (-0.0135, -0.0365), 0.0095),
    "blend": 0.0022,
    "rim_r": 0.0060,                                        # the rim reaches 6 mm in (the ears are 6.8 mm)
    "dy": 0.0010,                                           # shift so the bounding box is centred
}

# Pizza slice (1 Dec 2026, #041): a circle sector lying flat, its tip toward the camera (-y) and
# the curved crust edge at the back (+y), corners rounded. "L" is the slice's radius (tip to
# crust), "half_deg" half its angle, "rc" the corner rounding.
PIZZA_SLICE = {
    "kind": "pie",
    "L": 0.090,
    "half_deg": 21.0,
    "rc": 0.004,
    "rim_r": 0.0045,
    "dy": 0.0,
}

# Game controller (1 Dec 2026, #043): generic, no brand shape. Lying flat, face up: a wide body
# with two grips angling down toward the camera (-y). About 9 cm across, 6.3 cm deep.
CONTROLLER = {
    "kind": "controller",
    "body": ((-0.0225, 0.0075), (0.0225, 0.0075), 0.0185),  # capsule: a, b, radius
    "grip": ((-0.0265, 0.0040), (-0.0335, -0.0195), 0.0125),  # left grip; the right one is mirrored
    "blend": 0.0060,
    "rim_r": 0.0085,
    "dy": 0.0030,                                           # shift so the bounding box is centred
}



def _centred(pts):
    """Shift outline points so their bounding box is centred on the origin."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [(round(x - cx, 5), round(y - cy, 5)) for x, y in pts]


def _mirror(right):
    """A left-right symmetric outline from its right half, listed top to bottom (x >= 0)."""
    return right + [(-x, y) for x, y in reversed(right) if x > 0]


# Christmas tree cookie (4 Dec 2026, #046): three stacked tiers and a short trunk, a rounded
# polygon. Head (the tip) toward +y. About 7.6 cm across the bottom tier and 8.6 cm tall.
TREE = {
    "kind": "poly",
    "pts": _centred(_mirror([(0.0, 0.045), (0.019, 0.022), (0.010, 0.022), (0.029, 0.001), (0.018, 0.001),
                             (0.038, -0.024), (0.0075, -0.024), (0.0075, -0.039), (0.0, -0.039)])),
    "rc": 0.0018,                       # corner rounding: soft baked edges, the tips still read
    "rim_r": 0.0035,
    "dy": 0.0,
}

# Christmas stocking cookie (4 Dec 2026, #053): a straight leg with a wide cuff at the top and
# the foot pointing to +x at the bottom, a rounded polygon. About 6.6 cm across, 8.6 cm tall.
STOCKING = {
    "kind": "poly",
    "pts": _centred([(-0.020, 0.043), (0.014, 0.043), (0.014, 0.030), (0.011, 0.030), (0.011, -0.010),
                     (0.030, -0.015), (0.038, -0.027), (0.032, -0.039), (0.004, -0.043), (-0.014, -0.038),
                     (-0.018, -0.026), (-0.017, 0.030), (-0.020, 0.030)]),
    "rc": 0.0035,
    "rim_r": 0.0040,
    "dy": 0.0,
}

# Star cookie (4 Dec 2026, #056, the swap for the Swiss roll): a plump five-point star, one point
# toward +y, rounded tips. About 8.6 cm across and 8.2 cm tall (rounding included).
def _star(R, r, n=5):
    import math
    return [(round((R if k % 2 == 0 else r) * math.cos(math.pi / 2 + k * math.pi / n), 5),
             round((R if k % 2 == 0 else r) * math.sin(math.pi / 2 + k * math.pi / n), 5)) for k in range(2 * n)]


STAR = {
    "kind": "poly",
    "pts": _centred(_star(0.0405, 0.0198)),
    "rc": 0.005,                        # well-rounded tips (preview 1 at 3 mm showed shading streaks on a point)
    "rim_r": 0.004,
    "dy": 0.0,
}

SPECS = {"gingerbread": GINGERBREAD, "candy_cane": CANDY_CANE, "gummy_bear": GUMMY_BEAR, "pizza_slice": PIZZA_SLICE,
         "controller": CONTROLLER, "tree_cookie": TREE, "stocking_cookie": STOCKING,
         "star_cookie": STAR}
SHAPES = set(SPECS)
ACTIVE = GINGERBREAD


def use(name):
    """Pick the outline every function below uses by default (one recipe per process)."""
    global ACTIVE
    ACTIVE = SPECS[name]
    return ACTIVE


def cane_path(spec=None):
    """The cane's centreline pieces in the outline's own frame (before the dy shift):
    stick end x, hook centre (x, y), hook radius, tail end x."""
    spec = spec or ACTIVE
    x0, x1 = spec["stick"]
    R = spec["hook_r"]
    return x0, x1, (x1, R), R, x1 - spec["tail"]


def _cane(x, y, spec):
    x0, x1, (cx, cy), R, xt = cane_path(spec)
    r = spec["r"]
    d = _capsule(x, y, (x0, 0.0), (x1, 0.0), r)                   # the stick
    d = np.minimum(d, _capsule(x, y, (x1, 2 * R), (xt, 2 * R), r))  # the tail
    ring = np.abs(np.hypot(x - cx, y - cy) - R) - r                 # the hook: right half ring
    d = np.minimum(d, np.where(x >= cx, ring, np.inf))
    return d


def pie_apex(spec=None):
    """The slice's tip (x, y) in world coordinates (after the dy shift)."""
    spec = spec or ACTIVE
    return 0.0, -spec["L"] / 2 + spec.get("rc", 0.0) + spec.get("dy", 0.0)


def _pie(x, y, spec):
    """Exact signed distance to a circle sector (tip at the origin of the slice's own frame,
    opening toward +y), rounded by rc."""
    th = np.radians(spec["half_deg"])
    c, sn = np.cos(th), np.sin(th)
    rc = spec.get("rc", 0.0)
    r = spec["L"] - 2 * rc
    px = np.abs(x)
    py = y + spec["L"] / 2 - rc
    l = np.hypot(px, py) - r
    t = np.clip(px * sn + py * c, 0.0, r)
    m = np.hypot(px - sn * t, py - c * t)
    side = np.sign(c * px - sn * py)
    return np.maximum(l, m * side) - rc


def _circle(x, y, c, r):
    return np.hypot(x - c[0], y - c[1]) - r


def _capsule(x, y, a, b, r):
    ax, ay = a
    bx, by = b
    px, py = x - ax, y - ay
    vx, vy = bx - ax, by - ay
    t = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0.0, 1.0)
    return np.hypot(px - vx * t, py - vy * t) - r


def _poly(x, y, pts):
    """Exact signed distance to a closed polygon (any shape, convex or not; Inigo Quilez's method)."""
    P = np.asarray(pts, dtype=float)
    d = np.full(np.shape(x), np.inf)
    sgn = np.ones(np.shape(x))
    n = len(P)
    for i in range(n):
        ax, ay = P[i - 1]
        bx, by = P[i]
        ex, ey = ax - bx, ay - by
        wx, wy = x - bx, y - by
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0.0, 1.0)
        d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
        c1, c2, c3 = y >= by, y < ay, ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        sgn = np.where(flip, -sgn, sgn)
    return sgn * d


def _smin(a, b, k):
    """Smooth union (polynomial smooth minimum): rounds the inside corners where parts meet."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sdf(x, y, spec=None):
    spec = spec or ACTIVE
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float) - spec.get("dy", 0.0)
    if spec.get("kind") == "cane":
        return _cane(x, y, spec)
    if spec.get("kind") == "pie":
        return _pie(x, y, spec)
    if spec.get("kind") == "poly":
        return _poly(x, y, spec["pts"]) - spec.get("rc", 0.0)
    if spec.get("kind") == "controller":
        d = _capsule(x, y, *spec["body"])
        a, b, r = spec["grip"]
        return _smin(d, _capsule(-np.abs(x), y, a, b, r), spec["blend"])
    k = spec["blend"]
    ax = np.abs(x)                       # left-right mirror: build the left half, use |x|
    d = _capsule(x, y, *spec["body"])
    d = _smin(d, _circle(x, y, *spec["head"]), k)
    a, b, r = spec["arms"]
    d = _smin(d, _capsule(-ax, y, a, b, r), k)
    a, b, r = spec["legs"]
    d = _smin(d, _capsule(-ax, y, a, b, r), k)
    if "ears" in spec:                   # gummy bear
        c, r = spec["ears"]
        d = _smin(d, _circle(-ax, y, c, r), k * 0.6)
    return d


def grad(x, y, spec=None, e=1e-6):
    gx = (sdf(x + e, y, spec) - sdf(x - e, y, spec)) / (2 * e)
    gy = (sdf(x, y + e, spec) - sdf(x, y - e, spec)) / (2 * e)
    n = np.hypot(gx, gy) + 1e-12
    return gx / n, gy / n


def bbox(spec=None, step=0.0002):
    """The outline's extent [x0, x1, y0, y1], measured on a fine grid."""
    xs = np.arange(-0.07, 0.07, step)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    ins = sdf(X, Y, spec) < 0
    xi = np.nonzero(ins.any(1))[0]
    yi = np.nonzero(ins.any(0))[0]
    return xs[xi[0]], xs[xi[-1]], xs[yi[0]], xs[yi[-1]]


# ---------------------------------------------------------------- the 3D cookie
def half_height(d, H):
    """Half the cookie's thickness at depth d inside the outline (0 outside). The rim is a half
    circle (radius H / 2), or a half ellipse when the outline sets "rim_r" (its reach inward):
    the gummy bear is thicker than its arms are wide."""
    R = H / 2
    Rr = ACTIVE.get("rim_r", R)
    u = np.clip(1 - np.asarray(d, dtype=float) / Rr, 0.0, 1.0)
    hh = R * np.sqrt(np.clip(1 - u * u, 0.0, 1.0))
    return np.where(np.asarray(d) > 0, hh, 0.0)


def inside(P, H, spec=None, margin=0.0):
    """P: (n, 3) points; True where the point is inside the cookie (margin > 0 = a bit outside too)."""
    P = np.asarray(P, dtype=float)
    d = -sdf(P[:, 0], P[:, 1], spec)
    return np.abs(P[:, 2] - H / 2) <= half_height(d + margin, H)


def top(x, y, H, spec=None):
    """Height of the cookie's top surface above (x, y); 0 off the cookie."""
    d = -sdf(x, y, spec)
    hh = half_height(d, H)
    return np.where(hh > 0, H / 2 + hh, 0.0)


def front_y(z, H, spec=None, step=0.0002):
    """How far the cookie reaches toward the front (-y) at height z: the flat knife's way out."""
    hh_need = abs(z - H / 2)
    R = H / 2
    if hh_need >= R:
        return 0.0
    # depth inside the outline needed for that height: invert half_height
    d_need = (spec or ACTIVE).get("rim_r", R) * (1 - np.sqrt(max(0.0, 1 - (hh_need / R) ** 2)))
    xs = np.arange(-0.07, 0.07, step)
    ys = np.arange(-0.07, 0.07, step)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    ok = -sdf(X, Y, spec) >= d_need
    if not ok.any():
        return 0.0
    return float(-Y[ok].min())


def slab_counts(size, h, v, c, spec=None, chunk=400_000):
    """Cells with cookie in each cross slab, slab 0 = right end (+x), for a cut grid of v
    lengthwise, h horizontal and c cross cuts over the bounding box size (X, W, H). A cell
    counts when its centre is inside the cookie (the plan's CUBES; the rounds with real pieces
    count the pieces they build)."""
    X, W, H = size
    yc = -W / 2 + W / (v + 1) * (np.arange(v + 1) + 0.5)
    dz = H / (h + 1)
    zc = dz * (np.arange(h + 1) + 0.5)                      # cell centres from the board up
    xc = X / 2 - X / (c + 1) * (np.arange(c + 1) + 0.5)     # slab 0 at +x
    zoff = np.sort(np.abs(zc - H / 2))                      # each cell's distance from the middle
    counts = np.zeros(c + 1, dtype=np.int64)
    per = max(1, chunk // len(yc))
    for i0 in range(0, len(xc), per):
        XX, YY = np.meshgrid(xc[i0:i0 + per], yc, indexing="ij")
        hh = half_height(-sdf(XX, YY, spec), H)
        # z cells inside a column = cells whose centre is within hh of the middle
        n = np.searchsorted(zoff, hh, side="right")
        counts[i0:i0 + per] = n.sum(1)
    return [int(k) for k in counts]


# ---------------------------------------------------------------- the mesh (rings)
def outline(n=720, spec=None):
    """n points evenly spaced along the outline, counter-clockwise, and their outward normals."""
    step = 0.0002
    x0, x1, y0, y1 = bbox(spec, step)
    # march round the outline: points on a fine polar ray fan won't do (it isn't star-shaped
    # round the armpits), so trace the zero contour with marching squares and resample it
    # (grid nudged off round numbers, so no grid point sits exactly on the outline: those made
    # zero-length segments that broke the chaining)
    xs = np.arange(x0 - 0.002, x1 + 0.002, step) + 0.0000317
    ys = np.arange(y0 - 0.002, y1 + 0.002, step) + 0.0000223
    G = sdf(*np.meshgrid(xs, ys, indexing="ij"), spec)
    segs = []
    for i in range(len(xs) - 1):
        a, b = G[i, :-1], G[i + 1, :-1]
        cc, dd = G[i + 1, 1:], G[i, 1:]
        for j in np.nonzero((np.sign(a) != np.sign(b)) | (np.sign(b) != np.sign(cc))
                            | (np.sign(cc) != np.sign(dd)) | (np.sign(dd) != np.sign(a)))[0]:
            corners = [(xs[i], ys[j], a[j]), (xs[i + 1], ys[j], b[j]),
                       (xs[i + 1], ys[j + 1], cc[j]), (xs[i], ys[j + 1], dd[j])]
            pts = []
            for k in range(4):
                (px, py, pv), (qx, qy, qv) = corners[k], corners[(k + 1) % 4]
                if (pv < 0) != (qv < 0):
                    t = pv / (pv - qv)
                    pts.append((px + (qx - px) * t, py + (qy - py) * t))
            if len(pts) == 2 and np.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]) > 1e-9:
                segs.append(pts)
    # chain the segments into one loop
    from collections import defaultdict
    key = lambda p: (round(p[0] / 1e-7), round(p[1] / 1e-7))
    nb = defaultdict(list)
    for s0, s1 in segs:
        nb[key(s0)].append(s1)
        nb[key(s1)].append(s0)
    start = segs[0][0]
    loop, prev, cur = [start], None, start
    for _ in range(len(segs) + 2):
        nxt = [q for q in nb[key(cur)] if key(q) != key(cur) and (prev is None or key(q) != key(prev))]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        if key(cur) == key(start):
            break
        loop.append(cur)
    L = np.array(loop)
    # resample evenly by arc length
    seg = np.hypot(*np.diff(np.vstack([L, L[:1]]), axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n, endpoint=False)
    Lc = np.vstack([L, L[:1]])
    P = np.stack([np.interp(t, s, Lc[:, 0]), np.interp(t, s, Lc[:, 1])], 1)
    # counter-clockwise (positive area)
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0:
        P = P[::-1].copy()
    gx, gy = grad(P[:, 0], P[:, 1], spec)
    return P, np.stack([gx, gy], 1)


def inset(P, d, spec=None, iters=4):
    """The outline points moved inward to depth d (exactly on the level sdf = -d)."""
    Q = P.copy()
    gx, gy = grad(Q[:, 0], Q[:, 1], spec)
    Q = Q - np.stack([gx, gy], 1) * d
    for _ in range(iters):
        e = sdf(Q[:, 0], Q[:, 1], spec) + d
        gx, gy = grad(Q[:, 0], Q[:, 1], spec)
        Q = Q - np.stack([gx, gy], 1) * e[:, None]
    return Q


def rings(H, n=720, steps=16, spec=None):
    """The cookie's skin as rings round the rim, bottom cap edge first, top cap edge last:
    a list of (n, 3) arrays. Ring k sits at angle th from -90 to +90 degrees round the rim."""
    P, _ = outline(n, spec)
    R = H / 2
    Rr = (spec or ACTIVE).get("rim_r", R)
    out = []
    for k in range(steps + 1):
        th = -np.pi / 2 + np.pi * k / steps
        d = Rr * (1 - np.cos(th))
        Q = inset(P, d, spec) if d > 1e-7 else P
        z = H / 2 + R * np.sin(th)
        out.append(np.column_stack([Q, np.full(len(Q), z)]))
    return out


if __name__ == "__main__":
    x0, x1, y0, y1 = bbox()
    print("bbox x %.4f..%.4f y %.4f..%.4f -> size %.4f x %.4f" % (x0, x1, y0, y1, x1 - x0, y1 - y0))
    P, N = outline()
    print("outline points", len(P))
    print("front_y at mid", front_y(0.006, 0.012))
    print("slab counts 10x?", sum(slab_counts((x1 - x0, y1 - y0, 0.012), 3, 6, 7)))
