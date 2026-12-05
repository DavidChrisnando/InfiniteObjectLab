"""End-card test: lays finish._end_card over a finished v6 mp4 (no card in it) and saves stills.
blender -b --python endcard_test.py -- <mp4> <light 0/1> <out dir>"""
import bpy, sys, os
sys.path.insert(0, os.path.expanduser("~/InfiniteObjectLab/scripts"))
import finish

mp4, light, out = sys.argv[sys.argv.index("--") + 1:][:3]
light = light == "1"
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.view_settings.view_transform = "Standard"
ed = sc.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
mv = strips.new_movie("v", mp4, channel=1, frame_start=1)
length = mv.frame_final_duration
sc.frame_start, sc.frame_end = 1, length
finish._end_card(strips, length, 1.0, light_bg=light)
sc.render.use_sequencer = True
sc.render.image_settings.file_format = "PNG"
n = finish.END_CARD["frames"]
s0 = length - n + 1
for f in (s0, s0 + 4, s0 + 12, s0 + 22, length - 3, length):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f"card_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
print("ENDCARD", length, s0)
