# Handover (23 Nov 2026, updated 23:40)

Read CLAUDE.md (the brief), then this file, then PROGRESS.md. DECISIONS.md says why things are the way they are; ERRORS.md lists problems already solved.

## Videos

| # | Video | State | File |
| --- | --- | --- | --- |
| 001 | Soap | **posted** (tagged version) | `output/2026-11-21/001_soap_vs_1000_cuts_tag.mp4` |
| 002 | Kinetic sand block | done, qc PASS, **not posted** | `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4` |
| 003 | Chocolate bar v4 | **posted** | `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` |
| 005 | Red onion | **re-rendered without the skin rings** 23 Nov, qc PASS 32/32, waiting for approval | `output/2026-11-23/005_onion_vs_1000_cuts.mp4` |
| 006 | Lime | done, qc PASS, **approved**, not posted | `output/2026-11-23/006_lime_vs_1000_cuts.mp4` |
| 007 | Orange (material v2) | done 23 Nov, qc PASS 32/32, waiting for approval | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` |
| 008 | Tomato (material v2) | previews done and checked (physics cached), **full render waits for the user's approval** | `output/previews/008_tomato/` |

Every finished video has `<name>_cover.jpg` next to it and captions in POSTING.md. Nothing is posted without the user's approval.

## How jobs run now (23 Nov 2026 evening)

- Full video: `nohup caffeinate -i -s -m scripts/full_render.sh <rec> <name> > /dev/null 2>&1 &` (disk check, render, qc, cleanup, cover; a re-render replaces the old file only after qc PASS). Log: `output/queue.log`, last line `JOB DONE <rec> PASS|FAIL|SKIPPED`.
- Previews: `nohup caffeinate -i -s -m scripts/previews.sh <rec> > /dev/null 2>&1 &` (never starts a full render). Last line `PREVIEWS DONE <rec>`.
- Both write frames to `~/IOL_render` because **~/Documents is synced to iCloud** and macOS moves project files to the cloud (ERRORS.md, 23 Nov). `run_queue.sh` is retired (it started the full render without the self-check).
- Which physics caches recipes use: `scripts/cache_keys.py` (list in `output/cache_keys_23nov.txt`).

## Pending decisions (the user's)

1. Approve #005 onion and #007 orange before posting.
2. Tomato: full render as v2, or add a leafy green top first (new physics, about 1 h).
3. Move the project out of iCloud-synced Documents (recommended: `~/InfiniteObjectLab`, then update the paths in the scripts), or turn off Optimize Mac Storage.

## Next jobs, in order

1. #008 tomato full render once approved: `scripts/full_render.sh 008_tomato 008_tomato_vs_1000_cuts` (physics cached), then a POSTING entry.
2. Cucumber: a new **cylinder family** (a lying cylinder). The knife's model of the object needs a cylinder version first; see PROGRESS.md "Cylinder family". Previews before any full render.

## Known issues

- For a few frames before each round's first cut, the knife passes through its upright pose and shows its dark face (frame 0 itself is clean).
- **Disk: 11 GB free** (23 Nov, 23:40) after the user approved a Mac clean-up. A macOS update being prepared in the background (`MSUPrepareUpdate`) takes space now and then.
- **Project inside iCloud Drive:** files become cloud-only placeholders; reads and Git can stall for minutes (ERRORS.md).
- 8 GB of memory: never run two renders at once.

## Key rules

- **Never post anything.** The user posts, or approves each post.
- **Keep list (never delete):** CLAUDE.md and all .md notes, template, recipes, scripts, v4 sounds (library/sounds), fonts, branding, the physics cache in use, and final MP4s and covers in output/2026-11-21/, 2026-11-22/, 2026-11-23/.
- **Disk rule:** before each full render, peak use (about 3.8 GB of frames) plus 3 GB spare must be free. Free space only inside the project (things not needed to make future videos); if still short, skip and report.
- **One render at a time.**
- **Previews and a self-check before every full render**; qc must pass, cleanup runs, cover made, POSTING.md entry, PROGRESS.md updated, Git commit after each job. `--resume` after any interruption. Something that fails twice goes into ERRORS.md and the job is skipped.
- A short stretch of a finished video can be fixed with `scripts/patch.py` instead of a full re-render, when the fix changes only those frames.
