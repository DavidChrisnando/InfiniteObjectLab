"""
Places the ASMR sounds from the cut log (CLAUDE.md section 8). Called by finish.py while
the final video is put together, so sound and picture come from the same cut log.

The sound library (made once, e.g. with ElevenLabs) lives in library/sounds/, one folder
per family, any number of files in each (.wav, .mp3, .flac, .ogg, .m4a):

    library/sounds/swish/        knife movement before a cut
    library/sounds/soft_cut/     soap, avocado, cake, pancake
    library/sounds/crisp_cut/    apple, cucumber
    library/sounds/hard_cut/     ice, crystal, chocolate, marble
    library/sounds/juicy_cut/    fruit, jelly
    library/sounds/rapid_chop/   longer clips (2 to 6 s) of fast chopping
    library/sounds/settle_tap/   pieces landing and touching
    library/sounds/powder/       soft powder pouring / sifting (optional; falls back to settle_tap)
    library/sounds/ambience/     quiet room tone (a clip of 10 s or more; it is looped)

A recipe picks a profile with "sound_profile" (see PROFILES). Missing folders are skipped
with a note, so a video can be made before the library is complete; with no sounds at
all the video is silent and qc says so.

Rules (CLAUDE.md):
  * one cut sound on every knife stroke, starting exactly on the stroke's frame
  * small random changes in pitch and volume, never the same file twice in a row
  * above about 10 cuts a second, single hits change to the rapid-chop texture
  * every placement is written to audio_log.json, which qc checks against the cut log

Check the library on its own:
    /Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/audio_mix.py
"""

import os
import json
import random

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(PROJECT, "library", "sounds")
EXTS = (".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aif", ".aiff")

PROFILES = {
    "soft":    {"cut": "soft_cut", "tap": "settle_tap"},
    "crisp":   {"cut": "crisp_cut", "tap": "settle_tap"},
    "crystal": {"cut": "hard_cut", "tap": "settle_tap"},
    "hard":    {"cut": "hard_cut", "tap": "settle_tap"},
    "juicy":   {"cut": "juicy_cut", "tap": "settle_tap"},
}
RAPID_CPS = 10.0         # cuts per second above which single hits become the rapid-chop texture
LEVELS = {               # volume of each layer (1.0 = as recorded); tuned once the sounds exist
    "cut": 0.9, "swish": 0.35, "tap": 0.45, "rapid": 0.8, "powder": 0.5, "ambience": 0.18}


def library():
    """{family: [file paths]} for every family folder that has sounds."""
    out = {}
    if not os.path.isdir(LIBRARY):
        return out
    for fam in sorted(os.listdir(LIBRARY)):
        d = os.path.join(LIBRARY, fam)
        if os.path.isdir(d):
            files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(EXTS))
            if files:
                out[fam] = files
    return out


def strokes(rd):
    """[(frame, cuts in that stroke, kind)] for one round, in order."""
    out = []
    for c in rd["cut_list"]:
        if out and out[-1][0] == c["frame"]:
            out[-1] = (c["frame"], out[-1][1] + 1, c["kind"])
        else:
            out.append((c["frame"], 1, c["kind"]))
    return out


def rate_at(st, i, fps):
    """Cuts per second around stroke i (over the neighbouring strokes)."""
    a, b = max(0, i - 3), min(len(st) - 1, i + 3)
    span = (st[b][0] - st[a][0]) / fps
    n = sum(s[1] for s in st[a:b + 1])
    return n / span if span > 0 else 0.0


class Channels:
    """Hands out VSE channels so strips never overlap (Blender refuses overlapping strips)."""
    def __init__(self, first=10, last=120):
        self.ends = {ch: -1 for ch in range(first, last + 1)}

    def take(self, start, length):
        for ch, end in self.ends.items():
            if end < start:
                self.ends[ch] = start + length
                return ch
        raise RuntimeError("audio_mix: out of video-editor channels; too many overlapping sounds")


def place(scene, strips, rounds, fps, profile_name, first_frame=1, seed=3):
    """Adds the sound strips to the video editor of `scene`. Frames in `rounds` are scene
    frames of the rendered animation; first_frame is the animation frame that is video
    frame 1. Returns the placement log (also used by qc), or None if there are no sounds."""
    lib = library()
    if not lib:
        print("[audio] no sounds in library/sounds yet: the video is silent", flush=True)
        return None
    prof = PROFILES.get(profile_name or "soft", PROFILES["soft"])
    rnd = random.Random(seed)
    chans = Channels()
    sounds = {}
    log = {"profile": profile_name, "placements": [], "missing": []}
    last_pick = {}

    def sound(path):
        if path not in sounds:
            import bpy
            sounds[path] = bpy.data.sounds.load(path, check_existing=True)
        return sounds[path]

    lengths = {}

    def length_frames(path):
        if path not in lengths:
            sound(path)
            try:
                import aud
                a = aud.Sound(path)
                lengths[path] = max(1, int(a.length / a.specs[0] * fps) + 1)
            except Exception:
                lengths[path] = fps * 2                   # unknown: assume 2 s
        return lengths[path]

    def pick(fam):
        files = lib.get(fam)
        if not files:
            if fam not in log["missing"]:
                log["missing"].append(fam)
            return None
        choices = [f for f in files if f != last_pick.get(fam)] or files
        f = rnd.choice(choices)
        last_pick[fam] = f
        return f

    def add(fam, path, frame, volume, pitch=1.0, kind=None, cuts=None):
        v_frame = frame - first_frame + 1                 # video frame
        if v_frame < 1:
            return
        n = length_frames(path)
        ch = chans.take(v_frame, n)
        st = strips.new_sound(f"{fam}_{v_frame}_{ch}", path, channel=ch, frame_start=v_frame)
        st.volume = volume
        if hasattr(st, "pitch"):
            st.pitch = pitch
        log["placements"].append({"frame": frame, "video_frame": v_frame, "family": fam,
                                  "file": os.path.relpath(path, PROJECT), "volume": round(volume, 3),
                                  "pitch": round(pitch, 3), "kind": kind, "cuts": cuts})

    for rd in rounds:
        st = strokes(rd)
        fast_from = None
        for i, (f, n, kind) in enumerate(st):
            fast = rate_at(st, i, fps) > RAPID_CPS
            if fast:
                # rapid-chop texture: one clip after another while the cutting stays fast
                if fast_from is None or f >= fast_from:
                    path = pick("rapid_chop") or pick(prof["cut"])
                    if path:
                        add("rapid_chop" if "rapid_chop" in lib else prof["cut"], path, f,
                            LEVELS["rapid"] * rnd.uniform(0.9, 1.05), rnd.uniform(0.97, 1.03), kind, n)
                        fast_from = f + length_frames(path) - 3
                # quieter single hits on top keep every stroke audible and in sync
                path = pick(prof["cut"])
                if path:
                    add(prof["cut"], path, f, LEVELS["cut"] * 0.35 * rnd.uniform(0.8, 1.1),
                        rnd.uniform(0.92, 1.1), kind, n)
                continue
            fast_from = None
            gap = (f - st[i - 1][0]) if i else 99
            if gap >= 6:                                   # time to hear the knife move
                path = pick("swish")
                if path:
                    add("swish", path, max(rd["start"], f - min(8, gap - 2)),
                        LEVELS["swish"] * rnd.uniform(0.8, 1.1), rnd.uniform(0.9, 1.1))
            path = pick(prof["cut"])
            if path:
                add(prof["cut"], path, f, LEVELS["cut"] * rnd.uniform(0.85, 1.05), rnd.uniform(0.9, 1.1), kind, n)
        # pieces landing: a few taps while each round's heap builds (real cubes), or a soft
        # pour for the powder rounds
        tap_fam = "powder" if rd["round"] >= 4 and "powder" in lib else prof["tap"]
        cross = [s for s in st if s[2] == "X"]
        step = max(1, len(cross) // 12)
        for f, n, _ in cross[::step]:
            path = pick(tap_fam)
            if path:
                add(tap_fam, path, f + 3, LEVELS["powder" if tap_fam == "powder" else "tap"] * rnd.uniform(0.7, 1.0),
                    rnd.uniform(0.85, 1.15))
    # quiet room tone under everything, looped
    amb = lib.get("ambience")
    end = max(rd["end"] for rd in rounds)
    if amb:
        f = first_frame
        while f <= end:
            path = rnd.choice(amb)
            n = length_frames(path)
            add("ambience", path, f, LEVELS["ambience"])
            f += max(fps, n - 15)
    log["sound_files"] = sum(len(v) for v in lib.values())
    print(f"[audio] {len(log['placements'])} sounds placed"
          + (f"; missing families: {', '.join(log['missing'])}" if log["missing"] else ""), flush=True)
    return log


def check(log, rounds, mp4=None):
    """For qc: every knife stroke has a cut sound (or the rapid-chop texture) starting on
    its frame, and the mixed audio doesn't clip. Returns [(name, ok, detail)]."""
    res = []
    if not log:
        return [("AUDIO", True, "not checked: no sounds in library/sounds yet (video is silent)")]
    placed = {p["frame"] for p in log["placements"] if p["kind"]}
    missing = [f for rd in rounds for f, _, _ in strokes(rd) if f not in placed]
    total = sum(len(strokes(rd)) for rd in rounds)
    res.append(("AUDIO in sync", not missing,
                f"a cut sound starts on all {total} knife strokes" if not missing
                else f"{len(missing)} strokes without a sound, first at frame {missing[0]}"))
    if mp4:
        try:
            import aud
            import numpy as np
            data = np.asarray(aud.Sound(mp4).data())
            peak = float(np.abs(data).max()) if data.size else 0.0
            rms = float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) if data.size else 0.0
            peak_db = 20 * np.log10(max(peak, 1e-9))
            rms_db = 20 * np.log10(max(rms, 1e-9))
            res.append(("AUDIO no clipping", peak_db < -0.5, f"peak {peak_db:.1f} dBFS"))
            res.append(("AUDIO loudness", -30 <= rms_db <= -10, f"average level {rms_db:.1f} dBFS (aim -20 to -14)"))
        except Exception as e:
            res.append(("AUDIO levels", False, f"could not read the video's sound: {e}"))
    return res


if __name__ == "__main__":
    lib = library()
    need = ["swish", "soft_cut", "rapid_chop", "settle_tap", "ambience"]
    print(f"Sound library: {LIBRARY}")
    for fam in sorted(set(need) | set(lib)):
        print(f"  {fam:12s} {len(lib.get(fam, [])):3d} files" + ("" if lib.get(fam) else "   <- missing"))
    print(json.dumps({"ready_for_soft_profile": all(f in lib for f in need)}))
