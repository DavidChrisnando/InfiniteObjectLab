"""
Makes a video from one recipe: builds the object, slices it, animates it,
writes the cut log and renders.

How to run (Claude normally does this):
    /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend \
        --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview

Options after the recipe path:
    --preview            3-second, half-size, low-quality check (the default first step)
    --start N            first frame of the preview (default 1)
    --frames N           preview length (default 90 = 3 s; 9999 = the whole video)
    --full               full-quality render of the whole video
    --no-render          build the scene and cut log only

Output: output/previews/<recipe name>/  or  output/YYYY-MM-DD/<recipe name>/
    cutlog.json   every cut and its frame
    scene.blend   the built scene, for inspecting in Blender
    frames/       rendered PNG frames
    <name>.mp4    the video with the counter panel (no sound yet)
"""

import bpy
import sys
import os
import json
import datetime
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import objects    # noqa: E402
import materials  # noqa: E402
import slicer     # noqa: E402
import animate    # noqa: E402
import render     # noqa: E402
import finish     # noqa: E402

PROJECT = os.path.dirname(HERE)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("recipe")
ap.add_argument("--preview", action="store_true")
ap.add_argument("--full", action="store_true")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--frames", type=int, default=90, help="preview length in frames (90 = 3 s; 9999 = whole video)")
ap.add_argument("--no-render", action="store_true", help="build the scene and cut log only")
args = ap.parse_args(argv)

if "Knife" not in bpy.data.objects:
    sys.exit("This must be run on template/lab_template.blend. Rebuild it with scripts/build_template.py.")

with open(os.path.join(PROJECT, args.recipe) if not os.path.isabs(args.recipe) else args.recipe) as fh:
    recipe = json.load(fh)
name = os.path.splitext(os.path.basename(args.recipe))[0]

mode = "full" if args.full else "preview"
if mode == "full":
    out_dir = os.path.join(PROJECT, "output", datetime.date.today().isoformat(), name)
else:
    out_dir = os.path.join(PROJECT, "output", "previews", name)
os.makedirs(out_dir, exist_ok=True)

scene = bpy.context.scene
fps = scene.render.fps
subject_coll = bpy.data.collections["SUBJECT"]

# 1. object + materials
whole = objects.build(recipe["object"], "Whole")
subject_coll.objects.link(whole)
materials.apply_outer_and_inside(whole, recipe["material"]["outer"], recipe["material"]["inside"])
vs = whole.data.vertices
top_z = max(v.co.z for v in vs)
obj_x = (min(v.co.x for v in vs), max(v.co.x for v in vs))
obj_y = (min(v.co.y for v in vs), max(v.co.y for v in vs))

# 2. slicer: plan cuts and prepare every piece
cut_xs = slicer.plan_cuts(whole, recipe["cuts"]["count"])
slices, remainders = slicer.build_stage1(whole, cut_xs, subject_coll)

# 3. knife: slide it along its length so the straight part of the edge covers the
#    whole object, and the curved tip sticks out as little as possible toward the camera
knife = bpy.data.objects["Knife"]
flat_edge_front = min(v.co.y for v in knife.data.vertices if abs(v.co.z) < 1e-5)
knife.location.y = obj_y[0] - 0.003 - flat_edge_front

# 4. animation + cut log
cut_log = animate.animate(scene, whole, knife, slices, remainders, cut_xs, recipe["cuts"],
                          top_z, end_hold_frames=round(recipe.get("end_hold_s", 2.5) * fps))
cut_log["recipe"] = name
animate.save_cut_log(cut_log, os.path.join(out_dir, "cutlog.json"))
print(f"[produce] {len(cut_log['cuts'])} cuts, last cut at frame {cut_log['cuts'][-1]['frame']}, "
      f"pile settled at frame {cut_log['pile_settled_frame']}, video length {cut_log['frame_end'] / fps:.1f} s",
      flush=True)
if cut_log["overlap_frames"]:
    print(f"[produce] WARNING: pieces overlap on {cut_log['overlap_frames']} piece-frames. "
          f"Try a larger lean_deg or slower last_interval in the recipe.", flush=True)
else:
    print("[produce] overlap check: no pieces pass through each other", flush=True)

# 5. camera: tight and following the knife, then one pull-back after the last cut
frame_end = animate.animate_camera(
    scene, bpy.data.objects["Camera"], bpy.data.objects["CameraAim"],
    start_extent=obj_x, end_extent=cut_log["final_extent_x"], depth=obj_y[1] - obj_y[0], top_z=top_z,
    cut_log=cut_log, cut_xs=cut_xs, cam_spec=recipe.get("camera", {}),
    hold_frames=round(recipe.get("end_hold_s", 2.5) * fps))
cut_log["frame_end"] = frame_end
animate.save_cut_log(cut_log, os.path.join(out_dir, "cutlog.json"))
print(f"[produce] video length with the final reveal: {frame_end / fps:.1f} s", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"), copy=True, compress=True)

# 6. render
if not args.no_render:
    full_end = scene.frame_end
    render.configure(scene, mode, out_dir, start=args.start if mode == "preview" else 1,
                     end=None if mode == "preview" else full_end, preview_frames=args.frames)
    spf = render.render_frames(scene)
    pct = scene.render.resolution_percentage / 100
    finish.make_video(os.path.join(out_dir, "frames"), scene.frame_start, scene.frame_end, fps,
                      int(1080 * pct), int(1920 * pct), cut_log, recipe.get("test_number", 0),
                      os.path.join(out_dir, f"{name}.mp4"))
