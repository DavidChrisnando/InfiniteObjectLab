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
- 2026-12-02 22:23: on battery after the 031 bright render; the bright chain waits for AC before 035_pomegranate.
- 2026-12-03 02:02: back on AC power; bright chain continues with 031_rainbow_cake.
- 2026-12-03 22:24: the Mac went onto battery (100%). The fix chain (035 pomegranate first) is waiting for mains power; nothing is rendering.
- 2026-12-04 05:43: back on AC power; fix chain continues with 035_pomegranate_v6.
- 2026-12-05 06:16: the Mac went onto battery (100%) during the 044 cheeseburger render (it finished and passed). The chain is waiting for mains power before 044 bright; nothing is rendering.
- 2026-12-05 06:24: back on AC power; the chain continues with 044_cheeseburger_v6_bright.
- 2026-12-05 06:24: back on AC power; fix chain continues with 044_cheeseburger_v6_bright.
- 2026-12-05 12:01: the Mac went onto battery (100%) near the end of the 047 cheesecake render; I let it finish (about 15 min left). The chain waits for mains power before 047 bright.
- 2026-12-05 13:28: back on AC power; fix chain continues with 047_strawberry_cheesecake_v6_bright.
- 2026-12-05 13:29: back on AC power; the chain continues with 047_strawberry_cheesecake_v6_bright.
- Sun 6 Dec 05:29: on battery power (the chain waits for AC before the peppermint swirl full render).
- 2026-12-06 06:22: back on AC power; fix chain continues with 049_peppermint_swirl_v6.
- Sun 6 Dec 11:50: on battery power (96%); the chain waits for AC before the chocolate bauble full render. Croissant preview stills run meanwhile (previews are allowed on battery), with the chain paused.
- 2026-12-06 12:25: back on AC power; fix chain continues with 051_chocolate_bauble_v6.
- Sun 6 Dec 20:31: on battery power during the gummy bear v6.2 full render (278 of 1014 frames); render paused (process frozen) until back on AC.
- Sun 6 Dec 21:02: back on AC power; the gummy bear v6.2 render resumed.
- Sun 6 Dec 21:31: on battery power (79%); full render frozen until AC (power_guard).
- Mon 7 Dec 05:15: back on AC power; the full render carries on (power_guard).
- Mon 7 Dec 10:47: on battery power (100%); full render frozen until AC (power_guard).
- Mon 7 Dec 17:04: back on AC power; the full render carries on (power_guard).
- Mon 7 Dec 18:16: on battery power (100%); full render frozen until AC (power_guard).
- Mon 7 Dec 20:25: back on AC power; the full render carries on (power_guard).
- Tue 8 Dec 00:48: on battery power (100%); full render frozen until AC (power_guard).
- Tue 8 Dec 06:10: back on AC power; the full render carries on (power_guard).
- Tue 8 Dec 06:11: Claude Code stopped the render chain and power guard (Mac low on memory); mango bright stopped at frame 801, not restarted yet.
- Tue 8 Dec 11:16: on battery power (100%); full render frozen until AC (power_guard).
- Tue 8 Dec 14:33: back on AC power; the full render carries on (power_guard).
- Tue 8 Dec 16:15: on battery power (100%); full render frozen until AC (power_guard).
- Tue 8 Dec 16:30: back on AC power; the full render carries on (power_guard).
- Wed 9 Dec 05:26: on battery power (100%); full render frozen until AC (power_guard).
- Wed 9 Dec 05:31: back on AC power; the full render carries on (power_guard).
- Wed 9 Dec 05:38: on battery power (100%); full render frozen until AC (power_guard).
- Wed 9 Dec 06:21: back on AC power; the full render carries on (power_guard).
- Wed 9 Dec 14:45: on battery power (100%); full render frozen until AC (power_guard).
- Wed 9 Dec 18:37: back on AC power; the full render carries on (power_guard).
- Wed 9 Dec 19:25: on battery power (100%); full render frozen until AC (power_guard).
- Wed 9 Dec 20:09: back on AC power; the full render carries on (power_guard).
- Wed 9 Dec 21:12: on battery power (100%); full render frozen until AC (power_guard).
- Wed 9 Dec 21:33: back on AC power; the full render carries on (power_guard).
- Thu 10 Dec 05:38: on battery power (100%); full render frozen until AC (power_guard).
- Thu 10 Dec 06:24: back on AC power; the full render carries on (power_guard).
- Thu 10 Dec 14:21: on battery power (100%); full render frozen until AC (power_guard).
- Thu 10 Dec 14:51: back on AC power; the full render carries on (power_guard).
- Thu 10 Dec 17:04: on battery power (100%); full render frozen until AC (power_guard).
- Thu 10 Dec 20:41: back on AC power; the full render carries on (power_guard).
- Fri 11 Dec 14:58: on battery power (100%); full render frozen until AC (power_guard).
- Fri 11 Dec 15:46: back on AC power; the full render carries on (power_guard).
- Fri 11 Dec 21:03: on battery power (100%); full render frozen until AC (power_guard).
- Sat 12 Dec 15:05: back on AC power; the full render carries on (power_guard).
- Sat 12 Dec 15:54: on battery power (97%); full render frozen until AC (power_guard).
- Sat 12 Dec 16:50: back on AC power; the full render carries on (power_guard).
- 2026-12-12 16:50: back on AC power; fix chain continues with 063_croissant_v62_60s.
- 2026-12-12 22:49: back on AC power; fix chain continues with 063_croissant_v7_26s_hold.
- Sat 12 Dec 22:50: croissant v7 +hold full render frozen (kill -STOP 27440) to do chat Claude's 22:50 Seedance clip first (David: "do the seedance test clip first"); carried on afterwards.
- Sat 12 Dec 22:54: on battery power (82%); full render frozen until AC (power_guard).
- Sat 12 Dec 23:17: Seedance clip frames done; croissant v7 +hold full render carried on (kill -CONT 27440).
- Sat 12 Dec 23:18: back on AC power; the full render carries on (power_guard).
- Sun 13 Dec 00:11: croissant v7_26s full render frozen (kill -STOP 41107) for the realism still test (chat Claude 23:20, priority 3 above the 9am renders); carried on afterwards.
- Sun 13 Dec 00:34: realism stills done; croissant v7_26s full render carried on (kill -CONT 41107).
- 13 Dec 13:00: on battery (100%). Chain restarted after the disk stop; papaya waits for AC power (power_guard rules).
- 2026-12-13 14:39: back on AC power; fix chain continues with 060_papaya_v7_26s_hold.
- Tue 15 Dec 08:14: on battery power (100%); full render frozen until AC (power_guard).
- Tue 15 Dec 10:10: back on AC power; the full render carries on (power_guard).
- Wed 16 Dec 00:00: Mac restarted at 23:47 and the chain had died. Restarted on v6.2 34 s (21:12 note) as *_v62s recipes; papaya + present cake stills going to chat Claude for PASS (add 060_papaya / 048_present_cake to output/stills_pass.txt to release them); pinata v62s renders first meanwhile.
- Wed 16 Dec 00:15: fix chain (pinata v62s) paused (kill -STOP 4810) for the papaya v62s stills retry (scaled to 9.4 cm); resumed after.
- Wed 16 Dec 01:45: v6.2 34 s stills for chat Claude: output/previews/for_chat_claude/v62s_060_papaya.jpg and v62s_048_present_cake.jpg (frames 1, 24, 180, 330, 520, 780, 975, 1014). Papaya scaled to 9.4 cm (knife handle check). To release them to the chain, add 060_papaya / 048_present_cake to output/stills_pass.txt. Pinata v62s full render started 01:20.
- Wed 16 Dec 18:40 (Claude Code, David away until Fri 18):
  - Chat Claude 15:10/15:15 actioned: present cake released to the chain (stills_pass); papaya try 2 recipe (long 2:1 half, glossy seed hollow, brighter flesh; try 1 kept as 060_papaya_v62s_try0.json); passion fruit fix (thin pith, deep glossy pulp, bigger seeds; old as _try0.json); stills queued for papaya, passion fruit, Christmas pudding, cherry, kiwi (scripts/v62s_stills.sh takes the render lock) -> for_chat_claude/v62s_<obj>_try2.jpg.
  - Passion fruit: 080_passion_fruit_v62s is in render_tried.txt (its first v62s render), so the fixed recipe won't re-render by itself: on a stills PASS remove that line from output/render_tried.txt.
  - YouTube banner v2 (23:50 note): output/branding/yt_banner_v2.jpg + _notext.jpg (also in for_chat_claude). Rendered in Blender with the videos' own pipeline objects (objects.py + recipe materials for 041 pizza, 040 Dubai, 035 pomegranate, 064 mango), scanned board, cube trails into a low heap; text in Inter bold (counter font), 10,000 in the counter mint. scripts/banner.py + scripts/banner_text.py.
  - Clean covers (21:00 note), frame 14 (knife upright, whole object sharp): 047 cheesecake, 062 caramel bar, 063 croissant -> <name>_cover_clean.jpg next to each mp4.
  - POSTING.md: status block for the v62s re-renders at the top.
  - 20:15: stills ready for chat Claude in output/previews/for_chat_claude/: v62s_080_passion_fruit_try2.jpg (the one fix try), v62s_054_christmas_pudding_up_try2.jpg, v62s_095_cherry_try2.jpg (my note: no stem, reads as a plain red ball; the pit is pale), v62s_094_kiwi_try2.jpg. Papaya try2b rendering (try2 had a bug: domed top showed yellow skin bands, fixed before sending). Each needs its object added to output/stills_pass.txt to render. Present cake full render follows the stills.
  - 20:35: papaya try2b stills: v62s_060_papaya_try2b.jpg (top now orange; still a little puck-like in my view). Fallback for Sat 19 9am: 058 Neapolitan v62s stills queued -> v62s_058_neapolitan_ice_cream_try1.jpg.
  - 22:21: 048 present cake v62s PASS (checklist 0 fails) -> output/2026-12-16/048_present_cake_1_vs_10000_cuts_v62s.mp4. Chain idle again until more stills pass. Neapolitan stills running.
  - 22:55: 058 Neapolitan v62s stills (Sat 19 9am fallback): v62s_058_neapolitan_ice_cream_try1.jpg, clean in my view. Next stills queued: 059 club sandwich (Sun 20 9am), 049 peppermint (Mon 21), then 096 lychee, 097 peach, 098 plum, 099 strawberry, 016 avocado.
  - 01:20 Thu 17: stills ready in for_chat_claude (v62s_<obj>_try1.jpg): 059 club sandwich, 049 peppermint, 096 lychee, 097 peach, 098 plum, 099 strawberry. My notes: peppermint, lychee, peach strong; strawberry inside is flat red (no white core / seed pattern); club sandwich reads as a layered cake; the 10K finale heap goes beige/brown on peach, plum and club sandwich (brown breakout rule). 016 avocado stopped (knife handle, frame 215): scaled x0.92, stills try2 queued.
- Sat 19 Dec 02:10 (Claude Code): no chat Claude review since Wed 16 15:15 (CHAT_NOTES.md and stills_pass.txt unchanged), so no full renders since the present cake. Mac now on battery. Sat 19 9am: unless a papaya/Neapolitan stills PASS lands in time (renders take ~2 h on mains), post the existing papaya v7 +hold with its frame-14 clean cover (see NIGHTLY.md).
