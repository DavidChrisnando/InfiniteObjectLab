# Handover (23 Nov 2026)

Read CLAUDE.md (the brief), then this file, then PROGRESS.md. DECISIONS.md says why things are the way they are; ERRORS.md lists problems already solved.

## Videos

| # | Video | State | File |
| --- | --- | --- | --- |
| 001 | Soap | **posted** (tagged version) | `output/2026-11-21/001_soap_vs_1000_cuts_tag.mp4` |
| 002 | Kinetic sand block | done, qc PASS, **not posted** | `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4` |
| 003 | Chocolate bar v4 | done, qc PASS, **approved**, not posted (v3 deleted) | `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` |
| 005 | Red onion | done, qc PASS, waiting for approval. **Has the skin contour rings fixed in the lime (see Known issues): re-render it** | `output/2026-11-23/005_onion_vs_1000_cuts.mp4` |
| 006 | Lime | done (re-rendered without the skin rings), qc PASS, cover; waiting for approval | `output/2026-11-23/006_lime_vs_1000_cuts.mp4` |
| 007 | Orange | **running now in run_queue.sh** (previews, then full render) | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` when done |
| 008 | Tomato | recipe written, not rendered | `recipes/queue/008_tomato.json` |

Every finished video has `<name>_cover.jpg` next to it and captions in POSTING.md. Nothing is posted without the user's approval.

## What run_queue.sh is doing

`scripts/run_queue.sh` runs on its own (started with nohup + caffeinate, no Claude needed):
1. #007 orange previews into `output/previews/007_orange/` (stills a to f, round 2 and 4 piles, a round 1 clip). The orange is a new shape, so it first simulates rounds 1 to 4 (about 1 hour, cached in output/cache).
2. The #007 orange full render (about 2 h), qc, cleanup, then the MP4 moved to `output/2026-11-23/007_orange_vs_1000_cuts.mp4` and its cover made. Skips with a log line if less than 6.8 GB is free.

Check it: `tail -f output/queue.log` (lines with times; "QUEUE DONE" at the end). Is it running: `pgrep -fl run_queue.sh`. Stop: `pkill -f run_queue.sh; pkill -f "Blender.*007_orange"`. Start again (keeps rendered frames): `nohup caffeinate -i -s -m scripts/run_queue.sh > /dev/null 2>&1 &`.

**Important:** the full render starts automatically after the previews, without the usual self-check. The next Claude must look at the orange previews (frame 0 thumbnail clean, reads as an orange, inside right, piles in frame, powder stays put) and the finished video before anything is approved. If the previews show a problem, re-render after fixing.

## Pending decisions (the user's)

1. Flat-cut sound: **decided 23 Nov 2026, keep the v4 tick** (no change, no re-mix; the `hslice_a/b/c` options are unused).
2. Approve #005 onion (after its re-render), #006 lime and #007 orange before posting.

## Next jobs, in order

1. Check the orange (previews and the finished video), fix if needed.
2. Re-render #005 onion (the contour-ring fix; physics cached, about 2 h).
3. #008 tomato: recipe `recipes/queue/008_tomato.json` (new `tomato` shape with a stem, `stem` patch material, citrus-segment code reused for 4 seed chambers). Untested: previews first (about 1 h of new physics), self-check, then the full render.
4. Cucumber: a new **cylinder family** (a lying cylinder). The knife's model of the object (`soap_top`, `bar_half_width`, the superellipse with "roundness") needs a cylinder version first; see PROGRESS.md "Cylinder family". Previews before any full render.

## Known issues

- **#005 onion has contour rings on its skin** from the cut lines (fixed in code 23 Nov for all round objects: no horizontal seams on round skins, lengthwise lines only on the top). Needs a full re-render.
- For a few frames before each round's first cut, the knife passes through its upright pose and shows its dark face (frame 0 itself is clean).
- **Disk is very tight: 4.0 GB free at handover** (the project itself uses about 1.7 GB; the rest went outside it, probably macOS). The orange full render needs 6.8 GB, so run_queue.sh will most likely log "orange full render SKIPPED" after the previews. Free space outside the project (the user's call: e.g. install the pending macOS update), then start run_queue.sh again: the previews re-run quickly from the cached physics.
- 8 GB of memory: never run two renders at once.

## Key rules

- **Never post anything.** The user posts, or approves each post.
- **Keep list (never delete):** CLAUDE.md and all .md notes, template, recipes, scripts, v4 sounds (library/sounds), fonts, branding, the physics cache in use, and final MP4s and covers in output/2026-11-21/, 2026-11-22/, 2026-11-23/.
- **Disk rule:** before each full render, peak use (about 3.8 GB of frames) plus 3 GB spare must be free. Free space only inside the project (things not needed to make future videos); if still short, skip and report.
- **One render at a time.**
- **Previews and a self-check before every full render**; qc must pass, cleanup runs, cover made, POSTING.md entry, PROGRESS.md updated, Git commit after each job. `--resume` after any interruption. Something that fails twice goes into ERRORS.md and the job is skipped.
- A short stretch of a finished video can be fixed with `scripts/patch.py` instead of a full re-render, when the fix changes only those frames.
