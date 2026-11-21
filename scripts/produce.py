"""
Makes a video from one recipe. Round-format recipes (a "rounds" list: the six-round videos)
are handed to rounds.py. After every video (passed or failed), cleanup.py deletes its frame
images and test files and prints the space freed (the final MP4, recipe and physics cache are
kept; a failed video's MP4 and reason are in failed/). --keep-frames skips the cleanup.

Older one-minute recipes (below) are made here:
  Stage 1 (slicer.py + animate.py)  slices the object; slices tip over into a pile
  Stage 2 (dicer.py)                dices the pile in place, up to exactly 1,000 strokes
  timeline.py                       real time at each milestone, fast-forward between
  render.py                         renders only the frames the video shows
  finish.py                         counter panel + stage labels, exports the MP4

How to run (Claude normally does this):
    /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend \
        --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview

Options after the recipe path:
    --preview            half-size, low-quality check (the default first step)
    --start N            first VIDEO frame of the preview (default 1)
    --frames N           preview length in video frames (default 90 = 3 s; 9999 = whole video)
    --full               full-quality render of the whole video
    --samples N          override the render quality (Eevee samples) for a full render
    --out DIR            put the output in this folder instead of the default
    --no-render          build the scene and cut log only
    --keep-frames        keep the PNG frames after export (normally deleted to save disk)

Output: output/previews/<recipe name>/  or  output/YYYY-MM-DD/<recipe name>/
    cutlog.json   every stroke, every piece change, and which story frame each video frame shows
    scene.blend   the built scene, for inspecting in Blender
    frames/       rendered PNG frames, deleted after qc.py has checked them
    qc_report.txt the automatic quality checks
    counter.json  what the counter panel showed on every video frame (checked by qc.py)
    <name>.mp4    the video with the counter panel (no sound yet)
    timing.json   how long each step took
"""

import bpy
import sys
import os
import json
import time
import math
import datetime
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import objects    # noqa: E402
import materials  # noqa: E402
import slicer     # noqa: E402
import animate    # noqa: E402
import dicer      # noqa: E402
import timeline   # noqa: E402
import render     # noqa: E402
import finish     # noqa: E402

PROJECT = os.path.dirname(HERE)
T0 = time.perf_counter()

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("recipe")
ap.add_argument("--preview", action="store_true")
ap.add_argument("--full", action="store_true")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--frames", type=int, default=90)
ap.add_argument("--samples", type=int, default=None)
ap.add_argument("--out", default=None)
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--keep-frames", action="store_true")
ap.add_argument("--resume", action="store_true")   # round format: keep saved frames, render the rest
args = ap.parse_args(argv)

# ---- round-format recipes (six rounds, 21 Nov 2026 on) are made by rounds.py. After every
# video, passed or failed, its frames and test files are deleted (cleanup.py, 22 Nov 2026):
# qc has already checked the frames, and a failed video's MP4 and the reason are kept in failed/.
with open(os.path.join(PROJECT, args.recipe) if not os.path.isabs(args.recipe) else args.recipe) as _fh:
    _peek = json.load(_fh)
if "rounds" in _peek:
    import rounds
    import cleanup
    _name = os.path.splitext(os.path.basename(args.recipe))[0]
    _out = args.out or os.path.join(PROJECT, "output",
                                    datetime.date.today().isoformat() if args.full else "previews", _name)
    _argv = [args.recipe, "--rounds", ",".join(str(i + 1) for i in range(len(_peek["rounds"]))),
             "--out", _out] + (["--keep-frames"] if args.keep_frames else []) \
        + (["--resume"] if args.resume else [])
    if not args.full:
        _argv.append("--preview")
    if args.samples:
        _argv += ["--samples", str(args.samples)]
    sys.argv = [sys.argv[0], "--"] + _argv
    result = rounds.main()
    if result and not args.keep_frames:
        cleanup.run(result["out_dir"], result["name"])
    if result and not result["passed"]:
        print(f"[produce] qc FAILED: the video and the reason are in failed/ (see {result['out_dir']}/qc_report.txt)",
              flush=True)
    sys.exit(0 if result and result["passed"] else 1)

if "Knife" not in bpy.data.objects:
    sys.exit("This must be run on template/lab_template.blend. Rebuild it with scripts/build_template.py.")

with open(os.path.join(PROJECT, args.recipe) if not os.path.isabs(args.recipe) else args.recipe) as fh:
    recipe = json.load(fh)
name = os.path.splitext(os.path.basename(args.recipe))[0]

mode = "full" if args.full else "preview"
if args.out:
    out_dir = os.path.join(PROJECT, args.out) if not os.path.isabs(args.out) else args.out
elif mode == "full":
    out_dir = os.path.join(PROJECT, "output", datetime.date.today().isoformat(), name)
else:
    out_dir = os.path.join(PROJECT, "output", "previews", name)
os.makedirs(out_dir, exist_ok=True)
timing = {}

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
depth = obj_y[1] - obj_y[0]

# 2. Stage 1: plan cuts and prepare every piece
cut_xs = slicer.plan_cuts(whole, recipe["cuts"]["count"])
slices, remainders = slicer.build_stage1(whole, cut_xs, subject_coll)

# 3. knife: slide it along its length so the straight part of the edge covers the object
knife = bpy.data.objects["Knife"]
flat_edge_front = min(v.co.y for v in knife.data.vertices if abs(v.co.z) < 1e-5)
knife.location.y = obj_y[0] - 0.003 - flat_edge_front

# 4. Stage 1 animation (story time: natural pace)
s1 = animate.animate(scene, whole, knife, slices, remainders, cut_xs, recipe["cuts"], top_z, end_hold_frames=0)
if s1["overlap_frames"]:
    print(f"[produce] WARNING: Stage 1 pieces overlap on {s1['overlap_frames']} piece-frames.", flush=True)

# 5. Stage 2: dice the pile in place up to the target
pile_top = top_z * 0.95
s2 = dicer.plan(scene, slices + [remainders[-1]], knife, subject_coll,
                start_frame=s1["pile_settled_frame"] + 4, pile_top=pile_top,
                d=recipe.get("dice", {}), strokes_before=len(s1["cuts"]))
timing["build_s"] = round(time.perf_counter() - T0, 1)

# 6. the cut log: every stroke, every piece change
strokes = [(c["frame"], "slice") for c in s1["cuts"]] + s2["strokes"]
stroke_frames = [f for f, _ in strokes]
if any(b <= a for a, b in zip(stroke_frames, stroke_frames[1:])):
    sys.exit("Two strokes landed on the same frame. The animation must have at most one stroke per frame.")
target = recipe.get("dice", {}).get("target", 1000)
if len(strokes) != target:
    sys.exit(f"Planned {len(strokes)} strokes but the target is {target}.")
piece_events = sorted([(c["frame"], 1) for c in s1["cuts"]] + list(s2["piece_events"].items()))
story_end = s2["last_stroke_frame"] + 30 + round(recipe.get("timeline", {}).get("reveal_s", 5) * fps) + 30
scene.frame_start, scene.frame_end = 1, story_end

# 7. the video timeline: milestones in real time, fast-forward between
video = timeline.build(stroke_frames, story_end, fps, recipe.get("timeline", {}))
video_story = [v[0] for v in video]
print(f"[produce] story: {len(strokes)} strokes over {stroke_frames[-1] / fps:.0f} s of natural cutting; "
      f"video: {len(video)} frames = {len(video) / fps:.1f} s; pieces at the end: {s2['pieces_final']} "
      f"({s2['objects_made']} pieces made in total)", flush=True)

# 8. camera, smoothed in video time
cam_spec = recipe.get("camera", {})
yaw, elev = math.radians(cam_spec.get("yaw_deg", 18)), math.radians(cam_spec.get("elevation_deg", 35))
cam, aim = bpy.data.objects["Camera"], bpy.data.objects["CameraAim"]
d_tight = animate.frame_distance(cam, obj_x[1] - obj_x[0], depth, yaw, cam_spec.get("fill", 0.78))
fx = s2["final_extent_x"]
d_pile = animate.frame_distance(cam, fx[1] - fx[0], depth, yaw, cam_spec.get("pile_fill", 1.0))
d_end = animate.frame_distance(cam, fx[1] - fx[0], depth, yaw, cam_spec.get("end_fill", 1.35))
s1_frames = [c["frame"] for c in s1["cuts"]]
slow = min(cam_spec.get("follow_from_cut", 4), len(s1_frames)) - 1
ahead = cam_spec.get("lookahead_mm", 6) / 1000.0
centre0, pile_centre = (obj_x[0] + obj_x[1]) / 2, (fx[0] + fx[1]) / 2
stage2_from = s1_frames[-1] + 6
reveal_from = stroke_frames[-1] + 10


def cut_point(f):
    if f <= s1_frames[0]:
        return cut_xs[0]
    for k in range(1, len(s1_frames)):
        if f <= s1_frames[k]:
            t = (f - s1_frames[k - 1]) / (s1_frames[k] - s1_frames[k - 1])
            return cut_xs[k - 1] + (cut_xs[k] - cut_xs[k - 1]) * t
    return cut_xs[-1]


# Dicing framing (recipes that set camera.dice_fill): close on the pile during the
# lengthwise strips, then follow the knife as it sweeps back and forth chopping.
dice_follow = "dice_fill" in cam_spec
chop_fs = [c[0] for c in s2["chops"]]
chop_xs = [c[1] for c in s2["chops"]]
d_dice = animate.frame_distance(cam, cam_spec.get("dice_window_mm", 140) / 1000.0, depth, yaw,
                                cam_spec.get("dice_fill", 1.0))
d_strips = animate.frame_distance(cam, fx[1] - fx[0], depth, yaw, cam_spec.get("strips_fill", 1.25))


def chop_point(f):
    import bisect
    i = bisect.bisect_right(chop_fs, f)
    if i == 0:
        return chop_xs[0]
    if i >= len(chop_fs):
        return chop_xs[-1]
    t = (f - chop_fs[i - 1]) / (chop_fs[i] - chop_fs[i - 1])
    return chop_xs[i - 1] + (chop_xs[i] - chop_xs[i - 1]) * t


def target_x(f):
    if f >= reveal_from:
        return pile_centre
    if dice_follow and f >= s2["strips_end_frame"]:
        follow = cam_spec.get("dice_follow", 0.7)        # 1 = right on the knife, 0 = pile centre
        return pile_centre + (chop_point(f) - pile_centre) * follow
    if f >= stage2_from:
        return pile_centre
    w = 0.0 if f <= s1_frames[0] else 1.0 if f >= s1_frames[slow] else \
        animate._ease_in_out((f - s1_frames[0]) / (s1_frames[slow] - s1_frames[0]))
    return centre0 + (cut_point(f) + ahead - centre0) * w


def target_d(f):
    if f >= reveal_from:
        # keep drifting slowly back through the whole reveal, so the ending never
        # freezes (a still picture reads as a stalled video; qc fails it)
        p = min(1.0, (f - reveal_from) / max(1, story_end - reveal_from))
        return d_end * (1 + cam_spec.get("reveal_drift", 0.12) * p)
    if dice_follow and f >= s2["strips_end_frame"]:
        return d_dice
    if dice_follow and f >= stage2_from:
        return d_strips
    return d_pile if f >= stage2_from else d_tight


animate.key_camera_for_video(cam, aim, video_story, target_x, target_d, top_z, yaw, elev)

# 9. save the cut log and the scene
cut_log = {
    "recipe": name, "fps": fps, "rule": "1 cut = 1 knife stroke; pieces = exact pieces on screen",
    "strokes": [{"cut": i + 1, "frame": f, "kind": k} for i, (f, k) in enumerate(strokes)],
    "piece_events": [{"frame": f, "added": n} for f, n in piece_events],
    "pieces_final": s2["pieces_final"],
    "stage1_overlap_frames": s1["overlap_frames"],
    "video": [{"story": s, "mode": m, "label": lab} for s, m, lab, _ in video],
    "milestones": recipe.get("timeline", {}).get("milestones", [1, 10, 50, 200, 500, 1000]),
}
animate.save_cut_log(cut_log, os.path.join(out_dir, "cutlog.json"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"), copy=True, compress=True)
timing["build_and_save_s"] = round(time.perf_counter() - T0, 1)

# 10. render the frames the video shows, then finish
if not args.no_render:
    if mode == "preview":
        lo = max(1, args.start)
        hi = min(len(video), lo + args.frames - 1)
    else:
        lo, hi = 1, len(video)
    render.configure(scene, mode, out_dir, samples=args.samples)
    t = time.perf_counter()
    spf = render.render_video_frames(scene, video_story, lo, hi, os.path.join(out_dir, "frames"))
    timing["render_s"] = round(time.perf_counter() - t, 1)
    timing["render_s_per_frame"] = round(spf, 3)
    timing["frames"] = hi - lo + 1
    timing["samples"] = scene.eevee.taa_render_samples
    timing["resolution"] = [int(1080 * scene.render.resolution_percentage / 100),
                            int(1920 * scene.render.resolution_percentage / 100)]
    t = time.perf_counter()
    pct = scene.render.resolution_percentage / 100
    finish.make_video(os.path.join(out_dir, "frames"), lo, hi, fps, int(1080 * pct), int(1920 * pct),
                      cut_log, recipe.get("test_number", 0), os.path.join(out_dir, f"{name}.mp4"))
    timing["finish_s"] = round(time.perf_counter() - t, 1)

    # 11. quality checks (they need the frames), then delete the frames to save disk space
    frames_dir = os.path.join(out_dir, "frames")
    timing["frames_mb"] = round(sum(os.path.getsize(os.path.join(frames_dir, f))
                                    for f in os.listdir(frames_dir)) / 1e6)
    t = time.perf_counter()
    import subprocess
    qc_cmd = [bpy.app.binary_path, "-b", os.path.join(out_dir, "scene.blend"),
              "--python", os.path.join(HERE, "qc.py"), "--", out_dir] + (["--full"] if mode == "full" else [])
    qc_run = subprocess.run(qc_cmd, capture_output=True, text=True)
    timing["qc_s"] = round(time.perf_counter() - t, 1)
    timing["qc_passed"] = qc_run.returncode == 0
    print(f"[produce] qc {'PASSED' if qc_run.returncode == 0 else 'FAILED'}: see {out_dir}/qc_report.txt",
          flush=True)
    if not args.keep_frames:
        import shutil
        shutil.rmtree(frames_dir)
        print(f"[produce] deleted the frame images ({timing['frames_mb']} MB); the MP4 is kept", flush=True)
timing["total_s"] = round(time.perf_counter() - T0, 1)
with open(os.path.join(out_dir, "timing.json"), "w") as fh:
    json.dump(timing, fh, indent=2)
print(f"[produce] timing: {timing}", flush=True)
