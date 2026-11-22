"""
New sound for a finished video, without rendering it again (21 Nov 2026, video #1).

Takes a finished test folder (its cut log, counter and MP4), makes a fresh soundtrack
from the cut log with the current audio_mix.py, puts it under the existing picture in
Blender's video editor (the picture is not changed, only encoded once more at the
highest quality) and runs the qc checks on the result.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/remix.py -- \
        output/tests/full6 output/2026-11-21/001_soap_vs_1000_cuts.mp4

Next to the new MP4 it makes a folder <name>_files/ with soundtrack.wav, audio_log.json
and the qc report. For the frame checks it reads the picture back from the new MP4 at
small size (the original frames were deleted after the first render).
"""

import bpy
import os
import sys
import json
import glob
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix      # noqa: E402
import qc_rounds      # noqa: E402

FPS = 30


def _scene(name, n_frames):
    sc = bpy.data.scenes.new(name)
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, n_frames
    sc.view_settings.view_transform = "Standard"
    sc.render.use_sequencer = True
    ed = sc.sequence_editor_create()
    return sc, (ed.strips if hasattr(ed, "strips") else ed.sequences)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src_dir, out_mp4 = [os.path.abspath(a) for a in argv[:2]]
    # --flat-cut hslice_a: a different sound for the flat (horizontal) strokes (22 Nov 2026)
    flat = argv[argv.index("--flat-cut") + 1] if "--flat-cut" in argv else None
    src_mp4 = sorted(glob.glob(os.path.join(src_dir, "*.mp4")))[0]
    log = json.load(open(os.path.join(src_dir, "cutlog.json")))
    rows = json.load(open(os.path.join(src_dir, "counter.json")))
    rounds, hits = log["rounds"], log["knife_hits"]
    n_frames = rounds[-1]["end"]
    files = os.path.splitext(out_mp4)[0] + "_files"
    os.makedirs(files, exist_ok=True)

    # 1. the new soundtrack, from the cut log
    dry, alog = audio_mix.build(rounds, FPS, 1, n_frames, flat_family=flat)
    wet, stats = audio_mix.master(dry)
    alog.update(stats)
    wav = os.path.join(files, "soundtrack.wav")
    audio_mix.write_wav(wav, wet)
    alog["soundtrack"] = wav
    alog["dry_lufs"] = round(audio_mix.lufs(dry), 2)
    json.dump(alog, open(os.path.join(files, "audio_log.json"), "w"), indent=1)
    print(f"[remix] {len(alog['hits'])} chops for {sum(len(r['cut_list']) for r in rounds)} cuts; "
          f"{stats['lufs']} LUFS, true peak {stats['true_peak_dbtp']} dBTP", flush=True)

    # 2. the existing picture + the new sound -> new MP4
    sc, strips = _scene("Remix", n_frames)
    mv = strips.new_movie("picture", src_mp4, channel=1, frame_start=1)
    if mv.frame_final_duration != n_frames:
        raise SystemExit(f"remix: the video has {mv.frame_final_duration} frames, the cut log {n_frames}")
    strips.new_sound("soundtrack", wav, channel=2, frame_start=1)
    r = sc.render
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"   # encoded once more: no visible loss
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.audio_bitrate = 256
    r.ffmpeg.audio_channels = "STEREO"
    r.ffmpeg.audio_mixrate = 48000
    r.filepath = out_mp4
    r.use_file_extension = False
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"[remix] saved {out_mp4}", flush=True)

    # 3. small frames read back from the new MP4, for the black / frozen frame checks
    frames = os.path.join(files, "qc_frames")
    os.makedirs(frames, exist_ok=True)
    sc2, strips2 = _scene("ReadBack", n_frames)
    strips2.new_movie("picture", out_mp4, channel=1, frame_start=1)
    sc2.render.resolution_percentage = 10
    sc2.render.image_settings.file_format = "PNG"
    sc2.render.image_settings.color_mode = "RGB"
    sc2.render.filepath = os.path.join(frames, "f_####")
    sc2.render.use_file_extension = True
    bpy.ops.render.render(animation=True, scene=sc2.name)

    # 4. qc
    report = qc_rounds.check(files, rounds, rows, hits, frames, 1, n_frames, out_mp4, full=True,
                             audio_log=alog, whole_video=True)
    shutil.rmtree(frames)
    print(f"[remix] qc {'PASS' if report['passed'] else 'FAIL'}", flush=True)


main()
