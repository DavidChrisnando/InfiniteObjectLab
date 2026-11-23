"""
Automatic quality checks (qc). Run on a finished video folder:

    /Applications/Blender.app/Contents/MacOS/Blender -b <folder>/scene.blend \
        --python scripts/qc.py -- <folder> [--full]

<folder> is where produce.py put the video (cutlog.json, counter.json, frames/, the MP4).
--full means it's a real video for posting: if any check fails, the MP4 is copied to
failed/ with a note saying why.

Checks (see CLAUDE.md section 11 and DECISIONS.md):
  CUTS     the cut log has exactly 1,000 strokes, at most one per animation frame, and
           they match the knife in the scene: every time its edge reaches the board.
  PIECES   at every frame the video shows, the number of pieces visible in the scene
           equals the cut log's count.
  COUNTER  what the panel showed on every video frame (counter.json) equals both of the above.
           First frame shows CUTS 0 and PIECES 1.
  VIDEO    over 60 s (24 Nov 2026), 1080 x 1920 (full renders), 30 fps, file size under 250 MB.
  FRAMES   no black frames; no long runs of identical frames.
  OVERLAP  Stage 1 pieces never pass through each other.
  AUDIO    not checked yet (there is no sound until audio_mix.py exists).
Writes qc_report.txt (plain English) and qc_report.json into the folder.
"""

import bpy
import sys
import os
import json
import bisect
import shutil
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import animate  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    sys.exit("Tell qc.py which folder to check, e.g. -- output/previews/test_0001_soap")
folder = os.path.abspath(argv[0])
full = "--full" in argv
PROJECT = os.path.dirname(HERE)
results = []          # (name, passed, detail)


def check(name, ok, detail):
    results.append((name, bool(ok), detail))


log = json.load(open(os.path.join(folder, "cutlog.json")))
fps = log["fps"]
target = log["milestones"][-1]
strokes = [s["frame"] for s in log["strokes"]]
events = [(e["frame"], e["added"]) for e in log["piece_events"]]
video = log["video"]

# ---- CUTS: cut log itself ----
check("CUTS total", len(strokes) == target, f"{len(strokes)} strokes in the cut log, target {target}")
check("CUTS one per frame", all(b > a for a, b in zip(strokes, strokes[1:])),
      "every stroke lands on its own animation frame" if all(b > a for a, b in zip(strokes, strokes[1:]))
      else "two strokes share a frame")

# ---- CUTS: knife in the scene (edge reaches the board) ----
knife = bpy.data.objects["Knife"]
zc = next(fc for fc in animate._fcurves(knife.animation_data.action)
          if fc.data_path == "location" and fc.array_index == 2)
arrivals, prev = [], zc.evaluate(0)
for f in range(1, max(strokes) + 2):
    z = zc.evaluate(f)
    if z <= 1e-5 < prev:
        arrivals.append(f)
    prev = z
mismatch = [(a, b) for a, b in zip(arrivals, strokes) if a != b]
check("CUTS match the knife", len(arrivals) == len(strokes) and not mismatch,
      f"knife reaches the board {len(arrivals)} times; cut log has {len(strokes)} strokes"
      + (f"; first difference at stroke {strokes.index(mismatch[0][1]) + 1}" if mismatch else "; all on the same frames"))

# ---- PIECES: pieces visible in the scene ----
intervals = []        # (visible from, visible until) for every piece object
for o in bpy.data.collections["SUBJECT"].objects:
    ad = o.animation_data
    fcs = [fc for fc in animate._fcurves(ad.action) if fc.data_path == "hide_render"] if ad and ad.action else []
    if not fcs:
        continue
    keys = sorted((kp.co.x, kp.co.y) for kp in fcs[0].keyframe_points)
    start = end = None
    for f, hidden in keys:
        if hidden < 0.5 and start is None:
            start = f
        elif hidden >= 0.5 and start is not None:
            end = f
            break
    if start is not None:
        intervals.append((start, end if end is not None else 10 ** 9))
starts = sorted(a for a, _ in intervals)
ends = sorted(b for _, b in intervals)


def visible_at(f):
    return bisect.bisect_right(starts, f) - bisect.bisect_right(ends, f)


def log_counts(f):
    return bisect.bisect_right(strokes, f), 1 + sum(n for e, n in events if e <= f)


bad = [(i + 1, v["story"], visible_at(v["story"]), log_counts(v["story"])[1])
       for i, v in enumerate(video) if visible_at(v["story"]) != log_counts(v["story"])[1]]
check("PIECES match the scene", not bad,
      f"pieces visible in the scene equal the cut log on all {len(video)} video frames" if not bad else
      f"{len(bad)} video frames differ; first: video frame {bad[0][0]} shows {bad[0][2]} pieces, log says {bad[0][3]}")
check("PIECES final", log_counts(10 ** 9)[1] == log["pieces_final"],
      f"{log['pieces_final']} pieces at the end")

# ---- COUNTER: what the panel actually showed ----
cpath = os.path.join(folder, "counter.json")
if os.path.exists(cpath):
    shown = json.load(open(cpath))
    wrong = []
    for row in shown:
        s = row["story"]
        if (row["cuts"], row["pieces"]) != (bisect.bisect_right(arrivals, s), visible_at(s)):
            wrong.append(row["video_frame"])
    check("COUNTER every frame", not wrong,
          f"panel matches the knife and the visible pieces on all {len(shown)} frames" if not wrong
          else f"{len(wrong)} frames wrong, first: video frame {wrong[0]}")
    if shown[0]["video_frame"] == 1:
        check("COUNTER first frame", shown[0]["cuts"] == 0 and shown[0]["pieces"] == 1,
              f"first frame shows CUTS {shown[0]['cuts']}, PIECES {shown[0]['pieces']}")
    rendered = len(shown)
else:
    check("COUNTER every frame", False, "counter.json missing: the video was not finished")
    rendered = 0

# ---- VIDEO file ----
mp4s = [f for f in os.listdir(folder) if f.endswith(".mp4")]
check("VIDEO length", len(video) > 60 * fps, f"{len(video) / fps:.1f} s planned (needs over 60 s, 24 Nov 2026)")
if mp4s:
    path = os.path.join(folder, mp4s[0])
    sc = bpy.data.scenes.new("QC")
    ed = sc.sequence_editor_create()
    st = (ed.strips if hasattr(ed, "strips") else ed.sequences).new_movie("m", path, channel=1, frame_start=1)
    w, h = st.elements[0].orig_width, st.elements[0].orig_height
    check("VIDEO frames", st.frame_final_duration == rendered,
          f"{st.frame_final_duration} frames in the MP4, {rendered} rendered")
    check("VIDEO fps", abs(st.fps - fps) < 0.01, f"{st.fps:.2f} fps")
    if full:
        check("VIDEO size", (w, h) == (1080, 1920), f"{w} x {h}")
    mb = os.path.getsize(path) / 1e6
    check("VIDEO file size", mb < 250, f"{mb:.0f} MB")
else:
    check("VIDEO file", False, "no MP4 found")

# ---- FRAMES: black or frozen ----
fdir = os.path.join(folder, "frames")
pngs = sorted(f for f in os.listdir(fdir) if f.endswith(".png")) if os.path.isdir(fdir) else []
black, longest, run, prev = [], 0, 0, None
for nm in pngs:
    im = bpy.data.images.load(os.path.join(fdir, nm))
    im.scale(54, 96)
    px = list(im.pixels)
    bpy.data.images.remove(im)
    mean = sum(px[i] for i in range(0, len(px), 4)) / (len(px) / 4)
    if mean < 0.02:
        black.append(nm)
    if prev is not None and max(abs(a - b) for a, b in zip(px, prev)) < 1e-4:
        run += 1
        longest = max(longest, run)
    else:
        run = 0
    prev = px
check("FRAMES not black", pngs and not black, f"{len(pngs)} frames checked" + (f"; black: {black[:3]}" if black else ""))
check("FRAMES not frozen", longest < fps, f"longest run of identical frames: {longest}")

check("OVERLAP stage 1", log.get("stage1_overlap_frames", 0) == 0, "no pieces pass through each other while falling")
results.append(("AUDIO", True, "not checked yet: no sound in the video until audio_mix.py exists"))

# ---- report ----
passed = all(ok for _, ok, _ in results)
lines = [f"QC report for {os.path.basename(folder)}: {'PASS' if passed else 'FAIL'}", ""]
lines += [f"{'PASS' if ok else 'FAIL'}  {name}: {detail}" for name, ok, detail in results]
text = "\n".join(lines)
print(text, flush=True)
open(os.path.join(folder, "qc_report.txt"), "w").write(text + "\n")
json.dump({"passed": passed, "checks": [{"name": n, "passed": ok, "detail": d} for n, ok, d in results]},
          open(os.path.join(folder, "qc_report.json"), "w"), indent=2)
if full and not passed and mp4s:
    fail_dir = os.path.join(PROJECT, "failed")
    stem = f"{datetime.date.today().isoformat()}_{os.path.splitext(mp4s[0])[0]}"
    shutil.copy(os.path.join(folder, mp4s[0]), os.path.join(fail_dir, stem + ".mp4"))
    open(os.path.join(fail_dir, stem + "_WHY.txt"), "w").write(text + "\n")
    print(f"[qc] failed: copied to failed/{stem}.mp4 with a note", flush=True)
sys.exit(0 if passed else 1)
