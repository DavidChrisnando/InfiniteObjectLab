"""
qc for a re-cut made by recut.py (28 Nov 2026): the full qc_rounds checks (cuts, counter on every
frame, video, frames, audio) on the re-cut MP4, using the re-cut's own moved cut log and counter
rows, plus the re-cut rules: over 61 s and at most 75 s, the first cut on frames 0-3, every
chop where the moved cut log puts it, frame 0 shows the object (not black, the counter area
not empty). Blender opens without a scene and renders nothing 3D.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/qc_recut.py -- \
        output/2026-11-24/011_egg_vs_1000_cuts_recut.mp4
"""
import os
import sys
import json
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qc_rounds   # noqa: E402

mp4 = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
files = os.path.splitext(mp4)[0] + "_files"
log = json.load(open(os.path.join(files, "cutlog.json")))
rows = json.load(open(os.path.join(files, "counter.json")))
alog = json.load(open(os.path.join(files, "audio_log.json")))
rounds, hits = log["rounds"], log["knife_hits"]
last = rounds[-1]["end"]
frames = os.path.join(files, "qc_frames")
shutil.rmtree(frames, ignore_errors=True)
os.makedirs(frames)
subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192",
                os.path.join(frames, "f_%04d.png")], check=True)
report = qc_rounds.check(files, rounds, rows, hits, frames, 1, last, mp4, full=True,
                         audio_log=alog, whole_video=False)
shutil.rmtree(frames)

# the re-cut rules on top
import numpy as np   # noqa: E402
res = json.load(open(os.path.join(files, "qc_report.json")))
checks = [c for c in res["checks"] if c["name"] != "VIDEO length"]
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
adur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=duration",
                             "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout or 0)
secs = n / 30
checks.append({"name": "RECUT length", "passed": 61 < secs <= 75, "detail": f"{secs:.2f} s (needs over 61 s, at most 75)"})
f0 = rounds[0]["cut_list"][0]["frame"] - 1
checks.append({"name": "RECUT first cut", "passed": 0 <= f0 <= 3, "detail": f"first cut on frame {f0} (0-based)"})
# chops: each hit's time is its moved frame, and the first chop of every stroke is exactly on the stroke frame
off = [abs(h["time_s"] - (h["frame"] - 1) / 30) for h in alog["hits"]]
first_of = {}
for h in alog["hits"]:
    first_of.setdefault((h["round"], h["stroke_frame"]), h)
strokes = {(rd["round"], c["frame"]) for rd in rounds for c in rd["cut_list"]}
missing = [s for s in strokes if s not in first_of and not any(h["cuts_per_s"] > 25 for h in alog["hits"]
                                                              if h["round"] == s[0])]
# where cutting is 25 a second or slower every stroke's first chop is exactly on its frame; faster
# strokes are thinned evenly (audio_mix rule), covered by "AUDIO chops follow the cuts" above
# (a round that thins anywhere carries the thinning's phase across its passes, as in the original)
thinned = {h["round"] for h in alog["hits"] if h["cuts_per_s"] > 25}
late = [k for k, h in first_of.items() if k[0] not in thinned and abs(h["frame"] - k[1]) > 1e-3]
checks.append({"name": "RECUT chops on the cuts", "passed": max(off) < 0.5 / 48000 * 2 + 1e-4 and not missing and not late,
               "detail": f"{len(alog['hits'])} chops; every stroke in the unthinned rounds starts with a chop on its frame"
               if not missing and not late else f"{len(missing)} strokes without a chop, {len(late)} off their frame"})
# frame 0 shows the object: decode it and look at the middle of the picture
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-frames:v", "1", "-vf", "scale=108:192", "-f", "rawvideo",
                      "-pix_fmt", "gray", "-"], capture_output=True).stdout
im = np.frombuffer(raw, np.uint8).reshape(192, 108).astype(float)
mid = im[70:140, 20:88]
checks.append({"name": "RECUT frame 0 shows the object", "passed": mid.mean() > 25 and mid.std() > 10,
               "detail": f"middle of frame 0: brightness {mid.mean():.0f}, contrast {mid.std():.0f}"})
checks.append({"name": "RECUT audio length", "passed": abs(adur - secs) < 0.1, "detail": f"file {adur:.2f} s, picture {secs:.2f} s"})
for c in checks:
    c["passed"] = None if c["passed"] is None else bool(c["passed"])
passed = all(c["passed"] is not False for c in checks)
json.dump({"passed": passed, "checks": checks}, open(os.path.join(files, "qc_report.json"), "w"), indent=2)
label = {True: "PASS", False: "FAIL", None: "SKIP"}
text = "\n".join([f"QC report for {os.path.basename(mp4)} (re-cut): {'PASS' if passed else 'FAIL'}", ""] +
                 [f"{label[c['passed']]}  {c['name']}: {c['detail']}" for c in checks])
open(os.path.join(files, "qc_report.txt"), "w").write(text + "\n")
print(text, flush=True)
print(f"[qc_recut] {os.path.basename(mp4)}: {n} frames, {secs:.2f} s; qc {'PASS' if passed else 'FAIL'}", flush=True)
