"""
Recipe pre-check (21 Dec 2026, chat Claude 05:20: "recipe pre-check before queueing"). Catches, in a second and
without Blender, the mistakes that stopped renders and stills on 20 Dec, before they take the render lock:
  - powder_look shares: one per powder colour, summing to exactly 1 (macaron, jelly cup, Gummy Bear 2 stopped on it)
  - heap_mix: colour indices inside powder_colors, weights the same length
  - object shape: a known builder; silhouette shapes: "size" equal to the outline's real extent
  - realism_profile: every named profile exists and resolves
  - teaser rule (chat Claude 05:20): "next_object", when set, must be an object whose full video has already passed
    (a video in output/<date>/ whose recipe title ends with that name); empty = "Follow for tomorrow's cut"
Run with Blender's Python (numpy for the silhouette check):
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/precheck.py <recipe.json> [...]
Exit 0 = all PASS, 1 = a FAIL (the lines say what to fix). full_render.sh and fix_stills.sh run it first.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def shapes():
    src = open(os.path.join(HERE, "objects.py")).read()
    block = src[src.index("SHAPES = {"):]
    block = block[:block.index("}") + 1]
    return set(re.findall(r'"([a-z_0-9]+)"\s*:', block))


def passed_titles():
    """Object names (title after ': ') of every recipe whose full video exists in output/<date>/."""
    have = {os.path.basename(m)[:-4] for m in glob.glob(os.path.join(P, "output", "20*", "*.mp4"))}
    out = {}
    for rp in glob.glob(os.path.join(P, "recipes", "queue", "*.json")):
        stem = os.path.basename(rp)[:-5]
        num, _, rest = stem.partition("_")
        m = re.match(r"(.*)_(v6\w*|v7\w*)$", rest)
        if not m:
            continue
        name = f"{num}_{m.group(1)}_1_vs_10000_cuts_{m.group(2)}"
        if name in have:
            try:
                t = json.load(open(rp)).get("title", "")
            except ValueError:
                continue
            if ":" in t:
                out[t.split(":", 1)[1].strip().lower()] = name
    return out


def check(path, _titles=[]):
    res = []
    ok = lambda c, msg: res.append(("PASS" if c else "FAIL", msg))
    try:
        r = json.load(open(path))
    except Exception as e:
        return [("FAIL", f"not valid JSON: {e}")]
    if r.get("realism_profile"):
        try:
            import realism_profiles
            realism_profiles.apply(r, verbose=False)
            ok(True, f"realism_profile {r['realism_profile']} resolves ({len(r['_profile_applied'])} settings)")
        except Exception as e:
            ok(False, f"realism_profile: {e}")
    m = r.get("material", {})
    pc = m.get("powder_colors")
    sh = (m.get("powder_look") or {}).get("shares")
    if pc and sh:
        ok(len(sh) == len(pc), f"powder_look shares: {len(sh)} for {len(pc)} powder colours (need one each)")
        ok(abs(sum(sh) - 1) < 1e-9, f"powder_look shares sum to {sum(sh):.10f} (need exactly 1; make the last 1 - the others)")
    hm = m.get("heap_mix")
    if hm and pc:
        ci = hm.get("colors", [])
        ok(all(0 <= i < len(pc) for i in ci), f"heap_mix colours {ci} inside powder_colors 0..{len(pc) - 1}")
        if "weights" in hm:
            ok(len(hm["weights"]) == len(ci), "heap_mix weights: one per colour")
    shape = r.get("object", {}).get("shape")
    if shape:
        ok(shape in shapes(), f"object shape '{shape}' is a known builder (objects.SHAPES)")
        try:
            import silhouette
            if shape in silhouette.SHAPES:
                silhouette.use(shape)
                x0, x1, y0, y1 = silhouette.bbox()
                X, W = r["object"]["size"][:2]
                good = abs((x1 - x0) - X) <= 0.001 and abs((y1 - y0) - W) <= 0.001
                ok(good, f"silhouette size {X} x {W} vs outline {x1 - x0:.4f} x {y1 - y0:.4f}")
        except ImportError:
            res.append(("SKIP", "silhouette size (run with Blender's python for numpy)"))
    if r.get("end_card") == "next":
        nxt = (r.get("next_object") or "").strip()
        if not nxt:
            ok(True, "end card: generic \"Follow for tomorrow's cut\"")
        else:
            if not _titles:
                _titles.append(passed_titles())
            hit = _titles[0].get(nxt.lower())
            ok(bool(hit), f"teaser rule: next_object '{nxt}' " + (f"has a passed video ({hit})" if hit else
               "has NO passed full video yet: use \"\" (Follow for tomorrow's cut) until it passes"))
    return res


def main(paths):
    bad = 0
    for p in paths:
        res = check(p)
        f = [x for x in res if x[0] == "FAIL"]
        bad += bool(f)
        print(f"PRECHECK {os.path.basename(p)}: {'FAIL' if f else 'PASS'}")
        for s, msg in res:
            print(f"  {s:4s} {msg}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
