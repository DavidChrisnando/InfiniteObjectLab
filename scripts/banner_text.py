"""
Text on the YouTube banner v2 (16 Dec 2026, chat Claude's 15 Dec 23:50 note), in the counters' font (Inter, bold,
as finish.py draws CUTS / CUBES), through Blender's video editor:
  "1 OBJECT VS 10,000 CUTS" (10,000 in the counter mint/teal), "New object every day", "@infiniteobjectlab".
All inside the calm middle (x 800-1760) of the safe band (y 508-931).

  Blender -b --factory-startup --python scripts/banner_text.py -- <notext.png> <out.jpg>
"""
import os
import sys
import blf
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
W, H = 2560, 1440
MINT = (0.36, 0.92, 0.78, 1.0)
WHITE = (1.0, 1.0, 1.0, 1.0)
FONT = os.path.join(bpy.utils.system_resource("DATAFILES", path="fonts"), "Inter.woff2")

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.frame_start = sc.frame_end = 1
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 95
ed = sc.sequence_editor_create()
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
strips.new_image("bg", SRC, channel=1, frame_start=1, fit_method="FIT")
font = bpy.data.fonts.load(FONT, check_existing=True)
fid = blf.load(FONT)
BOLD_K = 1.045          # VSE's synthetic bold is a little wider than the regular outline blf measures


def width(text, size):
    blf.size(fid, size)
    return blf.dimensions(fid, text)[0] * BOLD_K


def text(name, s, ch, x_px, y_px, size, color, align="LEFT", bold=True, shadow=True):
    t = strips.new_effect(name=name, type="TEXT", channel=ch, frame_start=1, length=1)
    t.text = s
    t.font = font
    t.font_size = size
    t.color = color
    t.use_bold = bold
    t.location = (x_px / W, 1 - y_px / H)
    t.alignment_x = align
    t.anchor_x = align
    t.anchor_y = "CENTER"
    if shadow and hasattr(t, "use_shadow"):
        t.use_shadow = True
        t.shadow_color = (0, 0, 0, 0.55)
    t.blend_type = "ALPHA_OVER"
    return t


# title, three pieces side by side, centred on x 1280
size = 70
parts = [("1 OBJECT VS", WHITE), ("10,000", MINT), ("CUTS", WHITE)]
gap = 0.17 * size                       # one word space, set by hand (VSE drops or widens edge spaces)
ws = [width(p, size) for p, _ in parts]
total = sum(ws) + gap * (len(parts) - 1)
x = 1280 - total / 2
y_title = 585
for i, ((p, c), w) in enumerate(zip(parts, ws)):
    text(f"title{i}", p, 2 + i, x, y_title, size, c)
    x += w + gap
print(f"[banner_text] title {total:.0f} px wide (x {1280 - total / 2:.0f}-{1280 + total / 2:.0f})", flush=True)
text("sub", "New object every day", 6, 1280, 660, 40, (1, 1, 1, 0.9), align="CENTER", bold=False)
text("handle", "@infiniteobjectlab", 7, 1280, 714, 30, (MINT[0], MINT[1], MINT[2], 0.85), align="CENTER", bold=False)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print(f"[banner_text] -> {OUT}", flush=True)
