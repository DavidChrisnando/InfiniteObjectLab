"""
True-peak fix for a finished mp4, audio only (1 Dec 2026, chat Claude's notes: the v4 re-cuts
measure -0.3 to +1.8 dBTP). The picture is copied untouched. The mp4's own audio is the source
(so it lines up exactly), re-encoded with the delivery filter of audio_mix.fit_delivered: a 15 kHz
high-cut, then (if needed) 12 kHz, plus the smallest true-peak limiting that lands the file at or
under -1.2 dBTP. Writes <name>_tp.mp4 next to the original and prints the before/after numbers.

    <Blender python> scripts/tp_fix.py output/2026-11-26/019_peach_vs_1000_cuts_recut.mp4 [...]
"""
import os
import sys
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_mix as A  # noqa: E402

AIM = A.DELIVERY_DBTP - 0.2


def enc(src, out, t, lp):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
                    "-af", A._trim_filter(t, lp), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", out], check=True)
    return A.measure_file(out)


def fix(src):
    out = os.path.splitext(src)[0] + "_tp.mp4"
    m0 = A.measure_file(src)
    best, last = None, None
    for lp in (A.DELIVERY_LOWPASS_HZ, A.DELIVERY_LOWPASS_FALLBACK_HZ):
        for t in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
            m = enc(src, out, t, lp)
            last = (lp, t)
            if m["true_peak"] <= AIM:
                best = (lp, t, m)
                break
        if best and best[2]["lufs"] >= A.MP4_LUFS[0]:
            break                                 # the 15 kHz result is loud enough: keep it
    if best is None:
        raise SystemExit(f"{src}: no setting brought the true peak under {AIM} dBTP")
    lp, t, m = best
    if last != (lp, t):                           # the file on disk is from a later try: redo the best
        m = enc(src, out, t, lp)
    ok = m["true_peak"] <= A.DELIVERY_DBTP and A.MP4_LUFS[0] <= m["lufs"] <= A.MP4_LUFS[1]
    print(f"{os.path.basename(src)}: before {m0['lufs']} LUFS {m0['true_peak']} dBTP -> "
          f"{os.path.basename(out)} {m['lufs']} LUFS {m['true_peak']} dBTP (high-cut {lp} Hz, trim {t} dB) "
          f"{'PASS' if ok else 'FAIL'}", flush=True)
    return ok


if __name__ == "__main__":
    bad = [f for f in sys.argv[1:] if not fix(f)]
    sys.exit(1 if bad else 0)
