"""Prints the physics cache file each round of a recipe uses, without simulating or rendering.

Used to decide which files in output/cache are still needed (disk clean-up, 23 Nov 2026):
a cache file no current recipe names can be deleted safely (it would only be made again if a
recipe with that exact shape and timing came back).

Run (one round per run, so Blender's memory stays low; never while a render is running):
  /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend \
      --python scripts/cache_keys.py -- recipes/queue/006_lime.json --rounds 4
Prints a line "CACHEKEY <recipe> round <n> fall_<key>.npz <present|MISSING>" and stops.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rounds  # noqa: E402

_argv = sys.argv[sys.argv.index("--") + 1:]
_recipe = os.path.basename(_argv[0])


def _keys_only(pieces, centres, rd, size, cache_dir, seed=7):
    key = rounds.fall_cache_key(pieces, rd, size, seed)
    f = f"fall_{key}.npz"
    state = "present" if os.path.exists(os.path.join(cache_dir, f)) else "MISSING"
    print(f"CACHEKEY {_recipe} round {rd['round']} {f} {state}", flush=True)
    raise SystemExit(0)          # stop here: nothing is simulated, animated or rendered


rounds.simulate_fall = _keys_only
rounds.main()
