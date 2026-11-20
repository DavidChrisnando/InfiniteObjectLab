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
- 20 Nov 2026: Full 1-minute render-time test started (16 and 32 samples).

## Next

1. **Render-time results** for one full 1-minute video at 16 and 32 samples, and how many videos a night that allows (test running).
2. **Visual fixes for dicing:** the camera sits too far back during dicing, and each chop pushes pieces 0.8 mm apart, which over ~150 chop lines stretches the pile by about 12 cm. Smaller dicing gap, tighter framing.
3. `qc.py`: check CUTS against the strokes, PIECES against the pieces visible in the scene, the counter on every video frame against the cut log, plus length, size, black or frozen frames. (Requested; not built yet.)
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

## How to run things

All from Terminal in the project folder (Claude normally runs these):

- Rebuild the template: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/build_template.py`
- 3-second preview of a recipe: `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview`
- Preview of the whole clip: add `--frames 9999`. Start the preview later in the clip: add `--start 200`.
- Render speed test: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
