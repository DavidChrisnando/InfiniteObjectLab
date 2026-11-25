# Report: night of 24 to 25 Nov 2026

Nothing was posted by me. One render at a time.

## Posted so far

- #001 soap, #003 chocolate, #005 onion: all platforms.
- #006 lime: YouTube only, the full 1:09 version, held back from the Shorts feed so far (4 views).

## Power log (25 Nov, overnight run)

- **03:31: on battery** (100%, discharging): the charger was unplugged or came loose while you slept. Renders carry on; if the battery runs out, the Mac hibernates and the render pauses until it's woken (no frames lost, as on 24 Nov).
- **05:46: battery at 20%** (about 30 min left). The Mac will most likely hibernate around 06:15, partway through the orange render (about frame 900 of 2,080). Everything after that waits until the Mac is woken and plugged in; the render resumes by itself, with no frames lost. **If you read this and the Mac is asleep: plug in the charger and wake it.**
- **06:18 to 11:06: hibernated** (battery empty). Woken at 11:06 and on the charger again. The orange render resumed by itself at about frame 1,000, with no frames lost. Nothing was rendered for those 4.8 hours, so fewer of the new objects will fit before 14:00.
- **13:29: on battery again** (100%): the charger was unplugged during the apple render. At full load the battery lasts about 2.5 hours.

## Tonight

**The Mac slept from 21:36 to 01:07.** It was running on battery, which ran out (1% when the trackpad woke it), so it hibernated. caffeinate can't prevent that. The watermelon render paused and carried on afterwards, with nothing lost. This report is late for the same reason. It's on the charger now. Logged in ERRORS.md.

### Done

| Video | qc | Length | File |
| --- | --- | --- | --- |
| #011 Hard-boiled egg | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/011_egg_vs_1000_cuts.mp4` + frame-0 cover |
| #010 Kiwi (v2.1) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-25/010_kiwi_vs_1000_cuts.mp4` + frame-0 cover |
| #007 Orange v4.1 (re-render) | **PASS**, all 32 checks | 69.3 s | `output/2026-11-23/007_orange_vs_1000_cuts.mp4` + frame-0 cover (replaced the old one after qc) |
| #012 Watermelon | **PASS**, all 32 checks | 69.3 s | `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` + frame-0 cover |
| #008 Tomato: back to the standard sound as rendered (object sounds reverted) | **PASS** | 69.3 s | `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` (cover kept) |

- **Watermelon:** the previews passed your checks before the render:
  - it reads as a watermelon
  - the knife covers the whole object on every cut, with the handle clear (all 1,435 cuts)
  - the counter, tag and piles stay in frame
  - the flesh, seeds and rind read clearly
- **Object sounds are paused** (your call): the watermelon test clips are kept in `output/tests/object_sound/watermelon/`, but nothing is re-mixed with them.
### Still running (one at a time; the chain starts each step itself)

1. For each new object, in order (now on #013 apple previews, started 12:33): previews (physics, stills, clip qc). If the knife checks pass, the full render follows: **#013 green apple**, **#014 carrot**, **#015 lemon**, **#016 avocado**, **#017 Swiss cheese**, as many as fit.

**Self-check of the new objects** (frame 0 and the cross-section at phone size, 05:10 to 05:25). All five passed within the 2 fixes:
- **Apple:** fix 1 — saturated Granny Smith green with pale lenticels, a faint blush, a thin stem. Fix 2 — creamier flesh and visible seed pockets. The middle cut shows 5 almond pockets with dark seeds in a faint star.
- **Carrot:** fix 1 — deeper orange. A tapered, slightly bent carrot with faint rings. The cut shows the lighter outer ring and a yellower core. Modelled at 9.2 cm (the knife handle limit). The caption names no size.
- **Lemon:** fix 1 — brighter yellow. An oval with pointed nubs, a dimpled matte peel, 9 pale yellow segments with juice sacs, thin white pith and membranes.
- **Avocado:** fix 1 — the flesh fades smoothly from dark green to creamy yellow-green. Pear-shaped, with pebbly matte near-black skin and a large tan pit with a brown coat.
- **Swiss cheese:** fix 1 — more yellow, deeper holes. Round holes show on the outer faces and on every cut face. It's the #002 block shape, so its cached physics is reused, but its edges are rounder than a real cut block.

### Free disk

15 GB.

### Skipped

Nothing.

## What I need you to decide

1. **Kiwi:** check the finished video. Does it read as a kiwi?
