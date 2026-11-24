# Report: night of 24 to 25 Nov 2026

Nothing was posted by me. One render at a time.

## Posted so far

- #001 soap, #003 chocolate, #005 onion: all platforms.
- #006 lime: YouTube only, the full 1:09 version, held back from the Shorts feed so far (4 views).

## Tonight

**The Mac slept from 21:36 to 01:07.** It was running on battery, which ran out (1% when the trackpad woke it), so it hibernated. caffeinate can't prevent that. The watermelon render paused and carried on afterwards, with nothing lost. This report is late for the same reason. It's on the charger now. Logged in ERRORS.md.

### Done

| Video | qc | Length | File |
| --- | --- | --- | --- |
| #011 Hard-boiled egg | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/011_egg_vs_1000_cuts.mp4` + frame-0 cover |
| #012 Watermelon | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` + frame-0 cover |
| #008 Tomato, re-mixed with tomato sounds (vertical slice → tock, flat take 4) | **PASS** | 69.3 s | `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` (replaced in place, cover kept) |

- **Watermelon:** the previews passed your checks before the render:
  - it reads as a watermelon
  - the knife covers the whole object on every cut, with the handle clear (all 1,435 cuts)
  - the counter, tag and piles stay in frame
  - the flesh, seeds and rind read clearly
- **Watermelon sound test clips (ready):** `output/tests/object_sound/watermelon/`, 15 clips. `round3_`, `round5_` and `ending_` for `ref` (today's sound, no layer) and takes 01 to 04. The layer sits 7 dB under the chop, varied ±1.5 dB, and fades out across rounds 5 and 6. The final video is not re-mixed.
- **Tomato sounds:** the tomato's own sounds in rounds 1 to 3, crossfading to the standard sounds across round 4, standard in rounds 5 and 6.
  - Vertical cuts: the slice plays just before the low-passed v4 tock, 1.7 to 1.9 dB under it.
  - Flat cuts: take 4, with no tock, 3.4 to 3.5 dB under.
  - No slice lasts longer than 80% of the gap to the next cut on its pass.
  - In rounds 5 and 6 every hit stands apart: every gap drops by more than 10 dB.

### Still running (one at a time)

1. **#010 kiwi** full render (started 01:45, new physics first): done around 04:45. Its frame 0 passed with the coarser fibres, which read as short fuzzy strands at phone size.
2. **#007 orange v4.1** full render, last. I approved it on your criteria:
   - no swirls or rings at the stem (a no-texture test showed the mesh there is clean)
   - the pores read as dents
   - clearly an orange at phone size

   The current 007 MP4 stays until the new one passes qc. Done around 07:00.

### Free disk

15 GB.

### Skipped

Nothing.

## What I need you to decide

1. **Watermelon sound take:** listen to the clips once they're made and pick a take, or none. I'll re-mix the final watermelon video only after you pick.
2. **Kiwi:** check the finished video. Does it read as a kiwi?
