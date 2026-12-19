"""
Eevee + Cycles stills of the same pipeline frame (19 Dec 2026, papaya pilot4; chat Claude 15:30 and ChatGPT
PR #2 section 5). Opt-in hook for rounds.py --stills: STILL_HOOK=still_both. Writes, per frame:
  still_<f>.png          Eevee, production settings (the scene as rounds.py set it up)
  still_<f>_cycles.png   Cycles reference (only with STILL_CYCLES=1): Metal GPU, adaptive 8-32 samples,
                         threshold 0.06, OpenImageDenoise with albedo + normal, bounces 4 total / 2 diffuse /
                         2 glossy / 0 transmission, caustics off
and appends one line per render to timing.txt (seconds, process peak memory).
"""
import os
import resource
import time

import bpy


def _render(scene, path, out_dir, tag):
    t = time.perf_counter()
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    dt = time.perf_counter() - t
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9     # bytes on macOS
    line = f"{os.path.basename(path)}  {tag}  {dt:.1f} s  peak process memory {peak:.2f} GB"
    print(f"[still_both] {line}", flush=True)
    with open(os.path.join(out_dir, "timing.txt"), "a") as fh:
        fh.write(line + "\n")


def _cycles(scene):
    scene.render.engine = "CYCLES"
    cy = scene.cycles
    cy.use_adaptive_sampling = True
    cy.samples = 32
    cy.adaptive_min_samples = 8
    cy.adaptive_threshold = 0.06
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 4, 2, 2, 0
    cy.caustics_reflective = cy.caustics_refractive = False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        cy.device = "GPU"
        return "cycles metal"
    except Exception as e:
        print(f"[still_both] no Metal GPU ({e}): Cycles on CPU", flush=True)
        return "cycles cpu"


def run(scene, frame, out_dir, recipe):
    _render(scene, os.path.join(out_dir, f"still_{frame:04d}.png"), out_dir, "eevee 24")
    if os.environ.get("STILL_CYCLES") == "1":
        eng = scene.render.engine
        tag = _cycles(scene)
        _render(scene, os.path.join(out_dir, f"still_{frame:04d}_cycles.png"), out_dir, tag)
        scene.render.engine = eng
