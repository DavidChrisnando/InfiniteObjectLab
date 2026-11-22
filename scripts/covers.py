"""
Cover (22 Nov 2026, your rule): one still from the 1,000-cut round with the knife, the bar and
the pile all in view, saved next to the video as <video>_cover.jpg.

The frame comes from the video's cut log (<video>_files/cutlog.json): the round 6 cross cut
about 40% of the way through its cross pass. On a cut frame the knife is down on the board,
part of the bar is still standing and the pile is already growing behind it.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/covers.py -- output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4 [--frame 1900]
"""
import bpy
import os
import sys
import json

args = sys.argv[sys.argv.index("--") + 1:]
mp4 = os.path.abspath(args[0])
if not os.path.isfile(mp4):
    sys.exit(f"covers: no video at {mp4}. Give the path of a finished MP4.")
stem = os.path.splitext(mp4)[0]
if "--frame" in args:
    frame = int(args[args.index("--frame") + 1])
else:
    log = stem + "_files/cutlog.json"
    if not os.path.isfile(log):
        sys.exit(f"covers: no cut log at {log}. Pass --frame <number> to choose the frame by hand.")
    last = json.load(open(log))["rounds"][-1]
    xs = [c["frame"] for c in last["cut_list"] if c["kind"] == "X"]
    frame = xs[int(len(xs) * 0.4)]

sc = bpy.data.scenes.new("Covers")
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.view_settings.view_transform = "Standard"
sc.render.use_sequencer = True
ed = sc.sequence_editor_create()
(ed.strips if hasattr(ed, "strips") else ed.sequences).new_movie("m", mp4, channel=1, frame_start=1)
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
tmp = stem + "_covertmp_"
sc.render.filepath = tmp + "####"
sc.render.use_file_extension = True
# a one-frame animation render: a single still from a non-active scene comes out black (ERRORS.md)
sc.frame_start = sc.frame_end = frame
bpy.ops.render.render(animation=True, scene=sc.name)
os.replace(f"{tmp}{frame:04d}.jpg", stem + "_cover.jpg")
print(f"[covers] saved {stem}_cover.jpg (frame {frame})", flush=True)
