"""
Object sound layer test (24 Nov 2026, your idea; #012 watermelon first). Audio only: no Blender,
the picture is copied (ffmpeg -c:v copy), the finished video is never changed.

For each take, the video's soundtrack is rebuilt exactly as it is now (audio_mix.build, same seed:
the same chops, ticks and slice_only flat cuts), then a short object sound is laid under every cut:
  * the take is trimmed to its onset (5 ms before it), so its hit lands with the chop;
  * it sits LAYER_DB (about 7 dB) under the chop, measured with the same K-weighted 25 ms
    energy as the flat-cut level checks, with a little variation per cut (+-1.5 dB, pitch +-6%);
  * in the fast rounds it is cut short with the chop (a crisp tick), so it never smears;
  * it fades out across rounds 5 and 6: full up to round 5, down to 40% by the end of round 5,
    and to nothing by the middle of round 6 (powder doesn't crunch).
Then the same mastering as every video (-15 LUFS, -1 dBTP). Clips: round 3, round 5 and the ending
(last 6 s), one set per take plus a "ref" set with no layer, in the output folder.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/object_layer_test.py \
        output/2026-11-24/012_watermelon_vs_1000_cuts.mp4 library/sounds/objects/watermelon \
        output/tests/object_sound/watermelon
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
LAYER_DB = -7.0
VARY_DB = 1.5
PITCH = 0.06
LAYER_MS = 160          # longest the layer rings under a slow chop
SHORT_LAYER_MS = 45     # under a short tick in the fast rounds


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def k25(x):
    """K-weighted energy (dB) of the first 25 ms after the onset: the loudness of the hit itself."""
    y = A._k_weight(x)[: int(0.025 * A.SR)]
    return 10 * math.log10(np.mean(y * y) + 1e-20)


def trim_onset(x):
    env = np.convolve(np.abs(x), np.ones(int(A.SR * 0.003)) / (A.SR * 0.003), "same")
    on = int(np.argmax(env > env.max() * 0.2))
    return x[max(0, on - int(0.005 * A.SR)):]


def fade_factor(rd, rounds, t_frame):
    """1 up to round 5; round 5: 1 -> 0.4; round 6: 0.4 -> 0 by its middle."""
    n = len(rounds)
    r = rd["round"]
    if r < n - 1:
        return 1.0
    u = (t_frame - rd["start"]) / max(1, rd["end"] - rd["start"])
    if r == n - 1:
        return 1.0 - 0.6 * u
    return max(0.0, 0.4 * (1 - 2 * u))


def main():
    mp4, take_dir, out_dir = (os.path.abspath(p) for p in sys.argv[1:4])
    files = os.path.splitext(mp4)[0] + "_files"
    rounds = json.load(open(os.path.join(files, "cutlog.json")))["rounds"]
    n_src = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                                "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout.strip())
    n_frames = n_src
    os.makedirs(out_dir, exist_ok=True)
    takes = sorted(f for f in os.listdir(take_dir) if f.lower().endswith(A.EXTS))
    dry, alog = A.build(rounds, FPS, 1, n_frames)
    # the chop's own level, from the files actually used (median over the library's chop files)
    lib = A.library()
    chop_db = float(np.median([k25(trim_onset(A.load(p))) for p in lib[A.SLOW] + lib[A.FAST]]))
    by_round = {rd["round"]: rd for rd in rounds}
    clips = {"round3": ((by_round[3]["start"] - 1) / FPS, by_round[3]["end"] / FPS),
             "round5": ((by_round[5]["start"] - 1) / FPS, by_round[5]["end"] / FPS),
             "ending": (n_frames / FPS - 6.0, n_frames / FPS)}
    report = []
    for name in ["ref"] + takes:
        x = dry.copy()
        info = {"take": name}
        if name != "ref":
            src = trim_onset(A.load(os.path.join(take_dir, name)))
            base = 10 ** ((chop_db + LAYER_DB - k25(src)) / 20)     # take gain for -7 dB under the chop
            rnd = random.Random(11)
            n_long, n_short = int(LAYER_MS / 1000 * A.SR), int(SHORT_LAYER_MS / 1000 * A.SR)
            placed = 0
            for h in alog["hits"]:
                rd = by_round[h["round"]]
                ff = fade_factor(rd, rounds, h["frame"])
                if ff <= 0:
                    continue
                pitch = 1 + rnd.uniform(-PITCH, PITCH)
                m = max(1, int(len(src) / pitch))
                seg = np.interp(np.arange(m) * pitch, np.arange(len(src)), src)
                L = n_short if h["short"] else n_long
                seg = seg[:L].copy()
                fo = min(len(seg), int(0.03 * A.SR) if not h["short"] else int(0.012 * A.SR))
                seg[-fo:] *= np.linspace(1, 0, fo)
                g = base * 10 ** (rnd.uniform(-VARY_DB, VARY_DB) / 20) * ff * h["volume"]
                s0 = int(round(h["time_s"] * A.SR))
                seg = seg[: max(0, len(x) - s0)] * g
                x[s0:s0 + len(seg)] += seg
                placed += 1
            info.update(layer_hits=placed, layer_db_under_chop=-LAYER_DB)
        wet, stats = A.master(x)
        info.update(lufs=stats["lufs"], true_peak_dbtp=stats["true_peak_dbtp"])
        stem = os.path.splitext(name)[0]
        wav = os.path.join(out_dir, f"_{stem}.wav")
        full = os.path.join(out_dir, f"_{stem}_full.mp4")
        A.write_wav(wav, wet)
        run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", full])
        for cname, (t0, t1) in clips.items():
            cp = os.path.join(out_dir, f"{cname}_{stem}.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-i", full, "-t", f"{t1 - t0:.3f}",
                 "-c", "copy", "-avoid_negative_ts", "make_zero", cp])
        os.remove(wav)
        os.remove(full)
        report.append(info)
        print(f"[object_layer_test] {info}", flush=True)
    json.dump({"video": mp4, "chop_k25_db": round(chop_db, 2), "clips_s": clips, "takes": report},
              open(os.path.join(out_dir, "object_layer_test.json"), "w"), indent=1)


main()
