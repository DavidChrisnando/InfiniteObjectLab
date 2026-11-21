# Progress

Current phase: **Phase 1: Template and slicing prototype** (started 20 Nov 2026).
Gate: one full video (72 to 75 s, six rounds) passes every check and I would post it.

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

## Next

1. **Your judgement:** watch the new rounds 1 and 2 video and the three heap stills.
2. **Build rounds 3 to 6 in motion:** round 3 (about 30,000 cubes: real cubes near the surface, drawn underneath), and the fast rounds (several cuts per frame, a motion-blurred knife, the heap growing as grains pour off), the 2 to 3 s powder hold and the loop back to round 1.
3. Then the first full 73.6 s video. At 3.2 s per frame that's about 2 hours of rendering per video, so 3 or 4 a night.
4. Sound library (ElevenLabs) and `audio_mix.py` (rapid chop texture above 10 cuts a second).
5. Small: in round 2, the knife handle briefly passes behind the CUTS number at the end of the round.
6. Update the master brief (the Claude doc) to match CLAUDE.md.

## Blocked

- Nothing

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

## How to run things

All from Terminal in the project folder (Claude normally runs these):

- Rebuild the template: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/build_template.py`
- 3-second preview of a recipe: `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview`
- Preview of the whole clip: add `--frames 9999`. Start the preview later in the clip: add `--start 200`.
- Render speed test: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
- Six-round test (Claude normally runs this): `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/test_0003_rounds.json --rounds 1,2` (add `--preview` for a quick half-size version). Heap stills: `--rounds "" --heaps 4,5,6 --out output/tests/heaps`
