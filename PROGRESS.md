# Progress

Current phase: **Phase 1: Template and slicing prototype** (started 20 Nov 2026).
Gate: one full video (72 to 75 s, six rounds) passes every check and I would post it.

## Now (4 Dec 2026, 19:40): 12 new objects for 15 to 26 Dec previewed; fix re-renders 9 of 13 done

- **Chat Claude's 3 Dec note (David approved):** score-line fixes (035, 036, 040 bright, 041) and teal text on bright versions from 035. **Done and in POSTING.md** (all qc PASS, v6 checklist 0 fails): 035 and 036 dark and bright, plus 037, 038, 039, 030 and 040 bright. **Left:** 041 dark (rendering), 041 bright, 042 bright and 043 bright, by about 00:30 Sat. The dark 040 stays as is (two tries; ERRORS.md).
- **Frame-0 rule (LOOK 3e)** is in the v6 checklist for objects from #044.
- **New objects 044 to 056 (SCHEDULE.md):** every recipe (dark and bright) passed its preview. #050 Swiss roll failed twice and was swapped for #056 star cookie (ERRORS.md). New shape code: `silhouette.py` (tree, stocking and star outlines), plus pinwheel, diamond-grid and crown patterns in `new_batch.py`. The knife checks in `rounds.py` now stop previews before rendering if the blade leaves the frame or the object is too long for the handle.
- **Queued:** 24 full renders after the fixes, in posting order (044, 045, 047, 048, 054, 046, 053, 049, 056, 051, 052, 055), by about Sun morning. Calendar rows for 15 to 26 Dec are in POSTING.md, marked "queued"; `scripts/post_new_v6.py` fills each one when it passes.
- **fix_chain.sh** reads each render's own JOB DONE line (not the last log line), and checks again for a running Blender after waiting for mains power.

## Earlier (3 Dec 2026, 19:55): all 11 TikTok bright versions done; dark TV re-rendered with the loop fix

- **TikTok-only bright v6 versions (chat Claude, 2 Dec):** 031, 035, 036, 037, 038, 039, 030, 040, 041, 042, 043, all `*_v6_bright.mp4`, 37.1 s, qc PASS, v6 checklist 0 fails, halving covers. Made by `scripts/make_bright.py` (drops the dark `lighting`/`board` blocks) and `scripts/bright_chain.sh`; POSTING.md's bright table (`scripts/post_bright.py`) lists them. YouTube and Instagram keep the dark v6; chat Claude picks TikTok's each night. Weakest: 041 pizza (beige on beige).
- **Text on the light wall:** bright recipes set `"overlay_light_bg": true`, so the tracker and tag are dark grey with no shadow (finish.py, qc_rounds.py; DECISIONS.md).
- **TV loop seam fixed:** the screen static was still timed for v5 (ERRORS.md). Both TVs re-rendered: bright seam 5.61, dark 4.81, both PASS.
- **Next:** nothing is queued. The calendar after Mon 14 Dec is empty; the next objects need choosing (REQUESTS.md or chat Claude).

## Earlier (2 Dec 2026, 15:40): every v6 video in the queue is rendered; the gummy bear re-render (striped 10K) passed at 15:27

- **v6 re-renders, all qc PASS and v6 checklist PASS, POSTING updated:** #033 scotch egg (Thu 3), #031 rainbow cake (Fri 4), #035 pomegranate (Sat 5), #036 candy cane (Sun 6), #037 golf ball (Mon 7), #038 television (Tue 8), #030 geode (Thu 10).
- **New objects, all qc PASS and v6 checklist PASS:** #039 gummy bear (Wed 9), #040 Dubai chocolate (Fri 11), #041 pizza slice (Sat 12), #042 macaron (Sun 13), #043 game controller (Mon 14). Stills of every round for chat Claude in `output/previews/<rec>/v6stills/`; contact sheets in `output/previews/<rec>/final/`.
- **Fixes from the self-checks:** Dubai chocolate and macaron insides (2 tries each, ERRORS.md); the gummy bear's 10K round went cream-white, so `score_open` now takes `"color": "outer"` (cut lines keep each stripe's colour). **Running:** the #039 bear re-render with it (replaces the file only on PASS).
- Covers: the halving frame (`_v6_cover_halving.jpg`) for every v6 video.

## Earlier (1 Dec 2026, 21:55): #033 scotch egg v6 done; the re-render chain is running

- **#033 scotch egg v6 done 21:48:** `output/2026-12-01/033_scotch_egg_1_vs_10000_cuts_v6.mp4`, 37.1 s, -12.4 LUFS, -1.3 dBTP, qc PASS and v6 checklist PASS. Halving cover saved; final stills in `output/previews/033_scotch_egg_v6/final/`. POSTING Thu 3 Dec points at it (well before the Wed 8pm deadline).
- **Chain results:** #031 rainbow cake v6 PASS (1 Dec 23:15, Fri 4 Dec), #035 pomegranate v6 PASS (2 Dec 00:35, Sat 5 Dec), #036 candy cane (01:52, Sun 6), #037 golf ball (03:11, Mon 7), #038 television (04:36, Tue 8), all PASS. #030 geode v6 PASS (paused 05:19 to 06:06 on battery, done 06:40, Thu 10 Dec). **CHAIN DONE.** All-round stills of 039 to 043 done 07:17 (`output/previews/<rec>/v6stills/`, kept for chat Claude) and self-checked; Dubai chocolate and macaron insides fixed in 2 tries (ERRORS.md). **Running from 07:25:** full renders 039 → 040 → 041 → 042 → 043 (`output/chain_v6b.log`), about 85 min each; both self-checked from contact sheets, POSTING updated (`scripts/post_v6.py`).
- **Running:** `scripts/v6_chain.sh` 031 → 035 → 036 → 037 → 038 → 030 (log `output/chain_v6.log`), then stills and renders of 039 to 043.

## Earlier (1 Dec 2026, 20:15): v6 corrected by David (DECISIONS.md, 1 Dec evening)

- v6 = rounds 1 / 10 / 50 / 250 / 10K (as v5), 35 to 42 s, the 10K "drop" (holds 0.3 s, collapses straight down, heap in 0.5 s, colour patches). Template `recipes/templates/v6_base.json`; all 12 v6 recipes regenerated (`scripts/to_v6.py`, `--refresh` for 039 to 043), checklist PASS.
- Drop preview: 2 rounds on the scotch egg, self-checked (`output/previews/033_scotch_egg_v6/drop1`, `drop2`).
- The first egg v6 (pour, round 100) is renamed `_v6pour`: the Thursday fallback. The stopped cake render's files are deleted.
- **Running:** #033 scotch egg v6 full render, waiting for AC (`scripts/render_on_ac.sh`). Next: `scripts/v6_chain.sh` 031 035 036 037 038 030, then stills and renders of 039 to 043.

## Earlier (1 Dec 2026, 12:00): the first v6 (replaced the same evening)

- **Format change:** template v6 (`recipes/templates/v6_base.json`) replaces v5 for everything not yet posted: 32 to 38 s, rounds 1 / 10 / 50 / 100 / 10K, a straight-down powder "pour" instead of the explosion, no slow motion, holds under 1 s, quick reversed-drop loop, landings scaled to size, no booms or whooshes.
- **Code:** `finale: "pour"` in `powder_round.py`; `pour_sand` sound in `audio_mix.py`; v6 in `rounds_plan.py`, `rounds.py`, `qc_rounds.py` (32 to 38 s) and `v5_checklist.py`; `scripts/to_v6.py` converts a v5 recipe.
- **Re-render order:** #033 scotch egg (by Wed 2 Dec 8pm, else the 66 s version posts Thu), #031 rainbow cake, #035 pomegranate, #036 candy cane, #037 golf ball, #038 television. v6 files are named `<name>_v6.mp4`; the 66 s v5 files are kept.
- **Status (19:05):** #033 scotch egg v6 done, qc PASS and v6 checklist PASS (`output/2026-12-01/033_scotch_egg_1_vs_10000_cuts_v6.mp4`, 33.7 s, -12.7 LUFS, -1.4 dBTP); POSTING Thu 3 Dec points at it. #031 rainbow cake v6 rendering. All six v6 recipes made.
- **New queue (1 Dec evening notes, all v6):** #039 gummy bear (Wed 9), #030 geode v6 (Thu 10), #040 Dubai chocolate (Fri 11), #041 pizza slice (Sat 12), #042 macaron (Sun 13), #043 game controller (Mon 14). Recipes written and checklist PASS; new shapes in `silhouette.py` (gummy bear with an oval rim `rim_r`, pizza slice `pie`, controller) and materials (`axis_bands` stripes, `strands` kataifi, `zring` crust band). All five build in Blender.
- **Running (one at a time):** #031 cake v6 → `scripts/v6_chain.sh` (035, 036, 037, 038, 030) → `scripts/stills_after_chain.sh` (round-1 stills of 039 to 043). Then the full renders of 039 to 043 in posting order, each self-checked from its stills and finished video.

## Earlier (1 Dec 2026, 08:30): 10-day autonomous run (SCHEDULE.md)

- **The whole production queue is done.** #032 chocolate Santa, #033 scotch egg, #034 gingerbread man, #035 pomegranate, #036 candy cane and #037 golf ball are all v5, qc PASS, in `output/2026-11-30/`, and slotted in POSTING.md for 2 to 7 Dec. Nothing was posted (chat Claude posts).
- New shape families: cookie-cutter outlines (`scripts/silhouette.py`: gingerbread, candy cane) and a pomegranate fruit kind.
- **#038 Television (viewer request, posts Tue 8 Dec): done 1 Dec, qc PASS.** `output/2026-12-01/038_television_1_vs_10000_cuts.mp4` (-12.9 LUFS, -2.0 dBTP), halving cover. A new "television" shape (`objects._television`), live static that dies with a flash 1 s after the halving (`materials.add_screen`), a filled inside, static hiss and a plastic-glass crunch from library takes (no ElevenLabs). The render's qc failed only on mp4 loudness (-14.6 LUFS): fixed by re-encoding the audio with a 12 kHz high-cut, now a fallback in `audio_mix.fit_delivered` (ERRORS.md 1 Dec).
- **Chat Claude's notes 1 Dec (CHAT_NOTES.md):** (1) done: 14 v4 re-cuts true-peak fixed to `_recut_tp.mp4`, POSTING points at them. (2) done: three short cuts in `output/shorts/` (strawberry, pomegranate, mango; qc PASS; in POSTING, not in the calendar). (3) done: v5 checklist PASS on 035/036/037. (4) done: scotch egg re-rendered with warmer colours, qc PASS and v5 checklist PASS (10:24), same file name, new halving cover. (5) `score_open` recipe key (cut lines open to the inside colour) plus checklist items 3c/3d; golf-ball test stills after the scotch egg render. (6) NIGHTLY kept current.
- Calendar 30 Nov: gingerbread on Tue 1 Dec, rainbow cake on Fri 4 Dec, television on Tue 8 Dec. Sound fix in (round 1 = cut + thud; drops under the chops).
- **Next (old note):** Tue 8 Dec is open. A viewer request from REQUESTS.md (empty on 30 Nov), otherwise the next re-cut. Nightly report: `output/NIGHTLY.md`.

## Earlier (28 Nov 2026, 15:30): v5 objects 2 and 3

- **#028 Rainbow jawbreaker (v5):** approved, with two fixes (blue speckled candy shell, rainbow sprinkle mound). Both were done and checked on stills (`output/previews/028_jawbreaker_v5/review_v3/`). **The full render is running** (started 15:29).
- **#029 Jam donut (v5_cubes):** the preview is ready for review (`output/previews/029_jam_donut_v5_cubes/review/`): qc PASS, v5 checklist PASS. **No full render until you approve.**
- **No third v5 object** until you've reviewed the strawberry's analytics.
- Delivery audio: a 15 kHz high-cut fixes AAC's peak overshoot without losing loudness (DECISIONS.md).

## Strategy v5 (28 Nov 2026, STRATEGY.md)

- **Part 1, template v5:** built and working. v4 still works: all 28 v4 plans were checked and are unchanged.
  - The strawberry v5 pilot previews are in `output/previews/018_strawberry_v5/`: stills, plus a half-size preview video rendering now.
  - **No full render until you approve.** The "requested by" handle is still TBC.
  - The v5_cubes template is ready (`recipes/templates/v5_cubes_base.json`, 1 · 5 · 20 · 50 · 100, 66 s).
  - The macro push-in is a feasibility note only; it isn't built.
- **Part 2, re-cuts:** done. 14 v4_recut videos, about 61.7 s each, all qc PASS (POSTING.md, "Re-cuts").
- **Part 3, new objects:** waiting for the strawberry pilot approval.
- **Part 4, testing:** every recipe has a "variant" field, ANALYTICS.md is set up, and the v5 strawberry title and caption are in POSTING.md.

## Done

### Phase 0 (gate passed 20 Nov 2026)
- Git set up, first backup made (scripts, recipes, template and notes are backed up; rendered videos are not)
- Folder layout created, plus `DECISIONS.md` and `ERRORS.md`
- Computer: MacBook Pro M1, **8 GB memory**, macOS 15.0, **Blender 5.3.0**, Git 2.39.5
- Render speed measured (see Measurements)

### Phase 1
- 20 Nov 2026: **Template built**: `template/lab_template.blend`, made by `scripts/build_template.py`. Wooden board, knife (blade + handle), backdrop, 3 soft studio lights, fixed 3/4 camera, Eevee 1080 × 1920, 30 fps, 16 samples.
- 20 Nov 2026: **Stage 1 slicing works** (real cut pieces): first object is a pink soap bar, cut 30 times (recipe `recipes/queue/test_0001_soap.json`).
  - Every piece is prepared before the animation and checked to be a closed solid with a filled inside face (61 pieces, 0 problems).
  - First cut lands at frame 18 (0.6 s); cuts start slow and speed up (12 frames apart down to 4).
  - (First version: slices slid apart in a row. Replaced in session 2 by the falling pile below.)
  - The knife reaches the board on the exact frame of each cut, then lifts out of shot at the end.
  - **Cut log** written for every video (`cutlog.json`): the frame of every cut and the piece count. The counter and sounds will be made from this.
- 20 Nov 2026: Scripts written: `objects.py`, `materials.py`, `slicer.py`, `animate.py`, `render.py`, `produce.py`.
- 20 Nov 2026: 3-second previews and a low-quality preview of the full 12 s clip rendered: `output/previews/test_0001_soap/test_0001_soap.mp4` (no counter or sound yet).

- 20 Nov 2026 (session 2): **Your 9 feedback points from the first preview, all addressed:**
  1. Knife rebuilt: 13.5 cm blade (1.5 x the soap), polished mirror steel with real reflections, a bright ground cutting edge, curved tip.
  2. Camera moved to the side the slices fall toward, and the knife positioned so its curved tip barely sticks out toward the camera.
  3. Slices now tip over and land leaning on each other in a pile (first one lies flat, the rest lean at 62 degrees). Every frame is checked so no piece passes through another. After the last cut, the end piece tips over too.
  4. Layered inside: pink shell, cream layer, mint core, running the full length so every slice shows all three.
  5. Pace: 4 slow cuts (0.67 s apart), then a smooth speed-up to 7.5 cuts a second at the end.
  6. Framing: opens tight on the soap, then one slow orbit and pull-back to frame the finished pile.
  7. Lighting: brighter and warmer, with the "AgX Punchy" contrast setting so colours pop.
  8. Speckle: mostly from the low-quality preview (4 samples). At full size, 16 samples still showed slight grain once reflections were on; 32 samples is close to 64. **Production now uses 32 samples.**
  9. Ending: the last 2.5 s hold on the fully settled, striped pile, with the knife lifted out of shot.
- 20 Nov 2026: New preview of the full clip: `output/previews/test_0001_soap/test_0001_soap.mp4` (low quality, no counter or sound yet).

- 20 Nov 2026 (session 3): **Camera and counter.** Camera follows the cut tightly, never rotates, and only pulls back for the reveal. Counter panel built (`finish.py`): dark rounded panel, white numbers, mint labels, drawn only from the cut log.
- 20 Nov 2026 (session 3): **Big format change, now in CLAUDE.md and DECISIONS.md:**
  - Every video is 62 to 65 s (TikTok Creator Rewards), replacing "short only".
  - 1 cut = 1 knife stroke, ending at exactly 1,000. PIECES = exact pieces on screen.
  - Milestone structure: real time at each milestone (e.g. 1, 10, 50, 200, 500, 1,000) with a stage label on the panel, visible fast-forward between, then a reveal.
- 20 Nov 2026 (session 3): **Built for the new format:**
  - `dicer.py`: Stage 2 dices the pile in place. 8 lengthwise pull cuts, then chops sweeping back and forth with finer chop lines joining over time, so PIECES keeps climbing. Exactly 1,000 strokes, at most one per animation frame.
  - `timeline.py`: picks what the 63 s video shows. Test video: 6 milestones, real time 6 s each, fast-forwards at 7x to 21x, 4,594 pieces at the end.
  - `produce.py`, `render.py`, `finish.py` updated: renders only the frames the video shows; counter rolls during fast-forward; panel shows "STAGE 3/6 · 50 CUTS" or "FAST-FORWARD x16"; writes `counter.json` for checking.
- 20 to 21 Nov 2026: **Full 1-minute render-time test done** (16 and 32 samples, plugged in, Mac kept awake with caffeinate). Results in Measurements.
- 21 Nov 2026: **`qc.py` built and run automatically** after every export. Both test videos pass every counter check (CUTS = knife strokes, PIECES = pieces in the scene, panel correct on all 1,890 frames, 63.0 s, 1080 x 1920, 30 fps, 35 to 40 MB). Both **failed one check: 5 s frozen at the end** (the camera stopped moving during the reveal). Fixed: the camera now drifts slowly back through the whole reveal.
- 21 Nov 2026: **Frame images are deleted after each video is exported** (and after qc has checked them). Frames are now saved more tightly packed (still lossless): about 3.4 GB per video while rendering, instead of 5 GB.
- 21 Nov 2026: **Test #0002 preview passes every qc check** (`output/previews/test_0002_soap/test_0002_soap.mp4`, half size, 5,547 pieces at the end). Dicing framing fix in recipe `test_0002_soap.json`: chops push pieces 0.2 mm apart instead of 0.8 mm (shorter pile), camera closer during strips and following the knife during chops.

- 21 Nov 2026: **Disk clean-up.** Deleted: `failed/` contents (test_0001 MP4 and its note, 38 MB); `output/previews/` (test_0001, test_0002 and the check preview, 69 MB); `output/tests/` (Phase 0 speed-test frames and notes, 125 MB); in `output/benchmarks/` the scene files, cut logs, counter files and render logs (about 30 MB; the frames were already deleted automatically); the template's Blender backup (`lab_template.blend1`), Blender's leftover `quit.blend`, Python's cache folder, and my scratch stills (56 MB). **About 0.3 GB freed in total.** Kept: the two 1-minute MP4s plus their `timing.json` and `qc_report.txt`. Free space is now **21 GB** (it was 8.5 GB, so most of the gain came from your own clean-up).

- 21 Nov 2026 (session 4): **New six-round format built and tested** (rounds of 10, 50, 100, 250, 500 and 1,000 cuts, each on a fresh bar, CUTS and CUBES reset each round). Details are in CLAUDE.md and DECISIONS.md. New scripts:
  - `rounds_plan.py`: plans every round (which cuts, on which frame, and the exact CUBES count). Test plan: 73.6 s in total.
  - `rounds.py`: builds the real cubes, animates the knife, simulates the collapse once before rendering, renders, adds the counter, runs qc.
  - `powder.py`: the drawn mounds for rounds 4 to 6. `qc_rounds.py`: checks for the new format.
  - Knife is now darker brushed steel (template rebuilt). Counter: two big white numbers with mint labels, no box (`finish.py`).
- 21 Nov 2026: **Rounds 1 and 2 rendered in full** (32 samples, full size): `output/tests/rounds_1_2/test_0003_rounds.mp4` (18 s, no sound yet). **qc: PASS on every check.** 60 cuts, and the knife reaches each one on exactly the logged frame. The counter matches on all 540 frames and resets to 0 at round 2. CUBES ends at 72 (round 1) and 4,952 (round 2), and both equal the real cubes on screen.
- 21 Nov 2026: **Heap stills for rounds 4, 5 and 6:** `output/tests/heaps/heap_round4.png`, `heap_round5.png`, `heap_round6.png`. The first version was a flat, wide disc. I made it steeper (like a real powder pile) and gave it a soft dusted edge.
- 21 Nov 2026: Counter font changed: the old number font drew 0 with a dot inside, so it looked like "θ". Numbers now use Inter, like the labels. Frames of the test were deleted after export (856 MB).

**Choices I made while you were away (say if you want any changed):**
  1. Round 1 is 6 s and round 5 is 15 s, so the six rounds add up to 73.6 s (inside 72 to 75).
  2. Lengthwise cuts are both horizontal (from the front) and vertical (from above), so the sticks are near-square and the cross cuts then make real cubes.
  3. Round 1 ends with 72 cubes, not about 40. With a third of 10 cuts as cross cuts (3), a near-square grid gives 72; about 40 would need flat slabs, not cubes.
  4. The collapse is real physics, simulated once before rendering and then replayed. It looks the same every time and never jitters. Round 2's heap is a nice speckled mound. Round 1's is a chunky pile with a small stack still standing in the middle, which I think reads well for big cubes.
  5. Rounds change with a hard cut: the heap is held briefly, then a fresh bar appears.
  6. Round 3 (about 36,000 cubes) is not built yet. I recommend real cubes only near the surface, over a drawn mound underneath, to keep memory safe.
  7. Round 6's plan runs at about 84 cuts a second at its fastest (average about 60). Kept, because round 6 has to fit 1,000 cuts in 16 s.

- 21 Nov 2026 (session 5): **Your feedback on test #0003, all done:**
  1. **Cut order:** vertical cuts from above first (lines on the top), then horizontal cuts, then cross cuts. Each round's cuts are split across the three passes so every piece is a near-perfect cube, and CUTS still ends exactly on the round's number. Round 1 is 3 + 1 + 6 cuts and ends at 56 chunky cubes (13 x 14.5 x 16 mm). Round 2 is 16 + 8 + 26 and ends at 4,115 cubes.
  2. **Cubes fall as they're freed:** each cross cut tips its row over, and it tumbles onto the pile straight away, so the heap grows behind the knife. The last cut drops the last two rows. No explosion, only gravity. The physics result is cached, so re-renders skip it.
  3. **Round 1:** nothing whole is left in the middle; it's all chunky cubes.
  4. **Counter labels are twice as big** (88 px).
  5. **Powder heaps:** a softly pointed mound, a low side light from the right (the left side falls into soft shadow), loose grains around the base, and 55% pink so it reads as pink soap powder.
  6. **Speed: 3.2 s per frame, down from 8.85** (measured on the full rounds 1 + 2 render). Two changes. Frames are saved with light PNG compression; level 90 had cost 4.4 s per frame just to save. And 24 samples instead of 32, with no visible difference (16 showed slight blotches on the dark knife).
  - Also fixed: a zigzag seam on the side of the bar in round 2, and the knife swinging over the bar while turning between passes.
- 21 Nov 2026: **Rounds 1 and 2 rendered again in full:** `output/tests/rounds_1_2/test_0003_rounds.mp4` (18 s, no sound yet). **qc: PASS on every check.** **New heap stills:** `output/tests/heaps/heap_round4.png`, `heap_round5.png`, `heap_round6.png`.

**Choices I made while you were away (say if you want any changed):**
  1. Both last rows fall onto the pile (rather than one each way), so the heap stays together.
  2. Because rows fall to the right, the pile ends up right of where the bar stood. The camera is now 20 cm across (was 17) and aimed 1.5 cm right, so the bar starts slightly left of centre and the finished pile is centred.
  3. Powder colour is 55% pink, 20% cream, 25% mint. The real soap is mostly mint inside, but pink and mint grains blend into grey at powder size.
  4. The side light is only used for the powder rounds (4 to 6). Rounds change with a hard cut, so it shouldn't read as a lighting jump, but watch for it when we see the full video.

- 21 Nov 2026 (session 6): **First full six-round video, with sound: `output/tests/full/test_0003_rounds.mp4`** (73.5 s, 49 MB). **qc: PASS on all 24 checks.** It covers all 1,910 cuts, the counter on every frame, the CUBES of rounds 1 to 3 against the real cubes, the length, size and fps, no black or frozen frames, one sound per knife stroke, the loudness and the silence between passes. The frames were deleted afterwards.
  - Your fixes: round 2's heap is taller and tighter, so it stays clear of the frame edges. After its last cut the knife leaves to the left, so it no longer passes behind the CUTS number. The pink shell is thicker, so round 1's cubes show more pink.
  - Round 3: 30,024 real cubes falling row by row. Round 6 powder is 70% pink, keeping the soft cone and loose grains.
  - Rounds 4 to 6 in motion: the bar loses a slab at each cross cut, grains pour off, and the mound grows behind the knife. The fast rounds use a motion-blurred knife with at most one stroke every 2 frames. That stroke can pass through several cut lines at once, so the count still ends at exactly 1,000.
  - Ending: a 2.5 s hold on the powder. The side light fades out in the last second, so the jump back to round 1's first frame is seamless.
  - **Sound v4** (see DECISIONS.md): one dry wooden chop per knife stroke. `wood_tick` is used at 8 or more cuts a second and `wood_chop` below that. There is nothing underneath and true silence between passes. Mastered to -15 LUFS with a peak of -1.3 dBTP. Made by `audio_mix.py` from the cut log.
  - **Physics is reused between videos:** the falling cubes are cached by the exact cube shapes, the cut timing and the physics settings. Videos that change only colour, material, camera or lighting skip the simulation.
  - Bug fixed: saving the JSON copy of the qc report crashed after all the checks had passed. The frame deletion was finished by hand.

**Choices I made while you were away (say if you want any changed):**
  1. Round 2's taller heap: more physics steps, more friction and a gentle tip as each row falls. Round 3 uses the same settings.
  2. Round 3 is 30,024 real cubes, not 30,148. A few hairline slivers at the rounded corners aren't real cubes, so the counter shows the real number.
  3. Loudness: getting -15 LUFS with a -1 dBTP limit needs about 12 dB shaved off the loudest chop peaks. Your demo_mix_v4 is quieter, at -20.9 LUFS. If the chops sound squashed or crunchy on your phone, it's a one-number change to -18.
  4. Grains that fall while the knife cuts use the same colour mix as the mound, so they don't flash a different colour.

- 21 Nov 2026 (session 6, later): **New round structure: six rounds of 10, 25, 50, 100, 250 and 1,000 cuts. Video: `output/tests/full6/test_0004_rounds.mp4`** (70.3 s, 46 MB, recipe `recipes/queue/test_0004_rounds.json`). **qc: PASS on all 25 checks.** The frames were deleted automatically.
  - Each round ends visibly different: 56 big cubes, 630 medium cubes, 4,115 small cubes, about 30,000 tiny cubes, coarse grainy sand, then smooth pink powder.
  - Cut lines build up during the lengthwise and horizontal passes. In the 1,000 round the scored area shows as a matte, grainy band growing across the top and up the sides.
  - The pale hard-edged rectangle on top of the bar is gone. It was the soap's near-mirror clear coat reflecting the overhead light; the coat is softer now.
  - The final powder hold is now 2 s.
  - Physics: rounds 1, 3 and 4 reused their saved simulations. Only the new 25-cut round was simulated, in 34 s. Fixed a bug: the saved-physics name used to change on every run, so it would never have been found again.
  - The old six-round recipe (test #0003) moved to `recipes/done/`.

**Choices I made while you were away (say if you want any changed):**
  1. Round lengths are 6, 9.5, 12, 12, 13.5 and 17 s. You asked for about 11 s for the 50 round. I kept it at 12 s, the same as before, so its saved physics still matched; the 100 round's alone takes 85 minutes to simulate.
  2. Your two messages differed (five rounds, then six). I built the second one, with six rounds.

- 21 Nov 2026 (session 6, evening): **Video #1 is ready to post: `output/2026-11-21/001_soap_vs_1000_cuts.mp4`** (test_0004, 70.3 s, 54 MB). **qc: PASS on all 27 checks.** It has the new sound, re-mixed from its cut log; the picture was not re-rendered (`scripts/remix.py`).
  - **The sound follows the cuts now:** one chop per cut up to 25 a second. The 250 round runs at 19 to 25 chops a second and the 1,000 round rises from 26 to 40, with short 40 ms ticks above 25 a second. qc counts chops against cuts.
  - **Template fixes (for the next videos, not in video #1):**
    1. Round 2 forms a real mound.
    2. Round 6's cut band shows darker seams and a groove where the knife goes in.
    3. The powder cone has a solid foot.
    4. The knife is crisp in the 250 and 1,000 rounds (shutter 0.1).
    5. Horizontal cuts come in flat from the bar's right end.
    6. Every stroke leaves a bright line that fades over 3 frames.
  - **5-second test clip of round 6** with fixes 4 to 6 and the new sound: `output/tests/clip_r6/round6_test_clip.mp4`. qc: PASS.
  - Bugs fixed: chops just past the end of a test clip crashed the mix. The sound check now works on a clip from the middle of a round.

**Choices I made (say if you want any changed):**
  1. Above 25 cuts a second the chops are thinned to a steady 25 a second. Only the finale rises to 40. That gives the 250 round about 20 to 25, as you asked.
  2. Round 2's mound comes from tipping rows normally instead of gently. I measured 7 physics variants; the normal tip was the only change that broke up the standing stacks.
  3. The stroke flash is on in every round, not only 5 and 6.

- 21 Nov 2026: **Round 6 clip v2: `output/tests/clip_r6/round6_test_clip_v2.mp4`** (qc PASS). Your note on v1 was that the knife looked like an upright blade beside the bar. Horizontal cuts now use a flat blade along the bar's length that slides in from behind, right through the soap, with the tip and heel showing at the two ends; it never covers the front. The camera did not need to move. Clip v1 is kept in `output/tests/clip_r6_v1/`.

- 21 Nov 2026: **Channel mascot: 3 profile picture options** in `output/branding/`: `mascot_a.png` (pink cube on soft mint), `mascot_b.png` (mint cube on soft pink), `mascot_c.png` (as a, split open along the cut). Each is 1080 x 1080, with a 110 x 110 circle-cropped preview (`*_preview110.png`). The cube reaches 57% of the way from the centre, inside the 70% safe circle. Made by `scripts/branding_mascot.py` in an empty scene; the template and video #1 were not touched.

- 21 Nov 2026: **Mascot set 2** in `output/branding/`: `mascot_e.png` (scientist: goggles, lab coat, small knife), `mascot_e2.png` (scientist with a clipboard), `mascot_d.png` (chef: hat and chef knife). All are uncut, bright warm pink, with a big open grin on soft mint, and have 110 px circle previews. They reach 61 to 66% of the way from the centre (limit 70%). The goggle lenses are drawn as a white glint, because a see-through lens greyed the eyes.

- 21 Nov 2026: **Final mascot: e, the scientist. Profile picture: `output/branding/profile.png`** (1080 x 1080) and `profile_preview110.png`. Two tweaks from mascot e: the coat comes up higher (collar up the sides, longer lapels, a small pocket with a stitched edge), and the knife blade is a brighter clean silver with a white highlight streak. Everything else is the same. Made by `scripts/branding_mascot.py -- profile`.

- 21 Nov 2026: **Round 6 clip v3: `output/tests/clip_r6_v3/round6_test_clip_v3.mp4`** (qc PASS). Horizontal cuts now go from the top down, the blade stays in the soap between strokes, and the horizontal seams are subtle light pink, only on the sides; the white rings on top are gone. The first pass, the flat blade and the final pass are unchanged.

- 21 Nov 2026: **Round 6 clip v4: `output/tests/clip_r6_v4/round6_test_clip_v4.mp4`** (qc PASS). The blade no longer floats above the bar anywhere in cuts 266 to 330 (frames 133 to 170): the lengthwise returns touch the real top, the turn into the flat pass happens out of frame, and the flat blade stays under the top skin. A new check measured every frame from the clip's start (130) to the last horizontal cut (239) against the soap's real surface: no frame shows a gap.

- 22 Nov 2026 (night session):
  1. **Round 6 fix locked** (clip v4 approved): it lives in `scripts/rounds.py`. Every new video starts from `recipes/templates/six_rounds_base.json` and changes only the material. Git tag `round6-fix-locked`. Video #001 not re-rendered.
  2. **Space:**
     - Deleted the superseded outputs you listed: old test clips, the old full render, rounds 1 and 2 tests, heap stills, benchmarks and old previews.
     - Deleted the unused sound files; only the v4 set is left.
     - Deleted my own scratch renders.
     - No rendered frames are left anywhere, and nothing in the project is over 500 MB (it's 520 MB in total).
     - Free space went from 7.3 to 8.0 GB, about 0.75 GB freed. macOS now reports 6.6 GB, because space outside the project (most likely swap during the renders) changes with use.
  3. **Auto cleanup:** `produce.py` now runs round-format recipes (through rounds.py). After a video passes qc, `scripts/cleanup.py` deletes its frames and test clips, keeps the final MP4, the recipe, the physics cache and any preview stills, and prints the space freed. If qc fails, the frames are kept so the failure can be inspected.
  4. **Video #002 previews, Kinetic Sand Block vs 1,000 Cuts** (recipe `recipes/queue/002_kinetic_sand.json`, material only), in `output/previews/002_kinetic_sand/`:
     - `preview_a.png`: the uncut bar, seen from the video camera
     - `preview_b.png`: a close-up of the surface and a fresh cut face
     - `preview_c.png`: the round 3 pile of cubes
     - `preview_d.png`: the final sand pile
     - `preview_clip.mp4`: round 1 with sound (qc PASS)
     New: a grainy material (fine grain, tiny soft sparkle, no shine), darker and denser cut faces, crumbs as rows land, and a matte sand pile. It uses the same physics as #001, so all saved simulations are reused and #002 needs no physics run.
  - Fixed on the way: the first horizontal stroke of the slow rounds finished a frame early (the knife-and-plan check caught it in round 1). The new knife-height check also had false alarms where the bar's edges curve; it now flags only a knife that floats over the top area or a flat blade above the top face. The full soap and sand videos and the clip v4 range all pass.

- 22 Nov 2026: **Disk cleanup, job 1.** Deleted:
  - `output/tests/` (full6 and clip_r6_v4)
  - the template's backup copy (`lab_template.blend1`)
  - the unused physics file `fall_3ff7c7ceb2cb0029.npz` (video #001's old round 2; no current recipe uses it)
  - video #001's spare `soundtrack.wav` (the MP4 and its qc report are kept)

  The 4 physics files the base, #002 and test_0005 recipes use are kept. The project is now 429 MB (was 529 MB). Free space: 6.5 GB before, 7.6 GB after (macOS's number moves with system use). The big space is in other apps' caches, which were left alone: Spotify 3.5 GB, Adobe 1.7 GB, Google 1.3 GB, CoinPoker updater 0.6 GB.

- 22 Nov 2026: **Disk cleanup, rest of job 1.** Free space went from **7.5 GB to about 11.9 GB**:
  - Cleared the Google/Chrome cache (1.3 GB), the Adobe cache (1.6 GB) and the CoinPoker updater cache (0.6 GB).
  - Ran `brew cleanup` (46 MB).
  - Already done before: unused sound files (only the v4 set is left) and video #001's spare soundtrack.wav (its qc report is kept).
  - No Blender temp or cache files were found: Blender's folder only holds its settings.
  - Spotify's cache (3.5 GB) is left for you to clear in Spotify's settings.
  - `.git` is 24 MB, well under 1 GB, so nothing to shrink.
  - **.gitignore:** Git now backs up only code, recipes, notes, the template and the sound library. All rendered output, frames, the physics cache and *.mp4 / *.wav / *.png / *.jpg / *.npz files are left out. The mascot and preview images were untracked (still on disk and in past history).
  - **produce.py now cleans up after every video, passed or failed:** frames, test files, test clips and scene dumps are deleted. The final MP4, recipe and physics cache are kept, and a failed video's MP4 and reason stay in failed/.

- 22 Nov 2026: **#002 material fixed (it read as foam or eraser).**
  - **Grain:** a fine grain plus a coarser speckle that still shows at phone size, with strong light/dark variation and deeper bumps.
  - **Cut faces:** darker and denser, with missing grains as small shadowed pits.
  - **Edges:** the cut faces' edges crumble a little.
  - **Landing:** cubes settle slightly out of true after landing (a smooth warp over 6 frames, no pop).
  - **Crumbs:** about twice as many loose crumbs land on the board.
  - **Kept:** the soft sparkle and the matte look, with no shine.

  Re-rendered only `output/previews/002_kinetic_sand/preview_b.png` and `preview_clip.mp4` (qc PASS). preview_a, c and d still show the first version of the material.

- 22 Nov 2026 (overnight session, from 03:20):
  1. **Video #002 is done: `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4`** (70.3 s, 52 MB). **qc: PASS on all 29 checks**, including the 2 new tag checks. The Mac restarted at frame 1,407 of 2,108; all saved frames were complete, so the render resumed from frame 1,408 (`--resume`, 701 frames, 3.68 s a frame, 48 min) instead of starting over. Covers: `002_kinetic_sand_vs_1000_cuts_cover.jpg` (frame 1) and `_cover_end.jpg` (the powder pile), made by the new `scripts/covers.py`.
  2. **Username tag on every video:** "@infiniteobjectlab" just under the CUTS number, whole video (finish.py `TAG`; font in `library/fonts/`). qc checks its settings and that it's visible in the MP4.
  3. **`--resume`** for interrupted renders; long renders run under `caffeinate`.
  4. **Video #003 is done: `output/2026-11-22/003_chocolate_vs_1000_cuts.mp4`** (70.3 s, 45 MB, 3.41 s a frame, 2 h 5 min). **qc: PASS, 29/29.** Material: chocolate v2 (v1 read as caramel). Covers saved alongside it.
  5. **#004 chalk: previews done** (`output/previews/004_chalk/`, material v3 after 2 fixes; the cut faces still read a little smooth). **Full render skipped:** it needs about 7.5 GB (4.4 GB of frames plus 3 GB spare), and only 5.8 GB was free (macOS update files outside the project).
  6. `POSTING.md` (captions) and `MORNING.md` (night report) written.

- 22 Nov 2026 (morning, your answers):
  1. **Video #001 posted version: `output/2026-11-21/001_soap_vs_1000_cuts_tag.mp4`** (with the @infiniteobjectlab tag, 2,108 frames, 70.3 s). This is the one that was posted. The untagged `001_soap_vs_1000_cuts.mp4` was deleted at your request.
  2. Spotify cache cleared: **19.1 GB free**. #004 chalk unblocked.
  3. **Chalk cut faces fixed:** layered inside materials never got their grain (materials.py only added it when every layer had the same colour), so chalk cut faces rendered flat. Fixed; chalk v4 uses the kinetic-sand grain system, finer and chalkier. preview_b checked (reads as chalk), and the full #004 render started.
  4. **Covers:** now a frame from the 1,000 round with the knife, the bar and the pile in view (`covers.py` picks it from the cut log). #002 and #003 covers remade; the old frame-1 and powder-pile covers were deleted.
  5. **POSTING.md** rewritten in your caption format.
  6. **#003 chocolate v2 (a real chocolate bar):** crisp block (roundness 0.06, edges round off over about 1 mm), 6 x 4 pressed squares on top with bevels and grooves, true satin finish, lighter matte cut faces with fine texture and tiny edge chips. Previews in `output/previews/003_chocolate_v2/` (a, b, c), **waiting for your approval**. New physics was needed (a new shape): rounds 1 to 3 are done and saved; round 4 still needs about 85 min, once, before the full render.

- 22 Nov 2026 (evening): **Chocolate v3, a real chocolate bar** (`recipes/queue/003_chocolate_v3.json`, from the new `recipes/templates/slab_base.json`). Previews in `output/previews/003_chocolate_v3/` (a to d, `preview_clip.mp4` with sound, qc PASS on all 22 checks, and `preview_b_vs_reference.png`). **Waiting for your approval.**
  - The bar: 8 x 4 tapered squares with bevelled tops, pressed rectangles and grooves (objects.py `chocolate_slab`), 9.2 x 4.6 x 1 cm. Round 1 cuts exactly along the grooves: 32 squares that slide apart and stay upright.
  - Size limit found: when the knife lies along the bar, its handle starts about 50 mm from the centre, so objects must stay under about 9.4 cm long. At 13.6 cm the handle passed through the bar on every lengthwise cut. New permanent check `handle_gaps`.
  - Slicer fix: a cut cell holding separate bits (two squares' tops over a groove) is now split into separate pieces. Before, 81 of round 2's pieces were two bits glued by an invisible bridge.
  - Knife qc: knife problems have their own list, appear in the qc report as "KNIFE position", stop the run before rendering, and show as SKIP when a picture is reused (remix).
  - Physics for this bar: done once (about 21 min) and saved. The full render now needs **about 2 h 10 min**, with no new physics.
  - Framing: the slab family's camera is now 16 cm wide, aimed 1 cm right (same angle and lighting); the bar fills about 58% of the frame width (46% before). Closer than that crops the knife on cross cuts. New pre-render check: the knife is fully in frame on every cross cut (#002's soap recipe passes it too). Previews re-rendered at this framing; clip qc PASS.
  - Chalk cylinder work paused. The chocolate v2 render was stopped before any frames (its rounds 1 to 3 physics are in output/cache).

- 22 Nov 2026 (night): **#003 v3 full render running** (approved; 16 cm framing). **Onion and lime built** (sphere family, `recipes/templates/sphere_base.json`; recipes `005_onion.json`, `006_lime.json`):
  - Lime: deep green glossy peel with pores and pointed nubs; inside thin rind, white pith ring, 10 segments with pale membranes and juice-vesicle texture.
  - Red onion: lying on its side with a tapering neck and flattened root, papery skin with pole-to-pole lines; inside concentric rings (purple edge over pale lavender flesh).
  - New in the scripts: lime/onion shapes, smooth skin normals taken from the whole object, egg-shaped rings, citrus segments, onion skin lines, camera pull-back, the new framing rule (blade and cut point), handle check against the object's real reach.
  - Round 1 tested for both: all knife checks pass. Full preview sets (a to d + 5 s clip) are queued to start automatically after the #003 render (the Mac's memory is full while it renders).

- 22 Nov 2026 (late): **#003 chocolate v3 done.** `output/2026-11-22/003_chocolate_vs_1000_cuts_v3.mp4` (70.3 s, 40 MB) and `003_chocolate_vs_1000_cuts_v3_cover.jpg` (frame 1890: knife, 16 squares left, cocoa mound). qc PASS on all 30 checks, including KNIFE position and the tag. Render 3.77 s a frame, 2 h 18 min in total. Cleanup ran. The old #003 video, its cover and its files folder were deleted; POSTING.md now points at v3.

- 23 Nov 2026 (night): **#003 chocolate v4 done** (powder stays where it falls): `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` (71.2 s, 46 MB) + `_cover.jpg`. qc PASS on every check. The first full render failed one check (round 5 ended with 48 still frames: the new ridge had nothing moving after the knife left); fixed (crumbs keep rolling off the ridge) and only frames 1530 to 1593 were re-rendered and put back in with the new `scripts/patch.py`, then the whole video went through qc again. v3 is kept until you approve v4.
  - Powder look (your call): the ridge is low (at most about 28% of the object's height), wide, crumbly and ragged with loose grains, no imprint; the scrape pile grows against the blade over the whole push. Test clip and stills: `output/tests/powder_fix/`.
  - Flat-cut sound options A, B, C ready in `output/tests/flat_cut_sound/` (not chosen; all videos still use the v4 tick).
  - Sphere family: frame 0 knife pose fixed (silver blade angled above the object); onion powder-colour crash fixed; lime's missed flat cuts fixed (every flat stroke 4 mm); ridge spill and cone size capped so big round objects' powder stays in frame.

- 23 Nov 2026 (early morning): **#005 red onion done**: `output/2026-11-23/005_onion_vs_1000_cuts.mp4` (71.2 s) + `_cover.jpg`, qc PASS on every check. The first render crashed at frame 1,998 (the onion's flattened root end: its last cut leaves no piece); fixed and resumed from the saved frames. Camera: opens at 10.7 cm, pulls back to 20 cm and pans 1.5 cm right during round 1 so round 4's heap stays in frame.

- 23 Nov 2026 (morning): **#006 lime done**: `output/2026-11-23/006_lime_vs_1000_cuts.mp4` (71.2 s) + `_cover.jpg`, qc PASS on every check. Camera: opens at 9.4 cm, pulls back to 16.5 cm and pans 0.3 cm right.

- 23 Nov 2026 (afternoon): chocolate v4 approved (v3 deleted); flat-cut sound decided: keep the v4 tick. Round objects no longer show cut-line rings on the skin (no horizontal seams; lengthwise lines only on the top). **#006 lime re-rendered**: qc PASS, cover. #005 onion still has the rings (re-render next). Tomato shape and recipe written (untested). Handover: see HANDOVER.md; `scripts/run_queue.sh` runs the orange previews and full render on its own (log: output/queue.log). Free disk at handover: 4.0 GB (the orange full render will probably be skipped for space).

- 23 Nov 2026 (evening): **#007 orange done**: `output/2026-11-23/007_orange_vs_1000_cuts.mp4` (71.2 s, 50 MB) + `_cover.jpg`, qc PASS on all 32 checks. Previews (`output/previews/007_orange/`): v1 read as peach and white at phone size, so the material was changed once (v2: brighter peel, deeper flesh with fainter cell walls, orange-tinted membranes, thinner creamier pith, less white powder; colours only, physics reused). v2 stills `v2_preview_*.png`. New physics for the orange shape: round 4 took 50 min (23,801 cubes). Render 3.5 s a frame, 2 h 12 min. Frames now go to `~/IOL_render` (not synced) because ~/Documents is in iCloud Drive and macOS was moving project files to the cloud (see ERRORS.md). New scripts: `full_render.sh`, `previews.sh`, `cache_keys.py`.

- 23 Nov 2026 (late evening): **#005 onion re-rendered without the skin rings**: `output/2026-11-23/005_onion_vs_1000_cuts.mp4` (71.2 s, 44 MB) + new `_cover.jpg`, qc PASS on all 32 checks; the old version was replaced only after the new one passed. Check stills before the render: `output/previews/005_onion/v2_*.png` (frame 0 clean; round 2 flat pass shows only the pole-to-pole skin lines). Physics from the cache (downloaded back from iCloud). **Cache cleanup:** `scripts/cache_keys.py` listed the 20 caches the current recipes use (`output/cache_keys_23nov.txt`); the other 18 (317 MB, all from 22 Nov) were deleted, but freed no local space because iCloud had already made them cloud-only.

- 23 Nov 2026 (night): **#008 tomato previews** (`output/previews/008_tomato/`): new physics for rounds 1 to 4 (round 4: 22,942 cubes), stills a to f, round 1 clip qc PASS, knife and plan agree on all 1,435 cuts. v1 inside read as citrus and the skin had polygon blotches; fixed once (v2 stills `v2_preview_*.png`): new optional `seeds` in `materials.py` segments, no cell net, glossy jelly, smooth skin. The stem is still a small nub (a leafy top needs new physics). **Full render waits for your approval.** Report: MORNING.md.

- 24 Nov 2026 (night): **Project moved to `~/InfiniteObjectLab`** (out of iCloud; old copy `~/Documents/InfiniteObjectLab_OLD_iCloud` for you to delete). **Flat-cut sound `slice_only`** (wood_chop high-passed at 2.2 kHz, impact ducked, 40 ms) at a fixed level about 4 dB under the slow chops, every round. **No end scrape** from #005 on: future videos end 1 s after the last cut (about 69.3 s); qc needs over 60 s. Re-mixed without re-rendering (`scripts/remix_audio.py`, `scripts/qc_remix.py`), every one qc PASS: **#005 onion 68.2 s, #006 lime 68.2 s, #007 orange 68.2 s** (cut where the scrape started, last frame held 1 s), **#002 kinetic sand 70.3 s** (flat-cut sound only, ending kept). Covers unchanged. #007's re-mix is a stopgap until its new materials. **#008 tomato v3 previews** (`output/previews/008_tomato/`): squat stem-up tomato with a 6-leaf calyx, pinkish-red walls, translucent jelly, small seeds; new physics (round 4: 74 min, cached); clip qc PASS. Full render waits for your approval.

- 24 Nov 2026 (night, later): **#007 orange v3 materials** (materials only, physics cache reused): saturated waxy peel deepening toward the bottom, fine pores, navel bump on top; inside juicy translucent yellow-orange flesh with radial juice sacs (new `sacs` option; no cell net), thin white membranes, about 2 mm white pith, small core. New material options in `materials.py`: `deepen_bottom`, `navel`, `specular` (outer), `sacs` and `jelly` (segments). Peel colour limit: the scene's AgX Punchy view softens very saturated colours, so RGB(240,130,0) isn't reachable; the peel now renders about (212,116,59) in the light, clearly orange. Previews `output/previews/007_orange/v3_*.png` (2 fixes used: v1 sac pattern spiralled like wood grain, fixed). **Waiting for your approval** before the full render (new ending, slice_only flat cuts).

- 24 Nov 2026 (early morning): **#008 tomato done**: `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` (69.3 s, 40 MB) + frame-0 cover, qc PASS on all 32 checks (first video with the new ending: 1 s after the last cut, no scrape, and the slice_only flat cuts). Render 3.6 s a frame, 2 h 14 min. **#007 orange v3.1 full render started** 05:24. Short-edit test `output/tests/short_edit/006_lime_short.mp4` (49.2 s, qc PASS; `scripts/short_edit.py`). Cylinder family code and the #009 cucumber recipe written (Blender not run yet).

- 24 Nov 2026 (morning): **#007 orange re-rendered with the v3.1 materials**: `output/2026-11-23/007_orange_vs_1000_cuts.mp4` (69.3 s, 49 MB) + cover, qc PASS on all 32 checks; the stopgap re-mix was replaced only after it passed. Render 3.6 s a frame, 2 h 12 min. #009 cucumber previews started 07:36 (new physics).

- 24 Nov 2026 (morning): **#009 cucumber done**, the first cylinder-family video: `output/2026-11-24/009_cucumber_vs_1000_cuts.mp4` (69.3 s, 37 MB) + cover, qc PASS on all 32 checks. New in the code: the knife's model has its own long-axis exponent (`roundness_x`) so a lying cylinder's top stays level along its length; `cucumber` shape in objects.py (same formula as the knife's model, slight bow away from the camera); flesh translucency option. Snack-cucumber size 9.2 x 3.0 cm (the knife handle limit is about 9.4 cm). New physics: round 4 19,211 cubes in 29 min. Materials fixed twice after the previews (v1 skin pebbled like an avocado). Weak spot: the darker 3-chamber seed core hardly shows against the flesh (seeds and rind do).

## Next

See HANDOVER.md "Next jobs".

## Blocked

- Nothing

## Plan: real objects (22 Nov 2026, plan only, nothing built yet except the chocolate slab)

Standard: each object must read instantly at thumbnail size on frame 0 with the knife over it,
modelled in its real shape with real surface detail and a real inside. Every piece keeps the
real skin on its outer side and the real inside on its cut faces. The scene (board, knife,
camera, lighting, counter, tag, sound, rounds, cut order, round 6 fix, qc, cleanup) stays as it is.

**Originality (CLAUDE.md section 4):** this list is almost the same as InfiniteSlice01's grid,
and the chocolate spec matches one of their videos. Use them as the quality bar, but give each
object our own design (our own square motif, our own bill design, our own order) so the
channel doesn't read as a copy. Your call.

**How physics reuse really works:** the physics cache is keyed on the exact geometry of every
piece, so only objects with identical geometry share physics (e.g. a white- or dark-chocolate
bar on the same slab mesh is free). A shape family shares the modelling code, the knife's model
of the shape and the checks; each new geometry pays its physics once.

**Time per video:** render about 2 h 05 min (3.4 s a frame) for every video. On top of that,
the first time a geometry is used, physics for rounds 1 to 4 runs once: time grows with
round 4's piece count (the 30,000-cube soap took about 85 min; the 10,700-piece slab, see
Measurements). Modelling time per object is listed separately (Claude's session time, not
render time).

### Slab family (flat top, knife model = crisp block; built: `chocolate_slab` in objects.py)

| Object | How it's modelled | Inside | Modelling | First render |
| --- | --- | --- | --- | --- |
| Chocolate bar | Done: plate + 4 x 8 tapered, bevelled squares with a pressed rectangle, grooves | Lighter matte chocolate, fine texture, chips | done | physics measured now + 2 h 05 min |
| Cash stack | Box of stacked bills: paper band round the middle, our own fictional "LAB" note design (never a real currency), slight fanning of the edge sheets | Many thin paper layers along the height (inside layers along z), band colour where cut | 1 session | about 1 h physics + 2 h 05 min |
| Ice cream sandwich | Two cookie wafers with a dimple grid (heightfield, like the slab) and soft rounded edges, vanilla filling bulging slightly | Wafer / cream / wafer layers along the height | 1 session | about 1 h + 2 h 05 min |
| Steak | Organic outline (heightfield with a lumpy footprint), fat cap along one edge, marbling veins on the surface | Red meat with 3-D fat marbling that carries through every cut, fat edge on one side | 1 to 2 sessions | about 1 h + 2 h 05 min |

### Sphere family (knife model already exists: roundness 1.0 = an exact sphere or ellipsoid)

| Object | How it's modelled | Inside | Modelling | First render |
| --- | --- | --- | --- | --- |
| Onion | Sphere pinched at the top and root, papery skin with fine lines from pole to pole, small root tuft | Concentric rings: the existing ring layers already do this | 1 session (easiest) | about 1.5 h + 2 h 05 min |
| Lime | Slightly egg-shaped sphere with pointed ends, peel pores (fine cell bump), small stem nub | Thin rind, white pith ring, green flesh in 8 to 10 radial segments with juice-vesicle texture | 1 session | about 1.5 h + 2 h 05 min |
| Melon (cantaloupe) | Large sphere, raised netting pattern on the rind | Green rind, pale-orange flesh, seed cavity with seeds in the centre | 1 to 2 sessions | about 1.5 h + 2 h 05 min |
| Strawberry | Rounded cone, seeds sitting in small dimples, green leafy calyx on top | White core fading to red flesh at the edge | 2 sessions (calyx is fiddly) | about 1.5 h + 2 h 05 min |

### Cylinder family (needs the knife's model of a lying cylinder first: about 1 session)

| Object | How it's modelled | Inside | Modelling | First render |
| --- | --- | --- | --- | --- |
| Chalk stick | Cylinder with slightly rounded ends; the chalk material is ready | Pale dusty blue, powdery cut faces | 0.5 session after the family | about 1 h + 2 h 05 min |
| Cucumber | Cylinder with tapered ends, fine bumps, dark stripes along the length | Pale green flesh, three-lobed seed core | 1 session | about 1 h + 2 h 05 min |
| Banana | Curved and faceted (5 ridges), stem and dark tip. The curve means the knife can't use a simple formula: it needs to measure the real surface (see below) | Cream flesh with a faint seed core | 2 sessions | about 1 h + 2 h 05 min |

### Layer stack

| Object | How it's modelled | Inside | Modelling | First render |
| --- | --- | --- | --- | --- |
| Cake | Round or square cake: sponge layers with cream between, frosting on top with soft drips down the sides | Sponge / cream layers visible on every cut | 1 to 2 sessions | about 1 h + 2 h 05 min |

**Recommended order:** onion and lime (the sphere knife model already works) → ice cream sandwich and cash stack (reuse the slab's heightfield code) → the cylinder family → steak, cake, strawberry → banana.

**One structural upgrade worth considering:** letting the knife measure the real mesh (instead of a formula) for its height checks. That makes any shape safe, banana and steak included. About 1 to 2 sessions, once.

## Measurements

| Date | Test | Result |
| --- | --- | --- |
| 20 Nov 2026 | Eevee, 64 samples, simple test scene, on battery | 4.86 s per frame |
| 20 Nov 2026 | Eevee, 16 samples, simple test scene, on battery | 1.45 s per frame (replaced by the 32-sample setting below) |
| 20 Nov 2026 | Preview (half size, 4 samples), soap scene with 61 pieces | 0.21 s per frame: a whole 12 s clip previews in about 75 s |
| 20 Nov 2026 | Full size, real soap scene with reflections on, 16 samples, on battery | 2.3 s per frame (slight grain) |
| 20 Nov 2026 | Same, 32 samples | **4.5 s per frame** (production setting): about 45 min per 20 s video, about 3.75 h for 5 |
| 20 Nov 2026 | Same, 64 samples | 8.4 s per frame |
| 20 Nov 2026 | Preview of the new scene (half size, 4 samples) | 0.32 s per frame: the whole 12 s clip previews in about 2 min |
| 21 Nov 2026 | **Full 1-minute video (1,890 frames), 16 samples**, plugged in | 3.78 s per frame. Render 1 h 59 min + build, counter and qc about 4 min = **about 2 h 3 min per video: 3 a night** (8 h) |
| 21 Nov 2026 | **Full 1-minute video, 32 samples**, plugged in | 5.79 s per frame. Render 3 h 3 min + about 4 min = **about 3 h 6 min per video: 2 a night** |
| 21 Nov 2026 | Preview (half size, 4 samples), full 1-minute dicing scene | 2.62 s per frame, 1 h 24 min: hidden pieces make every frame slow |
| 21 Nov 2026 | Disk: frames per 1-minute video | 5.0 GB (old PNG settings), about 3.4 GB (new settings). Deleted after export. MP4: 35 to 40 MB |
| 21 Nov 2026 | **Rounds 1 + 2 in full (540 frames), 32 samples**, plugged in | **8.85 s per frame**, 1 h 20 min render. Whole run 1 h 28 min (round 2's collapse simulation: 7.4 min) |
| 21 Nov 2026 | Memory, rounds 1 + 2 (4,952 real cubes) | **Peak 2.6 GB** of 8 GB: safe |
| 21 Nov 2026 | Memory, three heap stills (rounds 4 to 6) | Peak 0.7 GB, 20 s for all three |
| 21 Nov 2026 | Disk, rounds 1 + 2 | Frames 856 MB (deleted after export). MP4 9.5 MB |
| 21 Nov 2026 | **Rounds 1 + 2 again, 24 samples, light PNG compression** | **3.2 s per frame** (was 8.85). 540 frames in 29 min, whole run 30 min (round 2's falling came from the cache; simulating it takes 5.8 min) |
| 21 Nov 2026 | Memory, rounds 1 + 2 render | Peak 2.3 GB of 8 GB |
| 21 Nov 2026 | Where the old 8.85 s went | Render 4.1 s + saving the PNG at compression 90: 4.4 s |
| 21 Nov 2026 | **First full six-round video (2,204 frames), 24 samples**, physics from the cache | **3.49 s per frame**. Whole run 2 h 14 min (build, render, counter, sound, qc) |
| 21 Nov 2026 | Physics, first time for a new bar shape | Round 2: about 6 min. Round 3: about 85 min (30,000 cubes). Rounds 1 and 4 to 6: seconds |
| 21 Nov 2026 | **Time per video** | About 2 h 15 min when the physics is cached (**3 a night**). About 3 h 45 min for a new bar shape (once, then cached) |
| 21 Nov 2026 | Memory, full video | Peak 2.1 GB of 8 GB |
| 21 Nov 2026 | Disk, full video | Physics cache 258 MB (kept). MP4 49 MB |
| 21 Nov 2026 | **Six rounds 10 to 1,000 (2,108 frames, 70.3 s), 24 samples** | 3.50 s per frame. Whole run **2 h 8 min** (3 cached simulations, the 25 round simulated in 34 s). Peak memory 2.5 GB |

## How to run things

All from Terminal in the project folder (Claude normally runs these):

- Rebuild the template: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/build_template.py`
- 3-second preview of a recipe: `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview`
- Preview of the whole clip: add `--frames 9999`. Start the preview later in the clip: add `--start 200`.
- Render speed test: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
- Six-round test (Claude normally runs this): `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/test_0003_rounds.json --rounds 1,2` (add `--preview` for a quick half-size version). Heap stills: `--rounds "" --heaps 4,5,6 --out output/tests/heaps`
- Full video: `recipes/queue/test_0004_rounds.json --rounds 1,2,3,4,5,6 --out output/tests/full6`

- 24 Nov 2026 (afternoon): **Object sound layer test (#012 watermelon only), waiting for sound takes.** Your idea: a short object sound (rind crunch + small juicy squish) under every cut, 6 to 8 dB under the chop, varied per cut, fading out across rounds 5 and 6; chops and slice_only flat cuts unchanged. Takes (4 at most, about 68 credits) go in `library/sounds/objects/watermelon/`; this session has no ElevenLabs access, so you generate them (prompts in the chat of 24 Nov) or give an API key. Then 3 test clips per usable take (round 3, round 5, ending) in `output/tests/object_sound/watermelon/`, after the watermelon's full render; the final video is re-mixed only after you pick. If it works: kiwi (soft, wet), egg (thin shell crack early, then soft).
- 24 Nov 2026 (19:56): **#011 hard-boiled egg done**: `output/2026-11-24/011_egg_vs_1000_cuts.mp4` (69.3 s, 36 MB) + frame-0 cover, qc PASS on all 32 checks. New egg taper (rounds_plan.egg_taper) in the mesh, the knife's model and the plan; all knife checks pass on 1,435 cuts. Powder pale cream (accepted).
- 25 Nov 2026 (01:45): **#012 watermelon done**: `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. Full-size melon modelled at 1:3.33 (same picture as the knife, board and camera scaled up with it); all knife checks pass. The render paused while the Mac hibernated on battery (21:36 to 01:07).
- 25 Nov 2026 (01:50): **#008 tomato re-mixed with its own flat-cut sound** (take 4), qc PASS, 69.3 s, replaced in place (old sound log kept as `audio_log_slice_only_24nov.json`). Cover unchanged.
- 25 Nov 2026 (02:10): **#008 tomato re-mixed again with tomato sounds v2** (vertical slice → tock, flat take 4, standard from round 5), qc PASS, 69.3 s, replaced in place. Earlier logs kept: `audio_log_slice_only_24nov.json`, `audio_log_flat_only_25nov.json`.
- 25 Nov 2026 (02:20): **#008 tomato reverted to its original standard sound** (identical hits to the render, qc PASS, 69.3 s). Object sounds paused (DECISIONS.md).
- 25 Nov 2026 (05:09): **#010 kiwi done**: `output/2026-11-25/010_kiwi_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. Kiwi v2.1 (elliptic cross-section, narrower stem end, dents, star scar, sheen fuzz, coarse fibres).
- 25 Nov 2026 (12:33): **#007 orange v4.1 re-rendered**: `output/2026-11-23/007_orange_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks; replaced the stopgap after qc. (Paused 06:18 to 11:06 while the Mac hibernated on battery.)
- 25 Nov 2026 (15:58): **#013 green apple done**: `output/2026-11-25/013_green_apple_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 25 Nov 2026 (18:42): **#014 carrot done**: `output/2026-11-25/014_carrot_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. Cylinder family with the taper (egg_m for the cylinder profile).
- 25 Nov 2026 (21:47): **#015 lemon done**: `output/2026-11-25/015_lemon_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 26 Nov 2026 (00:27): **#016 avocado done**: `output/2026-11-25/016_avocado_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 26 Nov 2026 (03:04): **#017 Swiss cheese done**: `output/2026-11-26/017_swiss_cheese_vs_1000_cuts.mp4` + frame-0 cover, qc PASS. (Cached #002 physics; paused three times on request for the mascot renders.)
- 26 Nov 2026 (06:10): **#018 strawberry done**: `output/2026-11-26/018_strawberry_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 26 Nov 2026 (09:00): **#019 peach done**: `output/2026-11-26/019_peach_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 26 Nov 2026 (11:16): **#020 butter done**: `output/2026-11-26/020_butter_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks (cached #002 block physics).
- 26 Nov 2026 (13:57): **#021 banana done**: `output/2026-11-26/021_banana_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. The queue is done.
- 26 Nov 2026 (20:04): **#022 dragon fruit done**: `output/2026-11-26/022_dragon_fruit_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. (The first frame took 37 minutes of setup: 18 scale-tip spots in six round materials make the shader slow to compile; then 3.6 s a frame.)

### Lighting and realism tests (26 Nov 2026, 20:05 to 20:08; stills only, no video re-rendered)

All from short test clips of the real scene (counters and tag burned in, exactly as in a video): frame 0 and the round 1 mid-cut frame 110. Test recipes are in `recipes/tests/`; the real recipes are untouched. `scripts/lighting.py` holds the variants (a recipe "lighting" block switches it on).

**Realism v2, strawberry** (`output/previews/realism_v2/strawberry_current_vs_realism_v2.png`): a strong small key light from the upper left, a 20% fill, and a clear coat and specular boost on the skin. **It looks more like a real photo than the current lighting:** directional light with a hard contact shadow gives the strawberry real weight on the board, where the current studio light is flat and toy-like. Drawbacks: the knife's shadow darkens the top of the strawberry in frame 0, and the glossier skin shows its highlight less than hoped. There is no CC0 photoscan or photo texture of a strawberry (none on Poly Haven or ambientCG; Sketchfab CC0 models need an account to download), so the skin is still our own material. Poly Haven does have CC0 scans of an apple, avocado, kiwi, lime, lemon, bananas, pomegranate, croissant, carrot cake and onion; using one needs the knife's shape model fitted to the scan first.

**Spotlight A, B and C** (`output/previews/lighting_spot/watermelon_contact_sheet.png` and `strawberry_contact_sheet.png`; columns: current, A, B, C; top row frame 0, bottom row mid-cut):
- **A (surgery lamp):** the most dramatic. A cool pool of light on near-black, and the fruit pops. The red flesh stays rich, not crushed.
- **B (15° angle + rim):** the best on a phone. The angle gives the fruit shape and a highlight on one side, and the faint rim and lifted background separate the silhouette from the black.
- **C (B + haze):** at this low density the haze barely shows, so it looks the same as B. To make the beam visible it needs a stronger haze; that's a quick test if you want it.
- **All three:** CUTS and CUBES read clearly; white with mint labels reads even better on dark than on the bright board. Pieces that fly out of the pool go dark, as intended.
- **The catch for all three:** in frame 0 the knife hovers between the overhead light and the fruit and throws a hard shadow across it, about half the watermelon. Frame 0 is also the cover, so with a spot style I'd move the knife's start pose (or the light) so its shadow misses the fruit. That's a small change.

**My pick for a phone screen:** B, with the frame-0 knife shadow fixed. Current lighting is the most readable but the least striking; realism v2 is the most photographic.
- 26 Nov 2026 (23:05): **#012 watermelon re-rendered with the new standard lighting**: `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` (69.3 s, over 60 s) + new frame-0 cover, qc PASS on all 32 checks; replaced the old one after qc. Check frames: `output/previews/012_watermelon/final_frame0.png`, `final_mid.png`.
- 27 Nov 2026 (00:47): **#023 coconut done** with the new standard lighting: `output/2026-11-26/023_coconut_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 27 Nov 2026 (03:41): **#024 mango done** with the new standard lighting (screen-sized pool): `output/2026-11-27/024_mango_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 27 Nov 2026 (06:16): **#025 sushi roll done** with the new standard lighting: `output/2026-11-27/025_sushi_roll_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 27 Nov 2026 (09:40): **#026 bread loaf done** with the new standard lighting: `output/2026-11-27/026_bread_loaf_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks.
- 27 Nov 2026 (12:31): **#027 layer cake done** (first layer-stack family video) with the new standard lighting: `output/2026-11-27/027_layer_cake_vs_1000_cuts.mp4` (69.3 s) + frame-0 cover, qc PASS on all 32 checks. The queue (#022 to #027) is done.
