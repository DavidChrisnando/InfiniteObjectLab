"""
Render settings and output.

Two modes:
  preview  3 seconds, half size, 4 samples: fast check before any full render
  full     1080 x 1920, 32 samples (our production setting)

Frames are saved as PNG first (so qc.py can check for black or frozen frames),
then joined into an MP4 with Blender's own video editor (no FFmpeg install needed).
"""

import bpy
import os
import time


def configure(scene, mode, out_dir, start=None, end=None, preview_frames=90):
    r = scene.render
    if mode == "preview":
        r.resolution_percentage = 50
        scene.eevee.taa_render_samples = 4
        start = start or 1
        end = end or start + preview_frames - 1   # default 90 frames = 3 seconds
    else:
        r.resolution_percentage = 100
        scene.eevee.taa_render_samples = 32   # production setting, see DECISIONS.md
    if start:
        scene.frame_start = start
    if end:
        scene.frame_end = min(end, scene.frame_end) if mode == "preview" else end
    r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
    r.filepath = os.path.join(out_dir, "frames", "f_")
    os.makedirs(os.path.join(out_dir, "frames"), exist_ok=True)


def render_frames(scene):
    t0 = time.perf_counter()
    bpy.ops.render.render(animation=True)
    secs = time.perf_counter() - t0
    n = scene.frame_end - scene.frame_start + 1
    print(f"[render] {n} frames in {secs:.1f} s ({secs / n:.2f} s per frame)", flush=True)
    return secs / n


def frames_to_mp4(frames_dir, first, last, fps, width, height, mp4_path):
    """Joins rendered PNG frames into an H.264 MP4 using Blender's video editor."""
    tmp = bpy.data.scenes.new("Encode")
    tmp.render.fps = fps
    tmp.render.resolution_x, tmp.render.resolution_y = width, height
    tmp.render.resolution_percentage = 100
    tmp.frame_start, tmp.frame_end = 1, last - first + 1
    seq = tmp.sequence_editor_create()
    names = [f"f_{i:04d}.png" for i in range(first, last + 1)]
    strips = seq.strips if hasattr(seq, "strips") else seq.sequences
    strip = strips.new_image("frames", os.path.join(frames_dir, names[0]), channel=1, frame_start=1)
    for nm in names[1:]:
        strip.elements.append(nm)
    tmp.render.image_settings.media_type = "VIDEO"
    tmp.render.image_settings.file_format = "FFMPEG"
    tmp.render.ffmpeg.format = "MPEG4"
    tmp.render.ffmpeg.codec = "H264"
    tmp.render.ffmpeg.constant_rate_factor = "HIGH"
    tmp.render.filepath = mp4_path
    tmp.render.use_file_extension = False
    tmp.render.use_sequencer = True
    win_scene = bpy.context.window.scene if bpy.context.window else None
    with bpy.context.temp_override(scene=tmp):
        bpy.ops.render.render(animation=True, scene=tmp.name)
    print(f"[render] video saved: {mp4_path}", flush=True)
