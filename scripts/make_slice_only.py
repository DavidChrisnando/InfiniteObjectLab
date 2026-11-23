"""
Builds the flat-cut sound "slice_only" from the v4 chops (24 Nov 2026, your call): the
wood_chop with the board "tock" removed, just the slice.

For each library/sounds/wood_chop_0N.mp3 -> library/sounds/slice_only_0N.wav:
  1. 4th-order Butterworth high-pass at 2.2 kHz (two 2nd-order sections, Q 0.5412 and 1.3066):
     removes the low "tock" and the board ring
  2. the first ~4 ms (the impact) ducked to 55%, easing back to full over the next 2 ms
  3. faded out by 40 ms (raised-cosine fade from 25 to 40 ms), before the wood ring
  4. peak-normalised like every library file (audio_mix sets the level in the mix)
Mono, 48 kHz, 16-bit, starting exactly on the hit (sample 0).

Runs with Blender's own Python (numpy) and ffmpeg; Blender itself is not opened:
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/make_slice_only.py
"""
import os
import math
import wave
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "sounds")
SR = 48000
HP_HZ, DUCK_MS, DUCK_GAIN, DUCK_EASE_MS = 2200.0, 4.0, 0.55, 2.0
FADE_FROM_MS, END_MS = 25.0, 40.0


def decode(path):
    """Mono float64 at 48 kHz, via ffmpeg."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f64le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f8").copy()


def highpass_biquad(fc, q):
    """RBJ cookbook high-pass (bilinear transform)."""
    w0 = 2 * math.pi * fc / SR
    al = math.sin(w0) / (2 * q)
    c = math.cos(w0)
    b = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2])
    a = np.array([1 + al, -2 * c, 1 - al])
    return b / a[0], a / a[0]


def lfilter(b, a, x):
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, s in enumerate(x):
        o = b[0] * s + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1, y2, y1 = x1, s, y1, o
        y[i] = o
    return y


def slice_only(x):
    for q in (0.5412, 1.3066):                    # 4th-order Butterworth = these two sections
        b, a = highpass_biquad(HP_HZ, q)
        x = lfilter(b, a, x)
    n = int(END_MS / 1000 * SR)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    t = np.arange(n) / SR * 1000                  # ms
    duck = np.where(t < DUCK_MS, DUCK_GAIN,
                    np.where(t < DUCK_MS + DUCK_EASE_MS,
                             DUCK_GAIN + (1 - DUCK_GAIN) * (t - DUCK_MS) / DUCK_EASE_MS, 1.0))
    fade = np.where(t < FADE_FROM_MS, 1.0,
                    0.5 + 0.5 * np.cos(math.pi * (t - FADE_FROM_MS) / (END_MS - FADE_FROM_MS)))
    y = x * duck * fade
    return y / max(np.abs(y).max(), 1e-9)


def write_wav(path, y):
    s = np.clip(np.round(y * 32767), -32767, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(s.tobytes())


def rms_db(x, ms=40):
    n = int(ms / 1000 * SR)
    return 20 * math.log10(max(math.sqrt(np.mean(x[:n] ** 2)), 1e-12))


if __name__ == "__main__":
    for k in range(1, 5):
        src = os.path.join(LIB, f"wood_chop_{k:02d}.mp3")
        x = decode(src)
        y = slice_only(x)
        out = os.path.join(LIB, f"slice_only_{k:02d}.wav")
        write_wav(out, y)
        print(f"{os.path.basename(out)}: {len(y) / SR * 1000:.0f} ms, RMS(40 ms) {rms_db(y):.1f} dBFS "
              f"(chop {rms_db(x / np.abs(x).max()):.1f} dBFS)")
