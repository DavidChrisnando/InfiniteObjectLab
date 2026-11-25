# Report: 24 Nov evening to 25 Nov 14:00 (I'll update it after each video)

Nothing was posted by me. One render at a time.

## Posted so far

- #001 soap, #003 chocolate, #005 onion: all platforms.
- #006 lime: YouTube only, the full 1:09 version, held back from the Shorts feed so far (4 views).

## Done

| Video | qc | Length | File |
| --- | --- | --- | --- |
| #011 Hard-boiled egg | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/011_egg_vs_1000_cuts.mp4` |
| #012 Watermelon | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` |
| #010 Kiwi (v2.1) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/010_kiwi_vs_1000_cuts.mp4` |
| #007 Orange v4.1 (re-render) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` (replaced the old one after qc) |
| #013 Green apple | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/013_green_apple_vs_1000_cuts.mp4` (done 15:58) |
| #014 Carrot | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/014_carrot_vs_1000_cuts.mp4` (done 18:42) |
| #015 Lemon | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/015_lemon_vs_1000_cuts.mp4` (done 21:47) |
| #016 Avocado | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/016_avocado_vs_1000_cuts.mp4` (done 26 Nov 00:27) |
| #017 Swiss cheese | **PASS**, all 32 checks | 69.3 s | `output/2026-11-26/017_swiss_cheese_vs_1000_cuts.mp4` (done 26 Nov 03:04) |
| #018 Strawberry | **PASS**, all 32 checks | 69.3 s | `output/2026-11-26/018_strawberry_vs_1000_cuts.mp4` (done 06:10) |
| #019 Peach | **PASS**, all 32 checks | 69.3 s | `output/2026-11-26/019_peach_vs_1000_cuts.mp4` (done 09:00) |
| #008 Tomato: back to the standard sound as rendered | **PASS** | 69.3 s | `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` |

Every video has the new ending, standard sounds, a frame-0 cover next to it, and a POSTING.md entry with captions ending "What should we cut next? 👇". The schedule in POSTING.md runs to 6 Dec. Object sounds are paused: the watermelon test clips are kept, but nothing is re-mixed with them.

## Still running (the chain starts each step itself, one at a time)

New objects, each previews then full render: **#020 butter** (previews started 09:00, cached block physics), **#021 banana**. About 3¼ hours each (butter about 2¼). Done around 15:00 if the Mac stays on power.

Self-check of these four (frame 0 and the cross-section at phone size):
- **Strawberry:** fix 1 — a bigger leafy calyx, softer dimples, finer streaks. Fix 2 — softer bump, pinker streaks; checked in the previews. Heart-shaped, glossy red, with yellow seeds in dimples.
- **Peach:** passed first time. Fuzzy skin with a red blush over yellow-orange, a seam groove, juicy flesh round a rough brown stone.
- **Butter:** fix 1 — warmer butter-yellow with a satin sheen. Reuses the #002 block (cached physics).
- **Banana:** fix 1 — slimmer, tapered ends, brighter yellow, a small dark tip, a greener stem end, and a visible seed-speck core. The curve is gentle: the knife's model of the object only allows a small bend, away from the camera. Modelled at 9.2 cm (knife handle limit).

**Self-check of the new objects** (frame 0 and the cross-section at phone size). All five passed within the 2 fixes:
- **Apple:** fix 1 — saturated Granny Smith green with pale lenticels, a faint blush, a thin stem. Fix 2 — creamier flesh and visible seed pockets. The middle cut shows 5 almond pockets with dark seeds in a faint star.
- **Carrot:** fix 1 — deeper orange. A tapered, slightly bent carrot with faint rings. The cut shows the lighter outer ring and a yellower core. Modelled at 9.2 cm (the knife handle limit). The caption names no size.
- **Lemon:** fix 1 — brighter yellow. An oval with pointed nubs, a dimpled matte peel, 9 pale yellow translucent segments, thin white pith and membranes.
- **Avocado:** fix 1 — the flesh fades smoothly from dark green to creamy yellow-green. Pear-shaped, with pebbly matte near-black skin and a large tan pit with a brown coat.
- **Swiss cheese:** fix 1 — more yellow, deeper holes. Round holes show on the outer faces and on every cut face. It reuses the #002 block shape and its cached physics, so its edges are rounder than a real cut block.

## Power log

The Mac ran out of battery twice. Each time the render paused and resumed on wake, with no frames lost, but no work was done while it slept.
- **24 Nov, 21:36 to 25 Nov, 01:07:** hibernated on battery (watermelon render).
- **25 Nov, 03:31:** on battery again.
- **25 Nov, 06:18 to 11:06:** hibernated (orange render), so 4.8 hours lost.
- **25 Nov, 13:29:** on battery again. At 14:09 it was at 90%. **Please keep the charger plugged in.**
- **25 Nov, 15:58:** battery at 21%. It will run out around 16:30, during the carrot previews; the chain then waits until the Mac is plugged in and woken. **Plug in the charger and wake the Mac to continue.**
- **25 Nov, 16:44:** back on the charger at 2%, just before the battery ran out. The carrot render carries on.
- **25 Nov, 17:49:** on battery again (70%) during the carrot render.
- **25 Nov, 18:43:** back on the charger (36%).
- **25 Nov, 23:26:** on battery again (100%) during the avocado render. That lasts about 2.5 hours, so it should get through the avocado but not the cheese.
- **26 Nov, 00:37:** the cheese render started on battery (about 65%). It will likely run out around 02:15, before the render ends (about 02:50). The render then waits until the Mac is plugged in and woken, and finishes by itself.
- **26 Nov, 02:03:** back on the charger at 5%, just before the battery ran out (no sleep). The cheese render paused three times on request (frames 498, 604 and 682) for the mascot renders and resumed each time.

## Free disk

26 GB.

## Skipped

Nothing.

## What I need you to decide

1. **Kiwi:** check the finished video. Does it read as a kiwi?
2. **New objects:** check each one as it finishes (apple first, around 15:35).
