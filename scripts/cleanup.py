"""
Cleanup after every video (22 Nov 2026). Called by produce.py once the video is made and qc has
checked it (passed or failed); can also be run by hand:

    python3 scripts/cleanup.py <video folder> <recipe name> [--dry-run]

Deletes, for that video only:
  * its rendered frame images (frames/ and qc_frames/ folders in the video folder)
  * its test files: folders in output/tests/ made from the same recipe (their cutlog.json
    names it), and frames and scene.blend dumps in output/previews/<recipe name>*/ (preview
    videos and stills there are kept)
  * the scene.blend dump in the video folder (the recipe rebuilds it)
Keeps: the final MP4 and its reports, the recipe, output/cache (physics), preview stills,
and everything belonging to other videos. Prints the space freed.
"""

import os
import sys
import json
import shutil

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _size(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def _recipe_of(folder):
    try:
        return json.load(open(os.path.join(folder, "cutlog.json"))).get("recipe")
    except (OSError, ValueError):
        return None


def targets(video_dir, recipe_name):
    """Everything cleanup would delete, as a list of paths."""
    video_dir = os.path.abspath(video_dir)
    out = [os.path.join(video_dir, d) for d in ("frames", "qc_frames") if os.path.isdir(os.path.join(video_dir, d))]
    for nm in ("scene.blend", "scene.blend1"):     # .blend1 = Blender's backup when a run is resumed
        if os.path.isfile(os.path.join(video_dir, nm)):
            out.append(os.path.join(video_dir, nm))
    tests = os.path.join(PROJECT, "output", "tests")
    if os.path.isdir(tests):
        for d in sorted(os.listdir(tests)):
            p = os.path.join(tests, d)
            if os.path.isdir(p) and os.path.abspath(p) != video_dir and _recipe_of(p) == recipe_name:
                out.append(p)
    previews = os.path.join(PROJECT, "output", "previews")
    if os.path.isdir(previews):
        for d in sorted(os.listdir(previews)):
            p = os.path.join(previews, d)
            if not (os.path.isdir(p) and (d.startswith(recipe_name) or _recipe_of(p) == recipe_name)):
                continue
            for root, dirs, files in os.walk(p):
                for sub in list(dirs):
                    if sub in ("frames", "qc_frames"):
                        out.append(os.path.join(root, sub))
                        dirs.remove(sub)
                # preview folders are kept for review (your rule, 22 Nov 2026): only their frames and
                # scene dumps go; preview videos and stills stay
                out += [os.path.join(root, f) for f in files if f in ("scene.blend", "scene.blend1")]
    return out


def run(video_dir, recipe_name, dry_run=False):
    paths = targets(video_dir, recipe_name)
    freed = 0
    for p in paths:
        freed += _size(p)
        if dry_run:
            print(f"[cleanup] would delete {os.path.relpath(p, PROJECT)}", flush=True)
            continue
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.exists(p):
            os.remove(p)
    free = shutil.disk_usage(PROJECT).free
    verb = "would free" if dry_run else "freed"
    print(f"[cleanup] {recipe_name}: {len(paths)} items, {verb} {freed / 1e9:.2f} GB; "
          f"free disk space now {free / 1e9:.1f} GB", flush=True)
    return freed


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    run(args[0], args[1], dry_run="--dry-run" in sys.argv)
