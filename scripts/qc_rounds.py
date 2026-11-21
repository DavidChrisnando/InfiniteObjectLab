"""
Automatic quality checks for the round format (six rounds) (called by rounds.py after export,
while the frame images still exist). Writes qc_report.txt and qc_report.json.

  CUTS     each round has exactly its planned number of cuts, and the knife in the
           scene completes a cut (edge reaches the board, or comes out of the far side
           for horizontal cuts) on exactly the frames in the cut log.
  COUNTER  on every frame the counter shows the cut log's CUTS and CUBES, both start at
           0 in every round, CUBES uses the approximately sign only from 10,000.
  CUBES    rounds made of real pieces: the final CUBES equals the number of real pieces.
  VIDEO    frame count, fps, 1080 x 1920 for full renders, file size; total length
           over 62 s and at most 75 s, only when all six rounds are in the video.
  FRAMES   no black frames; no frozen run longer than 1 s, except the final hold
           of the powder round (up to 3 s).
  AUDIO    once there are sounds: a cut sound starts on every knife stroke, no clipping,
           average level in range (audio_mix.check).
"""

import bpy
import os
import json
import shutil
import datetime

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check(out_dir, rounds, rows, hits, frames_dir, first, last, mp4, full, audio_log=None, whole_video=None):
    import rounds_plan
    res = []

    def add(name, ok, detail):
        res.append((name, bool(ok), detail))

    planned = [c["frame"] for rd in rounds for c in rd["cut_list"]]
    for rd in rounds:
        add(f"CUTS round {rd['round']}", len(rd["cut_list"]) == rd["cuts"],
            f"{len(rd['cut_list'])} cuts planned, target {rd['cuts']}")
    add("CUTS match the knife", hits == planned,
        f"knife completes {len(hits)} cuts, cut log has {len(planned)}"
        + ("; all on the same frames" if hits == planned else ""))
    wrong = []
    for row in rows[first - 1:last]:
        rd = next(r for r in rounds if r["round"] == row["round"])
        kc = sum(1 for h in hits if rd["start"] <= h <= row["frame"])
        _, cubes = rounds_plan.counts_at(rd, row["frame"])
        if (row["cuts"], row["cubes"]) != (kc, cubes) or row["cubes_text"] != rounds_plan.cubes_text(cubes):
            wrong.append(row["frame"])
    add("COUNTER every frame", not wrong,
        f"CUTS and CUBES match the knife and the cut log on all {last - first + 1} frames"
        if not wrong else f"{len(wrong)} frames wrong, first: frame {wrong[0]}")
    starts = [rows[rd["start"] - 1] for rd in rounds if first <= rd["start"] <= last]
    add("COUNTER resets", all(s["cuts"] == 0 and s["cubes"] == 0 for s in starts),
        f"{len(starts)} round starts show CUTS 0 and CUBES 0")
    for rd in rounds:
        if "real_pieces" in rd:
            add(f"CUBES round {rd['round']}", rd["cubes_final"] == rd["real_pieces"],
                f"counter ends at {rd['cubes_final']:,}; {rd['real_pieces']:,} real cubes on screen")

    sc = bpy.data.scenes.new("QC")
    ed = sc.sequence_editor_create()
    st = (ed.strips if hasattr(ed, "strips") else ed.sequences).new_movie("m", mp4, channel=1, frame_start=1)
    w, h = st.elements[0].orig_width, st.elements[0].orig_height
    add("VIDEO frames", st.frame_final_duration == last - first + 1,
        f"{st.frame_final_duration} frames in the MP4, {last - first + 1} rendered")
    add("VIDEO fps", abs(st.fps - 30) < 0.01, f"{st.fps:.2f} fps")
    if full:
        add("VIDEO size", (w, h) == (1080, 1920), f"{w} x {h}")
    mb = os.path.getsize(mp4) / 1e6
    add("VIDEO file size", mb < 250, f"{mb:.0f} MB")
    if whole_video is None:
        whole_video = len(rounds) == 6
    if whole_video and (first, last) == (1, rounds[-1]["end"]):
        secs = (last - first + 1) / 30
        # six rounds (10 to 1,000 cuts): about 70 s, and always over 62 s (DECISIONS.md, 21 Nov 2026)
        add("VIDEO length", 62 < secs <= 75, f"{secs:.1f} s (needs over 62 s, at most 75)")
    else:
        res.append(("VIDEO length", True, f"not checked: test of rounds {[r['round'] for r in rounds]} only"))

    pngs = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    black, runs, run, prev = [], [], 0, None
    for nm in pngs:
        im = bpy.data.images.load(os.path.join(frames_dir, nm))
        im.scale(54, 96)
        px = list(im.pixels)
        bpy.data.images.remove(im)
        if sum(px[i] for i in range(0, len(px), 4)) / (len(px) / 4) < 0.02:
            black.append(nm)
        if prev is not None and max(abs(a - b) for a, b in zip(px, prev)) < 1e-4:
            run += 1
        else:
            if run:
                runs.append((run, nm))
            run = 0
        prev = px
    if run:
        runs.append((run, "end"))
    end_hold = int(3 * 30) if rounds[-1].get("look") == "powder" else 30
    longest = max([r for r, _ in runs[:-1]] + [0])
    last_run = runs[-1][0] if runs and runs[-1][1] == "end" else 0
    add("FRAMES not black", pngs and not black, f"{len(pngs)} frames checked")
    add("FRAMES not frozen", longest < 30 and last_run < end_hold,
        f"longest still run {longest} frames; still at the end {last_run} frames")
    import audio_mix
    res += audio_mix.check(audio_log, [rd for rd in rounds if rd["start"] <= last and rd["end"] >= first], mp4,
                           window=(first, last))

    res = [(n, bool(ok), str(d)) for n, ok, d in res]   # numpy True/False -> plain, so JSON can save them
    passed = all(ok for _, ok, _ in res)
    lines = [f"QC report for {os.path.basename(out_dir)}: {'PASS' if passed else 'FAIL'}", ""]
    lines += [f"{'PASS' if ok else 'FAIL'}  {n}: {d}" for n, ok, d in res]
    text = "\n".join(lines)
    print(text, flush=True)
    open(os.path.join(out_dir, "qc_report.txt"), "w").write(text + "\n")
    json.dump({"passed": passed, "checks": [{"name": n, "passed": ok, "detail": d} for n, ok, d in res]},
              open(os.path.join(out_dir, "qc_report.json"), "w"), indent=2)
    if full and not passed:
        stem = f"{datetime.date.today().isoformat()}_{os.path.splitext(os.path.basename(mp4))[0]}"
        shutil.copy(mp4, os.path.join(PROJECT, "failed", stem + ".mp4"))
        open(os.path.join(PROJECT, "failed", stem + "_WHY.txt"), "w").write(text + "\n")
    return {"passed": passed}
