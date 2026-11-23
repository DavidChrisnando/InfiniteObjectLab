"""
qc for a video re-mixed by remix_audio.py (24 Nov 2026): the full qc_rounds checks on the new
MP4 (counter, cuts, video, frames, audio), using the original video's cut log and counter.

With --no-scrape re-mixes the last round is checked up to the end of the 1 s hold (the counter
stays at its final value there) and has no scrape, so no scrape checks run. Frames for the
black / frozen checks are read back from the new MP4 at small size with ffmpeg.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/qc_remix.py -- \
        output/2026-11-23/005_onion_vs_1000_cuts_files output/2026-11-23/005_onion_vs_1000_cuts_new.mp4
"""
import os
import sys
import json
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qc_rounds   # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
orig_files, mp4 = [os.path.abspath(a) for a in argv[:2]]
files = os.path.splitext(mp4)[0] + "_files"
log = json.load(open(os.path.join(orig_files, "cutlog.json")))
rows = json.load(open(os.path.join(orig_files, "counter.json")))
alog = json.load(open(os.path.join(files, "audio_log.json")))
rounds, hits = log["rounds"], log["knife_hits"]
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True).stdout.strip())
if alog.get("no_scrape"):
    rounds[-1]["scrape"] = None
    rounds[-1]["end"] = alog["kept_frames"] + 30
    if len(rows) < rounds[-1]["end"]:
        raise SystemExit("qc_remix: the counter log is shorter than the new video")
last = rounds[-1]["end"]
frames = os.path.join(files, "qc_frames")
shutil.rmtree(frames, ignore_errors=True)
os.makedirs(frames)
subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192", os.path.join(frames, "f_%04d.png")],
               check=True)
report = qc_rounds.check(files, rounds, rows, hits, frames, 1, last, mp4, full=True,
                         audio_log=alog, whole_video=True)
shutil.rmtree(frames)
print(f"[qc_remix] {os.path.basename(mp4)}: {n} frames, {n / 30:.2f} s; qc {'PASS' if report['passed'] else 'FAIL'}",
      flush=True)
