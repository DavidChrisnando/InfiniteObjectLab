# Handover (24 Nov 2026, updated 13:30)

Read CLAUDE.md (the brief), then this file, then PROGRESS.md. DECISIONS.md says why things are the way they are; ERRORS.md lists problems already solved.

## Videos

| # | Video | State | File |
| --- | --- | --- | --- |
| 001 | Soap | **posted** (tagged version) | `output/2026-11-21/001_soap_vs_1000_cuts_tag.mp4` |
| 002 | Kinetic sand block | re-mixed 24 Nov (slice_only flat cuts, ending kept), 70.3 s, qc PASS, approved, **post 26 Nov** | `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4` |
| 003 | Chocolate bar v4 | **posted** | `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` |
| 005 | Red onion | re-mixed 24 Nov (slice_only flat cuts, no end scrape), 68.2 s, qc PASS, **posted** (all platforms) | `output/2026-11-23/005_onion_vs_1000_cuts.mp4` |
| 006 | Lime | re-mixed 24 Nov, 68.2 s, qc PASS; **posted on YouTube** (full 1:09 version, held back from the Shorts feed so far, 4 views on 25 Nov); TikTok and Instagram still to post (plan: 49 s short edit `006_lime_vs_1000_cuts_short49.mp4` on Instagram, full video on TikTok) | `output/2026-11-23/006_lime_vs_1000_cuts.mp4` |
| 007 | Orange v3.1 | re-rendered 24 Nov, 69.3 s, qc PASS, approved, **post 28 Nov** | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` |
| 008 | Tomato v3 | done 24 Nov, 69.3 s, qc PASS, approved, **post 27 Nov** | `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` |
| 009 | Cucumber (cylinder family) | done 24 Nov, 69.3 s, qc PASS, 9.2 cm snack cucumber (weak seed core accepted), approved, **post 29 Nov** | `output/2026-11-24/009_cucumber_vs_1000_cuts.mp4` |

Every finished video has `<name>_cover.jpg` next to it (**frame 0, the rule since 24 Nov**) and captions in POSTING.md. The posting schedule (one a day, 25 to 29 Nov) is at the top of POSTING.md. Nothing is posted without the user's approval.

## How jobs run now (24 Nov 2026)

- Full video: `nohup caffeinate -i -s -m scripts/full_render.sh <rec> <name> > /dev/null 2>&1 &` (disk check, render, qc, cleanup, cover; a re-render replaces the old file only after qc PASS). Log: `output/queue.log`, last line `JOB DONE <rec> PASS|FAIL|SKIPPED`.
- Previews: `nohup caffeinate -i -s -m scripts/previews.sh <rec> > /dev/null 2>&1 &` (never starts a full render). Last line `PREVIEWS DONE <rec>`.
- **The project is `~/InfiniteObjectLab`** (moved out of iCloud-synced Documents on 24 Nov 2026; DECISIONS.md). Both scripts render straight into the project. `run_queue.sh` and `finish_orange_previews.sh` are retired.
- Re-mix a finished video without Blender: `scripts/remix_audio.py` (add `--no-scrape` to cut at the scrape and hold 1 s), then `scripts/qc_remix.py`. Videos have no end scrape from #005 on (DECISIONS.md, 24 Nov).
- Which physics caches recipes use: `scripts/cache_keys.py` (list in `output/cache_keys_23nov.txt`).

## Pending decisions (the user's)

None. All decisions from MORNING.md were made on 24 Nov (POSTING.md and DECISIONS.md).

## Next jobs, in order

1. More cylinder-family objects (chalk stick, banana needs the knife to measure the real surface).

## Known issues

- For a few frames before each round's first cut, the knife passes through its upright pose and shows its dark face (frame 0 itself is clean).
- **Disk: 19 GB free** (24 Nov) after the user approved a Mac clean-up. A macOS update being prepared in the background (`MSUPrepareUpdate`) takes space now and then.
- **The project folder has moved by itself twice** (24 Nov: to `~/Desktop` at 03:35, to `~/Downloads` at 13:21; cause unknown, nothing in Claude's sessions did it). Both times it was moved back to `~/InfiniteObjectLab`. If a command says the folder doesn't exist, look there first (ERRORS.md).
- The old iCloud copy is `~/Documents/InfiniteObjectLab_OLD_iCloud`: the user deletes it. Never work in it.
- 8 GB of memory: never run two renders at once.

## Key rules

- **Never post anything.** The user posts, or approves each post.
- **Keep list (never delete):** CLAUDE.md and all .md notes, template, recipes, scripts, v4 sounds (library/sounds), fonts, branding, the physics cache in use, and final MP4s and covers in output/2026-11-21/, 2026-11-22/, 2026-11-23/.
- **Disk rule:** before each full render, peak use (about 3.8 GB of frames) plus 3 GB spare must be free. Free space only inside the project (things not needed to make future videos); if still short, skip and report.
- **One render at a time.**
- **Previews and a self-check before every full render**; qc must pass, cleanup runs, cover made, POSTING.md entry, PROGRESS.md updated, Git commit after each job. `--resume` after any interruption. Something that fails twice goes into ERRORS.md and the job is skipped.
- A short stretch of a finished video can be fixed with `scripts/patch.py` instead of a full re-render, when the fix changes only those frames.
