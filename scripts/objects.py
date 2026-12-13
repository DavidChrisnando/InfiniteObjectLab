"""
Object library: builds the object to be cut from a recipe.

Every object is a closed, solid mesh (no holes), sitting on the board (bottom
at z = 0), centred on x = 0, y = 0. Closed meshes matter: the slicer fills each
cut with a solid face, which only works if the outside has no gaps.

Recipe example:
    "object": {"shape": "rounded_box", "size": [0.09, 0.06, 0.032], "roundness": 0.3}

Shapes so far:
    rounded_box  soap bar, cake, brick (roundness 0.1 = boxy, 1.0 = egg-like)
    sphere       apple, ball, marble
    lime, onion  lying on their side, stem axis along X: an ellipsoid body plus real end
                 details (lime nubs; onion neck and root). Smooth-shaded.
    cucumber     the cylinder family (24 Nov 2026): a long round body along X with rounded,
                 tapered ends ("roundness_x"), slightly bowed; smooth-shaded.
    chocolate_slab  a real milk chocolate bar (22 Nov 2026): thin plate with a grid of tapered,
                 bevelled squares, each with a small pressed rectangle, joined by grooves.
                 A modelled shape: shaded with its own flat faces (MESH_SHAPES below).
"""

import bpy
import bmesh


def _rounded_box(bm, size, roundness):
    # Start from a dense sphere and push each point toward the box corners.
    # Smaller exponent = flatter sides and sharper corners.
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    e = max(0.05, min(1.0, roundness))
    for v in bm.verts:
        v.co = [(abs(c) ** e) * (1 if c >= 0 else -1) for c in v.co]
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)


def _sphere(bm, size):
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=(sx / 2, sy / 2, sz / 2), verts=bm.verts)


def _profile(n, cell, groove, taper, bevel, recess_w, recess_ramp):
    """1-D breakpoints (position, square height 0..1, recess 0..1) across n squares of width
    cell, starting at 0. Square height: 0 in the groove, up the tapered wall, round the
    small bevel to 1 on the top. Recess: 1 inside the pressed rectangle, ramping at its edge."""
    pts = []
    for i in range(n):
        x0 = i * cell
        local = [(0.0, 0.0), (groove / 2, 0.0), (groove / 2 + taper, 0.85), (groove / 2 + taper + bevel, 1.0)]
        c = cell / 2
        rw = recess_w / 2
        local += [(c - rw - recess_ramp, 1.0), (c - rw, 1.0), (c + rw, 1.0), (c + rw + recess_ramp, 1.0)]
        local += [(cell - groove / 2 - taper - bevel, 1.0), (cell - groove / 2 - taper, 0.85),
                  (cell - groove / 2, 0.0)]
        for u, hgt in local:
            if c - rw - recess_ramp < u < c + rw + recess_ramp:
                rec = 1.0 if c - rw <= u <= c + rw else 0.0
            else:
                rec = 0.0
            pts.append((x0 + u, hgt, rec))
    pts.append((n * cell, 0.0, 0.0))
    return sorted({round(p[0], 9): p for p in pts}.values())     # one point per position


def _chocolate_slab(bm, spec):
    """Heightfield over a grid whose lines sit exactly on every wall, bevel and recess edge,
    so the tapered walls stay straight and sharp with few vertices (a frustum is exactly
    min(profile_x, profile_y)). Closed: top surface, flat bottom, four side walls."""
    X, W, H = spec["size"]
    nx, ny = spec.get("squares", [8, 4])
    plate = spec.get("plate_mm", 3.5) / 1000
    groove = spec.get("groove_mm", 1.0) / 1000
    taper = spec.get("taper_mm", 1.6) / 1000
    bevel = spec.get("bevel_mm", 0.6) / 1000
    recess_d = spec.get("recess_mm", 0.35) / 1000
    chamfer = spec.get("chamfer_mm", 0.4) / 1000   # keep below half the groove
    cx, cy = X / nx, W / ny
    rx = _profile(nx, cx, groove, taper, bevel, spec.get("recess_frac", [0.42, 0.3])[0] * cx, 0.0005)
    ry = _profile(ny, cy, groove, taper, bevel, spec.get("recess_frac", [0.42, 0.3])[1] * cy, 0.0005)
    # chamfer the plate edge: an extra line just inside each end
    def with_chamfer(pr, L):
        pr = list(pr)
        pr.insert(1, (chamfer, 0.0, 0.0))
        pr.insert(len(pr) - 1, (L - chamfer, 0.0, 0.0))
        return sorted({round(p[0], 9): p for p in pr}.values())
    rx, ry = with_chamfer(rx, X), with_chamfer(ry, W)
    xs = [p[0] - X / 2 for p in rx]
    ys = [p[0] - W / 2 for p in ry]
    top = []
    for j, (_, hy, ry_rec) in enumerate(ry):
        row = []
        for i, (_, hx, rx_rec) in enumerate(rx):
            z = plate + (H - plate) * min(hx, hy) - recess_d * min(rx_rec, ry_rec)
            if i in (0, len(rx) - 1) or j in (0, len(ry) - 1):
                z = plate - chamfer          # the chamfered outer edge of the plate
            row.append(bm.verts.new((xs[i], ys[j], z)))
        top.append(row)
    bot = [[bm.verts.new((xs[i], ys[j], 0.0)) for i in range(len(xs))] for j in range(len(ys))]
    NX, NY = len(xs), len(ys)
    for j in range(NY - 1):
        for i in range(NX - 1):
            bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
            bm.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]))
    ring = [(0, i) for i in range(NX - 1)] + [(j, NX - 1) for j in range(NY - 1)] + \
           [(NY - 1, i) for i in range(NX - 1, 0, -1)] + [(j, 0) for j in range(NY - 1, 0, -1)]
    for k in range(len(ring)):
        (j0, i0), (j1, i1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((top[j0][i0], bot[j0][i0], bot[j1][i1], top[j1][i1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def _lying_fruit(bm, spec, kind):
    """Round fruit and veg lying on their side, their stem axis along X (the bar's long axis),
    so the details that stick out (a lime's nubs, an onion's neck and root) sit at the two
    ends, where the knife's tip and heel already pass. The body is an exact ellipsoid of
    "size", which is also the knife's model of it (roundness 1.0)."""
    import math
    X, W, H = spec["size"]
    # pomegranate (30 Nov 2026): more rings, so the crown's walls and tips get enough vertices
    bmesh.ops.create_uvsphere(bm, u_segments=spec.get("u_segments", 128),
                              v_segments=spec.get("v_segments", 96), radius=1.0)
    # poles along X (pole-to-pole lines run along the fruit, like an onion's skin)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "Y"))
    for v in bm.verts:
        x, y, z = v.co
        u = x                                    # -1 .. 1 along the axis
        r = (y * y + z * z) ** 0.5               # 0 at the poles
        if kind == "lime":
            nub = spec.get("nub_mm", 3.0) / 1000 / (X / 2)
            t = max(0.0, (abs(u) - 0.82) / 0.18)
            x = u * (1 + nub * t ** 3)           # both ends drawn out into a soft point
            if spec.get("dent_mm"):              # lemon (25 Nov 2026): gently uneven, inward only
                dn = spec["dent_mm"] / 1000 / (H / 2)
                nn = (math.sin(2.3 * u + 1.1 * y + 0.2) * math.sin(1.5 * z - 0.7 * u + 1.7)
                      + 0.6 * math.sin(3.1 * y + 2.2 * z + 0.8) * math.sin(2.6 * u + 0.5))
                kk = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, nn / 1.2)))
                x, y, z = x * kk, y * kk, z * kk
        elif kind == "egg":
            # 24 Nov 2026: a hen's egg lying on its side, narrow end at +X. The cross-section
            # shrinks along X by rounds_plan.egg_taper (also the knife's and the plan's model).
            import rounds_plan
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), spec.get("egg", -0.12))
            y, z = y * f, z * f
        elif kind == "kiwi":
            # 24 Nov 2026 (v2, your notes): a real kiwi, not a plain oval. Lying on its side, stem
            # end at +X. Cross-section an ellipse (size W x H, e.g. 5.5 x 4.5 cm), a slightly
            # narrower stem end (the egg taper, which the knife's model also has), gentle uneven
            # dents (inward only, so nothing pokes outside the cube grid; at most "dent_mm"),
            # a small sunken scar at the stem end and a tiny raised nub at the blossom end.
            import rounds_plan
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), spec.get("egg", -0.06))
            y, z = y * f, z * f
            dn = spec.get("dent_mm", 0.45) / 1000 / (H / 2)
            n = (math.sin(2.1 * u + 1.3 * y + 0.7) * math.sin(1.7 * z - 0.9 * u + 2.1)
                 + 0.6 * math.sin(3.3 * y + 2.6 * z + 0.4) * math.sin(2.9 * u + 1.1)
                 + 0.4 * math.sin(4.7 * u - 3.9 * z + 1.9 * y + 0.3))
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.4)))
            x, y, z = x * k, y * k, z * k
            rr = (y * y + z * z) ** 0.5
            if u > 0 and rr < 0.14:                     # stem scar: a small sunken disc
                x -= spec.get("scar_mm", 0.5) / 1000 / (X / 2) * (1 - (rr / 0.14) ** 2)
            if u < 0 and rr < 0.09:                     # blossom end: a tiny raised point
                x -= spec.get("nub_mm", 0.8) / 1000 / (X / 2) * (1 - (rr / 0.09) ** 2) ** 2
        elif kind in ("dragonfruit", "coconut", "mango"):
            # 26 Nov 2026: round fruit lying on its side, stem end at +X, with the egg taper (also the
            # knife's model) and gentle inward dents. The dragon fruit also gets leafy scales raised
            # out of the skin, at the centres listed in the recipe ("scales": [[u, phi], ...]), each
            # a pointed flap rising toward its tip (pointing to +X, the stem end).
            import rounds_plan
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), spec.get("egg", 0.0) or None)
            y, z = y * f, z * f
            dn = spec.get("dent_mm", 0.5) / 1000 / (H / 2)
            n = (math.sin(2.0 * u + 1.6 * y + 0.6) * math.sin(1.5 * z - 1.2 * u + 0.4)
                 + 0.6 * math.sin(3.2 * y - 2.0 * z + 0.7) * math.sin(2.4 * u + 1.3))
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.2)))
            if spec.get("lumps_mm"):
                # geode (28 Nov 2026): a rough rock, with smaller knobbly lumps and flat-ish facets
                # over the big dents (inward only, so nothing pokes outside the cube grid)
                ln = spec["lumps_mm"] / 1000 / (H / 2)
                m = (math.sin(5.3 * u + 4.1 * y - 2.2 * z + 0.3) * math.sin(4.6 * z - 3.3 * u + 1.9 * y + 1.2)
                     + 0.7 * math.sin(8.9 * y + 7.1 * z - 3.0 * u + 2.4) * math.sin(7.7 * u - 6.2 * y + 0.9)
                     + 0.45 * math.sin(13.1 * u + 11.3 * z + 9.7 * y + 0.5))
                k *= 1 - ln * (0.5 + 0.5 * max(-1.0, min(1.0, m / 1.3)))
            x, y, z = x * k, y * k, z * k
            if kind == "dragonfruit":
                phi = math.atan2(z, y)
                rr = (y * y + z * z) ** 0.5
                lift = 0.0
                for uc, pc in spec.get("scales", []):
                    a = u - uc                                    # along the scale, toward its tip
                    if -0.06 < a < 0.3:
                        dp = (phi - pc + math.pi) % (2 * math.pi) - math.pi
                        across = abs(dp) * max(rr, 0.2)
                        w = 0.16 * (1 - (a + 0.06) / 0.36) ** 0.7 + 0.01   # wide at the base, pointed at the tip
                        if across < w:
                            t = (a + 0.06) / 0.36
                            lift = max(lift, spec.get("scale_mm", 2.0) / 1000 / (H / 2) * t ** 1.3 * (1 - (across / w) ** 2))
                y, z = y * (1 + lift / max(rr, 0.05)), z * (1 + lift / max(rr, 0.05))
        elif kind == "strawberry":
            # 26 Nov 2026: a strawberry lying on its side, calyx (wide shoulders) at -X, tip at +X.
            # Heart-shaped: the egg taper (also the knife's model) narrows it to the tip; the
            # tip is drawn in a little more (inward only); n leaves raised out of the skin round
            # the -X end (the calyx), plus a short stem.
            import rounds_plan
            # "flip" (v2b): built calyx-at--X as before, then mirrored so the calyx faces the camera
            # at +X; the recipe's "egg" is then the mirrored (knife model) taper, so build with -egg
            k_build = -spec.get("egg", -0.4) if spec.get("flip") else spec.get("egg", -0.4)
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), k_build)
            t0 = spec.get("tip_start", 0.55)               # v2 (26 Nov): a pointed tip, inward only
            if u > t0:
                f *= 1 - spec.get("tip_pinch", 0.18) * ((u - t0) / (1 - t0)) ** spec.get("tip_pow", 2.0)
            y, z = y * f, z * f
            dn = spec.get("dent_mm", 0.4) / 1000 / (H / 2)
            n = math.sin(2.4 * u + 1.2 * y + 0.5) * math.sin(1.9 * z - 0.8 * u + 1.1)
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n)))
            x, y, z = x * k, y * k, z * k
            cx = spec.get("calyx", {})
            phi = math.atan2(z, y)
            lobe = (0.5 + 0.5 * math.cos(cx.get("leaves", 7) * phi + cx.get("twist", 0.3))) ** 3
            tip = cx.get("reach", 0.38) * lobe ** 0.5
            u1 = 1 + u
            if (u1 < tip or u1 < 0.07) and not cx.get("geo"):
                edge = min(1.0, (max(tip, 0.07) - u1) / 0.03)
                lift = cx.get("leaf_mm", 0.6) / 1000 / (H / 2) * edge
                y, z = y * (1 + lift), z * (1 + lift)
            rr = (y * y + z * z) ** 0.5
            if u < 0 and rr < 0.06:                                   # the stem
                x -= spec.get("stem_mm", 5.0) / 1000 / (X / 2) * (1 - (rr / 0.06) ** 4) ** 0.5
        elif kind == "peach":
            # 26 Nov 2026: a peach lying on its side, stem at +X: round with gentle dents, a
            # seam groove running end to end on the front (facing the camera, so it shows and the
            # knife's top line stays true), a small stem dimple and a tiny point at -X.
            dn = spec.get("dent_mm", 0.5) / 1000 / (H / 2)
            n = (math.sin(2.2 * u + 1.5 * y + 0.3) * math.sin(1.4 * z - 1.0 * u + 0.8)
                 + 0.6 * math.sin(3.0 * y - 2.4 * z + 1.1) * math.sin(2.0 * u + 0.2))
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.2)))
            phi = math.atan2(z, y)
            d = (phi - spec.get("seam_phi", -1.9) + math.pi) % (2 * math.pi) - math.pi
            groove = math.exp(-(d / spec.get("seam_w", 0.13)) ** 2) * (1 - abs(u) ** 6)
            k -= spec.get("seam_mm", 1.4) / 1000 / (H / 2) * groove
            x, y, z = x * k, y * k, z * k
            rr = (y * y + z * z) ** 0.5
            if u > 0 and rr < 0.25:
                x -= spec.get("cavity_mm", 2.0) / 1000 / (X / 2) * (1 - (rr / 0.25) ** 2) ** 2
            if u < 0 and rr < 0.06:
                x -= 0.8 / 1000 / (X / 2) * (1 - (rr / 0.06) ** 2)
        elif kind == "avocado":
            # 25 Nov 2026: a Hass avocado lying on its side, narrow neck at +X. Egg taper (also the
            # knife's model) plus a pinched neck (inward only), gentle dents, a small stem nub.
            import rounds_plan
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), spec.get("egg", -0.3))
            if u > 0.15:
                f *= 1 - spec.get("neck", 0.08) * math.sin(math.pi * (u - 0.15) / 0.85)
            y, z = y * f, z * f
            dn = spec.get("dent_mm", 0.7) / 1000 / (H / 2)
            n = (math.sin(2.6 * u + 1.4 * y + 0.9) * math.sin(1.8 * z - 1.3 * u + 0.3)
                 + 0.7 * math.sin(3.4 * y - 2.1 * z + 1.4) * math.sin(2.2 * u + 1.9))
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.2)))
            x, y, z = x * k, y * k, z * k
            rr = (y * y + z * z) ** 0.5
            if u > 0 and rr < 0.12:                        # stem nub
                x += spec.get("nub_mm", 1.5) / 1000 / (X / 2) * (1 - (rr / 0.12) ** 2)
        elif kind == "apple":
            # 25 Nov 2026: a Granny Smith lying on its side, stem end at +X. Wider toward the stem
            # end (the egg taper with k > 0, also the knife's model), gentle uneven dents (inward
            # only), a deep stem cavity with a short thin stem standing out of it, and a shallow
            # calyx dimple at -X with five small dried sepals raised round it.
            import rounds_plan
            f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), spec.get("egg", 0.10))
            y, z = y * f, z * f
            dn = spec.get("dent_mm", 0.6) / 1000 / (H / 2)
            n = (math.sin(1.9 * u + 1.7 * y + 0.4) * math.sin(1.3 * z - 1.1 * u + 1.2)
                 + 0.7 * math.sin(2.7 * y - 2.2 * z + 0.9) * math.sin(2.3 * u + 0.6))
            k = 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.2)))
            x, y, z = x * k, y * k, z * k
            rr = (y * y + z * z) ** 0.5
            ux = X / 2
            if u > 0:
                cr = spec.get("cavity_r", 0.42)
                if rr < cr:                                   # stem cavity: a smooth deep dip
                    x -= spec.get("cavity_mm", 6.0) / 1000 / ux * (1 - (rr / cr) ** 2) ** 2
                sr = spec.get("stem_r", 0.07)
                if rr < sr:                                   # the stem: out of the cavity floor
                    x += spec.get("stem_mm", 12.0) / 1000 / ux * (1 - (rr / sr) ** 4) ** 0.5
            else:
                cr = spec.get("calyx_r", 0.26)
                if rr < cr:                                   # calyx dimple
                    x += spec.get("calyx_mm", 2.5) / 1000 / ux * (1 - (rr / cr) ** 2) ** 2
                if 0.03 < rr < 0.15:                          # five dried sepals
                    phi = math.atan2(z, y)
                    lobe = (0.5 + 0.5 * math.cos(5 * phi)) ** 3
                    x -= 0.9 / 1000 / ux * lobe * math.sin(math.pi * (rr - 0.03) / 0.12)
        elif kind == "pomegranate":
            # 30 Nov 2026: a pomegranate lying on its side, crown at +X (toward the camera side).
            # Round, a little squashed, softly faceted round the axis (inward only), gentle dents,
            # and the crown: a short tapering tube out of the +X end with a hollow middle and
            # "crown_tips" pointed sepals standing up round its rim.
            phi = math.atan2(z, y)
            fc = spec.get("facet_mm", 0.8) / 1000 / (H / 2)
            k = 1 - fc * (0.5 + 0.5 * math.cos(spec.get("facets", 6) * phi + 0.4)) * r ** 2
            dn = spec.get("dent_mm", 0.6) / 1000 / (H / 2)
            n = (math.sin(2.1 * u + 1.5 * y + 0.7) * math.sin(1.6 * z - 1.2 * u + 0.9)
                 + 0.7 * math.sin(2.9 * y - 2.4 * z + 1.1) * math.sin(2.0 * u + 0.4))
            k *= 1 - dn * (0.5 + 0.5 * max(-1.0, min(1.0, n / 1.2)))
            x, y, z = x * k, y * k, z * k
            rr = (y * y + z * z) ** 0.5
            ux = X / 2
            cr = spec.get("crown_r", 0.30)                 # crown footprint (share of the radius)
            if u > 0 and rr < cr:
                t = rr / cr
                h = spec.get("crown_mm", 7.0) / 1000 / ux
                wall = 1.0 if t < 0.62 else 0.5 + 0.5 * math.cos(math.pi * (t - 0.62) / 0.38)
                body = h * wall
                hole = 0.62 * h * max(0.0, 1 - (t / 0.42) ** 2) ** 1.5   # hollow middle
                lobe = (0.5 + 0.5 * math.cos(spec.get("crown_tips", 6) * phi)) ** 4
                ring = max(0.0, 1 - ((t - 0.5) / 0.2) ** 2)              # tips on the rim
                tip = spec.get("tip_mm", 4.0) / 1000 / ux * lobe * ring
                x += body - hole + tip
        elif kind == "onion":
            neck =spec.get("neck_mm", 8.0) / 1000 / (X / 2)
            if u > 0:                            # +X: the neck, tapering to a point
                t = max(0.0, (u - 0.55) / 0.45)
                x = u * (1 + neck * t ** 2.2)
                y, z = y * (1 - 0.35 * t ** 1.5), z * (1 - 0.35 * t ** 1.5)
            else:                                # -X: the root, flattened into a small disc
                t = max(0.0, (-u - 0.8) / 0.2)
                x = u * (1 - 0.06 * t)
        elif kind == "tomato" and spec.get("upright"):
            # 24 Nov 2026 (v3): a squat round tomato standing stem-up. The body is the exact
            # ellipsoid of "size" (wider than tall). The calyx is raised out of the same skin, so
            # the mesh stays one closed surface: "leaves" thin pointed leaves lying on the
            # shoulders, plus a short stem in the middle. The green colour comes from the material
            # (skin that sits outside the body ellipsoid, see materials.add_stem "outside").
            cx = spec.get("calyx", {})
            n = cx.get("leaves", 6)
            reach = cx.get("reach", 0.42)            # leaf length, as polar angle (radians) from the top
            thick = cx.get("leaf_mm", 0.7) / 1000 / (H / 2)
            st_r = cx.get("stem_radius", 0.075)      # stem radius, polar angle (radians)
            st_h = cx.get("stem_mm", 5.0) / 1000 / (H / 2)
            # this branch works with the poles along Z (stem axis vertical), so undo the X rotation
            x, y, z = -z, y, x                        # inverse of the 90° turn about Y above
            if z > 0:
                theta = math.acos(max(-1.0, min(1.0, z)))      # 0 at the top pole
                phi = math.atan2(y, x)
                lobe = (0.5 + 0.5 * math.cos(n * phi + cx.get("twist", 0.3))) ** 3   # 1 mid-leaf, 0 between
                tip = reach * lobe ** 0.5                       # pointed: narrower towards the tip
                lift = 0.0
                if theta < tip:
                    edge = min(1.0, (tip - theta) / 0.03)       # soft 0.03 rad edge, no cliff
                    lift = thick * edge * (1 - 0.5 * (theta / max(tip, 1e-6)) ** 2)
                if theta < st_r:                                # the stem: rounded top
                    lift = max(lift, st_h * (1 - (theta / st_r) ** 2) ** 0.5 + thick)
                k = 1 + lift
                x, y, z = x * k, y * k, z * k
            v.co = (x * X / 2, y * W / 2, z * H / 2)
            continue
        elif kind == "tomato":
            # 23 Nov 2026: a slightly squashed ball, flattened at both ends, with a short stem
            # at +X (lying on its side, so the stem sits where the knife's heel passes)
            stem = spec.get("stem_mm", 4.0) / 1000 / (X / 2)
            sr = spec.get("stem_radius", 0.09)               # stem thickness, share of the radius
            flat = 1 - 0.07 * max(0.0, abs(u) - 0.6) / 0.4   # shoulders flatter than a sphere
            x = u * flat
            if u > 0 and r < sr:
                x = x + stem * (1 - (r / sr) ** 2) ** 0.5
        v.co = (x * X / 2, y * W / 2, z * H / 2)
        v.co = (x * X / 2, y * W / 2, z * H / 2)
    if kind == "strawberry" and spec.get("calyx", {}).get("geo"):
        _strawberry_leaves(bm, spec)
    if kind == "strawberry" and spec.get("flip"):
        for v in bm.verts:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))


def _strawberry_leaves(bm, spec):
    """Strawberry v2c (26 Nov 2026, your notes): the calyx as real leaves, each a thin closed solid
    (a top and a bottom sheet joined round the edge), lying on the shoulders round the calyx end
    (-X before the flip) and curling up off the skin toward its pointed tip."""
    import math
    import rounds_plan
    X, W, H = spec["size"]
    cx = spec.get("calyx", {})
    k_build = -spec.get("egg", -0.4) if spec.get("flip") else spec.get("egg", -0.4)
    n_leaves = cx.get("leaves", 8)
    reach = cx.get("reach", 0.6)                   # leaf length along the axis (in -1..1 units)
    wmax = cx.get("width", 0.38)                   # half-width at its widest (radians round the axis)
    curl = cx.get("curl_mm", 1.6) / 1000
    base = cx.get("base_mm", 0.12) / 1000
    thick = cx.get("thick_mm", 0.25) / 1000
    NS, NW = 16, 7

    def surf(u, phi):
        f = rounds_plan.egg_taper(max(-1.0, min(1.0, u)), k_build)
        r = math.sqrt(max(1e-6, 1 - u * u)) * f
        p = (u * X / 2, r * math.cos(phi) * W / 2, r * math.sin(phi) * H / 2)
        nrm = (p[0] / (X / 2) ** 2, p[1] / (W / 2 * f) ** 2, p[2] / (H / 2 * f) ** 2)
        ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
        return p, tuple(c / ln for c in nrm)
    for i in range(n_leaves):
        phi0 = 2 * math.pi * i / n_leaves + cx.get("twist", 0.2)
        # leaves under the fruit would curl down below it and become its lowest point (the build
        # grounds an object on its lowest point, so the whole strawberry floated): they are left out
        if math.sin(phi0) < cx.get("skip_below", -0.25):
            continue
        grid = []
        for a in range(NS + 1):
            s = a / NS
            u = -1 + 0.04 + reach * s
            half = wmax * (math.sin(math.pi * min(1.0, 0.15 + 0.85 * s)) ** 0.7) * (1 - s ** 3) + 0.01
            row = []
            for b in range(NW + 1):
                t = -1 + 2 * b / NW
                phi = phi0 + half * t + 0.06 * math.sin(3 * s + i)          # a slight sideways wave
                p, nrm = surf(u, phi)
                lift = base + curl * s ** 2.2 * (1 - 0.3 * t * t)        # tips (and the middle) curl up
                bot = tuple(p[j] + nrm[j] * lift for j in range(3))
                top = tuple(p[j] + nrm[j] * (lift + thick * (1 - 0.7 * abs(t)) * (1 - 0.6 * s)) for j in range(3))
                row.append((bm.verts.new(bot), bm.verts.new(top)))
            grid.append(row)
        faces = []
        for a in range(NS):
            for b in range(NW):
                v00, v01, v11, v10 = grid[a][b], grid[a][b + 1], grid[a + 1][b + 1], grid[a + 1][b]
                faces.append(bm.faces.new((v00[1], v10[1], v11[1], v01[1])))        # top
                faces.append(bm.faces.new((v00[0], v01[0], v11[0], v10[0])))        # bottom
        edges = ([grid[0][b] for b in range(NW + 1)] + [grid[a][NW] for a in range(1, NS + 1)] +
                 [grid[NS][b] for b in range(NW - 1, -1, -1)] + [grid[a][0] for a in range(NS - 1, 0, -1)])
        for j in range(len(edges)):
            (b0, t0), (b1, t1) = edges[j], edges[(j + 1) % len(edges)]
            faces.append(bm.faces.new((b0, b1, t1, t0)))
        for fc in faces:
            fc.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=faces)


def _cucumber(bm, spec):
    """A lying cucumber (24 Nov 2026), the first of the cylinder family: a long round body along X
    whose ends round off and taper. The surface is exactly the knife's model of it (rounds.py
    SHAPE): |x/a|^nx + |y/b|^2 + |z'/c|^2 = 1, with nx = 2 / roundness_x, so every cross-section is
    a circle (an ellipse if W != H) that shrinks smoothly toward the tips. "bow_mm" bends it a
    little, away from the camera (+Y), so the flat blade, which comes in from behind and ends
    just out of the front, still clears it everywhere. Bumps and stripes are in the material,
    so the knife's model stays exact."""
    import math
    X, W, H = spec["size"]
    nx = 2.0 / spec.get("roundness_x", 0.3)
    bow = spec.get("bow_mm", 1.5) / 1000
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=160, radius=1.0)
    # poles along X: rings across the cucumber, dense toward the two tips
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "Y"))
    for v in bm.verts:
        x, y, z = v.co
        u = max(-1.0, min(1.0, x))                       # -1 .. 1 along the axis
        r = math.hypot(y, z)
        rho = max(0.0, 1 - abs(u) ** nx) ** 0.5          # cross-section radius at this x
        cy, cz = (y / r, z / r) if r > 1e-9 else (0.0, 0.0)
        if spec.get("egg"):
            # carrot (25 Nov 2026): thick at -X, narrowing toward the tip at +X (the egg taper with
            # the cylinder profile, also the knife's model)
            import rounds_plan
            rho *= rounds_plan.egg_taper(u, spec["egg"], nx)
        if spec.get("faces_mm"):
            # banana (26 Nov 2026): a few flat-ish faces round it with ridges between them,
            # pressed in (inward only) between the ridges
            phi = math.atan2(cz, cy)
            facet = 0.5 + 0.5 * math.cos(spec.get("faces", 5) * phi + 0.4)
            rho *= 1 - spec["faces_mm"] / 1000 / (W / 2) * facet
        if spec.get("ridge_mm"):
            # faint growth rings round the carrot: narrow grooves at uneven spacing, inward only
            phi = math.atan2(cz, cy)
            ph = 2 * math.pi * u * spec.get("ridges", 14) / 2 + 0.9 * math.sin(3.1 * u + 0.4) + 0.35 * math.sin(2 * phi + 4.3 * u)
            groove = (0.5 + 0.5 * math.sin(ph)) ** 8
            rho *= 1 - spec["ridge_mm"] / 1000 / (W / 2) * groove
        X_ = u * X / 2
        v.co = (X_, cy * rho * W / 2 + bow * (1 - u * u), cz * rho * H / 2)



def _cake(bm, spec):
    """A round layer cake standing up (layer-stack family, 26 Nov 2026): exactly the knife's model
    |x/a|^nx + |y/b|^n + |z'/c|^nz = 1 with nx = 2 / roundness_x, n = 2 / roundness (1.0: round
    from above) and nz = 2 / roundness_z (small: a flat top and bottom with softly rounded edges).
    Each point of a UV sphere (poles up) is pushed out along its ray to that surface."""
    X, W, H = spec["size"]
    n = 2.0 / spec.get("roundness", 1.0)
    nx = 2.0 / spec.get("roundness_x", spec.get("roundness", 1.0))
    nz = 2.0 / spec.get("roundness_z", 0.15)
    t = spec.get("taper_z")                       # cone family (11 Dec 2026): narrower toward the top
    import rounds_plan
    if isinstance(t, dict):
        return _tiered(bm, spec, X, W, H, n, nx, nz, t)
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=96 if not t else 160, radius=1.0)
    for v in bm.verts:
        dx, dy, dz = v.co
        lo, hi = 0.0, 2.0
        for _ in range(40):                       # the ray's length to the surface (bisection)
            mid = (lo + hi) / 2
            w = rounds_plan.taper_w(max(-1.0, min(1.0, dz * mid)), t)
            val = abs(dx * mid / w) ** nx + abs(dy * mid / w) ** n + abs(dz * mid) ** nz
            lo, hi = (mid, hi) if val < 1 else (lo, mid)
        s = (lo + hi) / 2
        v.co = (dx * s * X / 2, dy * s * W / 2, dz * s * H / 2)


def _tiered(bm, spec, X, W, H, n, nx, nz, t):
    """Tiered tree (11 Dec 2026, try 3): built as a stack of rings from the board to the tip (a lathe),
    so the tiers' overhangs come out right (rays from the middle cannot). Each ring is the model's
    cross-section at that height: |x/(a w)|^nx + |y/(b w)|^n <= 1 - |z'|^nz. Visual only, never
    outward: the branch tips are jagged (the outline pulled in a little between tips), and "bumps"
    (the baubles) stand out of the needles as small round domes."""
    import math
    import numpy as np
    import rounds_plan
    jag = spec.get("jag", 0.0)
    marks = [t.get("pot_top", -2), t.get("from", -2)]
    s = np.linspace(0, 1, spec.get("rings", 360))
    zs = list(-np.cos(math.pi * s))
    for m in marks:
        if -1 < m < 1:
            zs += [m - 1e-4, m + 1e-4]
    zs = sorted(set(round(z, 7) for z in zs))[1:-1]
    N = spec.get("ring_verts", 160)
    th = np.linspace(0, 2 * math.pi, N, endpoint=False)
    c, si = np.cos(th), np.sin(th)
    rings = []
    z0 = t.get("from", -1.0)
    for zn in zs:
        w = rounds_plan.taper_w(zn, t)
        rhs = max(1 - abs(zn) ** nz, 0.0)
        lo, hi = np.zeros(N), np.full(N, 2.0)
        for _ in range(30):
            mid = (lo + hi) / 2
            val = np.abs(c * mid / w) ** nx + np.abs(si * mid / w) ** n
            inside = val < rhs
            lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
        r = (lo + hi) / 2
        if jag and zn > z0:
            u = (zn - z0) / (1 - z0)
            tips = (0.5 + 0.5 * np.cos(spec.get("branches", 11) * th + 7.3 * u + 1.7 * np.sin(23 * u))) ** 0.6
            r = r * (1 - jag * (1 - tips) * (0.6 + 0.4 * np.sin(41 * u + 3 * th) ** 2))
        P = np.stack([c * r * X / 2, si * r * W / 2, np.full(N, zn * H / 2)], 1)
        rings.append(P)
    for b in spec.get("spheres", []):
        # 12 Dec 2026 (tree baubles): true spheres standing out of the surface. Each ring point's radius
        # becomes the far side of the sphere along its own ray from the axis, if the ray meets it
        C, R = np.array(b["c"]) - np.array([0, 0, H / 2]), b["R"]
        for P in rings:
            r0 = np.linalg.norm(P[:, :2], axis=1)
            ux, uy = P[:, 0] / np.maximum(r0, 1e-9), P[:, 1] / np.maximum(r0, 1e-9)
            bb = C[0] * ux + C[1] * uy
            cc = C[0] ** 2 + C[1] ** 2 + (P[:, 2] - C[2]) ** 2 - R * R
            disc = bb * bb - cc
            hit = disc > 0
            if hit.any():
                sfar = bb + np.sqrt(np.where(hit, disc, 0.0))
                rn = np.where(hit & (sfar > r0), sfar, r0)
                P[:, 0], P[:, 1] = ux * rn, uy * rn
    for b in spec.get("bumps", []):
        at, rad, out = np.array(b["at"]) - np.array([0, 0, H / 2]), b["r"], b.get("out", b["r"] * 0.7)
        for P in rings:
            d = np.linalg.norm(P - at, axis=1)
            k = np.clip(1 - (d / rad) ** 2, 0, None) ** 0.5
            if k.any():
                rad_dir = P[:, :2] / np.maximum(np.linalg.norm(P[:, :2], axis=1, keepdims=True), 1e-9)
                P[:, :2] += rad_dir * (out * k)[:, None]
    rv = [[bm.verts.new(tuple(p)) for p in P] for P in rings]
    for a, b in zip(rv[:-1], rv[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bot = bm.verts.new((0, 0, -H / 2))
    top = bm.verts.new((0, 0, H / 2))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((bot, rv[0][j], rv[0][i]))
        bm.faces.new((top, rv[-1][i], rv[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def _gingerbread(bm, spec):
    """A gingerbread man cookie (cookie-cutter family, 30 Nov 2026): the outline from
    silhouette.py, a round rim (a half circle all round the edge) and flat top and bottom,
    built as rings round the rim with the two flat caps filled in. Same shape as the plan's,
    the knife's and the powder's (they all call silhouette.py)."""
    import silhouette
    silhouette.use(spec["shape"])         # gingerbread or candy_cane
    X, W, H = spec["size"]
    x0, x1, y0, y1 = silhouette.bbox()
    if abs((x1 - x0) - X) > 0.001 or abs((y1 - y0) - W) > 0.001:
        raise ValueError(f"{spec['shape']}: set \"size\" to [{x1 - x0:.4f}, {y1 - y0:.4f}, H] "
                         f"(the outline's real width and height), not {X}, {W}")
    R = silhouette.rings(H, n=spec.get("outline_points", 720), steps=spec.get("rim_steps", 16))
    rv = [[bm.verts.new(tuple(p)) for p in ring] for ring in R]
    n = len(rv[0])
    for a, b in zip(rv[:-1], rv[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bot = bm.faces.new(list(reversed(rv[0])))
    topf = bm.faces.new(rv[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[bot, topf], quad_method="BEAUTY", ngon_method="BEAUTY")


def _television(bm, spec):
    """A retro CRT television (#038, viewer request, 30 Nov 2026). Front (the screen) faces the
    camera (-Y). Built as separate closed solids, like the strawberry's leaves (a cut cell's small
    bits ride on its big piece, rounds.build_pieces):
      body    the cake's superellipse box (roundness 0.2 = boxy with soft edges), so the plan,
              the knife and the powder all see the same shape;
      screen  a curved glass bulge: a superellipsoid sunk into the front, its dome 2.5 mm proud;
      knobs   two cylinders on the right-hand panel;
      ears    a small dark base on top at the back and two thin rabbit-ear rods in a V.
    Every detail is set in "tv" (metres): {"screen": [cx, cz, half_x, half_z], "knobs": [[x, z], ...],
    "knob_r", "knob_out", "ear_len", "ear_r", "ear_spread_deg", "ear_back_deg", "base_y"}."""
    import math
    from mathutils import Matrix, Vector
    X, W, H = spec["size"]
    tv = spec.get("tv", {})
    _cake(bm, spec)                                     # the body, centred on z = 0 for now
    lift = H / 2                                        # (build() grounds it afterwards)

    def superellipsoid(c, half, ex, ey, ez, seg=(64, 32)):
        g = bmesh.new()
        bmesh.ops.create_uvsphere(g, u_segments=seg[0], v_segments=seg[1], radius=1.0)
        for v in g.verts:
            dx, dy, dz = v.co
            lo, hi = 0.0, 2.0
            for _ in range(40):
                mid = (lo + hi) / 2
                val = abs(dx * mid) ** ex + abs(dy * mid) ** ey + abs(dz * mid) ** ez
                lo, hi = (mid, hi) if val < 1 else (lo, mid)
            s_ = (lo + hi) / 2
            v.co = (c[0] + dx * s_ * half[0], c[1] + dy * s_ * half[1], c[2] + dz * s_ * half[2])
        return g

    def merge(g):
        me = bpy.data.meshes.new("_tvpart")
        g.to_mesh(me)
        g.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def cylinder(r0, r1, length, mat_world, seg=24):
        g = bmesh.new()
        bmesh.ops.create_cone(g, cap_ends=True, cap_tris=True, segments=seg, radius1=r0, radius2=r1, depth=length)
        bmesh.ops.transform(g, matrix=mat_world, verts=g.verts)
        return g

    front = -W / 2
    # the screen: rounded-rectangle outline (exponent 6), domed front (exponent 2)
    sx, sz, sa, sc = tv.get("screen", [-0.010, 0.034, 0.025, 0.021])
    t = tv.get("screen_dome", 0.0065)
    sink = tv.get("screen_sink", 0.004)
    merge(superellipsoid((sx, front + sink, sz - lift), (sa, t, sc), 6, 2, 6))
    # the knobs: short cylinders along Y, sticking out of the front
    kr, kout = tv.get("knob_r", 0.0045), tv.get("knob_out", 0.004)
    for kx, kz in tv.get("knobs", [[0.030, 0.044], [0.030, 0.027]]):
        L = kout + 0.002
        m = Matrix.Translation((kx, front + 0.002 - L / 2, kz - lift)) @ Matrix.Rotation(math.radians(90), 4, "X")
        merge(cylinder(kr, kr * 0.92, L, m))
    # the rabbit ears: a flattened dark base and two thin rods in a V, leaning back a little
    by = tv.get("base_y", 0.02)
    merge(superellipsoid((0.0, by, H / 2 - 0.001), (0.0085, 0.0075, 0.0045), 2, 2, 2, seg=(32, 16)))
    L, r = tv.get("ear_len", 0.048), tv.get("ear_r", 0.0008)
    spread, back = math.radians(tv.get("ear_spread_deg", 30)), math.radians(tv.get("ear_back_deg", 12))
    for side in (-1, 1):
        rot = Matrix.Rotation(-back, 4, "X") @ Matrix.Rotation(side * -spread, 4, "Y")
        d = rot @ Vector((0, 0, 1))
        foot = Vector((side * 0.002, by, H / 2 + 0.001))
        m = Matrix.Translation(foot + d * (L / 2)) @ rot
        merge(cylinder(r, r * 0.85, L, m, seg=12))
        if tv.get("ear_tip_balls", False):
            # (v4 preview, 30 Nov 2026: in the 250 round a cut-off tip ball stayed floating where
            # the tip had been, so they are off by default)
            tip = foot + d * L
            merge(superellipsoid(tuple(tip), (0.0015, 0.0015, 0.0015), 2, 2, 2, seg=(16, 8)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


SHAPES = {"rounded_box": _rounded_box, "sphere": _sphere, "chocolate_slab": _chocolate_slab,
          "cucumber": _cucumber,
          "carrot": _cucumber,
          "lime": lambda bm, spec: _lying_fruit(bm, spec, "lime"),
          "onion": lambda bm, spec: _lying_fruit(bm, spec, "onion"),
          "tomato": lambda bm, spec: _lying_fruit(bm, spec, "tomato"),
          "egg": lambda bm, spec: _lying_fruit(bm, spec, "egg"),
          "kiwi": lambda bm, spec: _lying_fruit(bm, spec, "kiwi"),
          "apple": lambda bm, spec: _lying_fruit(bm, spec, "apple"),
          "avocado": lambda bm, spec: _lying_fruit(bm, spec, "avocado"),
          "strawberry": lambda bm, spec: _lying_fruit(bm, spec, "strawberry"),
          "peach": lambda bm, spec: _lying_fruit(bm, spec, "peach"),
          "pomegranate": lambda bm, spec: _lying_fruit(bm, spec, "pomegranate"),
          "banana": _cucumber,
          "sushi": _cucumber,
          "dragonfruit": lambda bm, spec: _lying_fruit(bm, spec, "dragonfruit"),
          "coconut": lambda bm, spec: _lying_fruit(bm, spec, "coconut"),
          "mango": lambda bm, spec: _lying_fruit(bm, spec, "mango"),
          "cake": _cake,
          "gingerbread": _gingerbread,
          "candy_cane": _gingerbread,       # same cookie-cutter builder, a tube-wide outline
          "gummy_bear": _gingerbread,       # same builder, a thick round rim (1 Dec 2026)
          "pizza_slice": _gingerbread,      # same builder, a circle-sector outline (1 Dec 2026)
          "controller": _gingerbread,       # same builder, a game-controller outline (1 Dec 2026)
          "tree_cookie": _gingerbread,      # same builder, a rounded-polygon outline (4 Dec 2026)
          "stocking_cookie": _gingerbread,  # same builder, a rounded-polygon outline (4 Dec 2026)
          "star_cookie": _gingerbread,      # same builder, a rounded-polygon outline (4 Dec 2026)
          "television": _television}
MESH_SHAPES = {"chocolate_slab", "lime", "onion", "tomato", "cucumber", "egg", "kiwi", "apple", "carrot", "avocado", "strawberry", "peach", "banana", "sushi", "dragonfruit", "coconut", "mango", "cake", "gingerbread", "candy_cane", "gummy_bear", "pizza_slice", "controller", "tree_cookie", "stocking_cookie", "star_cookie", "pomegranate", "television"}   # modelled shapes, not a formula
SMOOTH_MESH_SHAPES = {"lime", "onion", "tomato", "cucumber", "egg", "kiwi", "apple", "carrot", "avocado", "strawberry", "peach", "banana", "sushi", "dragonfruit", "coconut", "mango", "cake", "pomegranate", "television"}   # organic: smooth skin, normals from the whole object


def _lumpy(bm, g):
    """Real fruit is never a perfect primitive (14 Dec 2026, chat Claude 23:30, point 3): soft low-frequency
    lumps and a slight lopsidedness, pushed along the direction from the centre.
    g = {"mm": lump height, "scale_mm": lump size, "seed": n, "lean": fraction}"""
    from mathutils import Vector, noise
    c = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
    amp, sc = g.get("mm", 1.0) / 1000.0, 1000.0 / g.get("scale_mm", 25.0)
    off = Vector((g.get("seed", 3) * 17.3, g.get("seed", 3) * 5.1, g.get("seed", 3) * 11.7))
    lean = g.get("lean", 0.03)
    zmin = min(v.co.z for v in bm.verts)
    zmax = max(v.co.z for v in bm.verts)
    for v in bm.verts:
        d = v.co - c
        if d.length < 1e-9:
            continue
        n = noise.noise(v.co * sc + off) + 0.35 * noise.noise(v.co * sc * 2.3 + off * 2.0)
        v.co += d.normalized() * amp * n
        # lopsided: one side a little fuller toward the top
        t = (v.co.z - zmin) / max(1e-9, zmax - zmin)
        v.co.x *= 1.0 + lean * (t - 0.5) * (1 if v.co.x > c.x else -0.4)


def build(spec, name="Subject"):
    shape = spec.get("shape")
    if shape not in SHAPES:
        raise ValueError(f"Unknown object shape '{shape}'. Use one of: {', '.join(SHAPES)} "
                         f"(or add a new shape to scripts/objects.py).")
    bm = bmesh.new()
    if shape == "rounded_box":
        _rounded_box(bm, spec["size"], spec.get("roundness", 0.3))
    elif shape in MESH_SHAPES:
        SHAPES[shape](bm, spec)
    else:
        _sphere(bm, spec["size"])
    if spec.get("lumpy"):
        _lumpy(bm, spec["lumpy"])
    # sit the object on the board: lowest point at z = 0
    min_z = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -min_z), verts=bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for f in bm.faces:
        f.smooth = shape not in MESH_SHAPES or shape in SMOOTH_MESH_SHAPES
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)
