"""
Realism profiles (21 Dec 2026, after the papaya pilot7 batch, ChatGPT + David): named, reusable bundles of the
recipe settings that made an object look real, so the next object starts from what worked instead of from scratch.

A profile is recipes/realism_profiles/<name>.json:
    {"_about": "...", "inherits": ["dry_cut_face", "organic_heap"],
     "set": {"material.inside.specular": 0.15, "realism.wet": 0.0, "heap_dome": {...}}}
"set" keys are dotted paths into the recipe ("a.b.c" -> recipe["a"]["b"]["c"]); missing levels are created. A profile's
"inherits" are applied first, in order, then its own "set" (so a profile refines the ones it builds on).

A recipe opts in (nothing changes for recipes without it):
    "realism_profile": "papaya_v7"            (or a list, applied left to right)
    "realism_profile_overrides": {"heap_dome.max_h": 0.3}     (dotted paths; these win over every profile)
Precedence: recipe < profiles (left to right) < realism_profile_overrides. Applied in rounds.main() right after the
recipe is read, before anything is built, so stills, clips, batches and full renders all see the same settings.
The applied paths are recorded in recipe["_profile_applied"] (and printed) so a render's look can be traced.

Command line (no Blender needed):
    python3 scripts/realism_profiles.py --list
    python3 scripts/realism_profiles.py <recipe.json>            what the profiles set, old -> new
    python3 scripts/realism_profiles.py --check <recipe.json> <reference.json>
        resolve the recipe and compare every profile-set path against a reference recipe (regression test)
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(os.path.dirname(HERE), "recipes", "realism_profiles")
_MISSING = object()


def load(name, _seen=()):
    """The profile's resolved list of (path, value), inherits first. Errors name the file to fix."""
    if name in _seen:
        raise ValueError(f"realism profile loop: {' -> '.join(_seen + (name,))}")
    p = os.path.join(DIR, name + ".json")
    if not os.path.isfile(p):
        have = ", ".join(sorted(f[:-5] for f in os.listdir(DIR) if f.endswith(".json"))) if os.path.isdir(DIR) else "none"
        raise ValueError(f"no realism profile '{name}' (looked for {p}; available: {have})")
    prof = json.load(open(p))
    out = []
    for parent in prof.get("inherits", []):
        out += load(parent, _seen + (name,))
    out += list(prof.get("set", {}).items())
    return out


def _get(d, path):
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return _MISSING
        d = d[k]
    return d


def _set(d, path, value):
    ks = path.split(".")
    for k in ks[:-1]:
        if not isinstance(d.get(k), dict):
            d[k] = {}
        d = d[k]
    d[ks[-1]] = copy.deepcopy(value)


def apply(recipe, verbose=True):
    """Apply the recipe's realism_profile(s) in place and return the recipe. No-op without the key."""
    names = recipe.get("realism_profile")
    if not names:
        return recipe
    names = [names] if isinstance(names, str) else list(names)
    applied = []
    for n in names:
        for path, value in load(n):
            old = _get(recipe, path)
            _set(recipe, path, value)
            applied.append({"path": path, "profile": n, "old": None if old is _MISSING else old, "new": value})
    for path, value in (recipe.get("realism_profile_overrides") or {}).items():
        old = _get(recipe, path)
        _set(recipe, path, value)
        applied.append({"path": path, "profile": "overrides", "old": None if old is _MISSING else old, "new": value})
    recipe["_profile_applied"] = applied
    if verbose:
        print(f"[realism_profiles] {', '.join(names)}: {len(applied)} settings "
              f"({', '.join(sorted({a['path'] for a in applied}))})", flush=True)
    return recipe


def _main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--list":
        for f in sorted(os.listdir(DIR)):
            if f.endswith(".json"):
                p = json.load(open(os.path.join(DIR, f)))
                print(f"{f[:-5]:22s} {p.get('_about', '')[:90]}  inherits {p.get('inherits', [])}")
        return 0
    if argv[0] == "--check":
        r = apply(json.load(open(argv[1])), verbose=False)
        ref = json.load(open(argv[2]))
        bad = 0
        for a in r["_profile_applied"]:
            want = _get(ref, a["path"])
            got = _get(r, a["path"])
            ok = want == got
            bad += not ok
            print(f"{'OK  ' if ok else 'DIFF'} {a['path']}: {json.dumps(got)}" + ("" if ok else f"  (reference {json.dumps(want)})"))
        print(f"{'PASS' if not bad else 'FAIL'}: {len(r['_profile_applied']) - bad} of {len(r['_profile_applied'])} match")
        return 1 if bad else 0
    r = apply(json.load(open(argv[0])), verbose=False)
    for a in r.get("_profile_applied", []):
        print(f"{a['profile']:16s} {a['path']}: {json.dumps(a['old'])} -> {json.dumps(a['new'])}")
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
