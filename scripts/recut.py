"""
Re-cut of a finished v4 video (28 Nov 2026, STRATEGY.md part 2): a faster-paced version made
from the existing MP4 with ffmpeg, no Blender render. The original is never touched.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/recut.py \
        output/2026-11-24/011_egg_vs_1000_cuts.mp4

What changes (from the video's own cut log, <video>_files/cutlog.json):
  * the start is trimmed so the first cut lands on frame 2 (frames 0-3 allowed)
  * rounds 1 and 2 (10 and 25 cuts) play 1.5x faster (every third frame dropped)
  * the idle time between rounds goes: each round is kept from LEAD frames before its first
    cut to SETTLE frames (0.3 s) after its heap has landed (collapse_start + collapse_frames);
    the last round is kept to its end (its 1 s end hold)
  * if that would make the video shorter than MIN_S (61 s), the settle is lengthened first
    (up to the round's whole hold), then round 2's speed-up is reduced, until it is over 61 s

The picture: every output frame is one original frame (an exact frame map, decoded and
re-encoded once, x264 CRF 16). Cuts, knife hits and the counter rows are moved with the same
map, so a cut lands on the first output frame that shows it; the soundtrack is rebuilt from
the moved cut log with audio_mix.py (same v4 chops, slice_only on flat cuts, same mastering).

Writes <video>_recut.mp4, <video>_recut_cover.jpg (frame 0) and <video>_recut_files/
(cutlog.json, counter.json, frame_map.json, soundtrack.wav, audio_log.json). qc: qc_recut.py.
"""
import os
import sys
import json
import copy
import math
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix as A   # noqa: E402

FPS, W, H = 30, 1080, 1920
MIN_S = 61.0
LEAD_FIRST = 2       # output frame (0-based) of the first cut of the video
LEAD = 6             # original frames kept before the first cut of the other rounds
SETTLE = 9           # 0.3 s after the heap has landed
SPEED = {1: 1.5, 2: 1.5}


def segments(rounds, settle, speed):
    """[(round, first original frame, last original frame, speed)], frames 1-based."""
    out = []
    for i, rd in enumerate(rounds):
        f0 = rd["cut_list"][0]["frame"]
        s = speed.get(rd["round"], 1.0)
        if i == 0:
            a = f0 - int(math.floor(LEAD_FIRST * s))          # the first cut on output frame LEAD_FIRST
        else:
            a = max(rd["start"], f0 - LEAD)
        if i == len(rounds) - 1:
            b = rd["end"]
        else:
            b = min(rd["end"], rd["collapse_start"] + rd["collapse_frames"] + settle)
        out.append((rd["round"], a, b, s))
    return out


def frame_map(segs):
    """src[j] = the original frame (1-based) shown on output frame j (0-based)."""
    src = []
    for _, a, b, s in segs:
        j = 0
        while True:
            f = a + int(math.floor(j * s + 1e-9))
            if f > b:
                break
            src.append(f)
            j += 1
    return src


def plan_map(rounds):
    settle, speed = SETTLE, dict(SPEED)
    while True:
        segs = segments(rounds, settle, speed)
        src = frame_map(segs)
        if len(src) / FPS > MIN_S:
            return segs, src, settle, speed
        holds = [rd["end"] - (rd["collapse_start"] + rd["collapse_frames"]) for rd in rounds[:-1]]
        if settle < max(holds):
            settle += 3
        elif speed.get(2, 1.0) > 1.0:
            speed[2] = round(speed[2] - 0.05, 2)
            settle = SETTLE
        elif speed.get(1, 1.0) > 1.0:
            speed[1] = round(speed[1] - 0.05, 2)
        else:
            return segs, src, settle, speed


def main():
    mp4 = os.path.abspath(sys.argv[1])
    stem = os.path.splitext(mp4)[0]
    files = stem + "_files"
    out_mp4 = stem + "_recut.mp4"
    out_files = stem + "_recut_files"
    os.makedirs(out_files, exist_ok=True)
    log = json.load(open(os.path.join(files, "cutlog.json")))
    rows = json.load(open(os.path.join(files, "counter.json")))
    rounds = log["rounds"]
    segs, src, settle, speed = plan_map(rounds)
    N = len(src)
    first_out = {}                          # original frame -> first output frame (1-based) at or after it
    k = 0
    for f in range(1, rounds[-1]["end"] + 1):
        while k < N and src[k] < f:
            k += 1
        first_out[f] = k + 1 if k < N else None

    def mv(f):
        g = first_out.get(int(f))
        if g is None:
            raise SystemExit(f"recut: original frame {f} falls outside the re-cut")
        return g

    seg_of = {}
    new_rounds = []
    j0 = 0
    for (r, a, b, s), rd in zip(segs, rounds):
        n = sum(1 for f in src if a <= f <= b)
        nr = copy.deepcopy(rd)
        nr["start"], nr["end"] = j0 + 1, j0 + n
        for c in nr["cut_list"]:
            c["frame_original"] = c["frame"]
            c["frame"] = mv(c["frame"])
        for key in ("collapse_start", "fall_start"):
            if key in nr and a <= nr[key] <= b:
                nr[key] = mv(nr[key])
        nr["collapse_frames"] = int(round(rd["collapse_frames"] / s))
        nr["recut"] = {"original_frames": [a, b], "speed": s}
        new_rounds.append(nr)
        seg_of[r] = (a, b)
        j0 += n
    new_hits = [mv(h) for h in log["knife_hits"]]
    new_rows = []
    for j, f in enumerate(src):
        row = dict(rows[f - 1])
        row["frame_original"] = f
        row["frame"] = j + 1
        new_rows.append(row)
    new_log = dict(log, rounds=new_rounds, knife_hits=new_hits,
                   recut={"source": os.path.basename(mp4), "settle": settle, "speed": speed,
                          "frames": N, "seconds": round(N / FPS, 3)})
    json.dump(new_log, open(os.path.join(out_files, "cutlog.json"), "w"), indent=1)
    json.dump(new_rows, open(os.path.join(out_files, "counter.json"), "w"))
    json.dump({"src_frame_1based": src, "segments": segs}, open(os.path.join(out_files, "frame_map.json"), "w"))

    # sound: rebuilt from the moved cut log, the same rules as a full render
    dry, alog = A.build(new_rounds, FPS, 1, N)
    wet, stats = A.master(dry)
    alog.update(stats)
    wav = os.path.join(out_files, "soundtrack.wav")
    A.write_wav(wav, wet)
    alog["soundtrack"] = wav
    alog["dry_lufs"] = round(A.lufs(dry), 2)
    json.dump(alog, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)

    # picture: decode once, keep the mapped frames, encode once
    fsz = W * H * 3 // 2                     # yuv420p
    dec = subprocess.Popen(["nice", "-n", "10", "ffmpeg", "-v", "error", "-i", mp4, "-map", "0:v:0",
                            "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["nice", "-n", "10", "ffmpeg", "-y", "-v", "error",
                            "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-profile:v", "high",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "30",
                            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                            "-t", f"{N / FPS:.4f}", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    want = {}
    for j, f in enumerate(src):
        want.setdefault(f, 0)
        want[f] += 1
    f = 0
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        f += 1
        for _ in range(want.get(f, 0)):
            enc.stdin.write(buf)
        if f >= src[-1]:
            break
    dec.stdout.close()
    dec.kill()
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("recut: the encode failed")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out_mp4, "-frames:v", "1", "-q:v", "2",
                    stem + "_recut_cover.jpg"], check=True)
    print(f"[recut] {os.path.basename(out_mp4)}: {N} frames = {N / FPS:.2f} s (settle {settle}, speed {speed}); "
          f"first cut on frame {new_rounds[0]['cut_list'][0]['frame'] - 1} (0-based); "
          f"{len(alog['hits'])} chops, {stats['lufs']} LUFS, {stats['true_peak_dbtp']} dBTP", flush=True)


if __name__ == "__main__":
    main()
