# Report: 27 to 28 Nov 2026 (updated 28 Nov: strategy v5)

Claude never posts. One render at a time.

## Posted so far (your notes)

- #001 soap, #003 chocolate, #005 onion: all platforms.
- #006 lime: YouTube (full 1:09 version).
- #009 cucumber: Instagram and TikTok on 25 Nov, YouTube on 26 Nov.
- #002 kinetic sand: dropped on every platform. The file is kept.

## Done since your last check (all qc PASS, 69.3 s, frame-0 cover, POSTING.md entry)

| Video | qc | Path |
| --- | --- | --- |
| #017 Swiss cheese | **PASS**, 32 checks | `output/2026-11-26/017_swiss_cheese_vs_1000_cuts.mp4` |
| #018 Strawberry | **PASS**, 32 checks | `output/2026-11-26/018_strawberry_vs_1000_cuts.mp4` |
| #019 Peach | **PASS**, 32 checks | `output/2026-11-26/019_peach_vs_1000_cuts.mp4` |
| #020 Butter block | **PASS**, 32 checks | `output/2026-11-26/020_butter_vs_1000_cuts.mp4` (done 11:16) |
| #021 Banana | **PASS**, 32 checks | `output/2026-11-26/021_banana_vs_1000_cuts.mp4` (done 13:57) |
| #022 Dragon fruit | **PASS**, 32 checks | `output/2026-11-26/022_dragon_fruit_vs_1000_cuts.mp4` (done 20:04) |

Done earlier and scheduled: #010 kiwi, #011 egg, #012 watermelon, #013 green apple, #014 carrot, #015 lemon, #016 avocado (all qc PASS, 69.3 s).

**Profile picture:** the mascot "cheer" is now `output/branding/profile.png`. The old one is kept as `profile_v1.png`.

## Posting schedule (POSTING.md), one a day

27 Nov kiwi, 28 Nov egg, 29 Nov watermelon, 30 Nov apple, 1 Dec carrot, 2 Dec lemon, 3 Dec avocado, 4 Dec cheese. Then I added the new ones the same way: 5 Dec strawberry, 6 Dec peach, 7 Dec butter, 8 Dec banana.

## Done since the new queue (all qc PASS on all 32 checks, 69.3 s, frame-0 cover, POSTING.md entry)

| Video | Lighting | Path | Posts |
| --- | --- | --- | --- |
| #022 Dragon fruit | old studio | `output/2026-11-26/022_dragon_fruit_vs_1000_cuts.mp4` | 10 Dec |
| #012 Watermelon (re-render) | **new standard** | `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` | 29 Nov |
| #023 Coconut | **new standard** | `output/2026-11-26/023_coconut_vs_1000_cuts.mp4` | 11 Dec |
| #024 Mango | **new standard** | `output/2026-11-27/024_mango_vs_1000_cuts.mp4` | 12 Dec |
| #025 Sushi roll | **new standard** | `output/2026-11-27/025_sushi_roll_vs_1000_cuts.mp4` | 13 Dec |
| #026 Bread loaf | **new standard** | `output/2026-11-27/026_bread_loaf_vs_1000_cuts.mp4` | 14 Dec |
| #027 Layer cake (new layer-stack family) | **new standard** | `output/2026-11-27/027_layer_cake_vs_1000_cuts.mp4` | 15 Dec |

**New standard lighting:**
- the overhead spot on black, with a faint rim light
- a pool sized to the screen
- +0.3 EV exposure
- the knife 35% dimmer
- no knife shadow before the first cut

## Strategy v5 (your brief, 28 Nov): STRATEGY.md

- **The old-template strawberry render:** stopped at 23:59 during its previews, as you asked. The old 018 MP4 is kept.
- **Template v5:** built. The strawberry pilot previews are in `output/previews/018_strawberry_v5/` (v5_1 to v5_6 PNGs), plus a half-size preview video of the whole 66 s (rendering).
  - **No full render until you approve.**
  - I still need the "requested by" handle.
- **Re-cuts:** all 14 done, 61.7 to 61.8 s, qc PASS. Paths are in POSTING.md under "Re-cuts (v4_recut)".
- **ANALYTICS.md:** ready for your numbers.

## Still running

Nothing.

## Done: #018 Strawberry v5 (28 Nov 05:11)

- `output/2026-11-28/018_strawberry_1_vs_10000_cuts.mp4`: 66.0 s, qc PASS, true peak +0.2 dBTP measured on the mp4 (the −1.29 was the pre-encode WAV; see DECISIONS.md, 28 Nov), frame-0 cover.
- To check before posting: `output/previews/018_strawberry_v5/final/` has `preview_half_size.mp4`, `full_frame0.png` and `full_mid.png`.
- One qc check, the tag position, failed on the first run because qc expected the v4 layout. I fixed the check and re-checked: PASS (see ERRORS.md).

## Self-check of the new objects (frame 0 and the cross-section at phone size)

- **Strawberry:** 2 fixes (softer dimples, bigger leafy calyx, finer pink streaks). Heart-shaped, glossy red, with yellow seeds in dimples.
- **Peach:** passed first time. Fuzzy skin with a blush, a seam groove, a rough brown stone.
- **Butter:** 1 fix (a warmer butter-yellow, satin).
- **Banana:** 1 fix (slimmer, tapered, brighter, small dark tip, seed-speck core). The curve is gentle, because the knife's model of the object only allows a small bend away from the camera.

## Power log

- 26 Nov, 02:03: back on the charger at 5%, just before the battery ran out. It hasn't slept since and has been on AC power all morning.
- 26 Nov, 10:46: on battery again (100%) near the end of the butter render. That's enough for the butter, but not for the banana after it (about 3.5 hours).
- 26 Nov, 11:40: back on the charger (81%).
- 26 Nov, 13:34: on battery again (100%) during the banana render. **Still on battery at 15:52, when the new chain started: please plug in the charger.**
- 26 Nov, 17:58: battery at 18% during the dragon fruit render (frame 517 of 2,079). The Mac will likely hibernate around 18:25. The render resumes by itself once it's plugged in and woken. **Please plug in the charger and wake the Mac.**
- 26 Nov, 18:10: back on the charger at 11%, before it ran out (no sleep).
- The cheese render was paused three times on request (frames 498, 604 and 682) for the mascot renders, and resumed each time.
- 27 Nov, 00:58: on battery again (100%) during the mango previews. Back on the charger by 03:16 (43%, charging).
- 27 Nov, 11:40: on battery again (100%) during the cake render, the last in the queue.
- 27 Nov, 23:31: **still on battery (100%) as the strawberry render starts.** It needs about 3¼ hours, so please plug in the charger.

- 28 Nov, 23:40: **on battery (100%)** as the #030 geode full render starts (about 3 hours). Please plug in the charger.

## Free disk

19 GB.

## Skipped

Nothing.

## What I need you to decide

1. Nothing right now. Please keep the Mac on the charger.
- 2026-11-29 01:40: still on battery (48%, ~1h40 left), geode render at frame 1899/1980; charger please.
- 2026-11-29 01:55: geode done; still on battery (43%). Holding full renders until the charger is in.
- 2026-11-29 06:21: still on battery (25%). Cake full render is waiting for the charger and starts by itself when it's plugged in.
- 2026-11-29 14:21: still on battery (12%). NIGHTLY written early in case the Mac shuts down.
- 2026-11-29 20:02: back on AC power; starting 031 rainbow cake full render.
- 2026-11-29 20:02: back on AC power (battery 2%); 031 cake full render started.
- 2026-11-29 21:37: on battery again (charger out); cake render finished on battery at 22:08 (80% left). Santa previews wait for the charger.
- 2026-11-29 22:13: on battery (79%); Santa late stills and full render wait for the charger.
- 2026-11-29 23:42: still on battery (69%); Santa late preview stills started on battery, auto-stop at 30%.
- 2026-11-29 23:56: Santa late stills done on battery (65%); full render waits for the charger.
- 2026-11-30 05:24: back on AC power; 032 Santa full render started.
- 2026-11-30 12:01: on battery (the charger was unplugged) during the last 13 minutes of the 034 gingerbread render. It finished on battery at 12:14 at 100% charge; qc PASS. No new full render starts until AC is back.
- 2026-11-30 ~14:17: back on AC power. The chain rendered #035 pomegranate (14:17 to 16:36), #036 candy cane (to 18:52) and #037 golf ball (to 21:16), all on mains; all qc PASS.
- 2026-12-01 00:42: on battery (87%) at the end of the #038 television v4 preview (the preview itself ran on mains until about midnight). The #038 full render waits for AC.
- 2026-12-01 06:01: back on AC power; #038 television full render started.
- 2026-12-01 08:22: on AC; #033 scotch egg colour re-render started (chat notes item 4).
- 2026-12-01 20:11: on battery (100%) after the v6 drop previews. The #033 scotch egg v6 (corrected) full render waits for AC and starts by itself when the Mac is plugged in.
- 2026-12-01 20:28: back on AC power; 033_scotch_egg_v6 full render started.
- 2026-12-02 05:19: on battery (98%, from about 05:10); 030_geode_v6 full render paused (frames kept), resumes on AC.
- 2026-12-02 06:06: back on AC power; 030_geode_v6 full render resumed.
