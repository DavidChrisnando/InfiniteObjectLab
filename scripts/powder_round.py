"""
Drawn rounds in motion (the 1,000-cut powder finale and the 250-cut "grains" round). Called by rounds.py.

Past about 100 cuts the cubes are a pixel or two across, so they are not built one by one
(the 1,000-cut round would be 27 million). Instead (DECISIONS.md, 21 Nov 2026):
  * The bar is one mesh. Cut lines appear on its surface as the knife makes the
    lengthwise passes (same grooves as the cube rounds, softer when they are very fine).
  * Each cross cut takes the freed slab off the bar's right end (the bar is re-cut at
    the knife's plane, showing the layered inside), and the slab crumbles into grains.
  * Powder stays where it falls (22 Nov 2026; before, the whole cone slid along with the
    knife): each freed slab crumbles into a low powder ridge exactly where that part of the
    object was, spilling a little to the right and out to the sides. The ridge only ever
    grows; nothing on the board moves sideways. Loose grains lie along its sides.
  * The finale ends with a scrape (rounds_plan.scrape_frames): the knife lies flat, pushes
    slowly from the ridge's left end and gathers the ridge into the cone (powder.py's
    mound), then lifts away for the hold. The pile moves only during that push.
  * After the scrape a few grains keep trickling down the cone's slopes, so the hold is
    never a frozen picture.
The CUBES count still comes from the cutting plan (rounds_plan.py), never from this drawing.
"""

import bpy
import bmesh
import math
import numpy as np

import objects
import materials
import powder
import rounds_plan

G = 9.81
FALL_LIFE = 9          # frames a falling grain is followed for (it lands well before that)
PER_STROKE = 1800      # grains drawn for each knife stroke that frees bar
TRICKLE_PER_FRAME = 3  # grains rolling down the heap after the scrape
RIDGE_BULK = 1.0       # the ridge has the object's own volume (the gathered cone is fluffier: look "bulk")
RIDGE_HEIGHT = 0.28    # the ridge's highest point, as a share of the object's height
LAND = 6               # frames over which a freed slab's grains settle onto the ridge
# v6.2 footprint heap (10K round, "heap": "footprint")
FP_SPREAD = 1.25       # the outline spread out this much (the powder spills past where the object stood)
FP_ROOM = 2.0          # the grid's room around the object, and the most it spreads (7 Dec: 1.6 left the geode heap 20 mm tall with a dark shadowed front wall)
FP_RAMP = 0.06         # edge ramp width, as a share of the object's longest side
FP_BULK = 1.5          # loose crumbs take more room than the solid object
FP_MAX_H = 0.22        # at most this x the longest side tall (low and wide)
FP_GRAIN = 0.0008      # visible grains (m)
FP_SHELL, FP_VOL = 8000, 130000   # grains from the skin and from inside


def _points_object(name, grain, material, coll, shape="cube"):
    """A cloud of points drawn as little cubes (or, shape="grain", small lumpy irregular grains,
    used for crumbs on the board). Per point: rot (tumble), sc (size), gcol (colour)."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    ng = bpy.data.node_groups.new(name + "Nodes", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    cube = N.new("GeometryNodeMeshCube")
    cube.inputs["Size"].default_value = (grain, grain, grain)
    if shape == "grain":
        # a lumpy, slightly flattened pebble: an icosphere pushed in and out by noise and
        # squashed a little; random rotations per point make each crumb look different
        ico = N.new("GeometryNodeMeshIcoSphere")
        ico.inputs["Radius"].default_value = grain * 0.55
        ico.inputs["Subdivisions"].default_value = 1
        pos = N.new("GeometryNodeInputPosition")
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.2 / grain
        noise.inputs["Detail"].default_value = 1.0
        L.new(pos.outputs[0], noise.inputs["Vector"])
        shift = N.new("ShaderNodeVectorMath")
        shift.operation = "SUBTRACT"
        shift.inputs[1].default_value = (0.5, 0.5, 0.5)
        L.new(noise.outputs["Color"], shift.inputs[0])
        amt = N.new("ShaderNodeVectorMath")
        amt.operation = "SCALE"
        amt.inputs["Scale"].default_value = grain * 0.55
        L.new(shift.outputs[0], amt.inputs[0])
        setp = N.new("GeometryNodeSetPosition")
        L.new(ico.outputs["Mesh"], setp.inputs["Geometry"])
        L.new(amt.outputs[0], setp.inputs["Offset"])
        squash = N.new("GeometryNodeTransform")
        squash.inputs["Scale"].default_value = (1.15, 0.9, 0.7)
        L.new(setp.outputs["Geometry"], squash.inputs["Geometry"])
        cube = squash                                   # (used as the instance below)
    inst = N.new("GeometryNodeInstanceOnPoints")
    rot = N.new("GeometryNodeInputNamedAttribute")
    rot.data_type = "FLOAT_VECTOR"
    rot.inputs["Name"].default_value = "rot"
    sc = N.new("GeometryNodeInputNamedAttribute")
    sc.data_type = "FLOAT"
    sc.inputs["Name"].default_value = "sc"
    setm = N.new("GeometryNodeSetMaterial")
    setm.inputs["Material"].default_value = material
    L.new(gin.outputs[0], inst.inputs["Points"])
    L.new(cube.outputs["Geometry"] if shape == "grain" else cube.outputs["Mesh"], inst.inputs["Instance"])
    L.new(powder._sock(rot.outputs, "Attribute"), inst.inputs["Rotation"])
    L.new(powder._sock(sc.outputs, "Attribute"), inst.inputs["Scale"])
    L.new(inst.outputs["Instances"], setm.inputs["Geometry"])
    L.new(setm.outputs["Geometry"], gout.inputs[0])
    obj.modifiers.new("Grains", "NODES").node_group = ng
    return obj


def _set_points(obj, P, rot, sc, gcol):
    mesh = obj.data
    mesh.clear_geometry()
    n = len(P)
    if n == 0:
        mesh.update()
        return
    mesh.vertices.add(n)
    mesh.vertices.foreach_set("co", np.asarray(P, dtype=np.float32).ravel())
    for nm, typ, val, key in (("rot", "FLOAT_VECTOR", rot, "vector"), ("sc", "FLOAT", sc, "value"),
                              ("gcol", "FLOAT", gcol, "value")):
        a = mesh.attributes.get(nm) or mesh.attributes.new(nm, typ, "POINT")
        a.data.foreach_set(key, np.asarray(val, dtype=np.float32).ravel())
    mesh.update()


class PowderRound:
    def __init__(self, scene, recipe, rd, size, coll, lines_material, skin_normals, seed=11, set_cut_lines=None):
        self.rd, self.size = rd, size
        self.r = rd["round"]
        X, W, H = size
        self.roundness = recipe["object"].get("roundness", 0.3)
        rx = recipe["object"].get("roundness_x")
        self.ex = 2.0 / rx if rx else 2.0 / self.roundness     # long-axis exponent (cylinder family)
        self.shape = recipe["object"].get("shape")
        self.egg = recipe["object"].get("egg")                 # egg family taper (rounds_plan.egg_taper)
        self.taper = recipe["object"].get("taper_z")           # cone family (rounds_plan.taper_w, 11 Dec 2026)
        self.heap_dome = recipe.get("heap_dome")               # pilot7 organic heap (20 Dec 2026), opt-in
        rz = recipe["object"].get("roundness_z")
        self.ez = 2.0 / rz if rz else None                     # height-axis exponent (layer-stack family)
        self.skin_normals = skin_normals
        self.set_cut_lines = set_cut_lines
        C = rd["cross"]
        self.C = C
        EPS = 2e-6
        self.xs = [X / 2 - X * k / (C + 1) + EPS for k in range(C + 2)]
        self.cross = [c["frame"] for c in rd["cut_list"] if c["kind"] == "X"]
        # v5 (28 Nov 2026): "hold, then collapse". The bar keeps its shape (and every cut line)
        # until the burst; then the freed slabs crumble in one quick wave from right to left
        # ("wave", the 250 round) or the whole object slumps like kinetic sand ("slump", the finale).
        self.v5 = "burst" in rd
        self.slump = self.v5 and rd.get("look") == "powder"
        if self.v5 and not self.slump:
            b, nb = rd["burst"], rd["burst_frames"]
            self.rel = [b + round(nb * (k / max(1, C - 1))) for k in range(C)]
        elif self.slump:
            self.rel = [rd["burst"] + rd["burst_frames"]] * C       # (ridge timing; see lam())
        else:
            self.rel = self.cross
        self.loop = (rd["loop_start"], rd["end"]) if rd.get("loop_start") else None
        # "follow" (4 Dec 2026, chat Claude's "fall as you cut" test): the drop finale, but each slab
        # turns to powder and drops the moment the knife frees it, so the heap builds behind the knife
        # while the bar shrinks; the loop is the drop's usual loop
        self.follow = self.slump and bool(rd.get("follow"))
        # "+hold" (11 Dec 2026): the slabs are cut but hold until the collapse, then let go in one wave
        # from the knife's side (the first cross cut's end) across the object
        self.slab_rel = list(self.cross)
        if rd.get("wave"):
            nw = rd.get("wave_frames", 36)
            self.slab_rel = [rd["burst"] + round(nw * k / max(1, C - 1)) for k in range(C)]
        if self.follow:
            self.rel = self.slab_rel
        # v6 (1 Dec 2026, short format test): "pour" replaces the explosion. The object turns to
        # powder from the top down and the powder falls straight down (real gravity, no slow motion)
        # into a heap where it stood, like poured sugar. It reuses the explosion's grains and heap.
        self.pour = self.slump and rd.get("finale") == "pour"
        # v6 corrected (1 Dec 2026, David): "drop". After the last cut the shape holds ~0.3 s (the
        # burst delay), then the whole object collapses at once, straight down, and settles into a
        # heap in ~0.5 s. Grains keep the colour of the layer they came from; no sinking from the top.
        self.drop = self.slump and rd.get("finale") == "drop"
        self.fall = self.pour or self.drop                    # grains fall straight down (no arcs)
        self.explode = self.slump and rd.get("finale") in ("explode", "pour", "drop")
        self.last = rd["cut_list"][-1]["frame"]
        self.look = powder.look_for(rd, recipe)
        self.seed = seed + self.r

        # ---- the bar, re-cut at the knife's plane after every cross stroke
        bar = objects.build(recipe["object"], f"Bar{self.r}")
        self.base = bmesh.new()
        self.base.from_mesh(bar.data)
        bar_volume = self.base.calc_volume()
        bpy.data.objects.remove(bar)
        mesh = bpy.data.meshes.new(f"Round{self.r}")
        self.bar = bpy.data.objects.new(f"Round{self.r}", mesh)
        coll.objects.link(self.bar)
        mesh.materials.append(lines_material(f"R{self.r}_Skin", recipe["material"]["outer"], rd, size))
        inside_half = (X / 2 * recipe["material"]["inside"].get("along_x", 3.0), W / 2, H / 2)
        mesh.materials.append(materials.inside_from_recipe(f"R{self.r}_Inside", recipe["material"]["inside"],
                                                           inside_half, (0, 0, H / 2)))
        self.inside_half = np.array(inside_half)
        self.layers = [l.get("until", 0.0) for l in recipe["material"]["inside"]["layers"]]
        self.bar_k = None

        # ---- the powder on the board: ONE height field on a fixed grid (22-23 Nov 2026).
        # Powder stays where it falls: each cross cut's slab crumbles in place into its share of
        # a low ridge where it stood (spilling a little to the right and out to the sides). In the
        # finale the scrape pushes the ridge into a wave against the blade, which settles into
        # the cone; ridge, wave and cone are the same surface, so nothing pops or swaps.
        self.volume = bar_volume
        # low, wide and flat (23 Nov 2026, your call: the first ridge read as a solid loaf):
        # at most about a third of the object's height, crumbs splayed out to the sides
        self.Wr = W / 2 + 0.35 * max(W, H)
        self.peak = RIDGE_HEIGHT * H
        if "burst" in rd:
            # v5: a heap, not a low ridge (the ridge read as a flat speckled sheet in the first test)
            self.Wr = W / 2 + 0.12 * max(W, H)
            self.peak = 0.45 * H
        self.kern = min(max(0.003, 0.25 * H), 0.006)       # and spill a little to the right (at most 6 mm:
                                                            # the onion's 1.7 cm ran the ridge out of frame)
        self.sf = rounds_plan.scrape_frames(rd)
        a, b, H0 = powder.mound_size(bar_volume * self.look["bulk"])
        ridge_left, ridge_right = self.face_x(C), X / 2 + 3 * self.kern
        # the cone is gathered from the ridge, so it is never much longer than the ridge (a big
        # round object's full-volume cone was 12.8 cm wide and ended half out of frame)
        cap = 0.55 * (ridge_right - ridge_left)
        if a > cap:
            a, b, H0 = a * cap / a, b * cap / a, H0 * cap / a
        self.a, self.b, self.H0 = a, b, H0
        self.sy = max(1.0, 1.05 * self.Wr / b)              # the cone is at least as wide as the ridge
        x_lo, x_hi, y_hi = ridge_left - 0.006, X / 2 + 6 * self.kern, self.Wr * 1.12
        if self.sf:
            # the push starts just left of the ridge and stops where the finished cone's far
            # foot reaches just past the ridge's right end (at least 1.5 cm of push)
            self.x0 = ridge_left - 0.007
            self.x1 = max(self.x0 + 0.015, ridge_right + 0.1 * a - 2 * a)
            rd["scrape"].update(x0=round(float(self.x0), 5), x1=round(float(self.x1), 5))
            self.xc = self.x1 + a                           # the finished cone's centre
            x_lo, x_hi = min(x_lo, self.x1 - 0.003), max(x_hi, self.xc + 1.2 * a)
            y_hi = max(y_hi, 1.2 * b * self.sy)
        self.footprint = rd.get("heap") == "footprint"
        if self.footprint:
            # v6.2: the heap spreads out past the object's own outline (room on the grid for it)
            x_lo, x_hi = min(x_lo, -X / 2 * FP_ROOM - 0.004), max(x_hi, X / 2 * FP_ROOM + 0.004)
            y_hi = max(y_hi, W / 2 * FP_ROOM + 0.004)
        step = max(0.0004, y_hi / 160)
        self.gx = np.arange(x_lo, x_hi, step)
        self.gy = np.arange(-y_hi, y_hi + step / 2, step)
        self.step = step
        F = [0.0] + [c / rd["cubes_final"] for c in rd["cubes_after_cross"]]
        self.K = np.stack([(F[k] - F[k - 1]) * bar_volume * RIDGE_BULK
                           * _slab_profile(self.gx, self.face_x(k), self.face_x(k - 1), self.kern)
                           for k in range(1, C + 1)])                  # volume per metre along x, per cut
        self.lam_final = self.K.sum(0)
        self.lam_scale = 1.0 / self.lam_final.max()
        GX, GY = np.meshgrid(self.gx, self.gy, indexing="ij")
        self.GX, self.GY = GX, GY
        # ragged ends and sides, and a crumbly surface: irregular noise pinned to the board, so
        # it never slides and never shows a pattern or an imprint of the object
        self.D = 0.004 * powder.fbm(GX * 0, GY, 0.008, self.seed + 11)
        e = 1 + 0.22 * powder.fbm(GX, GY, 0.010, self.seed + 12)
        ry = np.clip(np.abs(GY) / (self.Wr * e), 0, 1)
        self.P2 = (1 - ry ** 2) ** 1.2                                  # low, flat mound across
        self.tex = (0.62 + 0.28 * powder.fbm(GX, GY, 0.005, self.seed + 7, 3)
                    + 0.16 * powder.fbm(GX, GY, 0.0014, self.seed + 8, 2))
        self.cumf = np.cumsum(self.lam_final) / self.lam_final.sum()
        self.ridge_full = self._ridge(self.lam_final)
        self.cone = (powder.mound_heights(GX - self.xc, GY / self.sy, a, b, H0, self.seed, self.look["lumps"])
                     if self.sf else None)
        if self.slump:
            # v5 review (28 Nov 2026): the finale ends as a tall, full mound right where the object
            # stood (not the low ridge): the object's own bulk, a little taller than a loose heap
            a, b, H0 = powder.mound_size(bar_volume * self.look["bulk"])
            k = min(1.0, 0.55 * X / a)
            a, b, H0 = a * k * 0.95, b * k * 0.95, max(H0 * k * 1.25, 0.62 * H)
            self.a, self.b, self.H0, self.xc, self.sy = a, b, H0, 0.0, 1.0
            self.cone = powder.mound_heights(GX, GY, a, b, H0, self.seed, self.look["lumps"])
            if self.footprint:
                self.cone = self._footprint_heap(bar_volume)
            self.ridge_full = self.cone                 # grains on the heap ride on the mound
            self.light_x = 0.0
        nx, ny = len(self.gx), len(self.gy)
        self.ridge_xy = np.stack([GX.ravel(), GY.ravel()], 1)
        idx = np.arange(nx * ny).reshape(nx, ny)
        quads = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        rmesh = bpy.data.meshes.new(f"Ridge{self.r}")
        rmesh.vertices.add(nx * ny)
        rmesh.loops.add(quads.size)
        rmesh.loops.foreach_set("vertex_index", quads.ravel())
        rmesh.polygons.add(len(quads))
        rmesh.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4))
        rmesh.polygons.foreach_set("use_smooth", np.ones(len(quads), dtype=bool))
        self.ridge = bpy.data.objects.new(f"Ridge{self.r}", rmesh)
        coll.objects.link(self.ridge)
        cell = sorted(rd["cell_mm"])
        self.grain = max(0.00012, cell[0] / 1000)
        rmesh.materials.append(powder.powder_material(f"RidgePowder{self.r}", recipe, self.grain, self.look, world=True))
        self._set_ridge(np.zeros((nx, ny)))
        rng = np.random.default_rng(self.seed + 21)
        pick = self.lam_final / self.lam_final.sum()
        # coarse grains lying on the ridge ("grains" look): fixed spots on the board, they rise
        # with the ridge under them and never move sideways
        # (powder rounds too: little clumps of at least 0.5 mm, so the ridge reads as loose powder)
        area_mm2 = (ridge_right - ridge_left) * 2 * self.Wr * 1e6 * 0.6
        n = int(max(self.look["loose_per_mm2"], 8.0 if "burst" in rd and rd.get("look") == "powder" else 1.2) * area_mm2 / 4)
        g = cell[1] / 1000 if self.look["loose_per_mm2"] > 0 else max(cell[1] / 1000, 0.0005)
        ix = rng.choice(nx, n, p=pick)
        iy = np.clip(np.round((rng.uniform(-0.9, 0.9, n) * self.Wr - self.gy[0]) / step).astype(int), 0, ny - 1)
        xy = np.stack([self.gx[ix], self.gy[iy]], 1)
        gm = powder.powder_material(f"Grains{self.r}", recipe, self.grain, self.look, use_instancer=True)
        obj = _points_object(f"RidgeGrains{self.r}", g, gm, coll, shape=self.look.get("grain_shape", "grain"))
        self.surf = (obj, ix, iy, xy, rng.uniform(0, 2 * math.pi, (n, 3)), rng.uniform(0.6, 1.3, n),
                     self._colour(xy, rng), g)
        # loose bits on the board along the ridge's sides, each appearing as its slab lands
        lg = max(self.grain, 0.00035)          # loose bits: at least 0.35 mm, so they show
        self.loose_mat = powder.powder_material(f"LooseMat{self.r}", recipe, self.grain, self.look,
                                                use_instancer=True)
        n = int(self.look["around"] * 1.5)
        ix = rng.choice(nx, n, p=pick)
        lx = self.gx[ix] + rng.uniform(-step / 2, step / 2, n)
        ly = rng.choice([-1.0, 1.0], n) * self.Wr * (0.85 + rng.exponential(0.18, n))
        faces = np.array([self.face_x(k) for k in range(1, C + 1)])
        slab = np.array([int(np.argmax(faces <= x)) + 1 if (faces <= x).any() else C for x in lx])
        self.side = {"p": np.stack([lx, ly, np.full(n, lg * 0.45)], 1),
                     "appear": np.array([self.rel[k - 1] for k in slab]) + LAND,
                     "rot": rng.uniform(0, 2 * math.pi, (n, 3)), "sc": rng.uniform(0.6, 1.2, n),
                     "gcol": self._colour(lx, rng)}
        self.side_obj = _points_object(f"RidgeLoose{self.r}", lg, self.loose_mat, coll,
                                       shape=self.look.get("grain_shape", "grain"))
        # the finished cone's own loose grains around its foot: they settle in as the cone forms
        self.around = None
        if self.sf:
            self.around = powder.scatter_around(f"Loose{self.r}", a, b * self.sy, H0, self.look["around"],
                                                (lg, lg, lg), self.loose_mat, (self.xc, 0, 0), self.seed + 3)
            m = len(self.around.data.vertices)
            self.around_p0 = np.zeros(m * 3)
            self.around.data.vertices.foreach_get("co", self.around_p0)
            self.around_p0 = self.around_p0.reshape(-1, 3)
            self.around_order = np.random.default_rng(self.seed + 5).permutation(m)
            self.light_x = self.xc
        else:
            self.light_x = float((self.gx * self.lam_final).sum() / self.lam_final.sum())
        print(f"[powder] round {self.r}: ridge {ridge_left * 100:.1f} to {ridge_right * 100:.1f} cm, "
              f"{2 * self.Wr * 100:.1f} cm wide, up to {self.ridge_full.max() * 1000:.1f} mm high; "
              f"cone {2 * a * 100:.1f} x {2 * b * self.sy * 100:.1f} cm, {H0 * 100:.1f} cm high"
              + (f"; scrape {self.x0 * 100:.1f} -> {self.x1 * 100:.1f} cm" if self.sf else ""), flush=True)
        # ---- falling and trickling grains
        self.fall_grain = max(self.grain, 0.0003)
        self.points = _points_object(f"Falling{self.r}", self.fall_grain, self.loose_mat, coll)
        self._events = {}
        self._lam_cache = {}
        self.objs = [self.bar, self.ridge, self.side_obj, self.points] + ([self.surf[0]] if self.surf else []) \
            + ([self.around] if self.around else [])
        if self.explode:
            self._dust_setup(recipe, coll, bar_volume)
            self.objs.append(self.dust_obj)

    def _footprint_heap(self, bar_volume):
        """v6.2 (6 Dec 2026, chat Claude): the 10K heap is low and wide and keeps the object's
        footprint (the gummy bear leaves a bear outline, the candy cane a J), not a dome. The outline
        seen from above is spread out a little (FP_SPREAD), its edges softened into a ramp, roughened,
        and scaled so it holds the object's volume (times FP_BULK, loose crumbs); a tall object is
        spread further until its heap is no taller than FP_MAX_H x its longest side."""
        X, W, H = self.size
        GX, GY = self.GX, self.GY
        import silhouette

        def mask(s):
            if self.shape in silhouette.SHAPES:
                silhouette.use(self.shape)
                return (silhouette.sdf(GX / s, GY / s) < 0).astype(float)
            if self.taper:
                # cone family (11 Dec 2026): the footprint is the widest outline, near the base (at half
                # height the tree is half as wide, which made the try-1 heap a tall drum)
                out = np.zeros(GX.shape)
                for z in np.linspace(0.04, 0.4, 10) * H:
                    P = np.stack([GX.ravel() / s, GY.ravel() / s, np.full(GX.size, z)], 1)
                    out = np.maximum(out, self._inside(P).reshape(GX.shape).astype(float))
                return out
            P = np.stack([GX.ravel() / s, GY.ravel() / s, np.full(GX.size, H / 2)], 1)
            return self._inside(P).reshape(GX.shape).astype(float)

        def blur(M, r):
            # a box blur twice (close to a Gaussian): the ramp at the heap's edges
            for _ in range(2):
                for ax in (0, 1):
                    c = np.cumsum(np.pad(M, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode="edge"), axis=ax)
                    M = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
            return M

        vol = bar_volume * FP_BULK
        cell = self.step ** 2
        for s in np.arange(FP_SPREAD, FP_ROOM, 0.05):
            r = max(1, int(round(FP_RAMP * max(X, W) / self.step)))
            prof = np.clip(blur(mask(s), r) * 1.6, 0, 1)
            prof = prof * prof * (3 - 2 * prof)
            rough = 1 + 0.18 * powder.fbm(GX, GY, 0.006, self.seed + 31) + 0.08 * powder.fbm(GX, GY, 0.0018, self.seed + 32, 2)
            prof = np.clip(prof * rough, 0, None)
            hd = self.heap_dome
            if hd:
                # pilot7 (20 Dec 2026, ChatGPT): an organic heap instead of the flat plateau: the footprint profile times a
                # rounded, slightly off-centre dome. Volume is still normalised below (hh), so the heap holds the same
                # powder, the FP_MAX_H cap still applies, and grains land on this surface as before.
                #   "heap_dome": {"base": 0.35 (height share kept at the rim), "power": 0.7 (dome fullness),
                #                 "offset": [0.12, -0.08] (peak shift, share of the half extent), "skew": 0.15}
                w = prof > 0.02
                if w.any():
                    cx, cy = GX[w].mean(), GY[w].mean()
                    ax = max(np.abs(GX[w] - cx).max(), 1e-6)
                    ay = max(np.abs(GY[w] - cy).max(), 1e-6)
                    ox, oy = hd.get("offset", [0.12, -0.08])
                    u = (GX - cx - ox * ax) / ax
                    v = (GY - cy - oy * ay) / ay
                    u = u * (1 + hd.get("skew", 0.15) * np.sign(u))      # one side slopes longer than the other
                    dome = np.clip(1 - u * u - v * v, 0, 1) ** hd.get("power", 0.7)
                    lumps = 1 + hd.get("lumps", 0.06) * powder.fbm(GX, GY, 0.012, self.seed + 33)
                    base = hd.get("base", 0.35)
                    prof = prof * (base + (1 - base) * dome) * lumps
            hh = vol / max(prof.sum() * cell, 1e-12)
            cap = (self.heap_dome or {}).get("max_h", FP_MAX_H)   # pilot7: a domed heap may stand taller (opt-in)
            if hh * prof.max() <= cap * max(X, W):
                break
        self.fp_spread = float(s)
        print(f"[powder] round {self.r}: footprint heap, spread {s:.2f}, up to {hh * prof.max() * 1000:.1f} mm high", flush=True)
        return hh * prof

    # ------------------------------------------------------------ timing helpers
    def k_at(self, f):
        """Slabs freed by frame f (v4: cross cuts done; v5: released by the burst wave)."""
        if self.slump and not self.follow:
            return 0
        if self.follow and self.loop and f >= self.loop[0]:
            # the loop rewinds the cut: a slab is whole again once all its grains are back home
            tau = self._tau(f)
            return sum(1 for c in self.slab_rel if c - self.rd["burst"] < tau)
        return sum(1 for c in self.rel if c <= f)

    def slump_share(self, f):
        """v5 finale: 0 = the whole object, 1 = slumped flat into the heap; the loop plays it back."""
        if not self.slump:
            return 0.0
        u = rounds_plan.burst_share(self.rd, f)
        if self.loop and f >= self.loop[0]:
            n = max(1, self.loop[1] - self.loop[0] + 1 - 10)
            u = 1 - min(1.0, (f - self.loop[0] + 1) / n)
        return u * u * (3 - 2 * u)

    def face_x(self, k):
        """x of the bar's cut end after k cross cuts (the last cut frees the last two slabs)."""
        return self.xs[k] if k < self.C else self.xs[self.C + 1]

    # ------------------------------------------------------------ the powder surface
    def lam(self, f):
        """Ridge volume per metre along x at frame f: each cut's share settles over LAND frames."""
        if f not in self._lam_cache:
            if self.slump:
                # the heap rises as the object sinks into it (a little behind, so the object
                # visibly flows down into it); the loop plays it back
                s = self.slump_share(f)
                self._lam_cache[f] = min(1.0, max(0.0, (s - 0.15) / 0.85)) ** 0.8 * self.lam_final
                return self._lam_cache[f]
            j = np.clip((f - np.array(self.rel) - 1) / LAND, 0, 1)
            self._lam_cache[f] = (j * j * (3 - 2 * j)) @ self.K
        return self._lam_cache[f]

    def _ridge(self, lam):
        L = np.interp(self.GX - self.D, self.gx, lam, left=0.0, right=0.0) * self.lam_scale
        # the small constant breaks the thin edges into patches of crumbs (ragged, never a clean line)
        return self.peak * np.clip(L * self.P2 * self.tex - 0.08, 0, None) / 0.92

    def xb(self, f):
        """The scraping blade's edge (x) at frame f."""
        down, done, _ = self.sf
        return self.x0 + (self.x1 - self.x0) * rounds_plan.scrape_ease((f - down) / (done - down))

    def _gather(self, f):
        """0 before the push, 1 at its end: how far the push is (time)."""
        if not self.sf or f < self.sf[0]:
            return 0.0
        down, done, _ = self.sf
        return min(1.0, (f - down) / (done - down))

    def pile_params(self, f):
        """During the push: (centre x, scale, share gathered) of the pile pressed against the
        blade. It grows over the whole push, from what the blade has passed plus a share of what
        is still ahead, so it reaches the full cone exactly as the push ends."""
        u = self._gather(f)
        xb = self.xb(f)
        S = float(np.interp(xb, self.gx, self.cumf, left=0.0, right=1.0))
        w = S + (1 - S) * u * u
        sc = max(w, 1e-6) ** (1 / 3)
        return xb + self.a * sc, sc, w

    # ------------------------------------------------------------ v5 finale: the explosion
    DUST_N = 26000
    SLOWMO = (15, 0.3)          # the first 15 frames after the burst run at 0.3x speed (0.5 s of slow motion)

    def _inside(self, P, margin=0.0):
        """True where the points are inside the object's own shape (margin 0.01 = 1% outside
        still counts). The cookie-cutter family (gingerbread, 30 Nov 2026) uses its exact outline."""
        X, W, H = self.size
        import silhouette
        if self.shape in silhouette.SHAPES:
            silhouette.use(self.shape)
            return silhouette.inside(P, H, margin=margin * H / 2)
        e = 2.0 / self.roundness
        if self.taper:
            zn = (P[:, 2] - H / 2) / (H / 2)
            w = rounds_plan.taper_w(np.clip(zn, -1, 1), self.taper)
            rho = (np.abs(P[:, 0] / (X / 2 * w)) ** self.ex + np.abs(P[:, 1] / (W / 2 * w)) ** e
                   + np.abs(zn) ** (self.ez or e))
            return rho <= 1 + margin
        ft = rounds_plan.egg_taper(np.clip(P[:, 0] / (X / 2), -1, 1), self.egg, self.ex)
        rho = (np.abs(P[:, 0] / (X / 2)) ** self.ex + np.abs(P[:, 1] / (W / 2 * ft)) ** e
               + np.abs((P[:, 2] - H / 2) / (H / 2 * ft)) ** (self.ez or e))
        return rho <= 1 + margin

    def _dust_setup(self, recipe, coll, bar_volume):
        """Review 3 (28 Nov 2026): the strawberry stays whole through the 10,000 cuts, then explodes
        into a cloud of red dust that rains down and settles into the mound. Every grain has a start
        point inside the object, an arc out and up, and a landing point on the mound (weighted by the
        mound's height, so the grains build exactly that shape). The loop plays the same flight backwards."""
        X, W, H = self.size
        rng = np.random.default_rng(self.seed + 991)
        n = self.DUST_N * 3
        P = np.stack([rng.uniform(-X / 2, X / 2, n), rng.uniform(-W / 2, W / 2, n), rng.uniform(0, H, n)], 1)
        inside = self._inside(P)
        P0 = P[inside][:self.DUST_N]
        m = len(P0)
        w = self.cone.ravel() / self.cone.sum()
        pick = rng.choice(len(w), m, p=w)
        GXr, GYr = self.GX.ravel(), self.GY.ravel()
        x1 = GXr[pick] + rng.uniform(-self.step / 2, self.step / 2, m)
        y1 = GYr[pick] + rng.uniform(-self.step / 2, self.step / 2, m)
        out = P0 - np.array([0, 0, H * 0.45])
        out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
        out[:, 2] = np.abs(out[:, 2]) * 0.6 + 0.25
        R = rng.uniform(0.012, 0.045, m)
        U = rng.uniform(0.006, 0.03, m)
        self.dust = {"p0": P0, "x1": x1, "y1": y1, "ctrl": P0 + out * R[:, None] + np.stack([np.zeros(m), np.zeros(m), U], 1),
                     "dur": rng.uniform(20, 42, m), "rot": rng.uniform(0, 2 * math.pi, (m, 3)),
                     "spin": rng.normal(0, 10, (m, 3)), "sc": rng.choice([0.7, 1.0, 1.0, 1.4, 2.2], m),
                     "gcol": self._colour(P0, rng)}
        if self.pour:
            self._pour_setup(P0, rng)
        elif self.drop:
            self._drop_setup(recipe, rng)
        self.dust_obj = _points_object(f"Dust{self.r}", FP_GRAIN if self.footprint else max(self.grain, 0.00045),
                                       self.loose_mat, coll, shape="grain")
        d = self.dust
        self.tau_end = float(d["dur"].max()) + 2

    def _pour_setup(self, P0, rng):
        """v6 pour: grain i is released when the falling top edge passes its height (top first,
        over pour_sweep() frames, a little ragged), then falls straight down under gravity, drifting
        only slightly inward onto the heap. "dur" is its landing time, so the heap (built from the
        landed share) rises exactly as the grains arrive."""
        X, W, H = self.size
        m = len(P0)
        n = self.pour_sweep()
        rel = (1 - P0[:, 2] / H) * n + rng.uniform(0, 1.5, m)
        sa = min(1.0, 0.9 * self.a / (X / 2))
        sb = min(1.0, 0.9 * self.b / (W / 2))
        tx = P0[:, 0] * sa + rng.normal(0, 0.0015, m)
        ty = P0[:, 1] * sb + rng.normal(0, 0.0015, m)
        q = np.argsort(np.argsort(rel)) / max(1, m - 1)          # share of the grains released before it
        h_land = self._lookup(self.cone, tx, ty) * q ** 0.7
        t_land = np.sqrt(np.maximum(2 * (P0[:, 2] - h_land), 0.0) / G) * 30     # frames of free fall
        self.dust.update({"x1": tx, "y1": ty, "rel": rel, "tland": t_land, "zland": h_land,
                          "dur": rel + t_land, "spin": rng.normal(0, 6, (m, 3))})

    DROP_SHELL, DROP_VOL = 34000, 18000

    def _drop_setup(self, recipe, rng):
        """v6 drop: dense grains on the object's skin (so the first frame of the collapse still
        reads as the object) plus grains all through it, each coloured by the layer it came from.
        All let go within 2 frames, fall straight down under gravity onto the rising heap (drifting
        only slightly inward), then the heap settles (see _slump_field)."""
        X, W, H = self.size
        c0 = np.array([0.0, 0.0, H / 2])
        shell, vol = [], []
        for _ in range(12):
            n = 200000
            P = np.stack([rng.uniform(-X / 2, X / 2, n), rng.uniform(-W / 2, W / 2, n), rng.uniform(0, H, n)], 1)
            ins = self._inside(P)
            sh = ins & ~self._inside(c0 + (P - c0) * 1.045)
            shell.append(P[sh])
            vol.append(P[ins & ~sh])
            if sum(len(a) for a in shell) >= self.DROP_SHELL and sum(len(a) for a in vol) >= self.DROP_VOL:
                break
        Ps = np.concatenate(shell)[:self.DROP_SHELL]
        Pv = np.concatenate(vol)[:self.DROP_VOL]
        if self.footprint:
            # v6.2: the heap is the grains themselves, mostly in their inside colours (a thin skin share)
            Ps = Ps[:FP_SHELL]
            while len(Pv) < FP_VOL:
                P = np.stack([rng.uniform(-X / 2, X / 2, 400000), rng.uniform(-W / 2, W / 2, 400000), rng.uniform(0, H, 400000)], 1)
                Pv = np.concatenate([Pv, P[self._inside(P)]])
            Pv = Pv[:FP_VOL]
        P0 = np.concatenate([Ps, Pv])
        m = len(P0)
        is_skin = np.zeros(m, bool)
        is_skin[:len(Ps)] = True
        rel = rng.uniform(0, 2.0, m)
        if self.follow:
            # each grain lets go when the cross cut that frees its slab lands
            i = np.clip(np.ceil((X / 2 - P0[:, 0]) / (X / (self.C + 1))), 1, self.C).astype(int)
            rel = rel + (np.array(self.slab_rel, dtype=float)[i - 1] - self.rd["burst"])
        sa = min(1.0, 0.95 * self.a / (X / 2))
        sb = min(1.0, 0.95 * self.b / (W / 2))
        jit = 0.0012
        if self.footprint:
            sa = sb = self.fp_spread                   # straight down, spreading with the heap
            jit = 0.0025                               # ragged edges, like the heap's own ramp
        tx = P0[:, 0] * sa + rng.normal(0, jit, m)
        ty = P0[:, 1] * sb + rng.normal(0, jit, m)
        # lower grains land first and lowest, the top of the object lands on top of the heap
        q = np.argsort(np.argsort(P0[:, 2])) / max(1, m - 1)
        h_land = self._lookup(self.cone, tx, ty) * q ** 0.7
        t_land = np.sqrt(np.maximum(2 * (P0[:, 2] - h_land), 0.0) / G) * 30
        self.dust = {"p0": P0, "x1": tx, "y1": ty, "rel": rel, "tland": t_land, "zland": h_land,
                     "dur": rel + t_land, "rot": rng.uniform(0, 2 * math.pi, (m, 3)),
                     "spin": rng.normal(0, 6, (m, 3)), "sc": rng.choice([0.7, 1.0, 1.0, 1.4], m),
                     "gcol": self._source_colour(recipe, P0, is_skin, rng)}
        if self.follow:
            # landing times of the grains in each column of the grid, for a heap that grows column by column
            ix = np.clip(np.round((tx - self.gx[0]) / self.step).astype(int), 0, len(self.gx) - 1)
            dur = self.dust["dur"]
            self._col = [(j, np.sort(dur[ix == j])) for j in range(len(self.gx)) if (ix == j).any()]

    def _follow_share(self, f, tau):
        """follow: the heap's height share in each grid column (its grains landed so far), shaped (nx, 1).
        Columns still under the standing bar stay empty until the knife has passed them."""
        js = np.array([j for j, _ in self._col], dtype=float)
        v = np.array([np.searchsorted(d, tau, side="right") / len(d) for _, d in self._col])
        share = np.interp(np.arange(len(self.gx)), js, v) ** 0.7
        k = self.k_at(f)
        if k < self.C:
            share = np.where(self.gx >= self.face_x(k), share, 0.0)
        return share[:, None]

    def _source_colour(self, recipe, P, is_skin, rng):
        """Each grain's ramp value from where it sat: the skin colour on the skin, the inside's
        layer or band colour inside (layers, z_bands or axis_bands), as the nearest powder colour.
        Objects whose inside is mostly drawn spots (television) get a share of random grains too."""
        X, W, H = self.size
        mat = recipe["material"]
        pcs = np.array(mat.get("powder_colors") or [])
        vals = np.array(powder.pick_values(self.look))
        if len(pcs) == 0 or len(pcs) != len(vals):
            return self._colour(P, rng)

        def bands(spec, coord, key):
            out = np.tile(np.array(spec[-1]["color"], float), (len(coord), 1))
            for band in reversed(spec[:-1]):
                out[coord < band[key]] = band["color"]
            return out

        def colour_of(part, inside):
            if part.get("axis_bands"):
                ab = part["axis_bands"]
                ax = {"X": 0, "Y": 1, "Z": 2}[ab.get("axis", "Y").upper()]
                return bands(ab["bands"], P[:, ax], "until")
            if part.get("z_bands"):
                return bands(part["z_bands"], P[:, 2], "until_z")
            if inside and len(part.get("layers", [])) > 1:
                L = part["layers"]
                hs = np.array([X / 2 * part.get("along_x", 3.0), W / 2, H / 2])
                u = np.abs((P - np.array([0, 0, H / 2])) / hs)
                pw = 2 if part.get("ring_power", 4) == 2 else 4
                d = (u ** pw).sum(1) ** (1 / pw)
                out = np.tile(np.array(L[-1]["color"], float), (len(P), 1))
                for layer in reversed(L[:-1]):          # skin-first list: "until" = where it starts
                    out[d >= layer["until"]] = layer["color"]
                return out
            c = part.get("color") or (part.get("layers") or [{"color": [0.5, 0.5, 0.5]}])[0]["color"]
            return np.tile(np.array(c, float), (len(P), 1))
        C = np.where(is_skin[:, None], colour_of(mat["outer"], False), colour_of(mat["inside"], True))
        pc = mat["inside"].get("papaya_chamber")
        if pc:
            # papaya pilot (19 Dec 2026): grains from the seed chamber are seeds or membrane, the same field the
            # shader uses (materials.papaya_q_np); deterministic with the round's rng
            import materials
            q = materials.papaya_q_np(P, pc)
            inch = (q < 0.82) & ~is_skin
            sd = inch & (rng.random(len(P)) < pc.get("seed_share", 0.55))
            C[sd] = pc.get("seed", [0.012, 0.008, 0.005])
            C[inch & ~sd] = pc.get("membrane", [0.50, 0.20, 0.05])
        idx = ((C[:, None, :] - pcs[None, :, :]) ** 2).sum(-1).argmin(1)
        g = vals[idx]
        if mat["inside"].get("spot"):
            mix = rng.random(len(P)) < 0.35
            g[mix & ~is_skin] = self._colour(P[mix & ~is_skin], rng)
        hm = mat.get("heap_mix")
        if hm:
            # 14 Dec 2026 (chat Claude 21:00, point 3): the heap keeps the frame-0 colour. Most grains come
            # from the inside, so the pinata ended as beige sand and the passion fruit and bauble beige-yellow;
            # "share" of all grains take the skin or shell colours instead ("colors": powder_colors indices,
            # "weights" optional)
            ci = np.array(hm["colors"])
            w = np.array(hm.get("weights", [1.0] * len(ci)), float)
            pick = rng.random(len(P)) < hm.get("share", 0.6)
            g[pick] = vals[rng.choice(ci, pick.sum(), p=w / w.sum())]
        # papaya pilot4 (PR #2, section 3): five finish bands from where each grain sat
        if recipe.get("papaya4") is True:
            from rounds_plan import egg_taper
            k = recipe["object"].get("egg") or 0.
            u = P[:,0]*2/X
            f = egg_taper(0.,k)*(1+k*u)
            q2 = (u/.62)**2 + ((2*P[:,1]/W)**2+(2*P[:,2]/H-1)**2)/(.45*f*f)
            # Stable per-source variation without consuming any physics RNG.
            a = np.mod(np.sin(P @ np.array([1871.,3253.,4219.]))*43758.5453,1.)
            peel = np.where(u + .27*(a-.5) > .15,0,1)
            pulp = np.where(a < .47,2,3)
            return vals[np.where(is_skin,peel,np.where((q2 < 1)&(a < .71),4,pulp))]
        return g

    def pour_sweep(self):
        """Frames the falling top edge takes to go from the top of the object to the board."""
        return max(6, self.rd["burst_frames"] - 4)

    def pour_top(self, f):
        """v6 pour: height of the object still standing at frame f (H = whole, 0 = all poured)."""
        H = self.size[2]
        return H * (1 - min(1.0, max(0.0, self._tau(f) / self.pour_sweep())))

    def _tau(self, f):
        """Explosion time (frames) at video frame f: slow motion at the burst, then real time; the loop
        runs it backwards, from the settled heap to the moment of the burst."""
        b = self.rd["burst"]
        n, k = (0, 1.0) if self.fall else self.SLOWMO        # v6: no slow motion anywhere
        if self.loop and f >= self.loop[0]:
            span = max(1, self.loop[1] - self.loop[0] + 1 - 10)
            u = min(1.0, (f - self.loop[0] + 1) / span)
            u = u * u * (3 - 2 * u)
            return self.tau_end * (1 - u)
        t = f - b
        if t <= 0:
            return 0.0
        return t * k if t <= n else n * k + (t - n)

    def _landed_share(self, tau):
        return float((self.dust["dur"] <= tau).mean())

    def _dust_points(self, f, Hf=None):
        d = self.dust
        tau = self._tau(f)
        if tau <= 0:
            return None
        if self.fall:
            t = tau - d["rel"]                                   # frames since this grain let go
            go = t > 0
            u = np.clip(t / np.maximum(d["tland"], 1e-6), 0, 1)
            ts = np.minimum(np.maximum(t, 0), d["tland"]) / 30
            z = np.maximum(d["p0"][:, 2] - 0.5 * G * ts ** 2, d["zland"]) + self.fall_grain * 0.4
            x = d["p0"][:, 0] + (d["x1"] - d["p0"][:, 0]) * u
            y = d["p0"][:, 1] + (d["y1"] - d["p0"][:, 1]) * u
            vis = go & (t - d["tland"] < 6)                      # 6 frames after landing it is part of the heap
            if self.footprint and Hf is not None:
                # v6.2: landed grains stay, lying on the heap's surface: the heap reads as visible grains
                vis = go
                landed = t >= d["tland"]
                z = np.where(landed, self._lookup(Hf, x, y) + self.fall_grain * 0.4, z)
            rot = d["rot"] + d["spin"] * np.minimum(np.maximum(t, 0), d["tland"])[:, None] / 30
            return np.column_stack([x, y, z])[vis], rot[vis], d["sc"][vis], d["gcol"][vis]
        s = np.clip(tau / d["dur"], 0, 1)
        su = 1 - (1 - s) ** 1.5                        # fast out of the burst, slowing at the top of the arc
        L = self._landed_share(tau)
        z1 = self._lookup(self._slump_field(f), d["x1"], d["y1"]) + self.fall_grain * 0.4
        p1 = np.column_stack([d["x1"], d["y1"], z1])
        a, b_, c = (1 - su) ** 2, 2 * (1 - su) * su, su ** 2
        P = a[:, None] * d["p0"] + b_[:, None] * d["ctrl"] + c[:, None] * p1
        # a grain shows in flight and for 6 frames after landing; then it is part of the heap
        vis = (s < 1) | (tau - d["dur"] < 6)
        rot = d["rot"] + d["spin"] * np.minimum(tau, d["dur"])[:, None] / 30
        return P[vis], rot[vis], d["sc"][vis], d["gcol"][vis]

    def _slump_field(self, f):
        """The mound rises as the object sinks into it: it grows from the middle out (scaled, so its
        foot spreads as it fills), always a little behind the sinking object."""
        if self.explode:
            L = self._landed_share(self._tau(f))
            if L <= 0:
                return np.zeros_like(self.GX)
            if self.drop:
                # the heap lands a little tall and narrow, then settles out over ~9 frames
                tau = self._tau(f)
                s = min(1.0, max(0.0, (tau - self.tau_end + 2) / 9.0))
                s = s * s * (3 - 2 * s)
                k = round(s, 3)
                if k < 1.0 and self.footprint:
                    # v6.2: the footprint heap lands a little tall, then settles out
                    return self.cone * (1.12 - 0.12 * k) * (self._follow_share(f, tau) if self.follow else L ** 0.7)
                if k < 1.0:
                    key = ("settle", k)
                    if key not in self._lam_cache:
                        fx = 0.9 + 0.1 * k
                        self._lam_cache[key] = powder.mound_heights(self.GX / fx, self.GY / fx, self.a, self.b,
                                                                    self.H0 * (1.15 - 0.15 * k), self.seed,
                                                                    self.look["lumps"])
                    return self._lam_cache[key] * (self._follow_share(f, tau) if self.follow else L ** 0.7)
            return self.cone * (self._follow_share(f, self._tau(f)) if self.follow else L ** 0.7)
        s = self.slump_share(f)
        if s < 0.93:
            return np.zeros_like(self.GX)
        return self.cone

    def field(self, f):
        """Powder heights on the grid (x by y) at frame f.
        Cutting: the ridge, growing in place. The push: the ridge behind the blade is gone, the
        pile pressed against the blade grows into the cone over the whole push, and the ridge
        still ahead lies under and around it. After the push: the cone."""
        if self.slump:
            return self._slump_field(f)
        if not self.sf or f < self.sf[0]:
            return self._ridge(self.lam(f))
        u = self._gather(f)
        if u >= 1:
            return self.cone
        xb = self.xb(f)
        # what is still ahead is drawn into the pile over the last 40% of the push (no pop at the end)
        ahead = np.where(self.GX >= xb, self.ridge_full, 0.0) * (1 - _smooth(0.6, 1.0, u))
        xcp, sc, _ = self.pile_params(f)
        pile = sc * powder.mound_heights((self.GX - xcp) / sc, self.GY / (self.sy * sc), self.a, self.b, self.H0,
                                         self.seed, self.look["lumps"])
        return np.maximum(ahead, pile)

    def pile_at(self, f):
        """(centre x, scale) of the finished cone once the push is over, else None."""
        if self.sf and f >= self.sf[1]:
            return self.xc, 1.0
        return None

    def pile_height(self, f, x, y):
        """Height of the finished cone's smooth surface (for grains trickling down it)."""
        r = np.sqrt(((x - self.xc) / self.a) ** 2 + (y / (self.b * self.sy)) ** 2)
        return self.H0 * np.clip(1 - np.clip(r, 0, 1) ** 1.35, 0, None) ** 1.25

    def floor(self, f, x, y):
        """Where a falling grain lands: the ridge's surface, roughly (no lumps)."""
        L = np.interp(x, self.gx, self.lam(f), left=0.0, right=0.0) * self.lam_scale
        ry = np.clip(np.abs(y) / self.Wr, 0, 1)
        return self.peak * np.clip(L * (1 - ry ** 2) ** 1.2 * 0.62 - 0.08, 0, None) / 0.92

    def _lookup(self, Hf, x, y):
        i = np.clip(np.round((x - self.gx[0]) / self.step).astype(int), 0, len(self.gx) - 1)
        j = np.clip(np.round((y - self.gy[0]) / self.step).astype(int), 0, len(self.gy) - 1)
        return Hf[i, j]

    def side_grains(self, f, Hf=None):
        """Visible loose grains beside the ridge: (index, positions). The blade carries the ones
        passes during the push go with the powder; grains the powder has covered are hidden."""
        sd = self.side
        vis = sd["appear"] <= f
        P = sd["p"].copy()
        if self.loop and f >= self.loop[0]:
            # the loop: loose grains go back into the heap, a few at a time
            keep = (self._landed_share(self._tau(f)) if self.explode else self.slump_share(f)) if self.slump else 0.0
            order = np.random.default_rng(self.seed + 77).random(len(P))
            vis &= order < keep
        if self.sf and f >= self.sf[0]:
            # grains the blade has passed went into the wave (hidden under the blade as it passes)
            vis &= P[:, 0] >= self.xb(min(f, self.sf[1]))
            Hf = self.field(f) if Hf is None else Hf
            vis &= self._lookup(Hf, P[:, 0], P[:, 1]) < 0.0004
        return np.nonzero(vis)[0], P[vis]

    def stay_problems(self):
        """For qc (22 Nov 2026): the powder's position may only change during the final
        scrape. On every frame from the first cross cut to the end of the round, the powder
        surface may only grow, never sink or slide, and loose grains on the board never move;
        during the push anything may move; after it nothing changes at all.
        Returns the frames that break this."""
        bad, prev, prev_g = [], None, None
        last = self.rd["end"] if not self.slump else self.rd["burst"] - 1
        for f in range(self.rel[0], last + 1):
            Hf = self.field(f)
            Hs = Hf[::3, ::3]
            gi, gp = self.side_grains(f, Hf)
            g = dict(zip(gi.tolist(), map(tuple, gp)))
            if prev is not None:
                pushing = self.sf and self.sf[0] <= f <= self.sf[1]
                if not pushing:
                    after = self.sf and f > self.sf[1]
                    moved = (np.abs(Hs - prev).max() > 1e-7) if after else bool((Hs < prev - 1e-7).any())
                    moved |= any(np.abs(np.subtract(p, prev_g[i])).max() > 1e-7 for i, p in g.items() if i in prev_g)
                    if moved:
                        bad.append(f)
            prev, prev_g = Hs, g
        return bad

    # ------------------------------------------------------------ grains
    def _colour(self, P, rng):
        """Grain colours in the same pink-heavy mix as the heap (coloured by where each grain
        sat in the bar, the mostly-mint core showed as a green blotch against the pink heap)."""
        sh = powder.shares(self.look)
        return rng.choice(powder.pick_values(self.look), len(P), p=sh)

    def _event(self, fc, k0, k1):
        """Grains of the slabs freed by the stroke at frame fc (cross cuts k0 -> k1). They
        crumble in place, from the top down, and drop onto the ridge right where the slab stood."""
        key = (fc, k0, k1)
        if key in self._events:
            return self._events[key]
        X, W, H = self.size
        rng = np.random.default_rng(self.seed * 100003 + fc)
        x_hi, x_lo = self.face_x(k0), self.face_x(k1)
        n = PER_STROKE * 2
        P = np.stack([rng.uniform(x_lo, x_hi, n), rng.uniform(-W / 2, W / 2, n), rng.uniform(0, H, n)], 1)
        inside = self._inside(P)
        P = P[inside][:PER_STROKE]
        m = len(P)
        tip = P[:, 2] / H
        # a small spill to the right and out to the sides, nothing more: the ridge forms in place
        V = np.stack([rng.uniform(0.0, 0.10, m) * (0.3 + tip), np.sign(P[:, 1]) * rng.uniform(0, 0.08, m) * tip,
                      rng.uniform(-0.05, 0.02, m)], 1)
        delay = rng.uniform(0, 2.0, m) * (1 - 0.5 * tip)      # the slab crumbles from the top down
        spin = rng.normal(0, 25, (m, 3))
        rot0 = rng.uniform(0, 2 * math.pi, (m, 3))
        sc = rng.uniform(0.7, 1.15, m)
        steps = FALL_LIFE + 1
        pos = np.zeros((steps, m, 3), dtype=np.float32)
        landed = np.full(m, -1)
        cur = P.copy()
        for j in range(steps):
            t = np.clip(j - delay, 0, None) / 30.0
            nxt = P + V * t[:, None] + np.array([0, 0, -0.5 * G]) * (t ** 2)[:, None]
            floor = self.floor(fc + j, nxt[:, 0], nxt[:, 1]) + self.fall_grain * 0.5
            hit = (landed < 0) & (nxt[:, 2] <= floor)
            nxt[:, 2] = np.maximum(nxt[:, 2], floor)
            landed[hit] = j
            cur = np.where((landed >= 0)[:, None] & ~hit[:, None], cur, nxt)
            pos[j] = cur
        ev = {"pos": pos, "landed": landed, "spin": spin, "rot0": rot0, "sc": sc, "delay": delay,
              "gcol": self._colour(P, rng)}
        self._events[key] = ev
        return ev

    def _falling(self, f):
        out = []
        if self.slump:
            return out
        strokes = sorted(set(self.rel))
        for fc in strokes:
            j = f - fc
            if j < 0 or j > FALL_LIFE:
                continue
            k1, k0 = self.k_at(fc), self.k_at(fc - 1)
            ev = self._event(fc, k0, k1)
            # a grain shows until 2 frames after it lands (it has then become part of the heap)
            vis = (ev["landed"] < 0) | (ev["landed"] + 2 >= j)
            if j == FALL_LIFE:
                vis &= ev["landed"] < 0
            t = np.clip(j - ev["delay"], 0, None) / 30.0
            fly = np.where(ev["landed"] < 0, t, np.clip(ev["landed"] - ev["delay"], 0, None) / 30.0)
            rot = ev["rot0"] + ev["spin"] * fly[:, None]
            out.append((ev["pos"][j][vis], rot[vis], ev["sc"][vis], ev["gcol"][vis]))
        return out

    def _ridge_trickle(self, f):
        """A round that ends as a ridge (no scrape): after its last cut a few crumbs keep rolling
        off the ridge's edges and come to rest just beside it, so the end of the round is never
        a frozen picture (23 Nov 2026: #003 v4 held still for 48 frames and failed qc)."""
        start = self.rel[-1] + LAND + 2
        if self.loop and f >= self.loop[0]:
            return []
        if f < start:
            return []
        out_P, out_r, out_s, out_c = [], [], [], []
        pick = self.lam_final / self.lam_final.sum()
        for fe in range(start, f + 1):
            rng = np.random.default_rng(self.seed * 6007 + fe)
            n = TRICKLE_PER_FRAME * 2
            x = rng.choice(self.gx, n, p=pick)
            side = rng.choice([-1.0, 1.0], n)
            r0, r1 = rng.uniform(0.7, 0.9, n), rng.uniform(1.0, 1.2, n)
            k = min(1.0, (f - fe) / 12.0)
            k = k * (2 - k)                                         # rolls out, slowing to a stop
            r = r0 + (r1 - r0) * k
            y = side * self.Wr * r
            z = self.floor(f, x, y) + self.fall_grain * 0.5
            out_P.append(np.stack([x, y, z], 1))
            out_r.append(rng.uniform(0, 2 * math.pi, (n, 3)) + (r - r0)[:, None] * 40)
            out_s.append(rng.uniform(0.7, 1.15, n))
            out_c.append(rng.choice(powder.pick_values(self.look), n, p=powder.shares(self.look)))
        return [(np.concatenate(out_P), np.concatenate(out_r), np.concatenate(out_s), np.concatenate(out_c))]

    def _trickle(self, f):
        """After the scrape: a few grains roll down the cone's slopes and come to rest at the foot.
        v5 slump: a steady flow of grains running down the rising mound while it slumps."""
        if self.slump:
            st = self.rd["burst"] + (int(self.tau_end) + 10 if self.explode else 6)
            if f < st or (self.loop and f >= self.loop[0]):
                return []
            return self._cone_trickle(f, st, 6 if self.explode else 14)
        if not self.sf:
            return self._ridge_trickle(f)
        return self._cone_trickle(f, self.sf[1] + 4, TRICKLE_PER_FRAME)

    def _cone_trickle(self, f, start, per_frame):
        if f < start:
            return []
        xc, s = (self.xc, 1.0) if self.slump else self.pile_at(f)
        sy = self.sy
        out_P, out_r, out_s, out_c = [], [], [], []
        for fe in range(max(start, f - 45) if self.slump else start, f + 1):
            rng = np.random.default_rng(self.seed * 7919 + fe)
            n = per_frame
            th = rng.uniform(-math.pi, 0, n)                     # down the slopes the camera sees
            r0 = rng.uniform(0.15, 0.55, n)
            acc = rng.uniform(1.5, 3.0, n)                       # radius units per second^2
            t = (f - fe) / 30.0
            r = np.minimum(r0 + 0.5 * acc * t * t, rng.uniform(1.0, 1.12, n))
            x = xc + self.a * s * r * np.cos(th)
            y = self.b * s * sy * r * np.sin(th)
            zz = (self._lookup(self.field(f), x, y) if self.slump else self.pile_height(f, x, y)) + self.fall_grain * 0.5
            out_P.append(np.stack([x, y, zz], 1))
            out_r.append(rng.uniform(0, 2 * math.pi, (n, 3)) + (r - r0)[:, None] * 12)
            out_s.append(rng.uniform(0.7, 1.15, n))
            out_c.append(rng.choice(powder.pick_values(self.look), n, p=powder.shares(self.look)))
        return [(np.concatenate(out_P), np.concatenate(out_r), np.concatenate(out_s), np.concatenate(out_c))]

    # ------------------------------------------------------------ per frame
    def hide(self, hidden=True):
        for o in self.objs:
            o.hide_render = o.hide_viewport = hidden

    def _set_ridge(self, Hg):
        """Ridge mesh heights; where there is no powder the grid sits just under the board."""
        z = np.where(Hg > 0.0002, Hg, -0.0005).ravel()
        co = np.column_stack([self.ridge_xy, z]).astype(np.float32)
        self.ridge.data.vertices.foreach_set("co", co.ravel())
        self.ridge.data.update()
        return bool((Hg > 0.0002).any())

    def _rebuild_bar(self, k, z_top=None):
        mesh = self.bar.data
        if k >= self.C:
            self.bar.hide_render = self.bar.hide_viewport = True
            return
        self.bar.hide_render = self.bar.hide_viewport = False
        bm = self.base.copy()
        if z_top is not None:
            # v6 pour: everything above z_top has turned to falling powder; the open top shows
            # the inside layers (filled with the inside material, like a cut face)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0, 0, z_top), plane_no=(0, 0, 1),
                                   clear_inner=False, clear_outer=True)
            edges = [e for e in bm.edges if e.is_boundary]
            for e in edges:
                e.smooth = False
            for fc in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
                fc.material_index = 1
                fc.smooth = False
        if k > 0:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(self.xs[k], 0, 0), plane_no=(1, 0, 0),
                                   clear_inner=False, clear_outer=True)
            edges = [e for e in bm.edges if e.is_boundary]
            for e in edges:
                e.smooth = False
            for fc in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
                fc.material_index = 1
                fc.smooth = False
        bm.to_mesh(mesh)
        bm.free()
        nv = len(mesh.vertices)
        if nv == 0:
            # nothing of the object is left on this side of the cut (the onion's flattened root
            # end: its last cut leaves no piece; 23 Nov 2026, crashed the onion's first render)
            self.bar.hide_render = self.bar.hide_viewport = True
            return
        V = np.zeros(nv * 3)
        mesh.vertices.foreach_get("co", V)
        rest = mesh.attributes.get("rest") or mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        rest.data.foreach_set("vector", V)
        mats = np.zeros(len(mesh.polygons), dtype=np.int64)
        mesh.polygons.foreach_get("material_index", mats)
        self.skin_normals(mesh, V.reshape(-1, 3), mats, self.size, self.roundness)
        mesh.update()
        if self.slump:
            # the slump moves the whole object's points every frame: keep its rest shape and its
            # smooth shading (per corner) so both can be squashed together
            self.V0 = V.reshape(-1, 3).copy()
            nl = len(mesh.loops)
            N0 = np.zeros(nl * 3)
            mesh.corner_normals.foreach_get("vector", N0)
            self.N0 = N0.reshape(-1, 3)
            LV = np.zeros(nl, dtype=np.int64)
            mesh.loops.foreach_get("vertex_index", LV)
            self.LV = LV
            self._s_prev = None

    def _jiggle(self, f):
        """Review 3: the strawberry gives a small jiggle with every knife stroke (squash and spring
        back, fading over a few frames)."""
        j = jiggle_amount(self.rd, f)
        if abs(j) < 1e-5 and getattr(self, "_j_prev", 0.0) == 0.0:
            return
        self._j_prev = j if abs(j) >= 1e-5 else 0.0
        V = self.V0 * np.array([1 + j / 2, 1 + j / 2, 1 - j])
        mesh = self.bar.data
        mesh.vertices.foreach_set("co", V.astype(np.float32).ravel())
        mesh.update()

    def _slump_bar(self, s):
        """Squash the object toward the board and spread it outward, more at its foot: kinetic
        sand slumping into a heap. s = 0 is the untouched shape (exactly the rest mesh)."""
        if s == self._s_prev:
            return
        self._s_prev = s
        X, W, H = self.size
        V0 = self.V0
        if getattr(self, "V1", None) is None:
            # (review: squashing it flat made the mound poke up through its skin) the object slumps
            # INTO the final mound: every point keeps its place in the shape (its height as a share of
            # the object's, spread out to the mound's footprint), so at the end the object is the mound
            h = np.clip(V0[:, 2] / H, 0, 1)
            x1 = V0[:, 0] / (X / 2) * self.a * 0.97
            y1 = V0[:, 1] / (W / 2) * self.b * 0.97
            top = powder.mound_heights(x1, y1, self.a, self.b, self.H0, self.seed, self.look["lumps"])
            # leaves and stem (points outside the body's own shape) sink into the mound first, under
            # the flowing surface, so no green is smeared over the heap
            self.leaf = ~self._inside(V0, margin=0.01)
            z1 = np.maximum(top * h, 0.0)
            V1 = np.column_stack([x1, y1, z1])
            # (review 2: pressed flat, the leaves showed as a green sheet at the foot) each leaf point
            # goes to the nearest point of the body and a little inside it: the leaves shrink onto the
            # skin and are swallowed as it flows
            li, bi = np.nonzero(self.leaf)[0], np.nonzero(~self.leaf)[0]
            if len(li) and len(bi):
                near = np.empty(len(li), dtype=np.int64)
                for c0 in range(0, len(li), 512):
                    d2 = ((V0[li[c0:c0 + 512], None, :] - V0[None, bi, :]) ** 2).sum(-1)
                    near[c0:c0 + 512] = bi[d2.argmin(1)]
                V1[li] = V1[near] * np.array([0.9, 0.9, 0.85])
            self.V1 = V1
            self.h0 = h
        h = self.h0
        # the top goes first (it sinks), the foot follows (it flows out): each point on its own clock,
        # with ripples running down the sides while it moves
        lag = np.where(self.leaf, -0.6, 0.35 * (1 - h))
        u = np.clip((s - lag * (1 - s)) / 1.0, 0, 1)
        u = u * u * (3 - 2 * u)
        V = V0 + (self.V1 - V0) * u[:, None]
        rip = 0.0007 * np.sin(V0[:, 0] * 260 + V0[:, 1] * 190 + V0[:, 2] * 400 - s * 14) * 4 * s * (1 - s)
        V[:, 0] += rip * np.sign(V0[:, 0])
        V[:, 1] += rip * np.sign(V0[:, 1])
        sx = np.ones(len(V0))
        sy = np.ones(len(V0))
        sz = np.ones(len(V0))
        mesh = self.bar.data
        mesh.vertices.foreach_set("co", V.astype(np.float32).ravel())
        if s > 0:
            # shading of the moving shape: recomputed from the surface itself (smooth)
            mesh.update()
            mesh.normals_split_custom_set([(0.0, 0.0, 0.0)] * len(mesh.loops))
            mesh.update()
            return
        S = np.column_stack([sx, sy, sz])[self.LV]
        N = self.N0 / S
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        mesh.normals_split_custom_set(N.tolist())
        mesh.update()

    def set(self, f):
        rd = self.rd
        self.hide(False)
        in_loop = bool(self.loop and f >= self.loop[0])
        # the loop: the object comes back whole and uncut (its cut lines go while it is under the heap)
        self.set_cut_lines(self.bar.data.materials[0].node_tree.nodes, rd, rd["start"] if in_loop else f)
        k = self.k_at(f)
        if k != self.bar_k and not self.pour:                 # (the pour rebuilds its own bar below)
            self._rebuild_bar(k)
            self.bar_k = k
        self.bar.hide_render = self.bar.hide_viewport = k >= self.C     # all freed: the bar is gone
        if self.pour:
            zt = self.pour_top(f)
            H = self.size[2]
            if zt >= H:
                if self.bar_k != 0:
                    self._rebuild_bar(0)
                    self.bar_k = 0
                self._jiggle(f)
            elif zt > 0.02 * H:
                key = ("pour", round(zt, 5))
                if self.bar_k != key:
                    self._rebuild_bar(0, z_top=zt)
                    self.bar_k = key
            self.bar.hide_render = self.bar.hide_viewport = zt <= 0.02 * H
        elif self.follow:
            self.bar.hide_render = self.bar.hide_viewport = k >= self.C
            if k == 0:
                self._jiggle(f)
        elif self.explode:
            tau = self._tau(f)
            whole = tau <= 0.0
            self.bar.hide_render = self.bar.hide_viewport = not whole
            if whole:
                self._jiggle(f)
        elif self.slump:
            sl = self.slump_share(f)
            self._slump_bar(round(sl, 4))
            self.bar.hide_render = self.bar.hide_viewport = sl >= 0.97
        Hf = self.field(f)
        shown = self._set_ridge(Hf)
        if self.footprint:
            shown = False           # v6.2: the heap is only its grains (no smooth surface under them)
        self.ridge.hide_render = self.ridge.hide_viewport = not shown
        if self.surf:
            obj, ix, iy, xy, rot, sc, gcol, g = self.surf
            h = Hf[ix, iy]
            vis = (h > g * 0.5) & (h <= self.ridge_full[ix, iy] + 1e-9)   # on the ridge, not under the pile
            if self.sf and f >= self.sf[0]:
                vis &= xy[:, 0] >= self.xb(min(f, self.sf[1]))
            _set_points(obj, np.column_stack([xy[vis], h[vis] + g * 0.3]), rot[vis], sc[vis], gcol[vis])
        gi, gp = self.side_grains(f, Hf)
        sd = self.side
        _set_points(self.side_obj, gp, sd["rot"][gi], sd["sc"][gi], sd["gcol"][gi])
        if self.around is not None:
            # the cone's own loose grains: they come with the pile as it grows against the blade
            pushing = self.sf and self.sf[0] <= f < self.sf[1]
            w = self.pile_params(f)[2] if pushing else (1.0 if self.sf and f >= self.sf[1] else 0.0)
            self.around.hide_render = self.around.hide_viewport = w <= 0
            if w > 0:
                P = self.around_p0.copy()
                if pushing:
                    xcp, sc, _ = self.pile_params(f)
                    P = (P - np.array([self.xc, 0, 0])) * np.array([sc, sc, 1.0]) + np.array([xcp, 0, 0])
                    P[P[:, 0] < self.xb(f), 2] = -0.01
                P[self.around_order[int(len(P) * w):], 2] = -0.01
                self.around.data.vertices.foreach_set("co", P.ravel())
                self.around.data.update()
        parts = self._falling(f) + self._trickle(f)
        if self.explode:
            dp = self._dust_points(f, Hf)
            _set_points(self.dust_obj, *(dp if dp is not None else ([], [], [], [])))
        if parts:
            _set_points(self.points, *(np.concatenate([p[i] for p in parts]) for i in range(4)))
        else:
            _set_points(self.points, [], [], [], [])


def jiggle_amount(rd, f):
    """Squash share at frame f from the latest knife stroke of round rd (0 when still)."""
    fs = None
    for c in rd["cut_list"]:
        if c["frame"] > f:
            break
        fs = c["frame"]
    if fs is None or ("burst" in rd and f >= rd["burst"]):
        return 0.0
    dt = f - fs
    amp = 0.012 if rd.get("mean_interval", 10) >= 4 else 0.005
    v = amp * math.exp(-dt / 3.0) * math.cos(dt * 2 * math.pi / 4.5)
    return v if dt < 14 else 0.0


def _smooth(a, b, u):
    t = min(1.0, max(0.0, (u - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _slab_profile(x, lo, hi, k):
    """A slab spanning lo..hi, crumbled in place and spilled a little to the right (an
    exponential tail of length k): volume per metre along x, integrating to 1."""
    w = max(hi - lo, 1e-6)
    out = np.zeros_like(x)
    m = (x >= lo) & (x <= hi)
    out[m] = 1 - np.exp(-(x[m] - lo) / k)
    r = x > hi
    out[r] = np.exp(-(x[r] - hi) / k) - np.exp(-(x[r] - lo) / k)
    return out / w
