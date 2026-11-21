"""
Drawn rounds in motion (the 1,000-cut powder finale; also the "grains" and "fine" looks). Called by rounds.py.

Past about 100 cuts the cubes are a pixel or two across, so they are not built one by one
(the 1,000-cut round would be 27 million). Instead (DECISIONS.md, 21 Nov 2026):
  * The bar is one mesh. Cut lines appear on its surface as the knife makes the
    lengthwise passes (same grooves as the cube rounds, softer when they are very fine).
  * Each cross cut takes the freed slab off the bar's right end (the bar is re-cut at
    the knife's plane, showing the layered inside), and the slab crumbles into grains
    that tumble to the right onto the heap.
  * The heap is the round's final mound (powder.py), grown in step with how much of
    the bar has been freed. Its left foot stays against the bar's cut end, so the heap
    grows behind the knife. Loose grains lie around its foot.
  * After the last cut the heap settles slightly and a few grains keep trickling down
    its slopes, so the hold is never a frozen picture.
The CUBES count still comes from the cutting plan (rounds_plan.py), never from this drawing.
"""

import bpy
import bmesh
import math
import numpy as np

import objects
import materials
import powder

G = 9.81
FALL_LIFE = 9          # frames a falling grain is followed for (it lands well before that)
PER_STROKE = 1800      # grains drawn for each knife stroke that frees bar
TRICKLE_PER_FRAME = 3  # grains rolling down the heap after the last cut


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
        self.skin_normals = skin_normals
        self.set_cut_lines = set_cut_lines
        C = rd["cross"]
        self.C = C
        EPS = 2e-6
        self.xs = [X / 2 - X * k / (C + 1) + EPS for k in range(C + 2)]
        self.cross = [c["frame"] for c in rd["cut_list"] if c["kind"] == "X"]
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

        # ---- the heap: the final mound, scaled to the share of the bar freed so far
        cell = sorted(rd["cell_mm"])
        self.grain = max(0.00012, cell[0] / 1000)
        hmesh, (a, b, H0) = powder.mound_mesh(f"Heap{self.r}", bar_volume * self.look["bulk"],
                                              self.seed, self.look["lumps"])
        self.a, self.b, self.H0 = a, b, H0
        self.heap = bpy.data.objects.new(f"Heap{self.r}", hmesh)
        coll.objects.link(self.heap)
        hmesh.materials.append(powder.powder_material(f"Powder{self.r}", recipe, self.grain, self.look, world=True))
        self.grain_mod = None
        if self.look["loose_per_mm2"] > 0:
            gm = powder.powder_material(f"Grains{self.r}", recipe, self.grain, self.look, use_instancer=True)
            dims = (cell[2] / 1000, cell[1] / 1000, cell[0] / 1000)
            per_m2 = self.look["loose_per_mm2"] / (dims[0] * dims[1] * 1e6) * 1e6 / 4
            self.grain_mod = powder.scatter_grains(self.heap, dims, per_m2, gm, self.seed)
        lg = max(self.grain, 0.00035)          # loose bits: at least 0.35 mm, so they show
        self.loose_mat = powder.powder_material(f"LooseMat{self.r}", recipe, self.grain, self.look,
                                                use_instancer=True)
        self.around = powder.scatter_around(f"Loose{self.r}", a, b, H0, self.look["around"], (lg, lg, lg),
                                            self.loose_mat, (0, 0, 0), self.seed + 3)
        n = len(self.around.data.vertices)
        self.around_p0 = np.zeros(n * 3)
        self.around.data.vertices.foreach_get("co", self.around_p0)
        self.around_p0 = self.around_p0.reshape(-1, 3)
        # ---- falling and trickling grains
        self.fall_grain = max(self.grain, 0.0003)
        self.points = _points_object(f"Falling{self.r}", self.fall_grain, self.loose_mat, coll)
        self._events = {}
        self._heap_cache = {}
        self.objs = [self.bar, self.heap, self.around, self.points]

    # ------------------------------------------------------------ timing helpers
    def k_at(self, f):
        """Cross cuts done by frame f."""
        return sum(1 for c in self.cross if c <= f)

    def face_x(self, k):
        """x of the bar's cut end after k cross cuts (the last cut frees the last two slabs)."""
        return self.xs[k] if k < self.C else self.xs[self.C + 1]

    def freed(self, f):
        k = self.k_at(f)
        if k <= 0:
            return 0.0
        rd = self.rd
        return rd["cubes_after_cross"][k - 1] / rd["cubes_final"]

    def heap_at(self, f):
        """(centre x, scale, xy stretch, z stretch) of the heap at frame f."""
        if f in self._heap_cache:
            return self._heap_cache[f]
        # grains land about two frames after their cut: the heap catches up smoothly
        F = sum(self.freed(f - d) for d in (1, 2, 3)) / 3
        s = F ** (1 / 3)
        u = min(1.0, max(0.0, (f - self.last - 2) / max(1, self.rd["collapse_frames"])))
        u = u * u * (3 - 2 * u)
        xy, z = 0.97 + 0.03 * u, 1.06 - 0.06 * u      # fresh heap slightly steeper, then it settles
        foot = self.face_x(self.k_at(f - 2)) - 0.002
        res = (foot + self.a * s * xy, s, xy, z)
        self._heap_cache[f] = res
        return res

    def heap_height(self, f, x, y):
        """Height of the heap's surface (smooth profile, without the small lumps)."""
        xc, s, xy, z = self.heap_at(f)
        if s <= 0:
            return np.zeros_like(x)
        r = np.sqrt(((x - xc) / (self.a * s * xy)) ** 2 + (y / (self.b * s * xy)) ** 2)
        return self.H0 * s * z * np.clip(1 - np.clip(r, 0, 1) ** 1.35, 0, None) ** 1.25

    # ------------------------------------------------------------ grains
    def _colour(self, P, rng):
        """Grain colours in the same pink-heavy mix as the heap (coloured by where each grain
        sat in the bar, the mostly-mint core showed as a green blotch against the pink heap)."""
        sh = powder.shares(self.look)
        return rng.choice([0.05, sh[0] + 0.02, 0.95], len(P), p=sh)

    def _event(self, fc, k0, k1):
        """Grains of the slabs freed by the stroke at frame fc (cross cuts k0 -> k1)."""
        key = (fc, k0, k1)
        if key in self._events:
            return self._events[key]
        X, W, H = self.size
        rng = np.random.default_rng(self.seed * 100003 + fc)
        x_hi, x_lo = self.face_x(k0), self.face_x(k1)
        n = PER_STROKE * 2
        P = np.stack([rng.uniform(x_lo, x_hi, n), rng.uniform(-W / 2, W / 2, n), rng.uniform(0, H, n)], 1)
        e = 2.0 / self.roundness
        inside = (np.abs(P[:, 0] / (X / 2)) ** e + np.abs(P[:, 1] / (W / 2)) ** e
                  + np.abs((P[:, 2] - H / 2) / (H / 2)) ** e) <= 1
        P = P[inside][:PER_STROKE]
        m = len(P)
        tip = P[:, 2] / H
        V = np.stack([0.05 + 0.55 * tip * rng.uniform(0.6, 1.2, m), rng.normal(0, 0.03, m),
                      rng.uniform(-0.05, 0.03, m)], 1)
        delay = rng.uniform(0, 2.0, m) * (1 - 0.5 * tip)      # the slab crumbles from the top down
        spin = rng.normal(0, 25, (m, 3))
        rot0 = rng.uniform(0, 2 * math.pi, (m, 3))
        sc = rng.uniform(0.7, 1.15, m)
        # follow every grain until it lands on the heap or the board
        steps = FALL_LIFE + 1
        pos = np.zeros((steps, m, 3), dtype=np.float32)
        landed = np.full(m, -1)
        cur = P.copy()
        for j in range(steps):
            t = np.clip(j - delay, 0, None) / 30.0
            nxt = P + V * t[:, None] + np.array([0, 0, -0.5 * G]) * (t ** 2)[:, None]
            floor = self.heap_height(fc + j, nxt[:, 0], nxt[:, 1]) + self.fall_grain * 0.5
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
        strokes = sorted(set(self.cross))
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

    def _trickle(self, f):
        """After the last cut: a few grains roll down the slopes and come to rest at the foot."""
        start = self.last + 4
        if f < start:
            return []
        xc, s, xy, z = self.heap_at(f)
        out_P, out_r, out_s, out_c = [], [], [], []
        for fe in range(start, f + 1):
            rng = np.random.default_rng(self.seed * 7919 + fe)
            n = TRICKLE_PER_FRAME
            th = rng.uniform(-math.pi, 0, n)                     # down the slopes the camera sees
            r0 = rng.uniform(0.15, 0.55, n)
            acc = rng.uniform(1.5, 3.0, n)                       # radius units per second^2
            t = (f - fe) / 30.0
            r = np.minimum(r0 + 0.5 * acc * t * t, rng.uniform(1.0, 1.12, n))
            x = xc + self.a * s * xy * r * np.cos(th)
            y = self.b * s * xy * r * np.sin(th)
            zz = self.heap_height(f, x, y) + self.fall_grain * 0.5
            out_P.append(np.stack([x, y, zz], 1))
            out_r.append(rng.uniform(0, 2 * math.pi, (n, 3)) + (r - r0)[:, None] * 12)
            out_s.append(rng.uniform(0.7, 1.15, n))
            out_c.append(rng.choice([0.05, powder.shares(self.look)[0] + 0.02, 0.95], n, p=powder.shares(self.look)))
        return [(np.concatenate(out_P), np.concatenate(out_r), np.concatenate(out_s), np.concatenate(out_c))]

    # ------------------------------------------------------------ per frame
    def hide(self, hidden=True):
        for o in self.objs:
            o.hide_render = o.hide_viewport = hidden

    def _rebuild_bar(self, k):
        mesh = self.bar.data
        if k >= self.C:
            self.bar.hide_render = self.bar.hide_viewport = True
            return
        self.bar.hide_render = self.bar.hide_viewport = False
        bm = self.base.copy()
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
        V = np.zeros(nv * 3)
        mesh.vertices.foreach_get("co", V)
        rest = mesh.attributes.get("rest") or mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        rest.data.foreach_set("vector", V)
        mats = np.zeros(len(mesh.polygons), dtype=np.int64)
        mesh.polygons.foreach_get("material_index", mats)
        self.skin_normals(mesh, V.reshape(-1, 3), mats, self.size, self.roundness)
        mesh.update()

    def set(self, f):
        rd = self.rd
        self.hide(False)
        self.set_cut_lines(self.bar.data.materials[0].node_tree.nodes, rd, f)   # lines and stroke flash
        k = self.k_at(f)
        if k != self.bar_k:
            self._rebuild_bar(k)
            self.bar_k = k
        self.bar.hide_render = self.bar.hide_viewport = k >= self.C     # all freed: the bar is gone
        xc, s, xy, z = self.heap_at(f)
        show_heap = s > 0
        self.heap.hide_render = self.heap.hide_viewport = not show_heap
        self.around.hide_render = self.around.hide_viewport = not show_heap
        if show_heap:
            self.heap.location = (xc, 0, 0)
            self.heap.scale = (s * xy, s * xy, s * z)
            if self.grain_mod:
                self.grain_mod.outputs[0].default_value = 1.0 / max(s * xy, 1e-3)
            P = self.around_p0 * np.array([s * xy, s * xy, 1.0]) + np.array([xc, 0, 0])
            # loose grains can't be under the bar that is still there
            X, W, H = self.size
            face = self.face_x(k)
            under = (P[:, 0] < face + 0.001) & (np.abs(P[:, 1]) < W / 2 + 0.001) & (k < self.C)
            P[under, 2] = -0.01
            self.around.data.vertices.foreach_set("co", P.ravel())
            self.around.data.update()
        parts = self._falling(f) + self._trickle(f)
        if parts:
            _set_points(self.points, *(np.concatenate([p[i] for p in parts]) for i in range(4)))
        else:
            _set_points(self.points, [], [], [], [])
