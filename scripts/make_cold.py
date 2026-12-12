"""
"+cold" payoff-first opening (12 Dec 2026, chat Claude's 19:10 note), made from a finished video, no re-render:

  0.0 to 0.5 s: the final 10K heap with the final CUTS and CUBES (a still from the start of the 3 s freeze:
                final numbers, no knife, before the follow line fades in), under the last 0.5 s of the
                video's own sound (the heap's settle), then a hard cut to the normal frame 0.
  Length +0.5 s; everything else unchanged. Only for videos that have +hold (chat Claude: +hold vs +hold +cold).

    python3 scripts/make_cold.py output/<date>/<video>.mp4 [freeze_s=3.0]
    -> output/<date>/<video>_cold.mp4 (+ _cold_cover.jpg = the normal frame 0 cover, copied)
"""
import json
import os
import shutil
import subprocess
import sys

COLD_S = 0.5


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


def make(mp4, freeze_s=3.0):
    stem = os.path.splitext(mp4)[0]
    out = stem + "_cold.mp4"
    d = dur(mp4)
    t_still = d - freeze_s + 0.1                 # inside the freeze, before the follow line shows
    t_tail = d - COLD_S                          # the last half second of sound: the settle
    fc = (f"[0:v]trim=start={t_still:.3f}:duration={1 / 30:.4f},setpts=PTS-STARTPTS,loop=loop={int(COLD_S * 30) - 1}:size=1:start=0,"
          f"setpts=N/30/TB,fps=30[cv];"
          f"[0:a]atrim=start={t_tail:.3f}:end={d:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={COLD_S - 0.03:.3f}:d=0.03[ca];"
          f"[0:v]setpts=PTS-STARTPTS[mv];[0:a]asetpts=PTS-STARTPTS[ma];"
          f"[cv][ca][mv][ma]concat=n=2:v=1:a=1[v][a0];[a0]volume=-0.6dB[a]")   # AAC re-encode: keep under -1 dBTP
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                           "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out])
    cover = stem + "_cover.jpg"
    if os.path.exists(cover):
        shutil.copy(cover, stem + "_cold_cover.jpg")
    print(f"{os.path.basename(out)}: {dur(out):.2f} s (was {d:.2f} s); opener still at {t_still:.2f} s, sound from {t_tail:.2f} s")
    return out


if __name__ == "__main__":
    make(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 3.0)
