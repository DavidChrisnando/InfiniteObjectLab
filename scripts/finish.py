"""
Finish: adds the counter panel on top of the rendered frames and exports the MP4.
(Sound will be added here too, by audio_mix.py, once the sound library exists.)

The counter is drawn ONLY from the cut log, never typed by hand:
    CUTS goes up by one on the exact frame of each cut.
    PIECES shows the exact count after that cut.

Panel design ("clean white on dark, mint accent"):
    a dark rounded panel near the top, clear of the action and of the
    TikTok / Reels / Shorts buttons, with
        TEST #0001               (mint, small, spaced out)
        CUTS 12    PIECES 13     (labels in mint, numbers in white)
    Numbers use a monospaced font so the digits don't jiggle as they change.

Colours and layout live in PANEL below, so the brand look is changed in one place.
"""

import bpy
import os
import numpy as np

MINT = (0.36, 0.92, 0.78, 1.0)
WHITE = (1.0, 1.0, 1.0, 1.0)
PANEL = {
    "box_color": (0.0, 0.004, 0.008),  # near-black (saved as raw values, so keep these tiny)
    "box_alpha": 0.90,
    "top_px": 150,       # distance from the top of the 1080 x 1920 frame (clear of app buttons)
    "height_px": 270,
    "side_px": 120,      # margin left and right
    "radius_px": 40,
}


def _fonts():
    d = bpy.utils.system_resource("DATAFILES", path="fonts")
    return (bpy.data.fonts.load(os.path.join(d, "Inter.woff2"), check_existing=True),
            bpy.data.fonts.load(os.path.join(d, "DejaVuSansMono.woff2"), check_existing=True))


def _panel_png(path, width, height):
    """Draws the dark rounded panel (with soft, anti-aliased corners) into a full-frame transparent PNG."""
    s = width / 1080
    x0, x1 = PANEL["side_px"] * s, width - PANEL["side_px"] * s
    y0, y1 = PANEL["top_px"] * s, (PANEL["top_px"] + PANEL["height_px"]) * s
    r = PANEL["radius_px"] * s
    yy, xx = np.mgrid[0:height, 0:width] + 0.5
    # distance outside a rounded rectangle (negative = inside)
    cx, cy = np.clip(xx, x0 + r, x1 - r), np.clip(yy, y0 + r, y1 - r)
    dist = np.hypot(xx - cx, yy - cy) - r
    alpha = np.clip(0.5 - dist, 0, 1) * PANEL["box_alpha"]
    img = np.zeros((height, width, 4), dtype=np.float32)
    img[..., 0:3] = PANEL["box_color"]
    img[..., 3] = alpha
    img = img[::-1]                       # Blender images start at the bottom row
    im = bpy.data.images.new("CounterPanel", width, height, alpha=True)
    im.pixels.foreach_set(img.ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def _text(strips, name, text, channel, start, end, x, y_px, size, color, font, align="CENTER", bold=False):
    t = strips.new_effect(name=name, type="TEXT", channel=channel, frame_start=start, length=max(1, end - start))
    t.text = text
    t.font = font
    t.font_size = size
    t.color = color
    t.use_bold = bold
    t.location = (x, 1 - y_px / 1920)
    t.alignment_x = align
    t.anchor_x = align
    t.anchor_y = "CENTER"
    t.blend_type = "ALPHA_OVER"
    return t


def make_video(frames_dir, first, last, fps, width, height, cut_log, test_number, mp4_path):
    """Joins rendered PNG frames, lays the counter panel over them, saves an H.264 MP4."""
    sc = bpy.data.scenes.new("Finish")
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, last - first + 1
    sc.view_settings.view_transform = "Standard"   # the frames already have their colour look baked in
    ed = sc.sequence_editor_create()
    strips = ed.strips if hasattr(ed, "strips") else ed.sequences
    length = last - first + 1

    # channel 1: the rendered animation
    names = [f"f_{i:04d}.png" for i in range(first, last + 1)]
    anim = strips.new_image("frames", os.path.join(frames_dir, names[0]), channel=1,
                            frame_start=1, fit_method="FIT")
    for nm in names[1:]:
        anim.elements.append(nm)

    # channel 2: the dark panel
    panel_path = os.path.join(os.path.dirname(mp4_path), "counter_panel.png")
    _panel_png(panel_path, width, height)
    panel = strips.new_image("panel", panel_path, channel=2, frame_start=1, fit_method="FIT")
    panel.frame_final_duration = length
    panel.blend_type = "ALPHA_OVER"

    # text sizes are designed for 1080 wide; scale for half-size previews
    k = width / 1080
    inter, mono = _fonts()
    top = PANEL["top_px"]
    _text(strips, "test", f"TEST #{test_number:04d}", 3, 1, length + 1, 0.5, top + 62, 38 * k, MINT, inter, bold=True)
    _text(strips, "cuts_label", "CUTS", 4, 1, length + 1, 0.30, top + 138, 34 * k, MINT, inter, bold=True)
    _text(strips, "pieces_label", "PIECES", 5, 1, length + 1, 0.70, top + 138, 34 * k, MINT, inter, bold=True)

    # the changing numbers: one text block per stretch between cuts, straight from the cut log.
    # (cut-log frames count from 1 in the animation; the video's frame 1 = animation frame `first`)
    events = [(1, 0, 1)] + [(c["frame"], c["cut"], c["pieces_after"]) for c in cut_log["cuts"]]
    ch = 6
    for i, (f, cuts, pieces) in enumerate(events):
        start = max(1, f - first + 1)
        end = (events[i + 1][0] - first + 1) if i + 1 < len(events) else length + 1
        end = min(end, length + 1)
        if end <= 1 or start > length:
            continue
        _text(strips, f"cuts_{cuts}", f"{cuts:,}", ch, start, end, 0.30, top + 200, 76 * k, WHITE, mono, bold=True)
        _text(strips, f"pieces_{cuts}", f"{pieces:,}", ch + 1, start, end, 0.70, top + 200, 76 * k, WHITE, mono, bold=True)
        ch = 6 if ch == 8 else 8   # alternate channels so neighbouring blocks never collide

    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.filepath = mp4_path
    sc.render.use_file_extension = False
    sc.render.use_sequencer = True
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"[finish] video with counter saved: {mp4_path}", flush=True)
    return panel_path
