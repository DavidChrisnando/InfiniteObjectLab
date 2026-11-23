# Report: 23 Nov 2026 (evening, 17:30 to 23:40)

Nothing was posted anywhere. The Mac was kept awake with caffeinate the whole time. iCloud Drive was not touched.

## Done

| Job | Result | File |
| --- | --- | --- |
| #007 Orange | **qc PASS, all 32 checks.** 71.2 s, 50 MB. Waiting for your approval | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` + `_cover.jpg` |
| #005 Red onion, re-rendered without the skin rings | **qc PASS, all 32 checks.** 71.2 s, 44 MB. The old version was replaced only after the new one passed. Waiting for your approval | `output/2026-11-23/005_onion_vs_1000_cuts.mp4` + `_cover.jpg` |
| #008 Tomato previews | Done and checked (below). **Full video not rendered: waiting for your approval** | `output/previews/008_tomato/` |
| Physics cache clean-up | 18 unused caches deleted (317 MB), 20 in use kept | list: `output/cache_keys_23nov.txt` |

Captions for #005 and #007 are in POSTING.md. POSTING.md also now says #003 chocolate v4 is posted and #006 lime is approved.

## What I checked and fixed

**#007 orange.** The first previews passed on shape, piles, knife and powder. But at phone size the inside read as **peach and white rather than orange**: the flesh was pale and the thick white pith made lots of white cubes. I fixed the colours once (v2):
- Brighter peel.
- Deeper, juicier flesh with fainter cell lines.
- Orange-tinted membranes.
- Thinner, creamier pith.
- Less white in the powder.

That's colours only, so the physics was reused. v2 passed: it reads as an orange, the inside shows peel, pith and 11 segments, the piles stay in frame, the knife never floats (qc checks every frame), the powder stays put, and frame 0 is clean. Stills: `output/previews/007_orange/v2_preview_*.png`. One small thing: a few round 2 cubes slide to the right edge of the frame, the same as on the lime.

**#005 onion.** Before the full render I checked a frame in round 2's flat cuts, where the rings used to show. Now there are only the onion's own pole-to-pole skin lines. Stills: `output/previews/005_onion/v2_*.png`.

**#008 tomato.** The first previews had two problems:
- The four seed chambers looked like **citrus** (cream jelly with the orange's cell pattern).
- The skin had polygon-shaped blotches.

I fixed both once (v2): smooth glossy red skin; red walls around a lighter, glossy jelly with **pale seeds** (a new seeds option in the material code, used only by the tomato). Stills: `output/previews/008_tomato/v2_preview_*.png`. The round 1 test clip passed qc. The stills for the later rounds (ridge, scrape, final cone) are from v1: same shape and motion, older colours.

Still weak on the tomato: **the stem is a small green nub with no leafy top**. A proper green top changes the shape, so it needs new physics (about 1 hour) before the full render.

## Skipped, and why

- **Tomato full render:** waiting for your approval, as you asked.
- **Emptying the Trash** (earlier today): Finder refused. Right-click the Trash in the Dock → Empty Trash.

## Problem found: the project is inside iCloud Drive

Your Documents folder is synced to iCloud, and macOS had moved over 1,000 project files to the cloud. Those included the physics caches, the sound library, scripts, finished videos and Git's own files. Nothing is lost, but every read waits for a download, and Git hung or failed twice. To work around it, every render now writes its frames to `~/IOL_render` (not synced) and only moves the finished files into the project. Deleting the old caches freed no space on the Mac for the same reason: they were already cloud-only. Details are in ERRORS.md.

## Free disk space

**11 GB free** (`df -h /`). A full render needs 6.8 GB, so the tomato can go next. macOS is also preparing a system update in the background, which takes space now and then.

## What I need you to decide

1. **Approve #007 orange and the new #005 onion** for posting (or tell me what to change).
2. **Tomato:** OK to render the full video as v2 is? Or add a leafy green top first (about 1 extra hour of physics, then I re-check the previews)?
3. **Move the project out of iCloud?** I recommend moving it to `~/InfiniteObjectLab`, which isn't synced, and updating the scripts' paths. The other option is turning off "Optimize Mac Storage" (System Settings → your name → iCloud → Drive). Wait until your iCloud upload has finished either way.
