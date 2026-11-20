# Progress

Current phase: **Phase 1: Template and slicing prototype** (started 20 Nov 2026).
Gate: one short video passes every check and I would post it.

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
  - The newest cut opens a 4 mm gap, older gaps relax to 1 mm, the whole row stays centred.
  - The knife reaches the board on the exact frame of each cut, then lifts out of shot at the end.
  - **Cut log** written for every video (`cutlog.json`): the frame of every cut and the piece count. The counter and sounds will be made from this.
- 20 Nov 2026: Scripts written: `objects.py`, `materials.py`, `slicer.py`, `animate.py`, `render.py`, `produce.py`.
- 20 Nov 2026: 3-second previews and a low-quality preview of the full 12 s clip rendered: `output/previews/test_0001_soap/test_0001_soap.mp4` (no counter or sound yet).

## Next

1. **Your feedback on the preview video** (look, cut speed, gap size, knife).
2. Fix known look issues: at frame 1 the knife takes up too much of the top-left corner (the first frame is our cover); the steel looks flat grey; the wood grain looks smeared.
3. Counter panel (`finish.py`): `TEST #0001 · CUTS 0 · PIECES 1`, drawn from the cut log. Needs a font and colour choice from you.
4. Stage 2 dicing (Geometry Nodes grid) and the handover from Stage 1, to reach the 1,000 count.
5. Sound: ElevenLabs library (start with soft cut, blade swish, settle), then `audio_mix.py`.
6. `qc.py` automatic checks, then a full-quality render.

## Blocked

- Nothing

## Measurements

| Date | Test | Result |
| --- | --- | --- |
| 20 Nov 2026 | Eevee, 64 samples, simple test scene, on battery | 4.86 s per frame |
| 20 Nov 2026 | Eevee, 16 samples, simple test scene, on battery | **1.45 s per frame** (production setting) |
| 20 Nov 2026 | Preview (half size, 4 samples), soap scene with 61 pieces | 0.21 s per frame: a whole 12 s clip previews in about 75 s |

## How to run things

All from Terminal in the project folder (Claude normally runs these):

- Rebuild the template: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/build_template.py`
- 3-second preview of a recipe: `/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/test_0001_soap.json --preview`
- Preview of the whole clip: add `--frames 9999`. Start the preview later in the clip: add `--start 200`.
- Render speed test: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
