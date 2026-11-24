# Sound library

v4, 21 Nov 2026. Choppy wooden chops only. The v3 slicing hiss sounded watery, so it is dropped.

## Use these (v4)

| Family | Files | Length | Use for |
| --- | --- | --- | --- |
| wood_chop | wood_chop_01 to 04 | 120 ms | One per knife stroke when cutting slower than about 8 cuts a second. A dry, punchy knife-on-wood "tock". |
| wood_tick | wood_tick_01 to 15 | 70 ms | One per knife stroke when cutting at 8 cuts a second or faster. Short enough that every chop stays separate even at 25 to 30 a second. |

All files start exactly on the hit (sample 0) and are peak-normalised.

`demo_mix_v4.mp3` (37 s) is the target: slow single chops, then rounds of steady chopping getting faster, about 1 s of silence between passes.

## Mixing rules

1. Every knife stroke gets one hit on its exact frame. Random file per hit, pitch ±4%, volume 88 to 100%.
2. Keep the rhythm machine-steady within a pass. No extra jitter.
3. Nothing underneath the chops: no hiss bed, no room tone, no swishes.
4. True silence in the pauses between passes and rounds.
5. Do not use: slice_bed, cut_*, cube_chop, cube_crunch, soap_cut, rapid_chop, knife_swish, room_tone. powder_settle and cubes_tumble only if very quiet and only if they don't make it sound wet.
6. Master: light compression, limiter at -1 dBTP, about -15 LUFS.

## Flat cuts: slice_only (24 Nov 2026, replaces the v4 tick on flat strokes)

`slice_only_01` to `04.wav` are made from `wood_chop_01` to `04` by `scripts/make_slice_only.py` (run with Blender's Python, no Blender):

1. 4th-order Butterworth high-pass at 2.2 kHz (two 2nd-order sections, Q 0.5412 and 1.3066): removes the board "tock" and ring. Measured: -3 dB at 2.2 kHz, -24 dB at 1.1 kHz, -70 dB at 300 Hz.
2. The first 4 ms (the impact) ducked to 55%, back to full over the next 2 ms.
3. Raised-cosine fade from 25 ms to 40 ms (before the wood ring); 40 ms long.
4. Peak-normalised, mono, 48 kHz, starting on the hit.

In the mix (`audio_mix.py`, `DEFAULT_FLAT`), every flat (horizontal) stroke in every round uses them: a random file each time (never the same twice in a row), pitch ±4%, volume 88 to 100% of a fixed gain of 0.33. That puts flat cuts about 4 dB under the slow chops after mastering, at the same level in every round. Lengthwise and cross cuts keep the v4 chops.

## Object layers (test, 24 Nov 2026)

`objects/watermelon/take_01..04.mp3`: ElevenLabs sound effects, 0.6 s each, prompt influence 0.6, for a short object layer under each cut (#012 watermelon test only; not used in any video yet). Prompts: 1 crisp rind crunch; 2 juicy squish; 3 rind crack + small squish (quiet, late onset at 88 ms); 4 crunchy juicy cut. To be trimmed to their onset and mixed 6 to 8 dB under the chop, fading out across rounds 5 and 6.

**Paused (25 Nov 2026):** object sounds (`objects/`) are not used in any video or render. Keep the files; don't re-mix with them.
