"""
The soundtrack, made from the cut log (CLAUDE.md section 8; sound decision v4 in
DECISIONS.md, 21 Nov 2026). Called by finish.py while the final video is put together,
so sound and picture come from the same cut log.

Sound v4 = dry wooden chops only (library/sounds/README.md):
  * wood_chop_01..04 (120 ms) for cutting slower than 8 cuts a second,
    wood_tick_01..15 (70 ms) for 8 cuts a second or faster
  * one hit per knife stroke, starting on the stroke's exact frame; a random file per
    hit (never the same file twice in a row), pitch +-4%, volume 88 to 100%
  * a machine-steady rhythm within each pass: hits sit exactly on the stroke frames,
    no extra timing jitter
  * nothing underneath: no hiss bed, no room tone, no swishes; true digital silence
    in the pauses between passes and rounds
  * master: light compression, a limiter at -1 dBTP (true peak), about -15 LUFS
The target sound is library/sounds/demo_mix_v4.mp3.

The mix is built and mastered here sample by sample (numpy), written as one WAV
(soundtrack.wav next to the video) and laid under the picture as a single strip.
Every hit is written to audio_log.json, and qc checks it against the cut log.

Check the library and measure a file on its own:
    /Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/audio_mix.py [-- file.mp3]
"""

import os
import re
import json
import math
import wave
import random
import numpy as np

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(PROJECT, "library", "sounds")
EXTS = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aif", ".aiff")
SR = 48000

SLOW, FAST = "wood_chop", "wood_tick"
FAST_CPS = 8.0                  # cuts per second at which wood_chop changes to wood_tick
PITCH = 0.04                    # +-4%
VOLUME = (0.88, 1.00)
TARGET_LUFS = -15.0
CEILING_DBTP = -1.0
COMP = {"threshold_db": -14.0, "ratio": 2.0, "attack_ms": 3.0, "release_ms": 80.0}   # light
LIMIT_RELEASE_MS = 6.0          # fast: the limiter only shaves the first instant of each chop


# ---------------------------------------------------------------- library
def library():
    """{family: [files]} from library/sounds/<family>_<NN>.<ext> (and family sub-folders).
    Demo mixes and the README are not part of the library."""
    out = {}
    if not os.path.isdir(LIBRARY):
        return out
    for root, _, files in os.walk(LIBRARY):
        for f in sorted(files):
            if not f.lower().endswith(EXTS) or f.startswith("demo_mix"):
                continue
            m = re.match(r"^(.*?)_(\d+)\.[^.]+$", f)
            fam = m.group(1) if m else os.path.basename(root)
            out.setdefault(fam, []).append(os.path.join(root, f))
    return out


def load(path):
    """Mono float64 samples at 48 kHz."""
    import aud
    s = aud.Sound(path)
    if int(s.specs[0]) != SR:
        s = s.resample(SR, False)
    d = np.asarray(s.data(), dtype=np.float64)
    return d.mean(axis=1) if d.ndim == 2 else d


# ---------------------------------------------------------------- timing
def strokes(rd):
    """[(frame, cuts in that stroke, kind)] for one round, in order."""
    out = []
    for c in rd["cut_list"]:
        if out and out[-1][0] == c["frame"]:
            out[-1] = (c["frame"], out[-1][1] + 1, c["kind"])
        else:
            out.append((c["frame"], 1, c["kind"]))
    return out


def cut_rate(st, i, fps):
    """Cuts per second around stroke i, within its own pass (V, H or X)."""
    kind = st[i][2]
    a = i
    while a > 0 and i - a < 3 and st[a - 1][2] == kind:
        a -= 1
    b = i
    while b < len(st) - 1 and b - i < 3 and st[b + 1][2] == kind:
        b += 1
    if b == a:
        return 0.0
    span = (st[b][0] - st[a][0]) / fps
    return sum(s[1] for s in st[a:b]) / span          # cuts in the strokes that start the gaps


# ---------------------------------------------------------------- mastering
def _biquad_response(b, a, n):
    w = np.linspace(0, math.pi, n // 2 + 1)
    z = np.exp(-1j * w)
    return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)


def _k_weight(x):
    """ITU-R BS.1770 K-weighting (48 kHz), applied in the frequency domain."""
    n = 1 << int(math.ceil(math.log2(len(x) + SR)))      # padded: the filter tail never wraps
    H = (_biquad_response((1.53512485958697, -2.69169618940638, 1.19839281085285),
                          (1.0, -1.69065929318241, 0.73248077421585), n)
         * _biquad_response((1.0, -2.0, 1.0), (1.0, -1.99004745483398, 0.99007225036621), n))
    return np.fft.irfft(np.fft.rfft(x, n) * H, n)[:len(x)]


def lufs(x):
    """Integrated loudness (BS.1770-4, mono, gated). -inf for silence."""
    y = _k_weight(x)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    if len(y) < blk:
        return -math.inf
    c = np.concatenate([[0.0], np.cumsum(y * y)])
    starts = np.arange(0, len(y) - blk + 1, hop)
    ms = (c[starts + blk] - c[starts]) / blk
    L = -0.691 + 10 * np.log10(np.maximum(ms, 1e-20))
    g = ms[L > -70]
    if not len(g):
        return -math.inf
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(L > -70) & (L > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean()))


def true_peak_db(x, chunk=SR * 4):
    """True peak (4x oversampled, band-limited), in dBTP."""
    peak = 0.0
    pad = 256
    for s in range(0, len(x), chunk):
        seg = x[max(0, s - pad):s + chunk + pad]
        n = len(seg)
        up = np.fft.irfft(np.fft.rfft(seg), n * 4) * 4
        peak = max(peak, float(np.abs(up).max()) if n else 0.0)
    return 20 * math.log10(max(peak, 1e-12))


def _smooth_gain(target_db, attack_ms, release_ms, step_s):
    """One-pole smoothing of a gain curve in dB: fast down (attack), slow back up (release)."""
    ka = math.exp(-step_s / (attack_ms / 1000))
    kr = math.exp(-step_s / (release_ms / 1000))
    out = np.empty_like(target_db)
    g = 0.0
    for i, t in enumerate(target_db):
        g = ka * g + (1 - ka) * t if t < g else kr * g + (1 - kr) * t
        out[i] = g
    return out


def _block_gain_to_samples(gb, n, blk):
    """Per-block gain (linear) to per-sample gain; never above either neighbouring block."""
    g = np.minimum(gb, np.concatenate([gb[1:], gb[-1:]]))
    return np.repeat(g, blk)[:n]


def compress(x):
    blk = 48                                                  # 1 ms
    nb = int(math.ceil(len(x) / blk))
    xp = np.pad(np.abs(x), (0, nb * blk - len(x))).reshape(nb, blk).max(axis=1)
    lvl = 20 * np.log10(np.maximum(xp, 1e-9))
    over = np.maximum(lvl - COMP["threshold_db"], 0)
    tgt = -over * (1 - 1 / COMP["ratio"])
    g = _smooth_gain(tgt, COMP["attack_ms"], COMP["release_ms"], blk / SR)
    return x * _block_gain_to_samples(10 ** (g / 20), len(x), blk)


def limit(x, ceiling_db=CEILING_DBTP - 0.3, release_ms=None):
    """Look-ahead brick-wall limiter on the 4x oversampled peak, so the true peak stays under."""
    blk = 48
    nb = int(math.ceil(len(x) / blk))
    pk = np.zeros(nb)
    chunk = blk * 4000
    for s in range(0, nb * blk, chunk):
        seg = x[max(0, s - 256):s + chunk + 256]
        up = np.abs(np.fft.irfft(np.fft.rfft(seg), len(seg) * 4)) * 4
        off = (s - max(0, s - 256)) * 4
        up = up[off:off + chunk * 4]
        m = len(up) // (blk * 4)
        if m:
            b0 = s // blk
            pk[b0:b0 + m] = np.maximum(pk[b0:b0 + m], up[:m * blk * 4].reshape(m, blk * 4).max(axis=1))
    need = np.minimum(0.0, ceiling_db - 20 * np.log10(np.maximum(pk, 1e-9)))
    look = 3                                                   # 3 ms look-ahead
    req = need.copy()
    for k in range(1, look + 1):
        req[:-k] = np.minimum(req[:-k], need[k:])
    g = _smooth_gain(req, 0.0001, release_ms or LIMIT_RELEASE_MS, blk / SR)
    g = np.minimum(g, req)                                     # never above what this block needs
    return x * _block_gain_to_samples(10 ** (g / 20), len(x), blk)


def soft_clip(x, ceiling_db=CEILING_DBTP - 0.5):
    """Rounds off only the very top of each chop (smoothly, no hard edge). Below about half
    the ceiling the sound passes through unchanged."""
    c = 10 ** (ceiling_db / 20)
    knee = 0.5 * c
    a = np.abs(x)
    over = a > knee
    y = x.copy()
    y[over] = np.sign(x[over]) * (knee + (c - knee) * np.tanh((a[over] - knee) / (c - knee)))
    return y


def master(dry, target_lufs=TARGET_LUFS):
    """Light compression, a soft clipper and a true-peak limiter at -1 dBTP, with the input
    level found so the result is about -15 LUFS.

    Measured 21 Nov 2026: the dry chops are about 20 dB louder at their peak than on
    average (demo_mix_v4 is -20.9 LUFS at -0.8 dBTP). A limiter alone can't reach -15 LUFS
    without pumping, because each chop's energy sits in its first few milliseconds; a soft
    clipper rounding off that first instant is the standard way to make sharp hits loud."""
    if not np.any(dry):
        return dry, {"lufs": -math.inf, "true_peak_dbtp": -math.inf}
    pk = np.abs(dry).max()
    x0 = compress(dry * (0.89 / pk))                # light: 2:1 above -14 dBFS on the normalised mix
    lo, hi = -12.0, 24.0                             # loudness rises steadily with gain: halve the range
    for _ in range(24):
        gain_db = (lo + hi) / 2
        y = limit(soft_clip(x0 * 10 ** (gain_db / 20)))
        L = lufs(y)
        if abs(L - target_lufs) < 0.1:
            break
        lo, hi = (gain_db, hi) if L < target_lufs else (lo, gain_db)
    tp = true_peak_db(y)
    if tp > CEILING_DBTP:                   # safety: never over the ceiling
        y = y * 10 ** ((CEILING_DBTP - 0.05 - tp) / 20)
        tp = true_peak_db(y)
    clean = x0 * 10 ** (gain_db / 20)
    shaved = 20 * math.log10(np.abs(clean).max() / max(np.abs(y).max(), 1e-9))
    return y, {"lufs": round(lufs(y), 2), "true_peak_dbtp": round(tp, 2), "gain_db": round(gain_db, 2),
               "peak_shaved_db": round(shaved, 1)}


def write_wav(path, y):
    """16-bit stereo WAV. Silence stays exactly zero."""
    s = np.clip(np.round(y * 32767), -32767, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(s, 2).tobytes())


# ---------------------------------------------------------------- the mix
def build(rounds, fps, first_frame, n_frames, seed=4):
    """Dry mix (mono, 48 kHz) and the log of every hit."""
    lib = library()
    for fam in (SLOW, FAST):
        if fam not in lib:
            raise FileNotFoundError(f"audio_mix: no {fam}_NN files in {LIBRARY}. Put the v4 sounds there "
                                    f"(see library/sounds/README.md).")
    samples = {f: load(f) for fam in (SLOW, FAST) for f in lib[fam]}
    rnd = random.Random(seed)
    x = np.zeros(int(math.ceil(n_frames / fps * SR)) + SR)
    log = {"sound": "v4 dry wooden chops", "hits": []}
    last = {}
    for rd in rounds:
        st = strokes(rd)
        for i, (f, n, kind) in enumerate(st):
            fam = FAST if cut_rate(st, i, fps) >= FAST_CPS else SLOW
            choices = [p for p in lib[fam] if p != last.get(fam)] or lib[fam]
            path = rnd.choice(choices)
            last[fam] = path
            pitch = 1 + rnd.uniform(-PITCH, PITCH)
            vol = rnd.uniform(*VOLUME)
            src = samples[path]
            # pitch: play the file faster or slower (resampled), like a tape
            m = max(1, int(len(src) / pitch))
            hit = np.interp(np.arange(m) * pitch, np.arange(len(src)), src) * vol
            s0 = round((f - first_frame) / fps * SR)              # exactly on the stroke's frame
            if s0 < 0:
                continue
            x[s0:s0 + m] += hit[:len(x) - s0]
            log["hits"].append({"frame": f, "video_frame": f - first_frame + 1, "family": fam,
                                "file": os.path.basename(path), "pitch": round(pitch, 4),
                                "volume": round(vol, 3), "kind": kind, "cuts": n})
    return x[:int(round(n_frames / fps * SR))], log


def place(scene, strips, rounds, fps, profile_name, first_frame=1, out_dir=None, n_frames=None, seed=4):
    """Builds and masters the soundtrack, writes soundtrack.wav and lays it under the video.
    Returns the log (None if the library is empty: the video is then silent)."""
    lib = library()
    if SLOW not in lib and FAST not in lib:
        print("[audio] no v4 sounds in library/sounds yet: the video is silent", flush=True)
        return None
    n_frames = n_frames or (max(rd["end"] for rd in rounds) - first_frame + 1)
    dry, log = build(rounds, fps, first_frame, n_frames, seed)
    wet, stats = master(dry)
    log.update(stats)
    path = os.path.join(out_dir or PROJECT, "soundtrack.wav")
    write_wav(path, wet)
    strips.new_sound("soundtrack", path, channel=10, frame_start=1)
    log["soundtrack"] = path
    log["dry_lufs"] = round(lufs(dry), 2)
    print(f"[audio] {len(log['hits'])} hits; mastered to {stats['lufs']} LUFS, true peak "
          f"{stats['true_peak_dbtp']} dBTP -> {path}", flush=True)
    return log


# ---------------------------------------------------------------- qc
def check(log, rounds, mp4=None, fps=30):
    """For qc: one hit on every knife stroke, on its frame; silence between passes and
    rounds; loudness and true peak in range. Returns [(name, ok, detail)]."""
    if not log:
        return [("AUDIO", True, "not checked: no sounds in library/sounds yet (video is silent)")]
    res = []
    hit_frames = [h["frame"] for h in log["hits"]]
    want = [f for rd in rounds for f, _, _ in strokes(rd)]
    res.append(("AUDIO one hit per stroke", hit_frames == want,
                f"{len(hit_frames)} hits for {len(want)} knife strokes, each on its stroke's frame"
                if hit_frames == want else f"{len(hit_frames)} hits for {len(want)} strokes"))
    y = None
    if log.get("soundtrack") and os.path.exists(log["soundtrack"]):
        with wave.open(log["soundtrack"]) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2")[::2].astype(np.float64) / 32767
    if y is not None:
        L, tp = lufs(y), true_peak_db(y)
        res.append(("AUDIO loudness", abs(L - TARGET_LUFS) <= 1.0, f"{L:.1f} LUFS (target {TARGET_LUFS:.0f})"))
        res.append(("AUDIO true peak", tp <= CEILING_DBTP + 0.05, f"{tp:.2f} dBTP (limit {CEILING_DBTP:.0f})"))
        first = min(rd["start"] for rd in rounds)
        loud_gaps = []
        for rd in rounds:                    # pauses: from 0.3 s after a pass's last hit to the next hit
            st = strokes(rd)
            for i in range(len(st) - 1):
                if st[i][2] != st[i + 1][2]:
                    a = round((st[i][0] + 9 - first) / fps * SR)
                    b = round((st[i + 1][0] - first) / fps * SR) - 1
                    if b > a and np.abs(y[a:b]).max() > 0:
                        loud_gaps.append(st[i][0])
        res.append(("AUDIO silence between passes", not loud_gaps,
                    "true silence in every pause between passes" if not loud_gaps
                    else f"{len(loud_gaps)} pauses not silent, first after frame {loud_gaps[0]}"))
    if mp4:
        try:
            import aud
            d = np.asarray(aud.Sound(mp4).data(), dtype=np.float64)
            res.append(("AUDIO in the video", d.size > 0 and np.abs(d).max() > 0.01,
                        f"sound track present, {d.shape[0] / SR:.1f} s"))
        except Exception as e:
            res.append(("AUDIO in the video", False, f"could not read the video's sound: {e}"))
    return res


if __name__ == "__main__":
    import sys
    lib = library()
    print(f"Sound library: {LIBRARY}")
    for fam in (SLOW, FAST):
        print(f"  {fam:10s} {len(lib.get(fam, [])):3d} files" + ("" if lib.get(fam) else "   <- missing"))
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for f in args:
        y = load(f)
        print(f"{os.path.basename(f)}: {len(y) / SR:.1f} s, {lufs(y):.1f} LUFS, true peak {true_peak_db(y):.2f} dBTP")
