"""
Object cut sounds (25 Nov 2026, your spec; #008 tomato first). Audio only: the picture is copied
(ffmpeg -c:v copy), no Blender. Replaces remix_flat_object.py's flat-only version.

Rounds 1 to 3 use the object's own sounds, round 4 crossfades to the standard sounds, rounds 5
and 6 are standard (v4 chops and ticks, slice_only flat cuts):
  * vertical cuts (lengthwise and cross): the object's slice plays just before the board tock,
    so it sounds like slice -> tock. The tock is the v4 chop low-passed (4th order, TOCK_HZ), so
    the chop's own high slice part is dropped and the two never double up. The slice sits
    V_UNDER_DB (2 dB) under the tock.
  * flat cuts: the object's flat slice, no tock, F_UNDER_DB (3.5 dB) under the chop hits.
  * every object slice lasts at most 80% of the gap to the next cut on its pass, with a 5 ms
    fade-out (no pile-up); each is trimmed to its onset, pitch +-3% and level +-1.5 dB per cut.
The whole mix is built from audio_mix.build with the same seed, so every hit is exactly where it
is now. Levels are measured per round in the mastered mix (K-weighted 25 ms energy at each hit)
and corrected per round (3 passes). Mastered like every video (-15 LUFS, -1 dBTP).

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/remix_object_sounds.py \
        output/2026-11-24/008_tomato_vs_1000_cuts.mp4 \
        library/sounds/objects/tomato/vertical_slice_take1.wav library/sounds/objects/tomato/flat_slice_take4.wav \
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
TOCK_HZ = 1800.0
V_UNDER_DB = 2.0
F_UNDER_DB = 3.5
VARY_DB = 1.5
PITCH = 0.03
LEAD_MS = 55            # the slice starts this long before the tock (shorter when cuts are close)
MAX_MS = 200            # longest an object slice rings (end of a pass)
GAP_SHARE = 0.8
FADE_MS = 5


def biquad_lp(x, f0, q):
    w0 = 2 * math.pi * f0 / A.SR
    al = math.sin(w0) / (2 * q)
    c = math.cos(w0)
    b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, v in enumerate(x):
        o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, v, y1, o
        y[i] = o
    return y


def lowpass4(x):
    return biquad_lp(biquad_lp(x, TOCK_HZ, 0.5412), TOCK_HZ, 1.3066)


def k25(x, s0=0):
    y = A._k_weight(x)[s0: s0 + int(0.025 * A.SR)]
    return 10 * math.log10(np.mean(y * y) + 1e-20)


def trim_onset(x):
    env = np.convolve(np.abs(x), np.ones(int(A.SR * 0.003)) / (A.SR * 0.003), "same")
    on = int(np.argmax(env > env.max() * 0.2))
    return x[max(0, on - int(0.005 * A.SR)):]


def main():
    src_mp4, v_take, f_take, out_mp4 = (os.path.abspath(p) for p in sys.argv[1:5])
    files = os.path.splitext(src_mp4)[0] + "_files"
    rounds = json.load(open(os.path.join(files, "cutlog.json")))["rounds"]
    n_frames = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v",
                                   "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src_mp4],
                                  capture_output=True, text=True).stdout.strip())
    by_round = {rd["round"]: rd for rd in rounds}
    # object weight: 1 in rounds 1-3, 1 -> 0 across round 4, 0 in rounds 5 and 6
    r4 = by_round[4]
    t4a, t4b = (r4["start"] - 1) / FPS, r4["end"] / FPS

    def w(t):
        return 1.0 if t <= t4a else max(0.0, 1 - (t - t4a) / (t4b - t4a))
    ts = None
    # the same mix three times (same seed, so every random draw is identical)
    std_full, alog = A.build(rounds, FPS, 1, n_frames)
    keep = A.FLAT_GAIN[A.DEFAULT_FLAT]
    A.FLAT_GAIN[A.DEFAULT_FLAT] = 0.0
    chops_std, _ = A.build(rounds, FPS, 1, n_frames)
    lib = A.library()
    chop_files = set(lib[A.SLOW] + lib[A.FAST])
    load0 = A.load
    A.load = lambda p: lowpass4(load0(p)) if p in chop_files else load0(p)
    chops_tock, _ = A.build(rounds, FPS, 1, n_frames)
    A.load = load0
    A.FLAT_GAIN[A.DEFAULT_FLAT] = keep
    flats_std = std_full - chops_std
    ts = np.arange(len(chops_std)) / A.SR
    wv = np.clip(1 - (ts - t4a) / (t4b - t4a), 0, 1)
    bed = wv * chops_tock + (1 - wv) * (chops_std + flats_std)
    tock_db = float(np.median([k25(trim_onset(lowpass4(load0(p)))) for p in chop_files]))
    chop_db = float(np.median([k25(trim_onset(load0(p))) for p in chop_files]))
    vs, fs = trim_onset(load0(v_take)), trim_onset(load0(f_take))
    v_base = 10 ** ((tock_db - V_UNDER_DB - k25(vs)) / 20)
    f_base = 10 ** ((chop_db - F_UNDER_DB - k25(fs)) / 20)
    hits = alog["hits"]
    # next and previous cut on the same pass (same round, same kind, next in time)
    nxt, prv = {}, {}
    for i, h in enumerate(hits):
        for j in range(i + 1, len(hits)):
            g = hits[j]
            if g["round"] != h["round"]:
                break
            if g["kind"] == h["kind"]:
                nxt[i] = g["time_s"] - h["time_s"]
                break
            break                                      # a different kind next: the pass ended
        if i and hits[i - 1]["round"] == h["round"] and hits[i - 1]["kind"] == h["kind"]:
            prv[i] = h["time_s"] - hits[i - 1]["time_s"]
    fade = int(FADE_MS / 1000 * A.SR)

    def place(off_v, off_f):
        y = bed.copy()
        rnd = random.Random(29)
        for i, h in enumerate(hits):
            g_w = w(h["time_s"])
            pitch = 1 + rnd.uniform(-PITCH, PITCH)
            vary = rnd.uniform(-VARY_DB, VARY_DB)
            vert = h["kind"] != "H"
            h["object_weight"] = round(g_w, 3)
            if g_w <= 0:
                continue
            src = vs if vert else fs
            m = max(1, int(len(src) / pitch))
            seg = np.interp(np.arange(m) * pitch, np.arange(len(src)), src)
            gap = nxt.get(i, MAX_MS / 1000 / GAP_SHARE)
            L = int(min(MAX_MS / 1000, GAP_SHARE * gap) * A.SR)
            seg = seg[:L].copy()
            f_ = min(fade, len(seg))
            seg[len(seg) - f_:] *= np.linspace(1, 0, f_)
            lead = 0.0
            if vert:                                   # just before the tock
                lead = min(LEAD_MS / 1000, 0.3 * prv.get(i, 1.0), 0.3 * gap)
            s0 = int(round((h["time_s"] - lead) * A.SR))
            off = (off_v if vert else off_f).get(h["round"], 0.0)
            seg = seg[: max(0, len(y) - s0)] * (v_base if vert else f_base) * 10 ** ((vary + off) / 20) * g_w
            y[s0:s0 + len(seg)] += seg
            h["object_lead_ms"] = round(lead * 1000, 1)
            h["object_len_ms"] = round(len(seg) / A.SR * 1000, 1)
        return y

    def levels(wet):
        """Per round, median dB at each hit: vertical slice (at its own start, before the tock),
        tock (at the cut), flat slice."""
        k = A._k_weight(wet)
        n25 = int(0.025 * A.SR)
        lv = {}
        for h in hits:
            if h.get("object_weight", 0) < 0.99:
                continue                               # only rounds with the full object sound
            t = h["time_s"]
            def at(tt):
                s0 = int(round(tt * A.SR))
                seg = k[s0:s0 + n25]
                return 10 * math.log10(np.mean(seg * seg) + 1e-20)
            if h["kind"] == "H":
                lv.setdefault((h["round"], "flat"), []).append(at(t))
            else:
                lv.setdefault((h["round"], "tock"), []).append(at(t))
                if h.get("object_lead_ms", 0) >= 25:   # the slice's own window is clear of the tock
                    lv.setdefault((h["round"], "vslice"), []).append(at(t - h["object_lead_ms"] / 1000))
        return {key: float(np.median(v)) for key, v in lv.items()}

    off_v, off_f = {}, {}
    for _ in range(3):
        y = place(off_v, off_f)
        wet, stats = A.master(y)
        L = levels(wet)
        for r in range(1, 4):
            if (r, "tock") in L and (r, "vslice") in L:
                off_v[r] = off_v.get(r, 0.0) + ((L[(r, "tock")] - L[(r, "vslice")]) - V_UNDER_DB)
            if (r, "tock") in L and (r, "flat") in L:
                off_f[r] = off_f.get(r, 0.0) + ((L[(r, "tock")] - L[(r, "flat")]) - F_UNDER_DB)
        off_v[4], off_f[4] = off_v.get(3, 0.0), off_f.get(3, 0.0)    # round 4 (crossfade) like round 3
    # report: per round, in the mastered mix
    k = A._k_weight(wet)
    n25 = int(0.025 * A.SR)
    rep = {}
    for h in hits:
        s0 = int(round(h["time_s"] * A.SR))
        seg = k[s0:s0 + n25]
        rep.setdefault((h["round"], "flat" if h["kind"] == "H" else "vertical"), []).append(
            10 * math.log10(np.mean(seg * seg) + 1e-20))
    per_round = {}
    for r in range(1, 7):
        d = {}
        if (r, "vertical") in rep:
            d["vertical_hit_db"] = round(float(np.median(rep[(r, "vertical")])), 1)
        if (r, "flat") in rep:
            d["flat_hit_db"] = round(float(np.median(rep[(r, "flat")])), 1)
        if (r, "tock") in L:
            d["slice_under_tock_db"] = round(L[(r, "tock")] - L.get((r, "vslice"), float("nan")), 1)
            if (r, "flat") in L:
                d["flat_under_tock_db"] = round(L[(r, "tock")] - L[(r, "flat")], 1)
        d["object_weight"] = "1" if r <= 3 else ("1 -> 0" if r == 4 else "0 (standard)")
        per_round[r] = d
    # separate hits in rounds 5 and 6: 5 ms RMS envelope, the dip between two hits vs the hits
    env = np.sqrt(np.convolve(wet * wet, np.ones(int(0.005 * A.SR)) / (0.005 * A.SR), "same"))
    gaps = {}
    for r in (5, 6):
        tt = [h["time_s"] for h in hits if h["round"] == r]
        dips = []
        for a, b in zip(tt, tt[1:]):
            sa, sb = int(a * A.SR), int(b * A.SR)
            if sb - sa < int(0.012 * A.SR):
                continue
            pk = env[sa:sa + int(0.008 * A.SR)].max()
            lo = env[sa + int(0.006 * A.SR): sb].min()
            dips.append(20 * math.log10((lo + 1e-9) / (pk + 1e-9)))
        dips = np.array(dips)
        gaps[r] = {"pairs": len(dips), "median_dip_db": round(float(np.median(dips)), 1),
                   "share_dip_over_10db": round(float((dips < -10).mean()), 3)}
    # flat cuts: the object's flat slice, crossfading into slice_only (one family for qc's check that
    # flat cuts and chops use different sounds)
    alog["flat_family"] = "object_flat+slice_only"
    for h in hits:
        if h["kind"] == "H":
            h["family"] = "object_flat+slice_only"
    alog["object_sounds"] = {"vertical": os.path.relpath(v_take, A.PROJECT), "flat": os.path.relpath(f_take, A.PROJECT),
                             "tock_lowpass_hz": TOCK_HZ, "v_under_tock_db": V_UNDER_DB, "f_under_db": F_UNDER_DB,
                             "rounds": "1-3 object, 4 crossfade, 5-6 standard", "per_round": per_round,
                             "separate_hits_rounds_5_6": gaps}
    alog.update(stats)
    out_files = os.path.splitext(out_mp4)[0] + "_files"
    os.makedirs(out_files, exist_ok=True)
    wav = os.path.join(out_files, "soundtrack.wav")
    A.write_wav(wav, wet)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src_mp4, "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", out_mp4], check=True)
    alog["no_scrape"] = False
    alog["kept_frames"] = n_frames
    json.dump(alog, open(os.path.join(out_files, "audio_log.json"), "w"), indent=1)
    print(json.dumps({"per_round": per_round, "separate_hits_rounds_5_6": gaps, "lufs": stats["lufs"],
                      "true_peak": stats["true_peak_dbtp"]}, indent=1), flush=True)
    os.remove(wav)


main()
