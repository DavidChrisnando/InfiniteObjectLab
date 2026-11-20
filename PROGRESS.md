# Progress

Current phase: **Phase 0: Setup**. The gate ("a test render runs from Claude Code") is **passed**. Ready for Phase 1.

## Done

- Project brief written (`CLAUDE.md`)
- Blender installed on the MacBook M1
- Project folder created
- 20 Nov 2026: Git set up in this folder, first backup made (scripts, recipes, template and notes are backed up; rendered videos are not)
- 20 Nov 2026: Full folder layout created (`template/`, `scripts/`, `library/`, `recipes/`, `output/`, `failed/`), plus `DECISIONS.md` and `ERRORS.md`
- 20 Nov 2026: Computer checked: MacBook Pro M1 (MacBookPro17,1), **8 GB memory**, macOS 15.0, **Blender 5.3.0**, Git 2.39.5
- 20 Nov 2026: Render speed measured with `scripts/render_speed_test.py` (results below)

## Next

1. Phase 1 starts: build `template/lab_template.blend` (camera, lights, wooden board, knife, render settings at 16 samples)
2. First slicing prototype: one object, a few real cuts, cut log written
3. Re-run the speed test on mains power to confirm the numbers below

## Blocked

- Nothing

## Measurements

Test scene: stand-in board, glossy sphere, blade and 3 soft lights. Eevee, 1080 × 1920, 30 frames. Laptop was **on battery** (93%) during the test, so plugged-in speed may be a little faster.

| Date | Test | Result |
| --- | --- | --- |
| 20 Nov 2026 | Eevee, 64 samples (Blender default) | **4.86 s per frame**: about 49 min per 20 s video, about 4 h for 5 videos |
| 20 Nov 2026 | Eevee, 16 samples | **1.45 s per frame**: about 15 min per 20 s video, about 1.2 h for 5 videos |

The first frame of each render is slower (about 2 to 11 s) because Blender prepares its materials once.

**What this means:** at 16 samples the frames look the same as 64 at phone size, and the render is 3.4 times faster. Five videos a night fits easily, with room for heavier scenes (real cuts and dicing will be slower than this simple test). Start production at 16 samples and raise it only if we see noise.

Run the test again: ask Claude, or in Terminal:
`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python scripts/render_speed_test.py -- --frames 30 --samples 16`
