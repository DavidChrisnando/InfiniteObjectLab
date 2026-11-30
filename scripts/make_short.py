"""
A 15 to 25 s cut of a finished video, from its mp4 only, no re-render (1 Dec 2026, chat Claude's
notes: Shorts stall at about 22 to 27 s watched of 66 s, so test short cuts).

    <Blender python> scripts/make_short.py <src.mp4> <out.mp4> <segments> [--dissolve N]

<segments> are mp4 frame ranges "a-b,c-d,..." (0-based, b exclusive; "end" = the last frame).
- Picture: the segments joined with hard cuts (each join is a jump to a later round, so the
  counters never run backwards inside a round), re-encoded x264 CRF 16.
- --dissolve N: the last N frames fade into the short's own frame 0, for videos without a
  built-in loop (v4). v5 videos end on their reversed finale, which already flows into frame 0.
- Sound: each segment's own audio, kept frame-exact. At each join the outgoing segment's audio
  runs on for 0.1 s and crossfades into the incoming one, which starts exactly on its frame.
  Then the delivery filter of audio_mix (15 kHz, else 12 kHz high-cut, plus the smallest
  true-peak limiting that lands at or under -1.2 dBTP).
- qc (written to <out>_qc.txt): length 15 to 25 s, 1080 x 1920, 30 fps, frame count, true peak
  <= -1 dBTP, loudness -14 to -11 LUFS, no black frames, longest still run, the loop seam, and
  (from the source's counter.json) CUTS never going down inside a round and rounds only moving
  forward. Also saves frame 0 as <out>_cover.jpg.
"""
import os
import sys
import json
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix as A  # noqa: E402

FPS = 30
SR = 48000
XF = 0.1                                          # audio crossfade at each join, seconds


def nframes(mp4):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                               "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", mp4],
                              capture_output=True, text=True).stdout.strip())


def gray(mp4, w=108, h=192):
    n = w * h
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]


def main():
    args = sys.argv[1:]
    dissolve = 0
    if "--dissolve" in args:
        i = args.index("--dissolve")
        dissolve = int(args[i + 1])
        del args[i:i + 2]
    src, out, spec = args
    total = nframes(src)
    segs = []
    for part in spec.split(","):
        a, b = part.split("-")
        segs.append((int(a), total if b == "end" else int(b)))
    tmp = out + ".work"
    os.makedirs(tmp, exist_ok=True)

    # picture
    fc = "".join(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(segs))
    fc += "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[vc]"
    n_out = sum(b - a for a, b in segs)
    if dissolve:
        d = dissolve / FPS
        fc += (f";[vc]split=3[m][t][f];[m]trim=end_frame={n_out - dissolve}[main];"
               f"[t]trim=start_frame={n_out - dissolve},setpts=PTS-STARTPTS[tail];"
               f"[f]trim=end_frame=1,loop={dissolve - 1}:1:0,setpts=N/{FPS}/TB[still];"
               f"[tail][still]xfade=transition=fade:duration={d:.4f}:offset=0[fade];"
               f"[main][fade]concat=n=2:v=1:a=0[vout]")
        # xfade keeps the tail's length only if both inputs are `dissolve` frames long
    else:
        fc += ";[vc]null[vout]"
    vid = os.path.join(tmp, "v.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[vout]", "-an",
                    "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS), vid],
                   check=True)

    # sound: each segment plus XF of run-on (not the last), crossfaded so each one starts on its frame
    parts = []
    for i, (a, b) in enumerate(segs):
        t0 = a / FPS
        t1 = b / FPS + (XF if i < len(segs) - 1 else 0.0)
        p = os.path.join(tmp, f"a{i}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af",
                        f"atrim=start={t0:.5f}:end={t1:.5f},asetpts=PTS-STARTPTS", "-ar", str(SR), "-ac", "2",
                        "-c:a", "pcm_f32le", p], check=True)
        parts.append(p)
    wav = os.path.join(tmp, "a.wav")
    if len(parts) == 1:
        os.replace(parts[0], wav)
    else:
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for p in parts:
            cmd += ["-i", p]
        f, last = "", "[0:a]"
        for i in range(1, len(parts)):
            lab = f"[x{i}]"
            f += f"{last}[{i}:a]acrossfade=d={XF}:c1=tri:c2=tri{lab};"
            last = lab
        f += f"{last}afade=t=out:st={n_out / FPS - 0.05:.4f}:d=0.05[aout]"
        subprocess.run(cmd + ["-filter_complex", f, "-map", "[aout]", "-c:a", "pcm_f32le", wav], check=True)

    # delivery: smallest peak trim that passes, as in tp_fix.py
    aim = A.DELIVERY_DBTP - 0.2

    # a short is mostly the dense fast rounds, so it can come out louder than the full video:
    # the level is set so the loudness lands near -12.5 LUFS before the peak search
    gain = 0.0

    def enc(t, lp):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", f"volume={gain:.2f}dB," + A._trim_filter(t, lp), "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                        "-ac", "2", "-shortest", "-movflags", "+faststart", out], check=True)
        return A.measure_file(out)

    m0 = enc(0.0, A.DELIVERY_LOWPASS_HZ)
    if m0["lufs"] > A.MP4_LUFS[1] - 1.0:
        gain = -12.5 - m0["lufs"]
    chosen, last = None, None
    for lp in (A.DELIVERY_LOWPASS_HZ, A.DELIVERY_LOWPASS_FALLBACK_HZ):
        for t in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
            m = enc(t, lp)
            last = (lp, t)
            if m["true_peak"] <= aim:
                chosen = (lp, t, m)
                break
        if chosen and chosen[2]["lufs"] >= A.MP4_LUFS[0]:
            break
    if chosen is None:
        raise SystemExit("make_short: no setting brought the true peak under the limit")
    lp, t, m = chosen
    if last != (lp, t):
        m = enc(t, lp)

    # qc
    res = []
    add = lambda name, ok, d: res.append(("PASS" if ok else "FAIL", name, d))
    n = nframes(out)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout)
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                         "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    add("length 15-25 s", 15.0 <= dur <= 25.0, f"{dur:.2f} s")
    add("frames", n == n_out, f"{n} frames (planned {n_out})")
    add("size and fps", wh == "1080,1920,30/1", wh)
    add("true peak (mp4)", m["true_peak"] <= A.DELIVERY_DBTP, f"{m['true_peak']} dBTP (volume {gain:+.1f} dB, high-cut {lp} Hz, trim {t} dB)")
    add("loudness (mp4)", A.MP4_LUFS[0] <= m["lufs"] <= A.MP4_LUFS[1], f"{m['lufs']} LUFS")
    fr = gray(out)
    dif = lambda x, y: sum(abs(p - q) for p, q in zip(x, y)) / len(x)
    black = [i for i, f in enumerate(fr) if sum(f) / len(f) < 8]
    add("no black frames", not black, f"{len(black)} black")
    run = best = 0
    for x, y in zip(fr, fr[1:]):
        run = run + 1 if x == y else 0
        best = max(best, run)
    add("no frozen frames", best <= 2, f"longest identical run {best} frames")
    seam, nxt, prev = dif(fr[-1], fr[0]), dif(fr[0], fr[1]), dif(fr[-2], fr[-1])
    add("last frame flows into frame 0", seam <= 1.5 * max(nxt, prev) + 0.5,
        f"seam jump {seam:.2f}, normal motion {prev:.2f} before and {nxt:.2f} after")
    cj = os.path.join(os.path.splitext(src)[0] + "_files", "counter.json")
    if os.path.exists(cj):
        rows = json.load(open(cj))
        by = {r["frame"]: r for r in rows}
        seq = [by.get(f + 1) for a, b in segs for f in range(a, b)]    # counter frames are 1-based
        if dissolve:
            seq = seq[:-dissolve]
        bad = []
        for i, (p, q) in enumerate(zip(seq, seq[1:])):
            if p is None or q is None:
                continue
            if q["round"] < p["round"] and q["round"] != 1:
                bad.append(f"short frame {i + 1}: round {p['round']} -> {q['round']}")
            elif q["round"] == p["round"] and 0 < q["cuts"] < p["cuts"]:     # a reset to 0 is the loop
                bad.append(f"short frame {i + 1}: CUTS {p['cuts']} -> {q['cuts']}")
        info = ", ".join(f"segment {i + 1}: round {by[a + 1]['round']}, CUTS {by[a + 1]['cuts']} to {by[b]['cuts']}"
                         for i, (a, b) in enumerate(segs) if a + 1 in by and b in by)
        add("counters truthful (CUTS never down inside a round)", not bad, ", ".join(bad[:5]) or info)
    else:
        add("counters truthful", False, "no counter.json next to the source")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "select=eq(n\\,0)", "-frames:v", "1", "-q:v", "2",
                    os.path.splitext(out)[0] + "_cover.jpg"], check=True)
    fails = [r for r in res if r[0] == "FAIL"]
    lines = [f"short qc for {os.path.basename(out)} (from {os.path.basename(src)}, segments {spec}"
             + (f", dissolve {dissolve}" if dissolve else "") + f"): {'FAIL' if fails else 'PASS'}", ""] \
        + [f"{s:4s}  {nm}: {d}" for s, nm, d in res]
    open(os.path.splitext(out)[0] + "_qc.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    for p in os.listdir(tmp):
        os.remove(os.path.join(tmp, p))
    os.rmdir(tmp)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
