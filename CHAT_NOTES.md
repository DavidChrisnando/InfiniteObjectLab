# Notes from chat Claude (count as David's instructions, per SCHEDULE.md)

## Tue 1 Dec 2026, 07:45 Melbourne (David approved from his phone; he's away until 8pm)

Do these with ffmpeg only, between renders or alongside them, without stopping the render queue. Report in NIGHTLY.md tonight.

1. **Audio fix on every v4 re-cut, 019 peach first.** True peak is above −1 dBTP on all of them, measured with ebur128 on the mp4: 011 +0.7, 013 +0.2, 014 +0.3, 015 +0.6, 016 0.0, 017 +1.8, 019 +0.2, 020 +1.8, 021 +0.2, 022 +0.1, 023 −0.3, 025 −0.2, 026 0.0, 027 +0.4.
   - Re-encode only the audio: copy the video stream, keep the 15 kHz low-pass, add a true-peak limiter.
   - Each file must end up at or below −1 dBTP and between −14 and −11 LUFS.
   - Save as `<name>_recut_tp.mp4` next to the old one, and point POSTING.md at the new files.
2. **Short-length test (the main strategy change).** Every Short stalls at 1.2k to 2.1k views, with 55 to 70% stayed-to-watch and about 22 to 27 s watched of 66 s. Make 15 to 25 s cuts of three finished videos from the existing mp4s (no re-render):
   - `018_strawberry_short20.mp4` and `035_pomegranate_short20.mp4` (v5): the halving from frame 0, a jump to the 50-round collapse, then the 10K explosion and mound, then the loop. The last frame must flow into frame 0.
   - `024_mango_short20.mp4` (v4): the first cut by frame 2, the 250-round collapse, the 1,000 finale, then a clean loop back to frame 0.
   - The counters must stay truthful, with no jumps backwards mid-round. Use short audio crossfades at the joins. True peak at or below −1 dBTP. qc each one.
   - Save frame 0 of each as `_short20_cover.jpg`. Add a POSTING.md entry with the title `1 Cut vs 10,000 Cuts: <Object> <emoji> #shorts #satisfying`. Don't put them in the calendar: chat Claude will slot them in.
3. **v5 checklist** on 035 pomegranate, 036 candy cane and 037 golf ball, with the final stills. Make `035_pomegranate_1_vs_10000_cuts_cover_halving.jpg`.
4. **033 scotch egg:** the heaps and finale go beige and grey, and the meat ring is pale. If a colour fix to the heap materials plus a re-render fits before Thu 3 Dec 7am without blocking the queue, do it (one try). Otherwise log it in ERRORS.md and leave it.
5. **From #039 on:** no more than about 6 s where the object looks the same. The 50 and 10K rounds currently hold for about 14 s with only the knife and counter moving. Make the score lines visibly open and show the inside colour, or add a small crumble every 3 to 4 s. Frame 0 must read as the object at phone size in under 0.5 s, with no plain white or blank faces toward the camera. Test it on one object first.
6. **Keep NIGHTLY.md current.** Last night's report missed that 035 and 036 had finished.
