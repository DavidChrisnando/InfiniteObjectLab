"""
Covers (22 Nov 2026): saves two stills from a finished video, next to it:
    <video>_cover.jpg        frame 1 (the brief's cover: the object with the counter at 0)
    <video>_cover_end.jpg    the finale's powder pile (last frame), an alternative cover

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/covers.py -- output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4
"""
import bpy
import os
import sys

mp4 = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if not os.path.isfile(mp4):
    sys.exit(f"covers: no video at {mp4}. Give the path of a finished MP4.")
stem = os.path.splitext(mp4)[0]
sc = bpy.data.scenes.new("Covers")
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.view_settings.view_transform = "Standard"
sc.render.use_sequencer = True
ed = sc.sequence_editor_create()
st = (ed.strips if hasattr(ed, "strips") else ed.sequences).new_movie("m", mp4, channel=1, frame_start=1)
n = st.frame_final_duration
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
tmp = stem + "_covertmp_"
sc.render.filepath = tmp + "####"
sc.render.use_file_extension = True
# one-frame animation renders: a single still from a non-active scene comes out black (ERRORS.md)
for f, name in ((1, "_cover.jpg"), (n, "_cover_end.jpg")):
    sc.frame_start = sc.frame_end = f
    bpy.ops.render.render(animation=True, scene=sc.name)
    os.replace(f"{tmp}{f:04d}.jpg", stem + name)
    print(f"[covers] saved {stem + name}", flush=True)
