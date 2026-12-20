"""
Papaya batch preview runner (20 Dec 2026, David: "stop waiting for approval between experimental variants").
Opt-in STILL_HOOK for rounds.py --stills: STILL_HOOK=papaya_variants PV_FILE=<variants.json>.

rounds.py builds the scene, the physics (cached) and the frame once; at every --stills frame this hook renders each
variant by setting values IN PLACE on the already-built scene (labelled papaya4 shader nodes, lights, heap powder
colours), then puts everything back to the baseline. Nothing is rebuilt, nothing in the physics or geometry changes,
and production never sees it (only this hook touches those values).

variants.json:
  {"res_pct": 50, "samples": 24,
   "variants": [{"name": "5a", "about": "baseline"},
                {"name": "5b", "frames": [40, 180], "knobs": {"dark": [0.82, 0.065, 0.012], "rim_mix": 0.38}}]}
Knobs (absolute values; missing = baseline):
  flesh colour  dark, bright, fibre, rim (scene-linear RGB), rim_mix (pale rim strength, PR #2 0.74)
  moisture      flesh_coat, flesh_coat_rough, flesh_spec (pilot5a 0.08 / 0.38 / 0.12), flesh_rough (0.215)
  seeds         seed_scale (Voronoi cells per m, 355: higher = smaller, more seeds), gel_lo / gel_hi (0.545 / 0.705:
                higher = bigger seeds), cav_x / cav_r (cavity length / radius share, 0.62 / 0.45; shader only: the
                heap grains keep the PR #2 cavity)
  lighting      light_scale {"KeyLight": 0.8, ...} (x baseline energy), light_color {"Spot": [1, 0.95, 0.9]}
  heap          heap_sat (x saturation of the powder colours), heap_val (x brightness)
  more          seed_coat (gel coat, 0.98), sss (flesh subsurface base, 0.19), world_scale (x studio HDRI strength)
Writes pv_<name>_f<frame>.png and pv_timing.txt in the --out folder.
"""
import colorsys
import json
import os
import time

import bpy

_BASE = None


def _nodes(label):
    for m in bpy.data.materials:
        if m.get("papaya4") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.label == label:
                    yield n


def _powder_ramps():
    for m in bpy.data.materials:
        if m.node_tree and "Powder" in m.name:
            for n in m.node_tree.nodes:
                if n.type == "VALTORGB":
                    yield n


# knob -> (node label, input index or name, kind)
_SOCK = {"dark": ("p4_meat", 1, "rgb"), "bright": ("p4_meat", 2, "rgb"), "fibre": ("p4_fibre", 2, "rgb"),
         "rim": ("p4_rim", 2, "rgb"), "rim_mix": ("p4_rimk", 0, "val"), "flesh_coat": ("p4_fcoat", 1, "val"),
         "flesh_coat_rough": ("p4_fcoatr", 1, "val"), "flesh_spec": ("p4_fspec", 1, "val"),
         "flesh_rough": ("p4_frough", 0, "val"), "seed_scale": ("p4_seedvor", "Scale", "val"),
         "gel_lo": ("p4_gelsize", "From Min", "val"), "gel_hi": ("p4_gelsize", "From Max", "val"),
         "cav_x": ("p4_cav_x", 1, "inv"), "cav_r": ("p4_cav_r", 1, "inv"),
         "seed_coat": ("p4_scoat", 1, "val"), "sss": ("p4_sss", 0, "val"),
         "seed_ao": ("p4_seedao", 1, "val"), "cav_dark": ("p4_cavdark", 1, "val"),
         "seed_bump": ("p4_seedbump", "Strength", "val")}


def _capture():
    base = {"socks": [], "lights": {}, "ramps": []}
    for label, idx, _ in set(_SOCK.values()):
        for n in _nodes(label):
            v = n.inputs[idx].default_value
            base["socks"].append((n, idx, tuple(v) if hasattr(v, "__len__") else v))
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            base["lights"][o.name] = (o.data.energy, tuple(o.data.color))
    for r in _powder_ramps():
        base["ramps"].append((r, [tuple(e.color) for e in r.color_ramp.elements]))
    sc = bpy.context.scene
    w = sc.world
    base["world"] = [(n, n.inputs["Strength"].default_value) for n in (w.node_tree.nodes if w and w.node_tree else [])
                     if n.type == "BACKGROUND"]
    base["render"] = (sc.render.resolution_percentage, sc.render.engine, sc.eevee.taa_render_samples)
    return base


def _restore(b):
    for n, idx, v in b["socks"]:
        n.inputs[idx].default_value = v
    for name, (e, c) in b["lights"].items():
        o = bpy.data.objects[name]
        o.data.energy, o.data.color = e, c
    for r, cols in b["ramps"]:
        for e, c in zip(r.color_ramp.elements, cols):
            e.color = c
    for n, v in b.get("world", []):
        n.inputs["Strength"].default_value = v


def _apply(knobs, b):
    found = set()
    for k, v in knobs.items():
        if k in _SOCK:
            label, idx, kind = _SOCK[k]
            for n in _nodes(label):
                found.add(k)
                if kind == "rgb":
                    n.inputs[idx].default_value = (*v, 1)
                elif kind == "inv":
                    n.inputs[idx].default_value = 1.0 / v
                else:
                    n.inputs[idx].default_value = v
        elif k == "light_scale":
            for name, s in v.items():
                e, _ = b["lights"][name]
                bpy.data.objects[name].data.energy = e * s
                found.add(k)
        elif k == "light_color":
            for name, c in v.items():
                bpy.data.objects[name].data.color = c
                found.add(k)
        elif k == "world_scale":           # the studio HDRI (reflections only in the dark look) x strength
            for n, v0 in b.get("world", []):
                n.inputs["Strength"].default_value = v0 * v
                found.add(k)
        elif k in ("heap_sat", "heap_val"):
            for r, cols in b["ramps"]:
                for e, c in zip(r.color_ramp.elements, cols):
                    h, s, val = colorsys.rgb_to_hsv(*c[:3])
                    if k == "heap_sat":
                        s = min(1.0, s * v)
                    else:
                        val = val * v
                    e.color = (*colorsys.hsv_to_rgb(h, s, val), c[3])
                found.add(k)
    missing = set(knobs) - found
    if missing:
        print(f"[papaya_variants] knobs with nothing to set in this scene: {sorted(missing)}", flush=True)


def run(scene, frame, out_dir, recipe):
    global _BASE
    cfg = json.load(open(os.environ["PV_FILE"]))
    if _BASE is None:
        _BASE = _capture()
    scene.eevee.taa_render_samples = cfg.get("samples", 24)
    for v in cfg["variants"]:
        if v.get("frames") and frame not in v["frames"]:
            continue
        scene.render.resolution_percentage = int(v.get("res_pct", os.environ.get("PV_RES", cfg.get("res_pct", 50))))
        _restore(_BASE)
        _apply(v.get("knobs", {}), _BASE)
        path = os.path.join(out_dir, f"pv_{v['name']}_f{frame:04d}.png")
        if os.path.exists(path) and os.environ.get("PV_SKIP_DONE") == "1":
            continue
        t = time.perf_counter()
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t
        with open(os.path.join(out_dir, "pv_timing.txt"), "a") as fh:
            fh.write(f"{v['name']} f{frame} {scene.render.resolution_percentage}% {dt:.1f} s\n")
        print(f"[papaya_variants] {v['name']} f{frame} {dt:.1f} s", flush=True)
    _restore(_BASE)
    pct, eng, smp = _BASE["render"]
    scene.render.resolution_percentage, scene.render.engine, scene.eevee.taa_render_samples = pct, eng, smp
