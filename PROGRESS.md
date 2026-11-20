# Progress

Current phase: **Phase 1: Template and slicing prototype** (started 20 Nov 2026).
Gate: one 1-minute video (62 to 65 s) passes every check and I would post it.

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

## Next

1. **Decide 16 or 32 samples** after you compare the two test videos (render speed vs grain). Then look at making renders faster: the dicing scene is slower than the simple scene (thousands of hidden pieces).
2. **Visual rethink after test #0002** (your 6 points: dice the bar in place into a finer and finer grid, every stroke adds pieces, speckled pink and mint, collapse into a heap, darker knife, closer 45 degree camera). Waiting on one decision: how the counter reaches 1,000 (a bar diced in place only takes about 40 to 60 strokes). Then 6 still frames before any full render.
3. **Make rendering faster:** the scene costs about 1.8 s per frame before any sampling, because thousands of hidden pieces are processed every frame (the half-size preview took 2.6 s per frame). Cutting that overhead is the biggest speed win.
4. Watch a full preview with you and tune: milestone choices, real-time length, strip moment placement (the strips currently happen inside a fast-forward; a milestone around stroke 35 would show them in real time).
5. Sound library (ElevenLabs) and `audio_mix.py`, including a sped-up texture for fast-forward parts.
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

## How to run things

All from Terminal in the project folder (Claude normally runs these):

- Rebuild the template: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/build_template.py`
- 3-second preview of a recipe: `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview`
- Preview of the whole clip: add `--frames 9999`. Start the preview later in the clip: add `--start 200`.
- Render speed test: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
