"""
Cover (24 Nov 2026, your rule): frame 0 of the video (Blender frame 1: CUTS 0, the whole uncut
object with the knife above it), saved next to the video as <video>_cover.jpg.
(22 Nov to 24 Nov the cover was a frame from the 1,000-cut round; that rule is retired.)

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/covers.py -- output/2026-11-24/008_tomato_vs_1000_cuts.mp4 [--frame 1]
"""
import bpy
import os
import sys

args = sys.argv[sys.argv.index("--") + 1:]
mp4 = os.path.abspath(args[0])
if not os.path.isfile(mp4):
    sys.exit(f"covers: no video at {mp4}. Give the path of a finished MP4.")
stem = os.path.splitext(mp4)[0]
frame = int(args[args.index("--frame") + 1]) if "--frame" in args else 1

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
