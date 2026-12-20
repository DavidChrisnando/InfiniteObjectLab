"""
Finish: adds the counter panel on top of the rendered frames and exports the MP4.
Sound is added here too, by audio_mix.py, from the same cut log (silent until library/sounds has sounds).

The counter is drawn ONLY from the cut log, never typed by hand:
    CUTS goes up by one on the exact frame of each cut.
    PIECES shows the exact count after that cut.

Panel design ("clean white on dark, mint accent"):
    a dark rounded panel near the top, clear of the action and of the
    TikTok / Reels / Shorts buttons, with
        TEST #0001 · STAGE 3/6 · 50 CUTS     (mint; white "FAST-FORWARD x12" between milestones)
        CUTS 12    PIECES 13                 (labels in mint, numbers in white)
    Numbers use a monospaced font so the digits don't jiggle as they change.

Colours and layout live in PANEL below, so the brand look is changed in one place.
"""

import bpy
import os
import json
import bisect
import math
import numpy as np

MINT = (0.36, 0.92, 0.78, 1.0)
# TikTok bright versions (3 Dec 2026, chat Claude): mint labels and the lit tracker round were hard
# to read on the light wall, so bright versions use a deep teal with no shadow instead
TEAL_ON_LIGHT = (0.0, 0.36, 0.33, 1.0)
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


def _count(story_frame, stroke_frames, piece_events):
    """CUTS and PIECES at a story frame: strokes so far, and 1 + every piece added so far."""
    cuts = bisect.bisect_right(stroke_frames, story_frame)
    pieces = 1 + sum(n for f, n in piece_events if f <= story_frame)
    return cuts, pieces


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
    _text(strips, "cuts_label", "CUTS", 4, 1, length + 1, 0.30, top + 138, 34 * k, MINT, inter, bold=True)
    _text(strips, "pieces_label", "PIECES", 5, 1, length + 1, 0.70, top + 138, 34 * k, MINT, inter, bold=True)

    # What the panel shows on every video frame, straight from the cut log:
    # the video frame -> story frame map, then CUTS / PIECES at that story frame.
    stroke_frames = [s["frame"] for s in cut_log["strokes"]]
    events = [(e["frame"], e["added"]) for e in cut_log["piece_events"]]
    shown = []
    for i in range(first, last + 1):
        v = cut_log["video"][i - 1]
        cuts, pieces = _count(v["story"], stroke_frames, events)
        top_line = f"TEST #{test_number:04d}  ·  {v['label']}"
        shown.append({"video_frame": i - first + 1, "story": v["story"], "mode": v["mode"],
                      "cuts": cuts, "pieces": pieces, "label": top_line})

    # one text block per run of identical values (rolls every frame during fast-forward)
    def runs(key):
        out, start = [], 0
        for j in range(1, len(shown) + 1):
            if j == len(shown) or shown[j][key] != shown[start][key]:
                out.append((start + 1, j + 1, shown[start][key]))
                start = j
        return out
    for n, (a, b, text) in enumerate(runs("label")):
        color = WHITE if "FAST" in text else MINT
        _text(strips, f"label_{n}", text, 3 + (n % 2) * 6, a, b, 0.5, top + 62, 32 * k, color, inter, bold=True)
    for n, (a, b, val) in enumerate(runs("cuts")):
        _text(strips, f"cuts_{n}", f"{val:,}", 6 + (n % 2), a, b, 0.30, top + 200, 76 * k, WHITE, mono, bold=True)
    for n, (a, b, val) in enumerate(runs("pieces")):
        _text(strips, f"pieces_{n}", f"{val:,}", 10 + (n % 2), a, b, 0.70, top + 200, 76 * k, WHITE, mono, bold=True)
    with open(os.path.join(os.path.dirname(mp4_path), "counter.json"), "w") as fh:
        json.dump(shown, fh)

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


# ---------------------------------------------------------------- six-round format (21 Nov 2026)
COUNTER = {
    "cuts_label_y": 178,     # px from the top of the 1080 x 1920 frame
    "cuts_y": 300,
    "cubes_label_y": 1408,
    "cubes_y": 1530,
    "label_size": 88,        # twice the first size: readable on a phone (feedback on test #0003)
    "number_size": 150,
}

# Username tag (22 Nov 2026): on every video, the whole video, just under the CUTS number.
# Poppins Medium is kept in library/fonts so the pipeline doesn't depend on installed fonts.
TAG = {
    "text": "@infiniteobjectlab",
    "font": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "library", "fonts", "Poppins-Medium.otf"),
    "size_px": 34,
    "alpha": 0.65,           # white at 65% opacity
    "top_px": 378,           # top of the text, px from the top of the 1080 x 1920 frame
    "shadow_alpha": 0.35,    # soft black shadow, 35%
    "shadow_down_px": 2,     # 2 px straight down
    "channel": 9,            # above the counter (channels 2 to 7)
}


# TikTok bright versions (2 Dec 2026): the tracker's unlit labels and the @ tag in dark warm grey,
# no shadow, so they read on the light wall (recipe "overlay_light_bg": true)
DARK_ON_LIGHT = (0.16, 0.13, 0.11, 0.8)


def _tag(strips, length, k, light_bg=False):
    """Adds the @infiniteobjectlab tag for the whole video. k = frame width / 1080."""
    if not os.path.isfile(TAG["font"]):
        raise SystemExit(f"finish: the tag font is missing: {TAG['font']}. "
                         "Copy Poppins-Medium.otf into library/fonts/ (it's free from Google Fonts).")
    font = bpy.data.fonts.load(TAG["font"], check_existing=True)
    t = strips.new_effect(name="username_tag", type="TEXT", channel=TAG["channel"],
                          frame_start=1, length=length)
    t.text = TAG["text"]
    t.font = font
    t.font_size = TAG["size_px"] * k
    t.color = DARK_ON_LIGHT if light_bg else (1.0, 1.0, 1.0, TAG["alpha"])
    # Blender's TOP anchor leaves a gap above the letters (measured 13 px at 34 px, 22 Nov 2026),
    # so the box is moved up by that much and the top of the "@", "b", "f", "l" and "j" lands on top_px
    gap = 13 / 34 * TAG["size_px"]
    t.location = (0.5, 1 - (TAG["top_px"] - gap) / 1920)
    t.alignment_x = "CENTER"
    t.anchor_x = "CENTER"
    t.anchor_y = "TOP"
    t.blend_type = "ALPHA_OVER"
    t.use_shadow = not light_bg
    t.shadow_color = (0, 0, 0, TAG["shadow_alpha"])
    # shadow_offset is a fraction of the font size; angle 90 degrees = straight down
    for attr, val in (("shadow_offset", TAG["shadow_down_px"] / TAG["size_px"]),
                      ("shadow_angle", math.radians(90)), ("shadow_blur", 0.35)):
        try:
            setattr(t, attr, val)
        except (AttributeError, TypeError):
            pass
    return t


def _shadow(t, k):
    """Soft dark shadow so white numbers read on the light wall and on the board."""
    for attr, val in (("use_shadow", True), ("shadow_color", (0, 0, 0, 0.55)),
                      ("shadow_offset", 0.04), ("shadow_blur", 0.6), ("shadow_angle", math.radians(65))):
        try:
            setattr(t, attr, val)
        except (AttributeError, TypeError):
            pass


# v5 (28 Nov 2026, STRATEGY.md part 1.4 and 1.6): the round tracker under the CUTS number, and an
# optional "requested by @handle" line under @infiniteobjectlab. Same font (Inter bold) and colours.
V5 = {
    "tracker_y": 398,          # centre of the tracker row, px from the top
    "tracker_gap_px": 134,     # between label centres (118 put "250 · 10K" too close)
    "tracker_size": 40, "tracker_on_size": 48,
    "tracker_off_alpha": 0.55,
    "tag_top_px": 440,         # v5 moves @infiniteobjectlab down under the tracker
    "requested_top_px": 486, "requested_size_px": 30, "requested_alpha": 0.65,
}


def _v5_overlay(strips, shown, length, k, overlay):
    inter, _ = _fonts()
    labels = overlay.get("tracker") or []
    n = len(labels)
    if n:
        y = V5["tracker_y"]
        xs = [0.5 + (i - (n - 1) / 2) * V5["tracker_gap_px"] / 1080 for i in range(n)]
        dim = (1.0, 1.0, 1.0, V5["tracker_off_alpha"])
        if overlay.get("light_bg"):    # TikTok bright versions (2 Dec 2026): white at 55% vanished on the light wall
            dim = DARK_ON_LIGHT
        ch = 40
        for i in range(n - 1):                       # the dots between labels never change
            t = _text(strips, f"trk_dot{i}", "·", ch, 1, length + 1, (xs[i] + xs[i + 1]) / 2, y,
                      V5["tracker_size"] * k, dim, inter, bold=True)
            if not overlay.get("light_bg"):
                _shadow(t, k)
        ch += 1
        runs, start = [], 0
        for j in range(1, len(shown) + 1):
            if j == len(shown) or shown[j]["tracker"] != shown[start]["tracker"]:
                runs.append((start + 1, j + 1, shown[start]["tracker"]))
                start = j
        for r, (a, b, cur) in enumerate(runs):
            for i, lab in enumerate(labels):
                on = i == cur
                t = _text(strips, f"trk_{r}_{i}", lab, ch + i + (r % 2) * n, a, b, xs[i], y,
                          (V5["tracker_on_size"] if on else V5["tracker_size"]) * k,
                          (TEAL_ON_LIGHT if overlay.get("light_bg") else MINT) if on else dim, inter,
                          bold=True)
                if not overlay.get("light_bg"):
                    _shadow(t, k)
    who = (overlay.get("requested_by") or "").strip().lstrip("@")
    if who:
        font = bpy.data.fonts.load(TAG["font"], check_existing=True)
        t = strips.new_effect(name="requested_by", type="TEXT", channel=60, frame_start=1, length=length)
        t.text = f"requested by @{who}"
        t.font = font
        t.font_size = V5["requested_size_px"] * k
        t.color = (1.0, 1.0, 1.0, V5["requested_alpha"])
        gap = 13 / 34 * V5["requested_size_px"]
        t.location = (0.5, 1 - (V5["requested_top_px"] - gap) / 1920)
        t.alignment_x = t.anchor_x = "CENTER"
        t.anchor_y = "TOP"
        t.blend_type = "ALPHA_OVER"
        t.use_shadow = True
        t.shadow_color = (0, 0, 0, TAG["shadow_alpha"])


# End card (5 Dec 2026, chat Claude, growth plan point 4): "Follow for tomorrow's object" for the last
# second before the loop point, in the tracker font, in the empty band between the @ tag and the
# object. Fades in and out, no sound, fully gone on the last frame so the loop seam stays clean.
# Recipe "end_card": true (new v6 renders from #044 that weren't final on 5 Dec).
END_CARD = {
    "text": "Follow for tomorrow's object",
    "y": 528,                  # centre, px from the top (tag ends about 475, objects start about 560+)
    "size": 44,
    "frames": 30,              # 1.0 s at 30 fps, ending on the last frame
    "fade": 8,                 # frames of fade in, and of fade out
}


def _end_card_alpha(i, n=None, fade=None):
    """Opacity on card frame i (0 .. n-1): ramps up, holds, ramps down to 0 on the last frame."""
    n = n or END_CARD["frames"]
    fade = fade or END_CARD["fade"]
    up = min(1.0, (i + 1) / fade)
    down = min(1.0, (n - 1 - i) / fade)
    return max(0.0, min(up, down))


# "requested by @handle" on the end card (8 Dec 2026, chat Claude's 20:15 note, point 6): a smaller line
# under "Follow for tomorrow's object", fading with it. Recipe "end_card_requested_by": "handle" (as written
# in REQUESTS.md). The handle is drawn as given, with one "@" in front.
END_CARD_REQ = {"dy": 50, "size": 32, "alpha": 0.8}


# "+hold" freeze (11 Dec 2026, chat Claude 10:40, point 2): the video ends on a 3 s freeze with the final
# CUTS and CUBES held still; the follow line (and "requested by @handle") sits small at the bottom, under
# CUBES, for the whole freeze instead of a separate card at the top. Fades in over 8 frames, out over 4.
FREEZE_CARD = {"y": 1690, "size": 36, "req_dy": 44, "req_size": 28, "fade_in": 8, "fade_out": 4}


# "NEXT" follow card (20 Dec 2026, chat Claude 01:20 growth strategy, point 1): recipe "end_card": "next" shows
# "NEXT: 1 <next_object> vs 10,000 cuts" (white, like the counter numbers) over "Follow so you don't miss it" (mint,
# like the counter labels), same place and timing as the v6 card (last 1.0 s, fades, gone on the loop frame).
# Recipe "next_object" is filled in at scheduling; empty -> one line "Follow for tomorrow's cut".
NEXT_CARD = {"size": 50, "sub_size": 40, "sub_dy": 60, "max_chars": 34}


def _next_lines(next_object, y0):
    obj = (next_object or "").strip()
    if not obj:
        return [("Follow for tomorrow's cut", y0, NEXT_CARD["size"], 1.0, 70, WHITE)]
    top = f"NEXT: 1 {obj} vs 10,000 cuts"
    size = NEXT_CARD["size"] * min(1.0, NEXT_CARD["max_chars"] / len(top))     # long names shrink to fit
    return [(top, y0, size, 1.0, 70, WHITE),
            ("Follow so you don't miss it", y0 + NEXT_CARD["sub_dy"], NEXT_CARD["sub_size"], 1.0, 72, MINT)]


def _end_card(strips, length, k, light_bg=False, requested_by=None, freeze_frames=None, style=None,
              next_object=None, end_at=None):
    inter, _ = _fonts()
    n = min(END_CARD["frames"], length)
    y0, size0, rdy, rsize = END_CARD["y"], END_CARD["size"], END_CARD_REQ["dy"], END_CARD_REQ["size"]
    if freeze_frames:
        n = min(freeze_frames, length)
        y0, size0, rdy, rsize = FREEZE_CARD["y"], FREEZE_CARD["size"], FREEZE_CARD["req_dy"], FREEZE_CARD["req_size"]
    s0 = (end_at or length) - n + 1          # end_at: test stills only (card over an earlier second)
    base = TEAL_ON_LIGHT if light_bg else WHITE
    who = (requested_by or "").strip().lstrip("@")
    if style == "next":
        lines = _next_lines(next_object, y0)
        if light_bg:
            lines = [(t, y, sz, al, ch, TEAL_ON_LIGHT) for t, y, sz, al, ch, _ in lines]
    else:
        lines = [(END_CARD["text"], y0, size0, 1.0, 70, base)]
    if who:
        lines.append((f"requested by @{who}", lines[-1][1] + rdy, rsize, END_CARD_REQ["alpha"], 74, base))
    for i in range(n):
        a = (max(0.0, min(1.0, (i + 1) / FREEZE_CARD["fade_in"], (n - 1 - i) / FREEZE_CARD["fade_out"]))
             if freeze_frames else _end_card_alpha(i, n))
        if a <= 0:
            continue
        for j, (txt, y, size, al, ch, col) in enumerate(lines):
            t = _text(strips, f"end_card_{j}_{i}", txt, ch + (i % 2), s0 + i, s0 + i + 1, 0.5,
                      y, size * k, (col[0], col[1], col[2], col[3] * a * al), inter, bold=True)
            if not light_bg:
                _shadow(t, k)
                try:
                    t.shadow_color = (0, 0, 0, 0.55 * a)
                except (AttributeError, TypeError):
                    pass


def make_video_counter(frames_dir, first, last, fps, width, height, rows, mp4_path, audio=None, overlay=None,
                       alpha_dir=None):
    """Joins the PNG frames and lays the counter over them: CUTS at the top, CUBES at the
    bottom, two big white numbers with mint labels, no box. rows[i] is what frame i+1 shows
    (from the cut log, see rounds.py)."""
    sc = bpy.data.scenes.new("Finish")
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    length = last - first + 1
    sc.frame_start, sc.frame_end = 1, length
    sc.view_settings.view_transform = "Standard"
    ed = sc.sequence_editor_create()
    strips = ed.strips if hasattr(ed, "strips") else ed.sequences
    names = [f"f_{i:04d}.png" for i in range(first, last + 1)]
    # seedance test (12 Dec 2026, chat Claude 22:50): alpha_dir set -> only the overlay (no frames, no sound)
    # as a transparent RGBA PNG sequence o_0001.png ... in alpha_dir
    if not alpha_dir:
        anim = strips.new_image("frames", os.path.join(frames_dir, names[0]), channel=1,
                                frame_start=1, fit_method="FIT")
        for nm in names[1:]:
            anim.elements.append(nm)
    else:
        audio = None
    k = width / 1080
    inter, mono = _fonts()
    L = COUNTER
    # RPM mechanic (12 Dec 2026): a recipe's "counter_labels" renames the two labels (e.g. RPM / SLICES)
    top_lb, bot_lb = (overlay or {}).get("counter_labels") or ("CUTS", "CUBES")
    # "+clean" test (12 Dec 2026, chat Claude 19:25): no CUTS / CUBES and no round tracker, only the small tag
    clean = bool((overlay or {}).get("clean"))
    for nm, label, y in (() if clean else (("cuts_label", top_lb, L["cuts_label_y"]), ("cubes_label", bot_lb, L["cubes_label_y"]))):
        light_bg = bool((overlay or {}).get("light_bg"))
        t = _text(strips, nm, label, 2 if nm == "cuts_label" else 3, 1, length + 1, 0.5, y,
                  L["label_size"] * k, TEAL_ON_LIGHT if light_bg else MINT, inter, bold=True)
        if not light_bg:
            _shadow(t, k)
    shown = rows[first - 1:last]

    def runs(key):
        out, start = [], 0
        val = lambda r: (r[key], r.get("cubes_scale", 1.0) if key == "cubes_text" else 1.0)
        for j in range(1, len(shown) + 1):
            if j == len(shown) or val(shown[j]) != val(shown[start]):
                out.append((start + 1, j + 1, val(shown[start])))
                start = j
        return out
    for key, y, ch in (() if clean else (("cuts_text", L["cuts_y"], 4), ("cubes_text", L["cubes_y"], 6))):
        for n, (a, b, (text, bounce)) in enumerate(runs(key)):
            size = L["number_size"] * (0.8 if len(text) > 10 else 1.0) * bounce   # "≈17.1 BILLION" clear of the edges
            t = _text(strips, f"{key}_{n}", text, ch + (n % 2), a, b, 0.5, y,
                      size * k, WHITE, inter, bold=True)   # Inter: DejaVu's dotted 0 read as "θ"
            _shadow(t, k)
    if overlay:                                       # v5: tracker, requested-by, tag moved down
        _v5_overlay(strips, shown, length, k, {**overlay, "tracker": None} if clean else overlay)
        TAG_TOP = TAG["top_px"]
        TAG["top_px"] = V5["tag_top_px"]
        _tag(strips, length, k, light_bg=bool(overlay.get("light_bg")))
        TAG["top_px"] = TAG_TOP
        if overlay.get("end_card"):
            _end_card(strips, length, k, light_bg=bool(overlay.get("light_bg")),
                      requested_by=overlay.get("end_card_requested_by"),
                      freeze_frames=overlay.get("freeze_card_frames"),
                      style="next" if overlay.get("end_card") == "next" else None,
                      next_object=overlay.get("next_object"))
    else:
        _tag(strips, length, k)
    # sounds from the cut log (audio_mix.py); audio = (rounds, sound profile)
    audio_log = None
    if audio:
        import audio_mix
        audio_log = audio_mix.place(sc, strips, audio[0], fps, audio[1], first_frame=first,
                                    out_dir=os.path.dirname(mp4_path), n_frames=length,
                                    flat_family=audio[2] if len(audio) > 2 else None)
    if alpha_dir:
        os.makedirs(alpha_dir, exist_ok=True)
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.film_transparent = True
        sc.render.filepath = os.path.join(alpha_dir, "o_####")
        sc.render.use_sequencer = True
        bpy.ops.render.render(animation=True, scene=sc.name)
        print(f"[finish] transparent overlay saved: {alpha_dir}", flush=True)
        return None
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    if audio_log:
        sc.render.ffmpeg.audio_codec = "AAC"
        sc.render.ffmpeg.audio_bitrate = 256
        sc.render.ffmpeg.audio_channels = "STEREO"
        sc.render.ffmpeg.audio_mixrate = 48000
    sc.render.filepath = mp4_path
    sc.render.use_file_extension = False
    sc.render.use_sequencer = True
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"[finish] video with counter saved: {mp4_path}", flush=True)
    return audio_log
