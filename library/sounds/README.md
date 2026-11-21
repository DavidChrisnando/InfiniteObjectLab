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
