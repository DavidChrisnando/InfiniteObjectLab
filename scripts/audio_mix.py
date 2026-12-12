"""
The soundtrack, made from the cut log (CLAUDE.md section 8; sound decision v4 in
DECISIONS.md, 21 Nov 2026). Called by finish.py while the final video is put together,
so sound and picture come from the same cut log.

Sound v4 = dry wooden chops only (library/sounds/README.md):
  * wood_chop_01..04 (120 ms) for cutting slower than 8 cuts a second,
    wood_tick_01..15 (70 ms) for 8 cuts a second or faster
  * the sound follows the CUTS, not the knife sweeps (21 Nov 2026, after video #1): one
    chop per cut while cutting is 25 cuts a second or slower. A sweep that makes several
    cuts has its chops spread evenly until the next sweep. Faster than that the chops
    are thinned to a steady 25 a second (the 250 round lands at about 20 to 25). In the
    last round the limit rises from 25 at its first cut to 40 at its last, so the
    finale clearly climaxes. Above 25 chops a second each wood_tick is cut to 40 ms so
    the chops stay separate and crisp. The first chop of each sweep is on its exact frame.
  * a random file per chop (never the same file twice in a row), pitch +-4%, volume
    88 to 100%; a machine-steady rhythm, no extra timing jitter
  * nothing underneath: no hiss bed, no room tone, no swishes; true digital silence
    in the pauses between passes and rounds
  * master: light compression, a limiter at -1.5 dBTP (true peak) before encoding, about -15 LUFS
    (mono measure). 28 Nov 2026, your note: AAC encoding adds peak, so qc measures loudness and
    true peak on the delivered mp4 (measure_file), with -1 dBTP as the delivery limit.
The target sound is library/sounds/demo_mix_v4.mp3.

Added 22 Nov 2026:
  * flat (horizontal) strokes never touch the board, so they can have their own quiet,
    short sound instead of the wood chop/tick: the recipe's "flat_cut_sound" names the family
    (test options hslice_a = dry "shk" slice, hslice_b = the tick without its board knock,
    hslice_c = a tiny crackle). Lengthwise and cross cuts keep the v4 chop/tick exactly.
  * the finale's ending scrape (rounds_plan.scrape_frames) gets one soft scrape
    (powder_scrape_NN), for the length of the push, fading out as the knife lifts.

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

import rounds_plan

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(PROJECT, "library", "sounds")
EXTS = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aif", ".aiff")
SR = 48000

SLOW, FAST = "wood_chop", "wood_tick"
FAST_CPS = 8.0                  # cuts per second at which wood_chop changes to wood_tick
PITCH = 0.04                    # +-4%
VOLUME = (0.88, 1.00)
TARGET_LUFS = -15.0
CEILING_DBTP = -1.5             # pre-encode limiter ceiling (was -1.0 until 28 Nov 2026)
DELIVERY_DBTP = -1.0            # the delivered mp4's true peak limit, measured after AAC encoding
MP4_LUFS = (-14.0, -11.0)       # the mp4 on the standard stereo meter: the -15 mono mix reads about -12,
                                # less any post-encode peak trim (fit_delivered)
COMP = {"threshold_db": -14.0, "ratio": 2.0, "attack_ms": 3.0, "release_ms": 80.0}   # light
LIMIT_RELEASE_MS = 6.0          # fast: the limiter only shaves the first instant of each chop
MAX_CPS = 25.0                  # chops a second: one per cut up to here, thinned above
FINALE_CPS = (25.0, 40.0)       # the last round's limit rises from 25 to 40 chops a second
SMEAR_CPS = (40.0, 70.0)        # v6.2 10K smear: a fast patter (ticks shortened to SMEAR_MS)
SMEAR_MS = 20.0
SHORT_ABOVE_CPS = 25.5          # faster than this, each tick is shortened ...
SHORT_MS, SHORT_FADE_MS = 40.0, 6.0   # ... to 40 ms, with a short fade so it doesn't click
FLAT_GAIN = {"hslice_a": 0.40, "hslice_b": 0.40, "hslice_c": 0.30,   # flat strokes: quiet next to the chops
             # slice_only (24 Nov 2026): the wood_chop high-passed at 2.2 kHz, impact ducked, 40 ms long
             # (scripts/make_slice_only.py). 0.33 puts it about 4 dB under the slow chops AFTER
             # mastering (K-weighted energy of each hit's first 25 ms, #005 onion: round 3 -3.9 dB;
             # the mastering shaves the chops' first instant, so the dry gap must be larger, about
             # 9 dB). The level is the same in every round (rounds 3, 5, 6 within 0.3 dB); in the
             # fast rounds the shorter wood_tick is quieter, so flat cuts sit about 0.7 dB under it.
             "slice_only": 0.33}
# Flat (horizontal) strokes use this family in every video unless the recipe names another
# "flat_cut_sound" (24 Nov 2026, replaces the v4 tick on flat cuts).
DEFAULT_FLAT = "slice_only"
SCRAPE, SCRAPE_GAIN = "powder_scrape", 0.30


# ---------------------------------------------------------------- library
def library():
    """{family: [files]} from library/sounds/<family>_<NN>.<ext> (and family sub-folders).
    Demo mixes and the README are not part of the library."""
    out = {}
    if not os.path.isdir(LIBRARY):
        return out
    for root, dirs, files in os.walk(LIBRARY):
        # object sounds (library/sounds/objects/) are paused (25 Nov 2026): never part of the library
        dirs[:] = [d for d in dirs if d != "objects"]
        for f in sorted(files):
            if not f.lower().endswith(EXTS) or f.startswith("demo_mix"):
                continue
            m = re.match(r"^(.*?)_(\d+)\.[^.]+$", f)
            fam = m.group(1) if m else os.path.basename(root)
            out.setdefault(fam, []).append(os.path.join(root, f))
    return out


def load(path):
    """Mono float64 samples at 48 kHz. Inside Blender this uses Blender's audio module; outside
    it (scripts/remix_audio.py, 24 Nov 2026) ffmpeg decodes the file."""
    try:
        import aud
    except ImportError:
        import subprocess
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f64le", "-"],
                             check=True, capture_output=True).stdout
        return np.frombuffer(raw, "<f8").copy()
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


def finale_cps(rd):
    """The finale's chop-rate limit, rising over the round. v6.2 (6 Dec 2026): the 10K knife smear
    ("smear" on the round) speeds the taps up into a fast, continuous patter."""
    return SMEAR_CPS if rd.get("smear") else FINALE_CPS


def chop_times(rd, fps, finale=False):
    """Where the chops go in one round: [(frame (float), kind, chops a second there,
    cuts a second there, stroke frame)]. See the module notes: cuts are spread evenly
    over each sweep, one chop per cut up to the limit, a steady thinning above it."""
    st = strokes(rd)
    if not st:
        return []
    f_first, f_last = st[0][0], st[-1][0]
    out = []
    i = 0
    while i < len(st):                                    # one pass (V, H or X) at a time
        j = i
        while j + 1 < len(st) and st[j + 1][2] == st[i][2]:
            j += 1
        p = st[i:j + 1]
        phase = 0.0
        for k, (f, n, kind) in enumerate(p):
            if k + 1 < len(p):
                d = p[k + 1][0] - f
            else:                                         # last sweep of the pass: same length as the one before
                d = (f - p[k - 1][0]) if k else 2
            slot = d / n                                  # frames per cut within this sweep
            for c in range(n):
                t = f + c * slot
                cps = fps / slot
                lim = MAX_CPS
                if finale:
                    u = (t - f_first) / max(1, f_last - f_first)
                    fc = finale_cps(rd)
                    lim = fc[0] + (fc[1] - fc[0]) * min(1.0, max(0.0, u))
                q = min(1.0, lim / cps)                   # chops per cut here
                m = math.ceil(phase - 1e-9)
                while m < phase + q - 1e-9:
                    out.append((t + (m - phase) / q * slot, kind, min(cps, lim), cps, f))
                    m += 1
                phase += q
        i = j + 1
    return out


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


def measure_file(path):
    """Integrated loudness, true peak and sample peak of a delivered file (the mp4 after AAC
    encoding), measured by ffmpeg's ebur128 meter (ITU-R BS.1770, stereo, 4x oversampled true peak).
    28 Nov 2026: the strawberry v5 soundtrack measured -1.29 dBTP before encoding but +0.2 in the mp4."""
    import re
    import subprocess
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true+sample",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = err[err.rfind("Summary:"):]
    num = lambda pat: float(re.search(pat, summ, re.S).group(1))
    return {"lufs": num(r"I:\s+(-?[\d.]+|-inf) LUFS"),
            "sample_peak": num(r"Sample peak:\s+Peak:\s+(-?[\d.]+|-inf)"),
            "true_peak": num(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf)")}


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
def build(rounds, fps, first_frame, n_frames, seed=4, flat_family=None):
    """Dry mix (mono, 48 kHz) and the log of every hit."""
    HISS_REF.clear()                     # the TV hiss is levelled against this video's round 1 chop
    lib = library()
    if flat_family is None and DEFAULT_FLAT in lib:
        flat_family = DEFAULT_FLAT
    for fam in (SLOW, FAST) + ((flat_family,) if flat_family else ()):
        if fam not in lib:
            raise FileNotFoundError(f"audio_mix: no {fam}_NN files in {LIBRARY}. Put the sounds there "
                                    f"(see library/sounds/README.md).")
    fams = (SLOW, FAST) + ((flat_family,) if flat_family else ()) + ((SCRAPE,) if SCRAPE in lib else ())
    samples = {f: load(f) for fam in fams for f in lib[fam]}
    rnd = random.Random(seed)
    x = np.zeros(int(math.ceil(n_frames / fps * SR)) + SR)
    log = {"sound": "v4 dry wooden chops", "hits": [], "flat_family": flat_family}
    last = {}
    short = int(SHORT_MS / 1000 * SR)
    fade = np.linspace(1.0, 0.0, int(SHORT_FADE_MS / 1000 * SR))
    for r, rd in enumerate(rounds):
        st = strokes(rd)
        fam_at = {f: (FAST if cut_rate(st, i, fps) >= FAST_CPS else SLOW) for i, (f, _, _) in enumerate(st)}
        finale = rd is rounds[-1] and rd.get("look") == "powder"
        for t, kind, cps, cut_cps, sf in chop_times(rd, fps, finale):
            fam = fam_at[sf]
            gain = 1.0
            if kind == "H" and flat_family:              # the blade never touches the board here
                fam, gain = flat_family, FLAT_GAIN.get(flat_family, 0.4)
            choices = [p for p in lib[fam] if p != last.get(fam)] or lib[fam]
            path = rnd.choice(choices)
            last[fam] = path
            pitch = 1 + rnd.uniform(-PITCH, PITCH)
            vol = rnd.uniform(*VOLUME) * gain
            src = samples[path]
            # pitch: play the file faster or slower (resampled), like a tape
            m = max(1, int(len(src) / pitch))
            hit = np.interp(np.arange(m) * pitch, np.arange(len(src)), src) * vol
            sh = int(SMEAR_MS / 1000 * SR) if rd.get("smear") else short   # v6.2 patter: even shorter ticks
            if cps > SHORT_ABOVE_CPS and m > sh:          # fast: a short, crisp tick
                hit = hit[:sh].copy()
                hit[-len(fade):] *= fade
                m = sh
            s0 = round((t - first_frame) / fps * SR)       # the first chop of a sweep: exactly on its frame
            if s0 < 0 or t >= first_frame + n_frames:      # outside this video (a test clip)
                continue
            seg = hit[:len(x) - s0]
            x[s0:s0 + len(seg)] += seg
            log["hits"].append({"frame": round(t, 4), "stroke_frame": sf, "time_s": round(s0 / SR, 5),
                                "family": fam, "file": os.path.basename(path), "pitch": round(pitch, 4),
                                "volume": round(vol, 3), "kind": kind, "chops_per_s": round(cps, 1),
                                "cuts_per_s": round(cut_cps, 1), "short": m < len(src) / pitch - 1, "round": rd["round"]})
        if rd.get("crunch"):
            _crunch_layer(x, rd, lib, rnd, log)
        if rd.get("static_hiss"):
            _static_hiss(x, rd, rnd, fps, first_frame, n_frames, log)
        if "burst" in rd:
            if r + 1 < len(rounds):
                rd["_next_cut"] = rounds[r + 1]["cut_list"][0]["frame"]
            _v5_collapse(x, rd, lib, rnd, fps, first_frame, n_frames, log)
        sf = rounds_plan.scrape_frames(rd) if SCRAPE in lib else None
        if sf:                                           # the ending scrape: one soft push
            down, done, _ = sf
            src = samples[lib[SCRAPE][0]]
            n = min(len(src), int(((done - down) / fps + 0.25) * SR))
            seg = src[:n] * SCRAPE_GAIN
            fo = min(n, int(0.3 * SR))
            seg[-fo:] *= np.linspace(1, 0, fo) ** 2
            s0 = round((down - first_frame) / fps * SR)
            if 0 <= s0 < len(x):
                seg = seg[:len(x) - s0]
                x[s0:s0 + len(seg)] += seg
                log["scrape"] = {"frame": down, "time_s": round(s0 / SR, 5), "length_s": round(len(seg) / SR, 3),
                                 "file": os.path.basename(lib[SCRAPE][0]), "round": rd["round"]}
    return x[:int(round(n_frames / fps * SR))], log


# v5 (28 Nov 2026): one collapse sound per round, at its burst (library/sounds/v5, scripts/gen_sfx.py),
# and a quiet reverse crunch as the heap reassembles in the loop.
# Sound fix (30 Nov 2026, chat Claude's notes; DECISIONS.md): the drops were 4 to 8 dB louder than
# the chops. Now the chops are the main sound:
#   * round 1 (the halving): no crumble or drop, only the cut and a soft short thud as the halves land;
#   * every later collapse is levelled against that round's own chops (V5_UNDER_DB: its loudest
#     400 ms sits that far under the chops' loudest 400 ms, and its peak under theirs), cut short
#     (V5_TAIL_S) and high-passed so it never booms;
#   * the 10K explosion stays the one big moment, 30% quieter than before (gain 1.5 -> 1.05);
#   * the settle rattle and the falling sand sit low under the chops.
V5_MIX = 2                      # audio_log "v5_mix": 2 = the 30 Nov 2026 rules (the v5 checklist reads it)
V5_GAIN = {"explosion_whoomp": 1.05, "reverse_crunch": 0.35, "reverse_whoosh": 0.7}
# v6 (1 Dec 2026, short format test): the 10K powder pours straight down, so its sound is a soft
# sandy pour (the library's sand_fall takes) over the drop and the short hold, 5 dB under the chops;
# no whoomp, no whoosh and no reverse sound in the loop.
V5_UNDER_DB = {"pour_sand": 5.0, "collapse_chunks": 4.0, "collapse_cubes": 4.0, "collapse_fine": 4.0, "slump_sand": 4.0,
               "settle_rattle": 14.0, "sand_fall": 9.0, "thud": 7.0}
V5_PEAK_UNDER_DB = 4.0          # a collapse's peak stays at least this far under the chops' peak
V5_TAIL_S = {"collapse_chunks": 0.7, "collapse_cubes": 0.8, "collapse_fine": 0.8, "slump_sand": 0.8}
V5_HIGHPASS_HZ = 140            # takes the boom out of the collapses
LIB_FAMILY = {"pour_sand": "sand_fall"}     # sound families that reuse another family's library takes
THUD_FRAMES = 7                 # the halves land 7 frames after the cut (rounds.py, "halves")


def _onepole_hp(x, hz):
    a = math.exp(-2 * math.pi * hz / SR)
    y = np.empty_like(x)
    prev_x = prev_y = 0.0
    for i, v in enumerate(x):
        prev_y = a * (prev_y + v - prev_x)
        prev_x = v
        y[i] = prev_y
    return y


def highpass(x, hz=V5_HIGHPASS_HZ):
    """Two one-pole high-pass filters in a row (12 dB an octave): cuts the low boom."""
    return _onepole_hp(_onepole_hp(np.asarray(x, dtype=np.float64), hz), hz)


def thud(rnd):
    """A soft, short thud (about 0.15 s): a low knock of the halves landing on wood, made here,
    not generated (no ElevenLabs sound needed)."""
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 95 * (1 + 0.04 * rnd.uniform(-1, 1))
    body = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.035)
    nz = np.random.default_rng(rnd.randrange(1 << 30)).normal(0, 1, n)
    lp = np.empty(n); acc = 0.0; k = math.exp(-2 * math.pi * 700 / SR)
    for i in range(n):                                  # soft woody knock: low-passed noise
        acc = k * acc + (1 - k) * nz[i]
        lp[i] = acc
    knock = lp / (np.abs(lp).max() or 1) * np.exp(-t / 0.018)
    y = 0.8 * body + 0.5 * knock
    a = int(0.004 * SR)
    y[:a] *= np.linspace(0, 1, a)
    return y


def _loudest_400ms(x, t0, t1):
    if len(x) < int(0.4 * SR):                          # a short sound (the thud): measured padded
        x = np.concatenate([x, np.zeros(int(0.4 * SR) - len(x))])
    best = -99.0
    s, step, w = int(t0 * SR), int(0.1 * SR), int(0.4 * SR)
    e = max(s + 1, int(t1 * SR) - w)
    for i in range(max(0, s), min(e, len(x) - w) + 1, step):
        best = max(best, lufs(x[i:i + w]))
    return best


def _chop_ref(x, rd, fps, first_frame):
    """(loudest 400 ms loudness, peak in dB) of this round's chops, measured on the mix so far
    (the round's chops are placed before its collapse)."""
    t0 = (rd["cut_list"][0]["frame"] - first_frame) / fps
    t1 = max((rd["burst"] - first_frame) / fps, t0 + 0.5)
    seg = x[max(0, int(t0 * SR)):int(t1 * SR)]
    pk = 20 * math.log10(np.abs(seg).max() + 1e-12) if len(seg) else -99.0
    return _loudest_400ms(x, t0, t1), pk


def _v5_family(rd):
    if rd.get("look") == "powder":
        if rd.get("finale") in ("pour", "drop"):
            return "pour_sand"
        return "explosion_whoomp" if rd.get("finale") == "explode" else "slump_sand"
    if rd.get("look") in ("grains", "fine", "fine_cubes"):
        return "collapse_fine"
    return "collapse_chunks" if rd["cuts"] <= 10 else "collapse_cubes"


def _v5_events(rd, fps):
    """(family, frame, length in frames) of the round's v5 sounds."""
    if rd["cuts"] == 1:
        # round 1, the halving: just the cut and a soft thud as the two halves land (30 Nov 2026)
        return [("thud", rd["burst"] + THUD_FRAMES, 5)]
    end = rd.get("loop_start", rd["end"] + 1) - 1
    if rd.get("finale") in ("pour", "drop"):
        # one soft pour from the moment the powder lets go until the loop (drop + hold)
        return [("pour_sand", rd["burst"], end - rd["burst"] + 1)]
    ev = [(_v5_family(rd), rd["burst"], rd["burst_frames"])]
    if rd.get("finale") == "explode":
        # sand rains from just after the whoomp until the loop starts (covers the whole hold)
        ev.append(("sand_fall", rd["burst"] + 6, end - rd["burst"] - 6))
    else:
        # the settle rattle: from as the heap lands until the next round's first cut (no silent gap
        # between rounds; review 3), low under the chops
        st = rd["burst"] + max(12, rd["burst_frames"])
        ev.append(("settle_rattle", st, rd.get("_next_cut", rd["end"] + 1) - st))
    if rd.get("loop_start"):
        fam = "reverse_whoosh" if rd.get("finale") == "explode" else "reverse_crunch"
        ev.append((fam, rd["loop_start"], rd["loop_frames"] - 10))
    return ev


def _v5_collapse(x, rd, lib, rnd, fps, first_frame, n_frames, log):
    ref_l, ref_pk = _chop_ref(x, rd, fps, first_frame)
    for fam, frame, span in _v5_events(rd, fps):
        if (fam != "thud" and LIB_FAMILY.get(fam, fam) not in lib) or not (first_frame <= frame < first_frame + n_frames):
            continue
        if fam == "thud":
            path, src = "thud (made in audio_mix.py)", thud(rnd)
        else:
            path = rnd.choice(lib[LIB_FAMILY.get(fam, fam)])
            src = load(path)
            src = src / (np.abs(src).max() or 1.0)
        want = int(span / fps * SR)
        if fam in ("sand_fall", "settle_rattle", "pour_sand") and len(src) < want:
            # long gaps: the take loops with a crossfade so the sound never drops out
            xf = int(0.3 * SR)
            seg = src.copy()
            while len(seg) < want:
                nxt = src.copy()
                seg[-xf:] = seg[-xf:] * np.linspace(1, 0, xf) + nxt[:xf] * np.linspace(0, 1, xf)
                seg = np.concatenate([seg, nxt[xf:]])
        else:
            seg = src
        if fam in V5_TAIL_S:
            want = min(len(src), int(V5_TAIL_S[fam] * SR))  # a short tail, no long rumble
        elif fam in ("explosion_whoomp", "thud"):
            want = len(src)                                 # the whole take
        n = min(len(seg), max(want, int(0.6 * SR)) if fam not in ("reverse_whoosh", "reverse_crunch", "thud")
                else want + (0 if fam == "thud" else int(0.05 * SR)))
        if fam in V5_TAIL_S:
            n = min(len(seg), want)
        seg = seg[:n].copy()
        if fam in ("reverse_whoosh", "reverse_crunch"):
            # the reversed take ENDS on the seam: line its end up with the loop's last rewind frame
            seg = src[-n:].copy() if len(src) >= n else np.concatenate([np.zeros(n - len(src)), src])
            fi = min(n, int(0.2 * SR))
            seg[:fi] *= np.linspace(0, 1, fi)
        elif fam != "thud":
            fo = min(n, int((0.25 if fam in V5_TAIL_S else 0.35) * SR))
            seg[-fo:] *= np.linspace(1, 0, fo) ** 2
        if fam in V5_TAIL_S:
            seg = highpass(seg)
        # level: a fixed gain (explosion, loop sounds) or set under this round's chops
        if fam in V5_UNDER_DB:
            g_l = 10 ** ((ref_l - V5_UNDER_DB[fam] - _loudest_400ms(seg, 0, len(seg) / SR)) / 20)
            pk = np.abs(seg).max() or 1.0
            g_p = 10 ** ((ref_pk - V5_PEAK_UNDER_DB) / 20) / pk
            seg = seg * min(g_l, g_p)
        else:
            seg = seg / (np.abs(seg).max() or 1.0) * V5_GAIN[fam]
        s0 = round((frame - first_frame) / fps * SR)
        seg = seg[:len(x) - s0]
        x[s0:s0 + len(seg)] += seg
        rel = _loudest_400ms(seg, 0, len(seg) / SR) - ref_l
        log["v5_mix"] = V5_MIX
        log.setdefault("v5_sounds", []).append({"family": fam, "frame": frame, "file": os.path.basename(path),
                                                 "time_s": round(s0 / SR, 4), "length_s": round(len(seg) / SR, 3),
                                                 "round": rd["round"], "vs_chops_db": round(rel, 1)})


# Television (#038, 30 Nov 2026, chat Claude's notes): a plastic-and-glass crunch under the chops,
# and the TV's static hiss. No new ElevenLabs sounds: the crunch is cut from the library's own
# crumbly takes (collapse_fine, settle_rattle), the hiss is filtered noise made here.
CRUNCH_UNDER_DB = 6.0           # each crunch's peak this far under its chop's peak
CRUNCH_MS = 110
CRUNCH_HP_HZ = 1800             # bright, brittle: no thud in it
HISS_UNDER_DB = 9.0             # the hiss's loudness this far under round 1's chop


def _crunch_snips(lib, rnd):
    """Short bright crunches: the loudest moments of the library's crumbly takes, high-passed."""
    if "_crunch" in _CACHE:
        return _CACHE["_crunch"]
    out = []
    n = int(CRUNCH_MS / 1000 * SR)
    for fam in ("collapse_fine", "settle_rattle", "collapse_cubes"):
        for path in lib.get(fam, []):
            src = load(path)
            env = np.abs(src)
            for _ in range(4):                          # four different grabs from each take
                i = int(np.argmax(env))
                a = max(0, i - int(0.004 * SR))
                seg = highpass(src[a:a + n], CRUNCH_HP_HZ)
                if len(seg) < n:
                    break
                fo = int(0.05 * SR)
                seg[-fo:] *= np.linspace(1, 0, fo) ** 2
                seg /= (np.abs(seg).max() or 1.0)
                out.append(seg)
                env[max(0, i - n):i + n] = 0                # the next grab is somewhere else
    _CACHE["_crunch"] = out
    return out


_CACHE = {}


def _crunch_layer(x, rd, lib, rnd, log):
    """One crunch under every chop of the round (placed after the round's chops, so each one is
    levelled against the chop it sits under). In the 10K round they thin out (powder doesn't crunch)."""
    snips = _crunch_snips(lib, rnd)
    if not snips:
        return
    hits = [h for h in log["hits"] if h["round"] == rd["round"]]
    keep = 1.0 if rd["cuts"] <= 250 else 0.3
    n_done = 0
    for h in hits:
        if keep < 1.0 and rnd.random() > keep:
            continue
        s0 = int(round(h["time_s"] * SR))
        if s0 >= len(x):
            continue
        pk = np.abs(x[s0:s0 + int(0.03 * SR)]).max()
        seg = rnd.choice(snips) * pk * 10 ** (-(CRUNCH_UNDER_DB + rnd.uniform(-1.5, 1.5)) / 20)
        if h.get("short"):
            seg = seg[:int(0.05 * SR)].copy()
            seg[-int(0.015 * SR):] *= np.linspace(1, 0, int(0.015 * SR))
        seg = seg[:len(x) - s0]
        x[s0:s0 + len(seg)] += seg
        n_done += 1
    log.setdefault("crunch", []).append({"round": rd["round"], "layered": n_done, "of": len(hits)})


def _hiss(n, rnd):
    """TV static hiss: white noise, band-limited to about 1.5 to 9 kHz, with a light crackle."""
    g = np.random.default_rng(rnd.randrange(1 << 30))
    w = g.normal(0, 1, n)
    y = highpass(w, 1500)
    k = math.exp(-2 * math.pi * 9000 / SR)              # one-pole low-pass at 9 kHz
    acc, lp = 0.0, np.empty(n)
    for i in range(n):
        acc = k * acc + (1 - k) * y[i]
        lp[i] = acc
    blk = int(0.01 * SR)                                # crackle: the level wavers every 10 ms
    wav = np.repeat(1 + 0.25 * g.uniform(-1, 1, n // blk + 1), blk)[:n]
    return lp * wav


def _static_hiss(x, rd, rnd, fps, first_frame, n_frames, log):
    """Round 1: hiss from the first frame until the screen dies ("until", its last frame of static,
    ending in a soft click). The last round: "back_frames" of hiss at the very end of the loop,
    fading in, so the loop's seam runs into frame 1's hiss."""
    g = rd["static_hiss"]
    ref = HISS_REF.get("lufs")
    if ref is None:                                     # round 1's chop, measured on the mix so far
        t0 = (rd["cut_list"][0]["frame"] - first_frame) / fps
        ref = HISS_REF["lufs"] = _loudest_400ms(x, t0, t0 + 0.5)
    if "until" in g:
        a, b = 0, int(round((g["until"] + 1 - first_frame) / fps * SR))
    else:
        b = int(round(n_frames / fps * SR))
        a = b - int(round(g["back_frames"] / fps * SR))
    a, b = max(0, a), min(len(x), b)
    if b - a < 100:
        return
    h = _hiss(b - a, rnd)
    h *= 10 ** ((ref - HISS_UNDER_DB - _loudest_400ms(h, 0, len(h) / SR)) / 20)
    if "until" in g:
        fo = int(0.012 * SR)                            # it stops dead, with a tiny click
        h[-fo:] *= np.linspace(1, 0, fo)
        clk = np.zeros(int(0.006 * SR))
        clk[:int(0.001 * SR)] = np.abs(h).max() * 1.2
        h = np.concatenate([h, highpass(clk, 800)])
    else:
        fi = int(0.15 * SR)
        h[:fi] *= np.linspace(0, 1, fi)
    h = h[:len(x) - a]
    x[a:a + len(h)] += h
    log.setdefault("static_hiss", []).append({"round": rd["round"], "from_s": round(a / SR, 3),
                                              "to_s": round((a + len(h)) / SR, 3), "under_chop_db": HISS_UNDER_DB})


HISS_REF = {}


def place(scene, strips, rounds, fps, profile_name, first_frame=1, out_dir=None, n_frames=None, seed=4,
          flat_family=None):
    """Builds and masters the soundtrack, writes soundtrack.wav and lays it under the video.
    Returns the log (None if the library is empty: the video is then silent)."""
    lib = library()
    if SLOW not in lib and FAST not in lib:
        print("[audio] no v4 sounds in library/sounds yet: the video is silent", flush=True)
        return None
    n_frames = n_frames or (max(rd["end"] for rd in rounds) - first_frame + 1)
    dry, log = build(rounds, fps, first_frame, n_frames, seed, flat_family)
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
def check(log, rounds, mp4=None, fps=30, window=None):
    """For qc: the chops follow the cuts (one per cut up to 25 a second, thinned above,
    the finale building to 40); silence between passes and rounds; loudness and true
    peak in range. Returns [(name, ok, detail)]."""
    if not log:
        return [("AUDIO", True, "not checked: no sounds in library/sounds yet (video is silent)")]
    res = []
    # chops follow the cuts: recompute where every chop belongs and compare
    want = []
    for rd in rounds:
        finale = rd is rounds[-1] and rd.get("look") == "powder"
        want += [round(t, 4) for t, *_ in chop_times(rd, fps, finale)
                 if window is None or window[0] <= t < window[1] + 1]
    got = [h["frame"] for h in log["hits"]]
    same = len(got) == len(want) and all(abs(a - b) < 1e-3 for a, b in zip(got, want))
    n_cuts = sum(len(rd["cut_list"]) for rd in rounds)
    res.append(("AUDIO chops follow the cuts", same,
                f"{len(got)} chops for {n_cuts} cuts, each where the plan puts it" if same
                else f"{len(got)} chops, the plan wants {len(want)}"))
    # one chop per cut wherever cutting is at or under the limit
    slow_missing = 0
    for rd in rounds:
        for f, n, kind in strokes(rd):
            if window and not (window[0] <= f and f + 3 <= window[1]):
                continue                                  # sweep cut off by the edge of a test clip
            hs = [h for h in log["hits"] if h["stroke_frame"] == f and h.get("round", rd["round"]) == rd["round"]]
            if hs and all(h["cuts_per_s"] <= MAX_CPS + 1e-6 for h in hs) and len(hs) != n:
                slow_missing += 1
    res.append(("AUDIO one chop per cut (up to 25 a second)", slow_missing == 0,
                "every cut has its chop" if not slow_missing else f"{slow_missing} sweeps with the wrong number of chops"))
    # speeds: no round over 25 a second except the finale, which builds to about 40
    detail, ok = [], True
    for rd in rounds:
        hs = [h for h in log["hits"] if h.get("round") == rd["round"]]
        if len(hs) < 2:
            continue
        span = (hs[-1]["time_s"] - hs[0]["time_s"]) or 1
        top = max(h["chops_per_s"] for h in hs)
        finale = rd is rounds[-1] and rd.get("look") == "powder"
        whole = window is None or (window[0] <= rd["cut_list"][0]["frame"] and rd["cut_list"][-1]["frame"] <= window[1])
        if finale and not whole:
            ok &= top <= finale_cps(rd)[1] + 0.01
            detail.append(f"round {rd['round']} (part): {len(hs)} chops, {min(h['chops_per_s'] for h in hs):.0f} "
                          f"to {top:.0f} a second")
        elif finale:
            first_s = [h for h in hs if h["time_s"] - hs[0]["time_s"] < 1.0]
            last_s = [h for h in hs if hs[-1]["time_s"] - h["time_s"] < 1.0]
            start, end = min(h["chops_per_s"] for h in first_s), max(h["chops_per_s"] for h in last_s)
            fc = finale_cps(rd)
            ok &= start <= fc[0] + 2 and end >= fc[1] - 4
            detail.append(f"round {rd['round']}: {len(hs)} chops, {start:.0f} to {end:.0f} a second")
        else:
            ok &= top <= MAX_CPS + 0.01
            detail.append(f"round {rd['round']}: {len(hs)} chops, up to {top:.0f} a second")
    res.append(("AUDIO chop speed", ok, "; ".join(detail)))
    if log.get("flat_family"):
        wrong = [h for h in log["hits"] if (h["kind"] == "H") != (h["family"] == log["flat_family"])]
        nh = sum(1 for h in log["hits"] if h["kind"] == "H")
        res.append(("AUDIO flat cuts", not wrong, f"{nh} flat strokes use {log['flat_family']}; lengthwise and "
                    "cross cuts keep the wood chop/tick" if not wrong else f"{len(wrong)} hits use the wrong sound"))
    # (24 Nov 2026) no ending-scrape check: videos have no scrape from #005 on
    y = None
    if log.get("soundtrack") and os.path.exists(log["soundtrack"]):
        with wave.open(log["soundtrack"]) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2")[::2].astype(np.float64) / 32767
    if y is not None:
        if not mp4:                          # no delivered file yet: the pre-encode soundtrack
            L, tp = lufs(y), true_peak_db(y)
            res.append(("AUDIO loudness (pre-encode)", abs(L - TARGET_LUFS) <= 1.0,
                        f"{L:.1f} LUFS (target {TARGET_LUFS:.0f})"))
            res.append(("AUDIO true peak (pre-encode)", tp <= CEILING_DBTP + 0.05,
                        f"{tp:.2f} dBTP (limit {CEILING_DBTP})"))
        first = window[0] if window else min(rd["start"] for rd in rounds)
        loud_gaps = []
        for rd in rounds:                    # pauses: from 0.3 s after a pass's last hit to the next hit
            st = strokes(rd)
            for i in range(len(st) - 1):
                if st[i][2] != st[i + 1][2]:
                    if rd.get("wave") and st[i + 1][0] >= rd["burst"]:
                        continue                 # +hold: the collapse (and its sound) may begin in a turn pause
                    a = max(0, round((st[i][0] + 9 - first) / fps * SR))
                    b = min(len(y), round((st[i + 1][0] - first) / fps * SR)) - 1
                    if b > a and np.abs(y[a:b]).max() > 0:
                        loud_gaps.append(st[i][0])
        res.append(("AUDIO silence between passes", not loud_gaps,
                    "true silence in every pause between passes" if not loud_gaps
                    else f"{len(loud_gaps)} pauses not silent, first after frame {loud_gaps[0]}"))
    if mp4:
        try:
            d = load(mp4)
            res.append(("AUDIO in the video", d.size > 0 and np.abs(d).max() > 0.01,
                        f"sound track present, {len(d) / SR:.1f} s"))
        except Exception as e:
            res.append(("AUDIO in the video", False, f"could not read the video's sound: {e}"))
        res += check_delivered(mp4)
    return res


DELIVERY_LOWPASS_HZ = 15000
# 1 Dec 2026 (#038 television): its bright plastic/glass crunch made AAC overshoot so much that the
# 15 kHz cut needed a 3.6 dB peak trim, which dropped the mp4 to -14.6 LUFS (qc FAIL). A 12 kHz
# high-cut with a 1.5 dB trim gave -12.9 LUFS / -2.0 dBTP. So after 15 kHz alone, 12 kHz is tried
# alone, and any extra peak trim is searched at 12 kHz (phone speakers barely play above 12 kHz).
DELIVERY_LOWPASS_FALLBACK_HZ = 12000


def _trim_filter(t, lowpass_hz=DELIVERY_LOWPASS_HZ):
    """The delivery audio filter (28 Nov 2026, donut preview). AAC's peak overshoot comes from the
    sharp high-frequency clicks of the chops: a 15 kHz high-cut (above what phone speakers play)
    took the donut mp4 from +1.1 to -1.2 dBTP with no loss of loudness, where a 2 dB volume trim
    cost 2 LU and fell under -14 LUFS. t > 0 also limits only the peaks t dB harder (a brick-wall
    limiter at -1.5 - t dBFS, no auto gain) when the high-cut alone is not enough."""
    f = f"aformat=sample_fmts=fltp,lowpass=f={lowpass_hz}:p=2"
    if t > 0:
        lim = 10 ** ((CEILING_DBTP - t) / 20)
        f = f"aresample=192000,alimiter=limit={lim:.4f}:attack=0.5:release=40:level=0,aresample=48000," + f
    return f


def fit_delivered(mp4, wav, aim=DELIVERY_DBTP - 0.2, tries=6):
    """28 Nov 2026: AAC encoding adds 1.5-3 dB of true peak to the limited mix, so the -1.5 dBTP
    pre-encode ceiling alone still left the mp4 near 0 dBTP. Measures the encoded mp4; if it is over
    `aim`, re-encodes only the audio from the soundtrack WAV (the picture is copied untouched): first
    with the 15 kHz high-cut alone, then, if still over, searching for the smallest extra peak
    limiting that lands between aim - 0.5 and aim. Returns the peak trim in dB (0 when the high-cut
    was enough or nothing was needed); the caller logs it."""
    import shutil
    import subprocess
    tp0 = measure_file(mp4)["true_peak"]
    if tp0 <= aim:
        return 0.0
    tmp = mp4 + ".trim.mp4"

    def enc(t, lp=DELIVERY_LOWPASS_FALLBACK_HZ):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", _trim_filter(t, lp), "-c:a", "aac", "-b:a", "256k",
                        "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", tmp], check=True)
        return measure_file(tmp)["true_peak"]

    if enc(0.0, DELIVERY_LOWPASS_HZ) <= aim:      # the 15 kHz high-cut alone
        shutil.move(tmp, mp4)
        return 0.0
    if enc(0.0) <= aim:                           # the 12 kHz high-cut alone
        shutil.move(tmp, mp4)
        return 0.0
    lo, hi, best = 0.0, None, None               # lo: a trim that is too small; hi: one that passes
    t = 0.5
    for _ in range(tries):
        tp = enc(t)
        if tp <= aim:
            hi = t
            best = (t, tmp + ".best")
            shutil.copy(tmp, best[1])
            if tp >= aim - 0.5:
                break
        else:
            lo = t
        t = (lo + hi) / 2 if hi is not None else t + (tp - aim) + 0.1
    if best is None:                              # never passed: the strongest trim tried, +1 dB
        t = t + 1.0
        enc(t)
        best = (t, tmp + ".best")
        shutil.copy(tmp, best[1])
    shutil.move(best[1], mp4)
    if os.path.exists(tmp):
        os.remove(tmp)
    return round(best[0], 2)


def check_delivered(mp4):
    """Loudness and true peak of the delivered mp4 (28 Nov 2026: measured on the final file, not the
    pre-encode audio)."""
    try:
        m = measure_file(mp4)
    except Exception as e:
        return [("AUDIO loudness (mp4)", False, f"could not measure the mp4: {e}")]
    return [("AUDIO loudness (mp4)", MP4_LUFS[0] <= m["lufs"] <= MP4_LUFS[1],
             f"{m['lufs']:.1f} LUFS stereo (range {MP4_LUFS[0]:.0f} to {MP4_LUFS[1]:.0f})"),
            ("AUDIO true peak (mp4)", m["true_peak"] <= DELIVERY_DBTP,
             f"{m['true_peak']:.1f} dBTP after AAC, sample peak {m['sample_peak']:.1f} dBFS "
             f"(limit {DELIVERY_DBTP:.0f}; pre-encode ceiling {CEILING_DBTP})")]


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
