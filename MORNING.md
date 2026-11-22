# Morning report: 23 Nov 2026

Nothing was posted anywhere. The Mac was kept awake with caffeinate all night.

## Videos finished tonight

| Video | qc | File |
| --- | --- | --- |
| #003 Chocolate Bar v4 (powder stays where it falls) | **PASS, every check** | `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` (71.2 s, 46 MB) + `_cover.jpg` |
| #005 Red Onion | **PASS, every check** | `output/2026-11-23/005_onion_vs_1000_cuts.mp4` (71.2 s) + `_cover.jpg` |
| #006 Lime | **PASS, every check** | `output/2026-11-23/006_lime_vs_1000_cuts.mp4` (71.2 s) + `_cover.jpg` |

v3 of the chocolate is kept (`output/2026-11-22/003_chocolate_vs_1000_cuts_v3.mp4`) until you approve v4. All three new videos have their captions in POSTING.md.

## Not done

- **#007 orange and #008 tomato: no time left.** Each full video takes about 2 hours to render. The fixes below (and a re-render of #003 v4) used the first part of the night. The orange recipe is written (`recipes/queue/007_orange.json`, built from the lime: orange pore-textured peel, thick white pith, 11 juicy segments) but has no previews yet and needs about 1 hour of new physics. The tomato needs new code (seed pockets with jelly, a stem) and was not started.

## What I fixed tonight

1. **Powder look (job 1, two tries).** The ridge is now low (at most about 28% of the object's height), wide, crumbly and ragged, with loose grains and no imprint of the object. During the scrape a pile pressed against the blade grows into the cone over the whole push. Test clip and stills: `output/tests/powder_fix/` (qc PASS). Checked frame by frame: the ridge never slides, the scrape is smooth, the cone ending is clean.
2. **Round 5 froze for 1.6 s** after its last cut (the new ridge had nothing moving), so #003 v4's first full render failed qc. Fix: crumbs keep rolling off the ridge. Rather than render the whole video again (2 hours), only frames 1,530 to 1,593 were re-rendered and put back in (new `scripts/patch.py`); the whole video then passed qc.
3. **Frame 0 for round objects:** the knife now hovers with its silver face angled above the object (it read as a black bar). For a few frames before each round's first cut the upright blade still passes through its usual dark pose.
4. **Onion crash** (22 rings in 3 colours broke the powder colours), **lime cut count** (the knife missed 63 flat cuts on round objects), **onion crash at frame 1,998** (its root end leaves no piece): all fixed, see ERRORS.md.
5. **Round objects' piles stay in frame:** round 4's heaps (23,500 tiny cubes) spilled off the right edge. The camera's one planned move now pulls back and pans a little right (onion 20 cm, lime 16.5 cm); frame 0 is unchanged.

## What I need you to decide

1. **Approve #003 chocolate v4** (or keep v3). If you approve it, I delete v3 and its cover.
2. **Pick the flat-cut sound: A, B or C.** 6-second excerpts of a slow and a fast flat pass (`output/tests/flat_cut_sound/option_X_round3.mp4` and `_round5.mp4`, plus `current_tick_*.mp4` to compare) and full #002 versions (`002_option_X.mp4`). All three pass qc. Once you pick, I re-mix every video without re-rendering.
3. **Approve each new video before posting:** #003 v4, #005 onion, #006 lime.

Free disk space now: **9.8 GB** (nothing had to be deleted for space tonight; the disk check passed before every full render).

Every video was checked by me before its full render (previews in `output/previews/005_onion/` and `006_lime/`) and after it (frames read back from the finished MP4: frame 0, the piles, the ridge, the scrape and the cone).
