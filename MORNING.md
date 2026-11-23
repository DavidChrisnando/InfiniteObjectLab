# Report: 24 Nov 2026 (03:10 to 10:30)

Nothing was posted. One render at a time; the Mac was kept awake with caffeinate. Every job below is finished and committed; nothing is running.

## Something you should know first

At about 03:35 the project folder was moved to `~/Desktop/InfiniteObjectLab`. I don't know what moved it: nothing in my session did. The Desktop is synced to iCloud, just like Documents. The tomato render was running, so its frames ended up split between the two places. I moved the project back to `~/InfiniteObjectLab` (an instant rename on the same disk) and put the frames back together, with none missing. The render carried on without stopping. Git was clean and no file had been made cloud-only. Please don't drag the project onto the Desktop or into Documents. Details are in ERRORS.md.

## Done

| Video | qc | Length | File |
| --- | --- | --- | --- |
| #008 Tomato v3 | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` + `_cover.jpg` (frame 0, as you asked) |
| #007 Orange v3.1 (your approved stills) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` + `_cover.jpg` (replaced the stopgap only after it passed) |
| #009 Cucumber (first cylinder video) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/009_cucumber_vs_1000_cuts.mp4` + `_cover.jpg` |
| Lime short edit (test) | **PASS** (no 60 s rule) | 49.2 s | `output/tests/short_edit/006_lime_short.mp4` |

All three new videos have the new ending (1 s after the last cut, no scrape) and the slice-only flat cuts. Captions are in POSTING.md.

## Notes on each job

- **Tomato:** squat and stem-up, with a green calyx, translucent jelly and seeds. It rendered at 3.6 s a frame and took 2 h 14 min.
- **Orange:** rendered from your approved v3.1 stills with no colour changes. The peel measures about RGB(210,107,45) under the scene's AgX colour setting.
- **Cucumber:** built as a snack cucumber, **9.2 × 3.0 cm instead of 20 × 4 cm**. When the knife lies along anything longer than about 9.4 cm, its handle passes through the object (the 22 Nov chocolate bar finding), so I kept the cucumber shape at a size the knife can cut.
  - **New code:** the knife's model of the object now has its own setting for the long axis (`roundness_x`), so a lying cylinder's top stays level along its length. The cucumber mesh is built from the same formula.
  - **Knife checks:** all pass — never above the top, the handle clear of the object, the cut point in frame, and knife and plan agreeing on all 1,435 cuts.
  - **Physics:** new, cached. Round 4's 19,211 cubes took 29 minutes.
  - **Previews:** I used both allowed fixes. v1's skin was pebbled all over and read like an avocado. v2 is smooth and waxy with soft stripes.
  - **Weak spot:** the darker 3-chamber seed core hardly stands out from the flesh. The seeds, the dark rind and the pale flesh all show.
- **Lime short edit:** rounds 1 to 4 sped up (6 → 2.5 s, 9.5 → 4 s, 12 → 6 s, 12 → 8 s); rounds 5 and 6 at normal speed. Frames are dropped, never blended. Every original chop and slice was moved to its new time at its original pitch: 826 of 826 hits, in order. Loudness -15.0 LUFS. No recipes were changed.
  - **Why 49 s and not ~40 s:** rounds 5 and 6 at normal speed already last 28.7 s, so ~40 s is impossible unless they're sped up or trimmed too.

## Free disk space

**19 GB** free.

## What I need you to decide

1. **Approve the new videos:** #008 tomato, #007 orange and #009 cucumber. For the cucumber, either accept the weak seed core or let me make the core darker and more translucent first (materials only, then a 2-hour re-render).
2. **Posting order.** Posted so far: #001 soap, #003 chocolate and, I believe, #005 onion. Ready: #006 lime (approved), #002 kinetic sand, plus the three above once approved. My suggestion is to alternate fruit and non-fruit so each post feels different: lime, kinetic sand, tomato, orange, cucumber.
3. **The lime short edit:** is a ~49 s version worth testing as a separate post? Or should I make a true 40 s version by also speeding up rounds 5 and 6 a little? Note that under 60 s doesn't qualify for TikTok Creator Rewards. Separately, covers aren't consistent: the tomato's is frame 0, as you asked; the orange and cucumber use the 1,000-cut round as before. Say which you want and I'll make them all match.
