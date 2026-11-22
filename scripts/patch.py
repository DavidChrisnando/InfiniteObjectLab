"""
Patch a finished video (23 Nov 2026): put a re-rendered stretch of frames into it, without
rendering the whole video again, then run the full qc on the result.

Rendering is deterministic, so a stretch re-rendered with the same recipe (after a fix that
only changes those frames) is exactly what a full render would give. Use it only when the fix
cannot change any other frame.

  1. Render the stretch, with its counter and tag (a normal test clip, frames kept):
       Blender -b template/lab_template.blend --python scripts/rounds.py -- <recipe> \
           --rounds 1,2,3,4,5,6 --frames A-B --keep-frames --out <clip folder>
  2. Patch:
       Blender -b --factory-startup --python scripts/patch.py -- <video folder> <clip folder> <out.mp4>
     <video folder> is the finished video's _files folder (MP4, cutlog, counter, audio log,
     soundtrack.wav). The new MP4 gets the original soundtrack, unchanged.

qc: every check runs on the patched MP4 (frames read back from it at small size, like
remix.py); the knife and powder checks are taken from the original run's pre-render checks
(run.log), which do not depend on the picture.
"""
import bpy
import os
import sys
import json
import glob
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qc_rounds      # noqa: E402

FPS = 30


def _scene(name, n):
    sc = bpy.data.scenes.new(name)
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.frame_start, sc.frame_end = 1, n
    sc.view_settings.view_transform = "Standard"
    sc.render.use_sequencer = True
    ed = sc.sequence_editor_create()
    return sc, (ed.strips if hasattr(ed, "strips") else ed.sequences)


def main():
    vid_dir, clip_dir, out_mp4 = [os.path.abspath(a) for a in sys.argv[sys.argv.index("--") + 1:][:3]]
    src = [p for p in glob.glob(os.path.join(vid_dir, "*.mp4"))][0]
    clip = [p for p in glob.glob(os.path.join(clip_dir, "*.mp4"))][0]
    log = json.load(open(os.path.join(vid_dir, "cutlog.json")))
    rows = json.load(open(os.path.join(vid_dir, "counter.json")))
    alog = json.load(open(os.path.join(vid_dir, "audio_log.json")))
    rounds, hits = log["rounds"], log["knife_hits"]
    n = rounds[-1]["end"]
    frames = sorted(glob.glob(os.path.join(clip_dir, "frames", "f_*.png")))
    a = int(os.path.basename(frames[0])[2:6])
    b = int(os.path.basename(frames[-1])[2:6])
    wav = os.path.join(vid_dir, "soundtrack.wav")
    if not os.path.isfile(wav):
        raise SystemExit(f"patch: no soundtrack.wav in {vid_dir}; it is needed to keep the sound unchanged")

    sc, st = _scene("Patch", n)
    m = st.new_movie("picture", src, channel=1, frame_start=1)
    if m.frame_final_duration != n:
        raise SystemExit(f"patch: the video has {m.frame_final_duration} frames, the cut log {n}")
    p = st.new_movie("patch", clip, channel=2, frame_start=a)
    if p.frame_final_duration != b - a + 1:
        raise SystemExit(f"patch: the clip has {p.frame_final_duration} frames, its frame images {b - a + 1}")
    st.new_sound("soundtrack", wav, channel=3, frame_start=1)
    r = sc.render
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec = "MPEG4", "H264"
    r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"     # encoded once more: no visible loss
    r.ffmpeg.audio_codec, r.ffmpeg.audio_bitrate = "AAC", 256
    r.ffmpeg.audio_channels, r.ffmpeg.audio_mixrate = "STEREO", 48000
    r.filepath, r.use_file_extension = out_mp4, False
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"[patch] frames {a}-{b} replaced -> {out_mp4}", flush=True)

    # qc on the patched video: frames read back small (black / frozen checks)
    files = os.path.splitext(out_mp4)[0] + "_files"
    os.makedirs(files, exist_ok=True)
    qf = os.path.join(files, "qc_frames")
    os.makedirs(qf, exist_ok=True)
    sc2, st2 = _scene("ReadBack", n)
    st2.new_movie("picture", out_mp4, channel=1, frame_start=1)
    sc2.render.resolution_percentage = 10
    sc2.render.image_settings.file_format = "PNG"
    sc2.render.image_settings.color_mode = "RGB"
    sc2.render.filepath = os.path.join(qf, "f_####")
    sc2.render.use_file_extension = True
    bpy.ops.render.render(animation=True, scene=sc2.name)
    run = open(os.path.join(vid_dir, "run.log")).read() if os.path.isfile(os.path.join(vid_dir, "run.log")) else ""
    knife_ok = "knife and plan agree" in run and "STOPPED" not in run
    powder_ok = "powder check: the powder only grows" in run
    alog["soundtrack"] = wav
    report = qc_rounds.check(files, rounds, rows, hits, qf, 1, n, out_mp4, full=True, audio_log=alog,
                             whole_video=True, knife_problems=[] if knife_ok else None,
                             powder={"checked": 1, "problems": []} if powder_ok else None)
    shutil.rmtree(qf)
    print(f"[patch] qc {'PASS' if report['passed'] else 'FAIL'}", flush=True)
    sys.exit(0 if report["passed"] else 1)


main()
