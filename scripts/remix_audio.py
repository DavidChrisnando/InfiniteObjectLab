"""
New soundtrack for a finished video, audio only (24 Nov 2026): no Blender, and the picture is
copied untouched (ffmpeg -c:v copy), so it never changes or loses quality.

Builds the soundtrack from the video's cut log with the current audio_mix.py (same mix and
mastering as a full render), writes soundtrack.wav and audio_log.json into <out>_files/, and
puts the new sound under the original picture. Optionally cuts test clips (also -c copy; a
clip starts on the keyframe at or just before the time asked for, about every 0.6 s) and
measures how loud the flat-cut hits are in each.

--no-scrape (24 Nov 2026, your call: no end scrape from #005 onwards): the video is cut at the
frame where the scrape starts (from the plan), its last frame is held for 1 s
(ffmpeg tpad=stop_mode=clone:stop_duration=1), the scrape sound is dropped and the last chops
ring out into the hold. The hold is a video filter, so the picture is encoded once more
(x264 CRF 14, visually lossless) instead of copied.

Runs with Blender's own Python (numpy) and ffmpeg; Blender itself is not opened:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/remix_audio.py \
        output/2026-11-23/005_onion_vs_1000_cuts_files output/2026-11-23/005_onion_vs_1000_cuts.mp4 \
        output/tests/flat_slice_only/005_onion_remix.mp4 --clips round3=18.8-24.8,round5=42.8-49.8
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
import rounds_plan      # noqa: E402

FPS = 30


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def probe_start(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                          "stream=start_time", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def hit_levels(y, hits, t0, t1, kind="H"):
    """K-weighted level (dB) of each hit of this kind between t0 and t1 s: the energy of its first
    25 ms on the K-weighted track (25 ms = the gap between hits at 40 a second, so the next hit
    never spills into the window)."""
    n = int(0.025 * A.SR)
    y = A._k_weight(y)
    out = []
    for h in hits:
        if h["kind"] == kind and t0 <= h["time_s"] < t1 - 0.04:
            s = int(round(h["time_s"] * A.SR))
            seg = y[s:s + n]
            out.append(10 * math.log10(np.mean(seg * seg) + 1e-20))
    return out


def main():
    a = sys.argv[1:]
    files_dir, src_mp4, out_mp4 = [os.path.abspath(p) for p in a[:3]]
    clips = []
    if "--clips" in a:
        for item in a[a.index("--clips") + 1].split(","):
            name, rng = item.split("=")
            if rng.startswith("last"):                 # e.g. ending=last6
                t0, t1 = -float(rng[4:]), 0.0
            else:
                t0, t1 = (float(v) for v in rng.split("-"))
            clips.append((name, t0, t1))
    log = json.load(open(os.path.join(files_dir, "cutlog.json")))
    rounds = log["rounds"]
    n_frames = rounds[-1]["end"]
    no_scrape = "--no-scrape" in a
    keep = n_frames
    if no_scrape:
        sf = rounds_plan.scrape_frames(rounds[-1])
        if not sf:
            raise SystemExit("remix_audio: --no-scrape, but this video's plan has no scrape")
        keep = sf[0] - 1                       # the last frame before the scrape starts
        n_frames = keep + FPS                  # + the 1 s hold
        A.SCRAPE = "__no_scrape__"             # the scrape sound is not used
    out_files = os.path.splitext(out_mp4)[0] + "_files"
    os.makedirs(out_files, exist_ok=True)

    dry, alog = A.build(rounds, FPS, 1, n_frames)
    wet, stats = A.master(dry)
    alog.update(stats)
    wav = os.path.join(out_files, "soundtrack.wav")
    A.write_wav(wav, wet)
    alog["soundtrack"] = wav
    alog["dry_lufs"] = round(A.lufs(dry), 2)
    json.dump(alog, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)
    nh = sum(1 for h in alog["hits"] if h["kind"] == "H")
    print(f"[remix_audio] {len(alog['hits'])} hits ({nh} flat, family {alog.get('flat_family')}); "
          f"{stats['lufs']} LUFS, true peak {stats['true_peak_dbtp']} dBTP")

    if no_scrape:
        vf = f"[0:v]trim=end_frame={keep},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1[v]"
        run(["ffmpeg", "-y", "-v", "error", "-i", src_mp4, "-i", wav, "-filter_complex", vf,
             "-map", "[v]", "-map", "1:a:0", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
             "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "18",
             "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-t", f"{n_frames / FPS:.4f}",
             "-movflags", "+faststart", out_mp4])
        print(f"[remix_audio] saved {out_mp4}: frames 1-{keep} + 1 s hold = {n_frames / FPS:.2f} s")
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", src_mp4, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
             "-movflags", "+faststart", out_mp4])
        print(f"[remix_audio] saved {out_mp4} (picture copied, not re-encoded)")
    alog["no_scrape"] = no_scrape
    alog["kept_frames"] = keep
    json.dump(alog, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)

    results = []
    for name, t0, t1 in clips:
        if t0 < 0:                             # "last 6 s": counted back from the end
            t0, t1 = n_frames / FPS + t0, n_frames / FPS
        cp = os.path.join(os.path.dirname(out_mp4), f"{name}_{t0:g}-{t1:g}s.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0}", "-i", out_mp4, "-t", f"{t1 - t0}",
             "-c", "copy", "-avoid_negative_ts", "make_zero", cp])
        lv = hit_levels(wet, alog["hits"], t0, t1)
        chops = hit_levels(wet, alog["hits"], t0, t1, kind="V") + hit_levels(wet, alog["hits"], t0, t1, kind="X")
        r = {"clip": os.path.basename(cp), "from_s": t0, "to_s": t1, "flat_hits": len(lv),
             "flat_median_db": round(float(np.median(lv)), 2) if lv else None,
             "flat_spread_db": round(float(np.percentile(lv, 90) - np.percentile(lv, 10)), 2) if lv else None,
             "chop_median_db": round(float(np.median(chops)), 2) if chops else None}
        results.append(r)
        print(f"[remix_audio] {r}")
    if results:
        json.dump(results, open(os.path.join(os.path.dirname(out_mp4), "flat_cut_levels.json"), "w"), indent=1)


main()
