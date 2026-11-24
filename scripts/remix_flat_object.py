"""
Object flat-cut sound (25 Nov 2026, your call; #008 tomato first). Audio only: the picture is
copied (ffmpeg -c:v copy), no Blender.

The video's soundtrack is rebuilt exactly as it is (audio_mix.build, same seed: the same v4 chops
and ticks on the lengthwise and cross cuts), but every flat (horizontal) cut gets the object's own
slice sound instead of slice_only, with no board tock:
  * the take is trimmed to its onset (5 ms before it), so the hit lands on the cut frame;
  * it sits UNDER_DB (3.5 dB) under the chops, measured with the K-weighted 25 ms energy used for
    the flat-cut level checks, varied per cut by +-1.5 dB and pitch +-3%;
  * in the fast rounds it is cut short (60 ms, faded), like the short ticks, so it never smears;
  * across rounds 5 and 6 it crossfades into the usual slice_only (fully slice_only at the end).
Mastered like every video (-15 LUFS, -1 dBTP).

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/remix_flat_object.py \
        output/2026-11-24/008_tomato_vs_1000_cuts.mp4 library/sounds/objects/tomato/flat_slice_take4.wav \
        output/2026-11-24/008_tomato_vs_1000_cuts_new.mp4
Then qc: Blender -b --factory-startup --python scripts/qc_remix.py -- <orig>_files <new>.mp4
"""
import os
import sys
import json
import math
import random
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix as A   # noqa: E402

FPS = 30
UNDER_DB = 3.5
VARY_DB = 1.5
PITCH = 0.03
SHORT_MS = 60


def k25(x):
    y = A._k_weight(x)[: int(0.025 * A.SR)]
    return 10 * math.log10(np.mean(y * y) + 1e-20)


def trim_onset(x):
    env = np.convolve(np.abs(x), np.ones(int(A.SR * 0.003)) / (A.SR * 0.003), "same")
    on = int(np.argmax(env > env.max() * 0.2))
    return x[max(0, on - int(0.005 * A.SR)):]


def main():
    src_mp4, take, out_mp4 = (os.path.abspath(p) for p in sys.argv[1:4])
    files = os.path.splitext(src_mp4)[0] + "_files"
    rounds = json.load(open(os.path.join(files, "cutlog.json")))["rounds"]
    n_frames = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                                   "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src_mp4],
                                  capture_output=True, text=True).stdout.strip())
    # the same mix twice (same seed, so every random draw is identical): with and without the
    # slice_only flat cuts; the difference is the slice_only layer alone
    dry_a, alog = A.build(rounds, FPS, 1, n_frames)
    keep = A.FLAT_GAIN[A.DEFAULT_FLAT]
    A.FLAT_GAIN[A.DEFAULT_FLAT] = 0.0
    dry_b, _ = A.build(rounds, FPS, 1, n_frames)
    A.FLAT_GAIN[A.DEFAULT_FLAT] = keep
    slice_only = dry_a - dry_b
    # crossfade weight for the object sound: 1 up to round 5, down to 0 at the end of round 6
    n = len(rounds)
    t0 = (rounds[n - 2]["start"] - 1) / FPS
    t1 = rounds[n - 1]["end"] / FPS
    def w(t):
        return 1.0 if t <= t0 else max(0.0, 1 - (t - t0) / (t1 - t0))
    ts = np.arange(len(dry_b)) / A.SR
    wv = np.clip(1 - (ts - t0) / (t1 - t0), 0, 1)
    x = dry_b + slice_only * (1 - wv)
    lib = A.library()
    chop_db = float(np.median([k25(trim_onset(A.load(p))) for p in lib[A.SLOW] + lib[A.FAST]]))
    src = trim_onset(A.load(take))
    base = 10 ** ((chop_db - UNDER_DB - k25(src)) / 20)
    short = int(SHORT_MS / 1000 * A.SR)

    def place(offset):
        """The object hits on top of the chop mix, with a per-round level correction (dB)."""
        y = x.copy()
        rnd = random.Random(23)
        placed = 0
        for h in alog["hits"]:
            if h["kind"] != "H":
                continue
            g_w = w(h["time_s"])
            pitch = 1 + rnd.uniform(-PITCH, PITCH)
            vary = rnd.uniform(-VARY_DB, VARY_DB)
            h.update(family="object_flat", file=os.path.basename(take), object_pitch=round(pitch, 4),
                     object_vary_db=round(vary, 2), object_weight=round(g_w, 3))
            if g_w <= 0:
                continue
            m = max(1, int(len(src) / pitch))
            seg = np.interp(np.arange(m) * pitch, np.arange(len(src)), src)
            if h["short"]:
                seg = seg[:short].copy()
                fo = int(0.015 * A.SR)
                seg[-fo:] *= np.linspace(1, 0, fo)
            s0 = int(round(h["time_s"] * A.SR))
            seg = seg[: max(0, len(y) - s0)] * base * 10 ** ((vary + offset.get(h["round"], 0.0)) / 20) * g_w
            y[s0:s0 + len(seg)] += seg
            placed += 1
        return y, placed

    def under(wet):
        """Per round: how far the flat cuts sit under the chops in the mastered mix (median dB)."""
        k = A._k_weight(wet)
        n25 = int(0.025 * A.SR)
        lv = {}
        for h in alog["hits"]:
            if h["kind"] == "H" and h.get("object_weight", 1) < 0.5:
                continue                      # mostly slice_only already: not this sound's level
            s0 = int(round(h["time_s"] * A.SR))
            seg = k[s0:s0 + n25]
            lv.setdefault((h["round"], h["kind"] == "H"), []).append(10 * math.log10(np.mean(seg * seg) + 1e-20))
        return {r: float(np.median(lv[(r, False)]) - np.median(lv[(r, True)]))
                for r in {rr for rr, _ in lv} if (r, True) in lv and (r, False) in lv}

    offset = {}
    for _ in range(3):                         # measure, correct each round, again
        y, placed = place(offset)
        wet, stats = A.master(y)
        u = under(wet)
        offset = {r: offset.get(r, 0.0) + (u[r] - UNDER_DB) for r in u}
    alog["flat_object_under_db"] = {str(r): round(v, 2) for r, v in sorted(u.items())}
    x = y
    alog["flat_family"] = "object_flat"
    alog["flat_object"] = {"take": os.path.relpath(take, A.PROJECT), "under_chop_db": UNDER_DB,
                           "vary_db": VARY_DB, "pitch": PITCH, "crossfade_s": [round(t0, 2), round(t1, 2)],
                           "placed": placed}
    alog.update(stats)
    out_files = os.path.splitext(out_mp4)[0] + "_files"
    os.makedirs(out_files, exist_ok=True)
    wav = os.path.join(out_files, "soundtrack.wav")
    A.write_wav(wav, wet)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src_mp4, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", out_mp4], check=True)
    os.remove(wav)
    alog["no_scrape"] = False
    alog["kept_frames"] = n_frames
    json.dump(alog, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)
    print(f"[remix_flat_object] {placed} flat cuts with {os.path.basename(take)} "
          f"({UNDER_DB} dB under the chops); {stats['lufs']} LUFS, true peak {stats['true_peak_dbtp']} dBTP; "
          f"saved {out_mp4}", flush=True)


main()
