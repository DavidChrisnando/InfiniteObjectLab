"""
Render settings and output.

Two modes:
  preview  half size, 4 samples: fast check before any full render
  full     1080 x 1920, 32 samples (our production setting; see DECISIONS.md)

The video does not play the animation straight through: timeline.py decides which
moment of the story each video frame shows (real time at milestones, fast-forward
between). So we render exactly those moments, one PNG per video frame
(f_0001.png, f_0002.png ...). qc.py checks the PNGs for black or frozen frames,
then finish.py joins them into the MP4.
"""

import bpy
import os
import time


def configure(scene, mode, out_dir, samples=None):
    r = scene.render
    if mode == "preview":
        r.resolution_percentage = 50
        scene.eevee.taa_render_samples = samples or 4
    else:
        r.resolution_percentage = 100
        scene.eevee.taa_render_samples = samples or 24   # production setting, see DECISIONS.md
    r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"     # no transparency needed: smaller files on disk
    r.image_settings.compression = 15       # level 90 cost 4.4 s per frame to save (21 Nov 2026)
    r.use_file_extension = True
    os.makedirs(os.path.join(out_dir, "frames"), exist_ok=True)


def render_video_frames(scene, story_frames, first, last, frames_dir):
    """Renders video frames first..last (1-based); video frame i shows story frame story_frames[i-1]."""
    t0 = time.perf_counter()
    n = last - first + 1
    for i in range(first, last + 1):
        scene.frame_set(story_frames[i - 1])
        scene.render.filepath = os.path.join(frames_dir, f"f_{i:04d}.png")
        bpy.ops.render.render(write_still=True)
        done = i - first + 1
        if done % 50 == 0 or done == n:
            el = time.perf_counter() - t0
            print(f"[render] {done}/{n} frames, {el / done:.2f} s per frame, "
                  f"about {(n - done) * el / done / 60:.0f} min left", flush=True)
    secs = time.perf_counter() - t0
    print(f"[render] {n} frames in {secs:.1f} s ({secs / n:.2f} s per frame)", flush=True)
    return secs / n
