"""
Short edit of a finished video (24 Nov 2026 test, ffmpeg and Blender's Python only, no Blender):
each round is sped up by its own factor (picture: frames dropped, never blended, so every shown
frame is a real rendered frame), and the soundtrack is rebuilt from the video's audio log: every
original hit (same file, same pitch, same volume) is placed at its new time, so chops and slices
land on their new frames at their original pitch. Then mastered like every video and checked.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/short_edit.py \
        output/2026-11-23/006_lime_vs_1000_cuts.mp4 output/tests/short_edit/006_lime_short.mp4 \
        --speeds 2.4,2.375,2.0,1.5,1,1
Recipes are not changed. qc here: frames, fps, size, black/frozen frames, every hit placed and
inside the video, loudness and true peak (no 60 s length rule).
"""
import os
import sys
import json
import math
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix as A   # noqa: E402

FPS = 30


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def main():
    a = sys.argv[1:]
    src, out = os.path.abspath(a[0]), os.path.abspath(a[1])
    speeds = [float(s) for s in a[a.index("--speeds") + 1].split(",")]
    files = os.path.splitext(src)[0] + "_files"
    rounds = json.load(open(os.path.join(files, "cutlog.json")))["rounds"]
    alog = json.load(open(os.path.join(files, "audio_log.json")))
    n_src = int(run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                     "stream=nb_read_frames", "-of", "csv=p=0", src], text=True).stdout.strip())
    # segments in source time (s): one per round, the last one to the end of the video
    segs = []
    for i, rd in enumerate(rounds):
        t0 = (rd["start"] - 1) / FPS
        t1 = (rd["end"] / FPS) if i < len(rounds) - 1 else n_src / FPS
        segs.append((t0, min(t1, n_src / FPS), speeds[i]))
    # time map: source time -> new time
    starts, acc = [], 0.0
    for t0, t1, k in segs:
        starts.append(acc)
        acc += (t1 - t0) / k
    total = acc

    def remap(t):
        for (t0, t1, k), s in zip(segs, starts):
            if t0 <= t < t1 + 1e-9:
                return s + (t - t0) / k
        return total

    # ---- picture: per segment trim + speed-up (frames dropped to 30 fps), then joined
    parts = []
    for i, (t0, t1, k) in enumerate(segs):
        parts.append(f"[0:v]trim=start={t0:.6f}:end={t1:.6f},setpts=(PTS-STARTPTS)/{k},fps={FPS}[v{i}]")
    vf = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    out_files = os.path.splitext(out)[0] + "_files"
    os.makedirs(out_files, exist_ok=True)

    # ---- sound: every original hit at its new time, original file, pitch and volume
    lib = A.library()
    by_name = {os.path.basename(p): p for fam in lib.values() for p in fam}
    cache = {}
    n_out = int(round(total * FPS))
    x = np.zeros(int(math.ceil(total * A.SR)) + A.SR)
    short = int(A.SHORT_MS / 1000 * A.SR)
    fade = np.linspace(1.0, 0.0, int(A.SHORT_FADE_MS / 1000 * A.SR))
    hits_new = []
    for h in alog["hits"]:
        path = by_name[h["file"]]
        if path not in cache:
            cache[path] = A.load(path)
        srcw = cache[path]
        m = max(1, int(len(srcw) / h["pitch"]))
        hit = np.interp(np.arange(m) * h["pitch"], np.arange(len(srcw)), srcw) * h["volume"]
        if h.get("short") and m > short:
            hit = hit[:short].copy()
            hit[-len(fade):] *= fade
        t_new = remap(h["time_s"])
        s0 = int(round(t_new * A.SR))
        seg = hit[:len(x) - s0]
        x[s0:s0 + len(seg)] += seg
        hits_new.append({**h, "time_s": round(s0 / A.SR, 5), "time_src_s": h["time_s"]})
    dry = x[:int(round(total * A.SR))]
    wet, stats = A.master(dry)
    wav = os.path.join(out_files, "soundtrack.wav")
    A.write_wav(wav, wet)
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", wav, "-filter_complex", vf, "-map", "[v]", "-map", "1:a:0",
         "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-g", "18", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
         "-t", f"{total:.4f}", "-movflags", "+faststart", out])

    # ---- qc (no 60 s rule)
    res = []
    add = lambda name, ok, d: res.append((name, bool(ok), d))
    n = int(run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                 "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", out], text=True).stdout.strip().split(",")[-1])
    info = run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                "-of", "csv=p=0", out], text=True).stdout.strip().split(",")
    add("VIDEO frames", abs(n - n_out) <= 1, f"{n} frames ({n / FPS:.2f} s), planned {n_out}")
    add("VIDEO fps", info[2] == "30/1", f"{info[2]}")
    add("VIDEO size", info[:2] == ["1080", "1920"], f"{info[0]} x {info[1]}")
    raw = run(["ffmpeg", "-v", "error", "-i", out, "-vf", "scale=54:96", "-f", "rawvideo", "-pix_fmt", "gray", "-"]).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 96, 54).astype(float)
    black = int((fr.mean(axis=(1, 2)) < 5).sum())
    same = np.abs(np.diff(fr, axis=0)).max(axis=(1, 2)) < 1
    longest = run_ = 0
    for s in same[:-30]:                       # the final 1 s hold is allowed
        run_ = run_ + 1 if s else 0
        longest = max(longest, run_)
    add("FRAMES not black", black == 0, f"{len(fr)} frames checked, {black} black")
    add("FRAMES not frozen", longest < 30, f"longest still run {longest} frames before the end hold")
    inside = all(0 <= h["time_s"] < total for h in hits_new)
    add("AUDIO every hit placed", len(hits_new) == len(alog["hits"]) and inside,
        f"{len(hits_new)} of {len(alog['hits'])} hits, all inside the video")
    order = all(b["time_s"] >= a_["time_s"] for a_, b in zip(hits_new, hits_new[1:]))
    add("AUDIO hits keep their order", order, "every hit after the one before it")
    L, tp = A.lufs(wet), A.true_peak_db(wet)
    add("AUDIO loudness", abs(L - A.TARGET_LUFS) <= 1.0, f"{L:.1f} LUFS (target {A.TARGET_LUFS:.0f})")
    add("AUDIO true peak", tp <= A.CEILING_DBTP + 0.05, f"{tp:.2f} dBTP (limit {A.CEILING_DBTP:.0f})")
    passed = all(ok for _, ok, _ in res)
    seg_txt = "; ".join(f"round {i + 1}: {(t1 - t0):.1f} s -> {(t1 - t0) / k:.1f} s (x{k:g})"
                        for i, (t0, t1, k) in enumerate(segs))
    lines = [f"QC report for {os.path.basename(out)}: {'PASS' if passed else 'FAIL'}", "",
             f"length {total:.2f} s ({seg_txt})", ""] + [f"{'PASS' if ok else 'FAIL'}  {nm}: {d}" for nm, ok, d in res]
    open(os.path.join(out_files, "qc_report.txt"), "w").write("\n".join(lines) + "\n")
    json.dump({"hits": hits_new, **stats, "segments": segs}, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)
    os.remove(wav)
    print("\n".join(lines))


main()
