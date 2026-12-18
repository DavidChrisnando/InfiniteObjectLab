# Posting

Captions for videos ready to post. Claude never posts; you (or Claude in Chrome, after your approval) post them natively on each platform.

Lengths: #001 and #002 70.3 s, #003 71.2 s, #005 to #007 68.2 s (no end scrape from #005, 24 Nov 2026), new renders about 69.3 s; all 1080 × 1920, 30 fps, with the @infiniteobjectlab tag burned in. The cover (`*_cover.jpg`, next to each video) is **frame 0** (CUTS 0, the whole uncut object with the knife above it); `scripts/covers.py` makes it (rule since 24 Nov 2026; the lime, kinetic sand, orange and cucumber covers were remade from frame 0 that day).

## v6.2 34 s re-renders, status 16 Dec 2026 (Claude Code; chat Claude 15 Dec 21:12, 16 Dec 15:10 and 15:15)

These override the older calendar rows below where they differ. v6.2 34 s + new look = `_v62s` (scripts/make_v62s.py).
- **Sat 19 12pm: #084 Pinata v62s** (cover PASS 16 Dec 15:15): `output/2026-12-16/084_pinata_1_vs_10000_cuts_v62s.mp4`, cover `..._v62s_cover_halving.jpg`. qc PASS.
- **Sun 20 12pm: #048 Present Cake v62s** (stills PASS 16 Dec 15:10): **ready** `output/2026-12-16/048_present_cake_1_vs_10000_cuts_v62s.mp4` (finished 16 Dec 22:21, qc PASS, checklist 0 fails), covers `..._v62s_cover.jpg` / `_cover_halving.jpg`, contact sheet `output/previews/048_present_cake_v62s/final/contact_sheet.jpg`.
- **#083 Red Cabbage v62s** (cover PASS): `output/2026-12-16/083_red_cabbage_1_vs_10000_cuts_v62s.mp4`, for its slot.
- **Sat 19 9am: #060 Papaya**: v62s try 1 failed stills (a disc); try 2 (long 2:1 half, long glossy seed hollow) stills to chat Claude. If it fails, 058 Neapolitan v62s takes the slot (stills needed).
- **#080 Passion Fruit**: v62s render NOT PASS (porridge inside); one fix try (thin pith, deep glossy yellow-orange pulp, bigger seeds), stills to chat Claude.
- **Thu 24 12pm: #052 Mince Pie DROPPED** (16 Dec 15:15). Replacement: 095 cherries if their stills pass first, else 094 kiwi (stills queued 16 Dec).

## Posting calendar: 29 Nov 2026 to 3 Jan 2027 (SCHEDULE.md; queue changed 29 Nov: recognisable foods first)

Chat Claude posts and schedules everything; Claude Code never posts. Times are Melbourne.

**v7 +hold (13 Dec 2026):** +hold try 2 passed on the croissant at v7 length (`063_croissant_1_vs_10000_cuts_v7_hold.mp4`), so every v7 render from now on is `_v7_26s_hold` (tag `+hold`). The croissant's 9am Thu 17 post is the `_hold` file.
**+cold test (13 Dec 2026, chat Claude 19:10):** the 12pm mains Sat 19 strawberry cheesecake, Sun 20 present cake and Mon 21 peppermint swirl get a `+cold` copy (`..._v7_hold_cold.mp4`, +0.5 s: the final heap and counts, hard cut to frame 0) next to the +hold file when they render (`output/cold_list.txt`, `scripts/make_cold.py`). Chat Claude picks which of the two posts.
**v6 short format test (1 Dec 2026, corrected by David; DECISIONS.md):** from Thu 3 Dec every main post on all three platforms is the 35 to 42 s v6 version (`_v6.mp4`: rounds 1 / 10 / 50 / 250 / 10K, the 10K drops straight down). Wed 2 Dec chocolate Santa stays v5 66 s, the last baseline. If the new scotch egg v6 isn't done by Wed 2 Dec 8pm, the first v6 (`033_scotch_egg_1_vs_10000_cuts_v6pour.mp4`, 33.7 s) posts Thursday, not the v5. The 66 s v5 files are kept.
**TikTok bright versions (2 Dec 2026, chat Claude's TikTok test: the bright avocado re-cut got 212 views, the last 8 dark posts 1 to 47):** Thu 3 Dec TikTok posts the bright 013 green apple re-cut (`output/2026-11-25/013_green_apple_vs_1000_cuts_recut_tp.mp4`). From Fri 4 Dec each v6 object also gets a **TikTok-only bright option**, `<name>_v6_bright.mp4` with `_v6_bright_cover_halving.jpg`: the same v6 animation, timing and sound, lit like the re-cuts (light wood board, bright room). **YouTube and Instagram keep the dark `_v6.mp4`. Chat Claude picks TikTok's version each night.** Same title and caption as the dark v6.

<!-- BRIGHT TABLE START -->
| TikTok date | # | Bright option | Status |
| --- | --- | --- | --- |
| Fri 4 Dec | 031 | Rainbow cake | **ready** `output/2026-12-02/031_rainbow_cake_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, qc PASS, v6 checklist PASS, dark-grey tracker and tag; re-rendered 3 Dec 17:00), cover `031_rainbow_cake_1_vs_10000_cuts_v6_bright_cover_halving.jpg` |
| Sat 5 Dec | 035 | Pomegranate | **ready** `output/2026-12-03/035_pomegranate_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, re-rendered 4 Dec 08:32: cut lines keep the red skin, teal text; qc PASS, v6 checklist PASS), cover `_v6_bright_cover_halving.jpg` |
| Sun 6 Dec | 036 | Candy cane | **ready** `output/2026-12-03/036_candy_cane_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, re-rendered 4 Dec 12:36: cut lines keep the red and white stripes, teal text; qc PASS, v6 checklist PASS), cover `_v6_bright_cover_halving.jpg` |
| Mon 7 Dec | 037 | Golf ball | **ready** `output/2026-12-03/037_golf_ball_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, re-rendered 5 Dec 02:10 with outer cut lines, so the ball stays white through the 10K cutting, and teal text; loop check passes; qc PASS, v6 checklist PASS, -12.1 LUFS, -1.2 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Tue 8 Dec | 038 | Television | **ready** `output/2026-12-03/038_television_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, re-rendered 4 Dec 15:20 with teal text; loop check passes; qc PASS, v6 checklist PASS), cover `_v6_bright_cover_halving.jpg` |
| Wed 9 Dec | 064 | Mango (viewer request) | **SCHEDULED on TikTok 4pm (chat Claude, 8 Dec 19:40)**, ready, v6.2 (33.8 s, -12.7 LUFS, -1.9 dBTP, finished 8 Dec 07:59; qc PASS, v6.2 checklist PASS) `output/2026-12-08/064_mango_1_vs_10000_cuts_v62_bright.mp4`, cover `output/2026-12-08/064_mango_1_vs_10000_cuts_v62_bright_cover_halving.jpg` |
| Thu 10 Dec | 039 | Giant gummy bear | **ready, v6.2** `output/2026-12-07/039_gummy_bear_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, finished 7 Dec 07:03; qc PASS, v6.2 checklist PASS), cover `output/2026-12-07/039_gummy_bear_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. Backup: v6fall `output/2026-12-05/039_gummy_bear_1_vs_10000_cuts_v6fall_bright.mp4` (cover `..._v6fall_bright_cover_halving.jpg`), and the old `output/2026-12-03/039_gummy_bear_1_vs_10000_cuts_v6_bright.mp4` |
| Fri 11 Dec | 030 | Geode | **ready, v6.2** `output/2026-12-07/030_geode_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, -12.1 LUFS, -1.3 dBTP, finished 7 Dec 21:51; qc PASS, v6.2 checklist PASS), cover `output/2026-12-07/030_geode_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. *Backup:* v6 bright `output/2026-12-03/030_geode_1_vs_10000_cuts_v6_bright.mp4` |
| Sat 12 Dec | 040 | Dubai chocolate bar | **ready, v6.2** `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, -12.1 LUFS, -1.4 dBTP, finished 8 Dec 16:01; halves lie flat at the halving; qc PASS, v6.2 checklist PASS), cover `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright_cover_halving.jpg` (or the 10-cut heap `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright_cover_cubes10.jpg`, chat Claude's call). Backup: v6 `output/2026-12-03/040_dubai_chocolate_1_vs_10000_cuts_v6_bright.mp4` |
| Sun 13 Dec | 041 | Pepperoni pizza slice | **SCHEDULED on TikTok 4pm, bright (chat Claude, 12 Dec 17:20)**, **ready, v6.2** `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, -12.1 LUFS, -1.5 dBTP, finished 8 Dec 18:57; halves lie flat; qc PASS, v6.2 checklist PASS), cover `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. Backup: v6 `output/2026-12-03/041_pizza_slice_1_vs_10000_cuts_v6_bright.mp4` |
| Mon 14 Dec | 042 | Pink macaron | **SCHEDULED on TikTok 4pm, bright (chat Claude, 12 Dec 17:20)**, **ready, v6.2** `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, finished 9 Dec 00:43; qc PASS, v6.2 checklist PASS), cover `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. Backup: v6 `output/2026-12-03/042_macaron_1_vs_10000_cuts_v6_bright.mp4` |
| Tue 15 Dec | 043 | Game controller | **ready, v6.2** `output/2026-12-09/043_controller_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, finished 9 Dec 03:26; qc PASS, v6.2 checklist PASS), cover `output/2026-12-09/043_controller_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. Backup: v6 `output/2026-12-03/043_controller_1_vs_10000_cuts_v6_bright.mp4` |
| Wed 16 Dec | 044 | Cheeseburger | **ready, v6.2** `output/2026-12-11/044_cheeseburger_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, finished 11 Dec; qc PASS, v6.2 checklist PASS), cover `output/2026-12-11/044_cheeseburger_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. *Backup:* **ready** `output/2026-12-05/044_cheeseburger_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, rendered 5 Dec 07:45, teal text; loop check passes; qc PASS, v6 checklist PASS, -12.8 LUFS, -1.4 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Thu 17 Dec | 045 | Lasagna Slice | **ready, v6.2** `output/2026-12-11/045_lasagna_slice_1_vs_10000_cuts_v62_bright.mp4` (33.8 s, finished 11 Dec 15:53; qc PASS, v6.2 checklist 0 fails), cover `output/2026-12-11/045_lasagna_slice_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. *Backup:* **ready** `output/2026-12-05/045_lasagna_slice_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, rendered 5 Dec 10:51, teal text; loop check passes; qc PASS, v6 checklist PASS, -12.2 LUFS, -1.2 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Fri 18 Dec | 051 | Chocolate Bauble (snow globe out, 14 Dec 16:00) | dark from Tue 15: post the dark `output/2026-12-14/051_chocolate_bauble_1_vs_10000_cuts_v7_hold.mp4` on TikTok 4pm |
| Sat 19 Dec | 047 | Strawberry Cheesecake | **ready** `output/2026-12-05/047_strawberry_cheesecake_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, rendered 5 Dec 14:45, teal text; loop check passes; qc PASS, v6 checklist PASS, -12.2 LUFS, -1.2 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Sun 20 Dec | 048 | Present Cake | **ready** `output/2026-12-05/048_present_cake_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, rendered 5 Dec 17:41, teal text; loop check passes; qc PASS, v6 checklist PASS, -12.6 LUFS, -1.4 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Mon 21 Dec | 049 | Peppermint Swirl | ready: `output/2026-12-06/049_peppermint_swirl_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, -12.3 LUFS, -1.3 dBTP, done 6 Dec 09:08; qc PASS, v6 checklist 0 fails; teal text and teal end card) |
| Tue 22 Dec | 072 | Matryoshka Doll | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was 056 Star Cookie |
| Wed 23 Dec | 051 | Chocolate Bauble | ready: `output/2026-12-06/051_chocolate_bauble_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, -12.8 LUFS, -1.4 dBTP, done 6 Dec 15:04; qc PASS, v6 checklist 0 fails; teal text and teal end card) |
| Thu 24 Dec | 052 | Mince Pie | ready: `output/2026-12-06/052_mince_pie_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, -12.4 LUFS, -1.5 dBTP, done 6 Dec 18:49; qc PASS, v6 checklist 0 fails; teal text and teal end card) |
| Fri 25 Dec | 073 | Christmas Tree | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was 053 Stocking Cookie |
| Sat 26 Dec | 054 | Christmas Pudding | **ready** `output/2026-12-05/054_christmas_pudding_1_vs_10000_cuts_v6_bright.mp4` (37.1 s, rendered 5 Dec 20:53, teal text, **the first video with the "Follow for tomorrow's object" end card**; loop check passes; qc PASS, v6 checklist PASS, -12.4 LUFS, -1.3 dBTP), cover `_v6_bright_cover_halving.jpg` |
| Sun 27 Dec | 055 | Pineapple | queued: full render after the fixes; not ready yet |
| Mon 28 Dec | 057 | Red velvet cake slice | queued: preview first, full render after the 15 to 26 Dec videos; not ready yet |
| Tue 29 Dec | 074 | Watermelon | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was open (#058 moved: 60 s test at 9am, chat Claude 8 Dec 20:15) |
| Wed 30 Dec | 075 | Horned Melon (Kiwano) | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was open (#059 moved: 60 s test at 9am, chat Claude 8 Dec 20:15) |
| Thu 31 Dec | 076 | Battenberg Cake | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was open (#060 moved: 60 s test at 9am, chat Claude 8 Dec 20:15) |
| Fri 1 Jan | 093 | Party Popper | try 2 stills queued (v6.2). Swapped in 11 Dec for #077 Disco Ball, which failed twice (ERRORS.md) |
| Sat 2 Jan | 078 | Red Dragon Fruit | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was open (#062 moved: 60 s test at 9am, chat Claude 8 Dec 20:15) |
| Sun 3 Jan | 079 | Baseball | not built yet (now v7 `v7_26s`, chat Claude 12 Dec 19:25); was open (#063 moved: 60 s test at 9am, chat Claude 8 Dec 20:15) |
<!-- BRIGHT TABLE END -->

- **Up to Fri 4 Dec:** main post YouTube 9am, Instagram 9am, TikTok 4pm; extra YouTube (re-cut) 12pm.
- **From Sat 5 Dec (chat Claude, 4 Dec, YouTube timing test):** the **main post goes on YouTube at 12pm** and the **re-cut at 9am**. Instagram stays 9am and TikTok 4pm. Why: the 12pm layer cake re-cut had 2.4K views in 8 h and was still climbing, against 1.4K for the 9am rainbow cake; our previous best, the strawberry, went up at 11:20am.

Titles, captions and cover choice are in each video's entry below. A main slot with no finished video gets the next unused re-cut, and NIGHTLY.md says so.

Unused re-cuts, in fallback order:
1. 013 green apple
2. 014 carrot
3. 015 lemon
4. 020 butter

**YouTube look test (David, 8 Dec):** 6 days, files we already have. YouTube and Instagram post the same file that day; TikTok stays bright. If a v6.2 re-render of that day's object is ready (for example 040 or 042), use its file with the same look.

| Date | # | YouTube and Instagram | TikTok |
| --- | --- | --- | --- |
| Wed 9 Dec | #064 | **dark** `output/2026-12-07/064_mango_1_vs_10000_cuts_v62.mp4` | bright |
| Thu 10 Dec | #039 | **bright** `output/2026-12-07/039_gummy_bear_1_vs_10000_cuts_v62_bright.mp4` | bright |
| Fri 11 Dec | #030 | **dark** `output/2026-12-07/030_geode_1_vs_10000_cuts_v62.mp4` | bright |
| Sat 12 Dec | #040 | **bright** `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright.mp4` (v6.2) | bright |
| Sun 13 Dec | #041 | **dark** `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62.mp4` (v6.2) | bright |
| Mon 14 Dec | #042 | **bright** `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_bright.mp4` | bright |

**12 Dec 19:25 (chat Claude): every new render is v7 (`v7_26s`, about 26 s), every slot; the 60 s test is dropped (the croissant 60 s file is unused). v6.2 videos already rendered post as planned.** **3 a day from Tue 15 Dec (chat Claude 8 Dec 20:15, David approved):** YouTube 9am, 12pm (the calendar main) and a new 6pm slot; TikTok 10am, 4pm and 8pm, each the bright version; Instagram stays at 9am. Every YouTube post a different object, no object again within 14 days. 6pm Tue 15 to Sun 20: orange, Rubik's cube, lemon, ice cream sandwich, rainbow jelly (#061, moved from 1 Jan), chocolate cheesecake. 9am: carrot Tue 15, butter Wed 16 (lemon re-cut dropped), then the 60 s test (`v62_60s`) Thu 17 to Mon 21 with croissant, caramel bar, papaya, club sandwich and Neapolitan, moved off their 29 Dec to 3 Jan main days. Those main days are open now. **TikTok is 2 a day from Tue 15, not 3 (chat Claude 9 Dec 14:55):** 4pm (the main) and 8pm (the 6pm object); the 10am TikTok slot waits until chat Claude says. **Swap (chat Claude 9 Dec 18:55):** 6pm Sun 20 is #070 tiramisu; the chocolate cheesecake moves to 6pm Sat 26 Dec, the first open 6pm after Christmas.

**9am YouTube re-cuts (chat Claude, 8 Dec 18:25):** Wed 9 to Thu 17 Dec, one a day, are the nine re-cuts that have never been on YouTube (checked against ANALYTICS.md: only layer cake, banana, bread loaf, egg and Swiss cheese went up). After Thu 17 Dec there are no re-cuts left: **leave the slot empty and make no new re-cuts** (chat Claude, 8 Dec 19:40; decided after the look test ends, about Mon 14 Dec).

| Date | Main post (IG 9am, TikTok 4pm; YouTube 9am to 4 Dec, **12pm from 5 Dec**) | Extra YouTube re-cut (12pm to 4 Dec, **9am from 5 Dec**) | YouTube 6pm (new slot from Tue 15 Dec) | TikTok 8pm (bright, from Tue 15 Dec; the 10am slot waits, chat Claude 9 Dec) |
| --- | --- | --- | --- | --- |
| Sun 29 Nov | **#028 Rainbow Jawbreaker (v5)** `output/2026-11-28/028_jawbreaker_1_vs_10000_cuts.mp4`; cover `028_jawbreaker_1_vs_10000_cuts_cover_halving.jpg` (halving) | #022 Dragon Fruit re-cut `output/2026-11-26/022_dragon_fruit_vs_1000_cuts_recut_tp.mp4` (not uploaded on the day, per ANALYTICS; re-slotted from 9 Dec) |  |  |
| Mon 30 Nov | **#029 Jam Donut (v5_cubes)** on **YouTube and Instagram 9am** `output/2026-11-28/029_jam_donut_1_vs_100_cuts.mp4`; cover `029_jam_donut_1_vs_100_cuts_cover_halving.jpg` (halving). **TikTok 4pm: #016 Avocado re-cut** `output/2026-11-25/016_avocado_vs_1000_cuts_recut_tp.mp4` instead of the donut (test: does the old bright look still work on TikTok?). | #023 Coconut re-cut `output/2026-11-26/023_coconut_vs_1000_cuts_recut_tp.mp4` (not uploaded on the day, per ANALYTICS; re-slotted from 9 Dec) |  |  |
| Tue 1 Dec | **#034 Gingerbread Man (v5)** `output/2026-11-30/034_gingerbread_man_1_vs_10000_cuts.mp4`; cover `034_gingerbread_man_1_vs_10000_cuts_cover.jpg` (frame 0: the whole iced man). qc PASS 30 Nov. **Scheduled by chat Claude (30 Nov): YouTube and Instagram 9am, TikTok 4pm** (TikTok uses the gingerbread, not the green apple). | #019 Peach re-cut `output/2026-11-26/019_peach_vs_1000_cuts_recut_tp.mp4` (not uploaded on the day, per ANALYTICS; re-slotted from 9 Dec) |  |  |
| Wed 2 Dec | **#032 Chocolate Santa (v5)** `output/2026-11-30/032_chocolate_santa_1_vs_10000_cuts.mp4`; cover `032_chocolate_santa_1_vs_10000_cuts_cover_halving.jpg` (halving). qc PASS 30 Nov. | #016 Avocado re-cut `output/2026-11-25/016_avocado_vs_1000_cuts_recut_tp.mp4` (not uploaded on the day, per ANALYTICS; re-slotted from 9 Dec) |  |  |
| Thu 3 Dec | **v6 (all three platforms): #033 Scotch Egg v6** `output/2026-12-01/033_scotch_egg_1_vs_10000_cuts_v6.mp4` (37.1 s, done 1 Dec 21:48, qc PASS, v6 checklist PASS); cover `033_scotch_egg_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Not posting:* the first v6 `_v6pour.mp4` (replaced by David's correction) and the v5 `output/2026-11-30/033_scotch_egg_1_vs_10000_cuts.mp4`; both kept. **TikTok only (2 Dec, chat Claude): the bright 013 green apple re-cut** `output/2026-11-25/013_green_apple_vs_1000_cuts_recut_tp.mp4` (61.8 s), cover `013_green_apple_vs_1000_cuts_recut_cover.jpg`, caption in the #013 entry. YouTube and Instagram keep the scotch egg v6. | #025 Sushi Roll re-cut `output/2026-11-27/025_sushi_roll_vs_1000_cuts_recut_tp.mp4` (not uploaded on the day, per ANALYTICS; re-slotted from 9 Dec) |  |  |
| Fri 4 Dec | **v6 (all three platforms): #031 Rainbow Layer Cake v6** `output/2026-12-01/031_rainbow_cake_1_vs_10000_cuts_v6.mp4` (37.1 s, done 1 Dec 23:15, qc PASS, v6 checklist PASS); cover `031_rainbow_cake_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-11-29/031_rainbow_cake_1_vs_10000_cuts.mp4`. | #027 Layer Cake re-cut `output/2026-11-27/027_layer_cake_vs_1000_cuts_recut_tp.mp4` |  |  |
| Sat 5 Dec | **v6 (all three platforms): #035 Pomegranate v6** `output/2026-12-01/035_pomegranate_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.5 dBTP, re-rendered 4 Dec 07:09 so the cut lines keep the red skin in the 250 and 10K rounds; heap in red and cream patches, ≈19.4 BILLION, qc PASS, v6 checklist PASS); cover `035_pomegranate_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-11-30/035_pomegranate_1_vs_10000_cuts.mp4`. | #021 Banana re-cut `output/2026-11-26/021_banana_vs_1000_cuts_recut_tp.mp4` |  |  |
| Sun 6 Dec | **v6 (all three platforms): #036 Candy Cane v6** `output/2026-12-02/036_candy_cane_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.3 dBTP, re-rendered 4 Dec 09:50 so the cut lines keep the red and white stripes in the 250 and 10K rounds; red and white patchy heap, ≈5.4 BILLION, qc PASS, v6 checklist PASS); cover `036_candy_cane_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-11-30/036_candy_cane_1_vs_10000_cuts.mp4`. | #026 Bread Loaf re-cut `output/2026-11-27/026_bread_loaf_vs_1000_cuts_recut_tp.mp4` |  |  |
| Mon 7 Dec | **v6 (all three platforms): #037 Golf Ball v6** `output/2026-12-02/037_golf_ball_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.1 LUFS, -1.2 dBTP, done 2 Dec 03:11; orange, yellow and blue patchy heap, ≈19.4 BILLION, qc PASS, v6 checklist PASS); cover `037_golf_ball_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-11-30/037_golf_ball_1_vs_10000_cuts.mp4`. | #011 Egg re-cut `output/2026-11-24/011_egg_vs_1000_cuts_recut_tp.mp4` |  |  |
| Tue 8 Dec | **v6 (all three platforms): #038 Television v6** `output/2026-12-02/038_television_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.3 dBTP, done 2 Dec 04:36; circuit-green and white patchy heap, ≈34.9 BILLION, qc PASS, v6 checklist PASS); cover `038_television_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-12-01/038_television_1_vs_10000_cuts.mp4`. | #017 Swiss Cheese re-cut `output/2026-11-26/017_swiss_cheese_vs_1000_cuts_recut_tp.mp4` |  |  |
| Wed 9 Dec | **SCHEDULED (chat Claude, 8 Dec 19:40): YouTube 12pm mango dark, Instagram 9am mango dark, TikTok 4pm mango bright, YouTube 9am dragon fruit re-cut.** **YouTube + Instagram: DARK** `output/2026-12-07/064_mango_1_vs_10000_cuts_v62.mp4` (look test).  **v6.2 (all three platforms): #064 Mango v6.2 (viewer request, @itz.zuni_9)** `output/2026-12-07/064_mango_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.7 LUFS, -1.9 dBTP, finished 7 Dec 23:22: orange flesh and a flat white stone at the halving, deep orange cubes with a green and red skin edge, ≈18.1 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-07/064_mango_1_vs_10000_cuts_v62_cover_halving.jpg` (the halving). | **SCHEDULED 9am.** #022 Dragon Fruit re-cut `output/2026-11-26/022_dragon_fruit_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-26/022_dragon_fruit_vs_1000_cuts_recut_cover.jpg`. Title `1 Dragon Fruit vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before) |  |  |
| Thu 10 Dec | **YouTube + Instagram: BRIGHT** `output/2026-12-07/039_gummy_bear_1_vs_10000_cuts_v62_bright.mp4` (look test).  **v6.2 (all three platforms): #039 Giant Gummy Bear v6.2** `output/2026-12-06/039_gummy_bear_1_vs_10000_cuts_v62.mp4` (33.8 s, finished 7 Dec 05:43: dust falls behind the knife from the first 10K sweep, low wide grainy heap, closer camera; qc PASS, v6.2 checklist PASS); cover `output/2026-12-06/039_gummy_bear_1_vs_10000_cuts_v62_cover_halving.jpg` (the halving). Backup if needed: v6fall `output/2026-12-05/039_gummy_bear_1_vs_10000_cuts_v6fall.mp4` (cover `..._v6fall_cover_halving.jpg`). | #025 Sushi Roll re-cut `output/2026-11-27/025_sushi_roll_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-27/025_sushi_roll_vs_1000_cuts_recut_cover.jpg`. Title `1 Sushi Roll vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before) |  |  |
| Fri 11 Dec | **YouTube + Instagram: DARK** `output/2026-12-07/030_geode_1_vs_10000_cuts_v62.mp4` (look test).  **v6.2 (all three platforms): #030 Amethyst Geode v6.2** `output/2026-12-07/030_geode_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.1 LUFS, -1.3 dBTP, finished 7 Dec 20:27: closer camera, dust falls behind the knife from the first 10K sweep into a low wide purple and grey heap, ≈19.3 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-07/030_geode_1_vs_10000_cuts_v62_cover_halving.jpg` (the halving). *Backup if needed:* the v6 `output/2026-12-02/030_geode_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.5 dBTP, done 2 Dec 06:40; purple and grey patchy heap, ≈19.3 BILLION, qc PASS, v6 checklist PASS); cover `030_geode_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). *Kept, not posting:* the 66 s v5 `output/2026-11-28/030_geode_1_vs_10000_cuts.mp4`. | #019 Peach re-cut `output/2026-11-26/019_peach_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-26/019_peach_vs_1000_cuts_recut_cover.jpg`. Title `1 Peach vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before). **Posted about 10am Fri 11 Dec** (chat Claude 09:50: stays on Fri 11; the carrot stays on Tue 15) |  |  |
| Sat 12 Dec | **YouTube + Instagram: BRIGHT** `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright.mp4` (look test).  **v6.2 (all three platforms): #040 Dubai Chocolate v6.2** `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.1 LUFS, -1.4 dBTP, finished 8 Dec 11:14; halves flat on the board at the halving, green pistachio cubes, ≈25.0 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_cover_halving.jpg` (the halving) or `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_cover_cubes10.jpg` (10-cut heap, my pick: the green barely shows at the halving). Backup: v6 `output/2026-12-02/040_dubai_chocolate_1_vs_10000_cuts_v6.mp4`. | #023 Coconut re-cut `output/2026-11-26/023_coconut_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-26/023_coconut_vs_1000_cuts_recut_cover.jpg`. Title `1 Coconut vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before) |  |  |
| Sun 13 Dec | **SCHEDULED (chat Claude, 12 Dec 17:20): YouTube 12pm pizza dark, Instagram 9am pizza dark, TikTok 4pm pizza bright, YouTube 9am avocado re-cut.** **YouTube + Instagram: DARK** `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62.mp4` (look test).  **v6.2 (all three platforms): #041 Pizza Slice v6.2** `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.1 LUFS, -1.5 dBTP, finished 8 Dec 17:37; halves flat at the halving, red pepperoni cubes, crust-coloured powder triangle, ≈8.0 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_cover_halving.jpg` (the halving). Backup: v6 `output/2026-12-02/041_pizza_slice_1_vs_10000_cuts_v6.mp4`. | #016 Avocado re-cut `output/2026-11-25/016_avocado_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-25/016_avocado_vs_1000_cuts_recut_cover.jpg`. Title `1 Avocado vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before) |  |  |
| Mon 14 Dec | **SCHEDULED (chat Claude, 12 Dec 17:20): YouTube 12pm macaron bright, Instagram 9am macaron bright, TikTok 4pm macaron bright, YouTube 9am green apple re-cut.** **YouTube + Instagram: BRIGHT** `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_bright.mp4` (look test).  **v6.2 (all three platforms): #042 Macaron v6.2** `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.0 LUFS, -1.2 dBTP, finished 8 Dec 23:12 at the third try, camera pulled back to 14.0 cm so the knife stays in frame; pink and cream heap, ≈20.3 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_cover_halving.jpg`. Look-test day is BRIGHT: YouTube and Instagram post the v6.2 bright (done 9 Dec 00:43). Backup: **v6 (all three platforms): #042 Macaron v6** `output/2026-12-02/042_macaron_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 2 Dec 12:46; pink and cream heap, ≈20.3 BILLION, qc PASS, v6 checklist PASS); cover `042_macaron_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | #013 Green Apple re-cut `output/2026-11-25/013_green_apple_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-25/013_green_apple_vs_1000_cuts_recut_cover.jpg`. Title `1 Green Apple vs 1,000 Cuts 🔪 #shorts #satisfying` (chat Claude, 8 Dec; never on YouTube before) |  |  |
| Tue 15 Dec | **v6.2 (all three platforms): #043 Game Controller v6.2** `output/2026-12-09/043_controller_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.1 LUFS, -1.2 dBTP, finished 9 Dec 02:06; the halves lie flat and slide apart at the halving, blue and circuit-green heap, ≈15.6 BILLION; qc PASS, v6.2 checklist PASS); cover `output/2026-12-09/043_controller_1_vs_10000_cuts_v62_cover_halving.jpg`. Backup: **v6 (all three platforms): #043 Game Controller v6** `output/2026-12-02/043_controller_1_vs_10000_cuts_v6.mp4` (37.1 s, -13.1 LUFS, -1.3 dBTP, done 2 Dec 14:06; blue and circuit-green heap, ≈15.6 BILLION, qc PASS, v6 checklist PASS); cover `043_controller_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | #014 Carrot re-cut `output/2026-11-25/014_carrot_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-25/014_carrot_vs_1000_cuts_recut_cover.jpg`. Title `1 Carrot vs 1,000 Cuts 🔪 #shorts #satisfying` (moved here chat Claude 8 Dec 20:15: the lemon gets a v6.2 at 6pm Thu 17) | **#065 Orange v6.2** (6pm slot, chat Claude 8 Dec 20:15): **dark ready** `output/2026-12-09/065_orange_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.0 LUFS, -1.7 dBTP; **re-rendered 10 Dec 03:51 with the deeper heap colour** (chat Claude 9 Dec 14:55): bright orange segments at the halving, an orange 250 heap, a warm tan-orange 10K heap; qc PASS, v6.2 checklist 0 fails); cover `output/2026-12-09/065_orange_1_vs_10000_cuts_v62_cover_halving.jpg`; contact sheet for chat Claude `output/previews/065_orange_v62/final/contact_sheet.jpg`. **Bright ready** `output/2026-12-09/065_orange_1_vs_10000_cuts_v62_bright.mp4` (9 Dec 07:09, qc PASS, checklist 0 fails) for TikTok 8pm. Title `1 Cut vs 10,000 Cuts: Orange` | 8pm: #065 Orange bright |
| Wed 16 Dec | **v6.2 (all three platforms): #044 Cheeseburger v6.2** `output/2026-12-10/044_cheeseburger_1_vs_10000_cuts_v62.mp4` (33.8 s; qc PASS, v6.2 checklist 0 fails), cover `output/2026-12-10/044_cheeseburger_1_vs_10000_cuts_v62_cover_halving.jpg`. Backup: **v6 (all three platforms): #044 Cheeseburger v6** `output/2026-12-05/044_cheeseburger_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.8 LUFS, -1.4 dBTP, done 5 Dec 06:16; bun, patty, cheese, tomato and lettuce heap, ≈22.0 BILLION, qc PASS, v6 checklist PASS); cover `044_cheeseburger_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | #020 Butter Block re-cut `output/2026-11-26/020_butter_vs_1000_cuts_recut_tp.mp4`, cover `output/2026-11-26/020_butter_vs_1000_cuts_recut_cover.jpg`. Title `1 Butter Block vs 1,000 Cuts 🔪 #shorts #satisfying` (moved here chat Claude 8 Dec 20:15: the lemon gets a v6.2 at 6pm Thu 17) | **#066 Rubik's Cube v6.2** (6pm slot, chat Claude 8 Dec 20:15): **ready**: dark `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.0 LUFS, -1.2 dBTP; qc's only FAIL was a false alarm, the knife crossing the strip under the @handle tag on the loop's last frame; checked by eye and finished by hand 9 Dec 14:40), bright for TikTok 8pm `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62_bright.mp4` (qc PASS, checklist 0 fails); covers `_cover_halving.jpg` next to each; contact sheets `output/previews/066_rubiks_cube_v62(_bright)/final/contact_sheet.jpg`. Title `1 Cut vs 10,000 Cuts: Rubik's Cube` | 8pm: #066 Rubik's Cube bright |
| Thu 17 Dec | **v6.2 (all three platforms): #045 Lasagna Slice v6.2** `output/2026-12-11/045_lasagna_slice_1_vs_10000_cuts_v62.mp4` (33.8 s; qc PASS, v6.2 checklist 0 fails), cover `output/2026-12-11/045_lasagna_slice_1_vs_10000_cuts_v62_cover_halving.jpg`. Backup: **v6 (all three platforms): #045 Lasagna Slice v6** `output/2026-12-05/045_lasagna_slice_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 5 Dec 09:20; pasta, sauce and cheese heap, ≈31.7 BILLION, qc PASS, v6 checklist PASS); cover `045_lasagna_slice_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **v7 (variant `v7_26s`; the 60 s test was dropped, chat Claude 12 Dec 19:25): #063 Croissant**, four rounds 10 · 100 · 1,000 · 10,000 then the 3 s freeze, about 26 s; **ready (+hold):** `output/2026-12-12/063_croissant_1_vs_10000_cuts_v7_hold.mp4` (26.2 s, qc PASS, v7 checklist PASS, done 13 Dec 00:10), cover `output/2026-12-12/063_croissant_1_vs_10000_cuts_v7_hold_cover.jpg`. A `+cold` copy exists (`..._v7_hold_cold.mp4`, 26.7 s) but the croissant is not one of the 3 +cold posts. Title `1 Cut vs 10,000 Cuts: Croissant` (moved off the main calendar: 14-day rule) | **#067 Lemon v6.2** (6pm slot, chat Claude 8 Dec 20:15): **ready**: dark `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.1 LUFS, -1.3 dBTP, finished 9 Dec 12:08; yellow segments and white pith at the halving; qc PASS, checklist 0 fails), bright for TikTok 8pm `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62_bright.mp4` (13:37, qc PASS, checklist 0 fails); covers `_cover_halving.jpg` next to each. Title `1 Cut vs 10,000 Cuts: Lemon` | 8pm: #067 Lemon bright |
| Fri 18 Dec | **14 Dec 16:00 (chat Claude, David approved):** **SNOW GLOBE OUT.** Post **#051 Chocolate Bauble v7 +hold** `output/2026-12-14/051_chocolate_bauble_1_vs_10000_cuts_v7_hold.mp4` (qc PASS 14 Dec 02:29) with its cover `051_chocolate_bauble_1_vs_10000_cuts_v7_hold_cover.jpg`: YouTube 12pm, Instagram, TikTok 4pm (dark). Title `1 Cut vs 10,000 Cuts: Chocolate Bauble`. The snow globe comes back only if a new try gets chat Claude's PASS. *Was:* **v6.2 (all three platforms): #071 Snow Globe v6.2** (chat Claude 10 Dec 21:00: water, glitter and a little house inside): **not built yet**; round-1 stills go to chat Claude before the full render. Replaces #046 Christmas Tree Cookie (dropped, files kept, unposted) | **v7 (variant `v7_26s`; the 60 s test was dropped, chat Claude 12 Dec 19:25): #062 Chocolate Caramel Bar**, four rounds 10 · 100 · 1,000 · 10,000 then the 3 s freeze, about 26 s; **not rendered yet**. Title `1 Cut vs 10,000 Cuts: Chocolate Caramel Bar` (moved off the main calendar: 14-day rule) | **#068 Ice Cream Sandwich v6.2** (6pm slot, chat Claude 8 Dec 20:15): **ready**: dark `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62.mp4` (finished 9 Dec 19:04; wafer, vanilla, wafer layers; qc PASS, checklist 0 fails), bright for TikTok 8pm `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62_bright.mp4` (21:53, qc PASS, checklist 0 fails); covers `_cover_halving.jpg` next to each; contact sheet `output/previews/068_ice_cream_sandwich_v62/final/contact_sheet.jpg`. Title `1 Cut vs 10,000 Cuts: Ice Cream Sandwich` | 8pm: #068 Ice Cream Sandwich bright |
| Sat 19 Dec | **v6 (all three platforms): #047 Strawberry Cheesecake v6** `output/2026-12-05/047_strawberry_cheesecake_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 5 Dec 12:16; strawberry red and cream heap, ≈13.7 BILLION, qc PASS, v6 checklist PASS); cover `047_strawberry_cheesecake_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **v7 (variant `v7_26s`; the 60 s test was dropped, chat Claude 12 Dec 19:25): #060 Papaya**, four rounds 10 · 100 · 1,000 · 10,000 then the 3 s freeze, about 26 s; **not rendered yet**. Title `1 Cut vs 10,000 Cuts: Papaya` (moved off the main calendar: 14-day rule) | **#061 Rainbow Jelly v6.2** (6pm slot, chat Claude 8 Dec 20:15): **dark ready** `output/2026-12-09/061_rainbow_jelly_1_vs_10000_cuts_v62.mp4` (33.8 s, -12.0 LUFS, -1.2 dBTP, finished 9 Dec 23:50; rainbow stripes at the halving, rainbow cubes and a rainbow 250 heap, the 10K heap blends to olive; qc PASS, v6.2 checklist 0 fails); cover `output/2026-12-09/061_rainbow_jelly_1_vs_10000_cuts_v62_cover_halving.jpg`; contact sheet for chat Claude `output/previews/061_rainbow_jelly_v62/final/contact_sheet.jpg`. **Bright ready** `output/2026-12-10/061_rainbow_jelly_1_vs_10000_cuts_v62_bright.mp4` (10 Dec 02:25, qc PASS, checklist 0 fails) for TikTok 8pm. Title `1 Cut vs 10,000 Cuts: Rainbow Jelly` | 8pm: #061 Rainbow Jelly bright |
| Sun 20 Dec | **v6 (all three platforms): #048 Present Cake v6** `output/2026-12-05/048_present_cake_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.4 dBTP, done 5 Dec 16:14; red wrapping outside, rainbow layers inside, rainbow heap ≈35.8 BILLION, qc PASS, v6 checklist PASS); cover `048_present_cake_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **v7 (variant `v7_26s`; the 60 s test was dropped, chat Claude 12 Dec 19:25): #059 Club Sandwich**, four rounds 10 · 100 · 1,000 · 10,000 then the 3 s freeze, about 26 s; **not rendered yet**. Title `1 Cut vs 10,000 Cuts: Club Sandwich` (moved off the main calendar: 14-day rule) | **#070 Tiramisu v6.2** (6pm slot, swapped in for the chocolate cheesecake, chat Claude 9 Dec 18:55): **not rendered yet**; dark `070_tiramisu_1_vs_10000_cuts_v62.mp4`. Title `1 Cut vs 10,000 Cuts: Tiramisu` | 8pm: #070 Tiramisu bright |
| Mon 21 Dec | **v6 (all three platforms): #049 Peppermint Swirl v6** `output/2026-12-06/049_peppermint_swirl_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.3 LUFS, -1.3 dBTP, done 6 Dec 07:49; red and white heap, ≈13.7 BILLION; end card, qc PASS, v6 checklist PASS); cover `049_peppermint_swirl_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **v7 (variant `v7_26s`; the 60 s test was dropped, chat Claude 12 Dec 19:25): #058 Neapolitan Ice Cream**, four rounds 10 · 100 · 1,000 · 10,000 then the 3 s freeze, about 26 s; **not rendered yet**. Title `1 Cut vs 10,000 Cuts: Neapolitan Ice Cream` (moved off the main calendar: 14-day rule) | **#080 Passion Fruit v6.2** (6pm, chat Claude 10 Dec 21:00: purple shell, yellow pulp, black seeds): **not built yet**. Title `1 Cut vs 10,000 Cuts: Passion Fruit` | 8pm: #080 Passion Fruit bright |
| Tue 22 Dec | **v6.2 (all three platforms): #072 Matryoshka Doll v6.2** (smaller dolls nested inside): **not built yet**; round-1 stills go to chat Claude before the full render. Replaces #056 Star Cookie (dropped, files kept, unposted) |  | **#081 Cassette Tape v6.2** (6pm, chat Claude 10 Dec 21:00: retro tech; reels of tape inside): **not built yet**; round-1 stills go to chat Claude before the full render. Title `1 Cut vs 10,000 Cuts: Cassette Tape` | 8pm: #081 Cassette Tape bright |
| Wed 23 Dec | **14 Dec 16:00 (chat Claude, David approved):** **#095 Cherry Cluster v7 +hold** (two glossy dark-red cherries on stems, red flesh, pit inside): **not built yet**; round-1 stills to chat Claude for PASS before the full render. *Was:* **v6 (all three platforms): #051 Chocolate Bauble v6** `output/2026-12-06/051_chocolate_bauble_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.8 LUFS, -1.4 dBTP, done 6 Dec 13:47; chocolate and red heap, ≈19.4 BILLION; end card, qc PASS, v6 checklist PASS); cover `051_chocolate_bauble_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **14 Dec 16:00 (chat Claude, David approved):** **9am: #094 Kiwi v7 +hold** (whole kiwi with one half beside it cut-face up at frame 0): not built yet; stills first. | **#082 Blood Orange v6.2** (6pm, chat Claude 10 Dec 21:00: deep red segments): **not built yet**. Title `1 Cut vs 10,000 Cuts: Blood Orange` | 8pm: #082 Blood Orange bright |
| Thu 24 Dec | **v6 (all three platforms): #052 Mince Pie v6** `output/2026-12-06/052_mince_pie_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.5 dBTP, done 6 Dec 16:57; pastry and fruit-mince heap, ≈19.8 BILLION; end card, qc PASS, v6 checklist PASS); cover `052_mince_pie_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **14 Dec 16:00 (chat Claude, David approved):** **9am: #096 Lychee v7 +hold**: not built yet; stills first. | **#083 Red Cabbage v6.2** (6pm, chat Claude 10 Dec 21:00: purple and white swirls): **not built yet**. Title `1 Cut vs 10,000 Cuts: Red Cabbage` | 8pm: #083 Red Cabbage bright |
| Fri 25 Dec | **v6.2 (all three platforms): #073 Christmas Tree v6.2** (chat Claude 10 Dec 21:05: a real decorated tree in a pot; trunk rings, green needle layers, baubles cut open): **not built yet**; round-1 stills go to chat Claude before the full render. Replaces #053 Stocking Cookie (dropped, files kept, unposted); the tree cookie is dropped too | **14 Dec 16:00 (chat Claude, David approved):** **9am: #097 Peach v7 +hold** (14-day rule clear: re-cut was 11 Dec): not built yet; stills first. | **#084 Piñata v6.2** (6pm, chat Claude 10 Dec 21:00: sweets spill out): **not built yet**. Title `1 Cut vs 10,000 Cuts: Piñata` | 8pm: #084 Piñata bright |
| Sat 26 Dec | **14 Dec 16:00 (chat Claude, David approved):** **#054 Christmas Pudding v7 +hold with the brown upgrade** (glossy dark fruit, white icing drip, red berries and green holly on top; inside dotted with red cherries and orange peel): stills first. **If the stills don't pass, post #094 Kiwi instead.** *Was:* **v6 (all three platforms): #054 Christmas Pudding v6** `output/2026-12-05/054_christmas_pudding_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.3 dBTP, done 5 Dec 19:13; dark fruit pudding and white icing heap, ≈19.7 BILLION, qc PASS, v6 checklist PASS); cover `054_christmas_pudding_1_vs_10000_cuts_v6_cover_halving.jpg` (the halving). | **14 Dec 16:00 (chat Claude, David approved):** **9am: #098 Plum v7 +hold**: not built yet; stills first. | **#069 Chocolate Cheesecake v6.2** (6pm slot, moved here from Sun 20 by chat Claude 9 Dec 18:55: a day apart from the strawberry cheesecake was too close): **not rendered yet**; dark `069_chocolate_cheesecake_1_vs_10000_cuts_v62.mp4`. Title `1 Cut vs 10,000 Cuts: Chocolate Cheesecake` | 8pm: #069 Chocolate Cheesecake bright |
| Sun 27 Dec | **#055 Pineapple v6**: preview passed 4 Dec; full render queued (dark and bright). Not ready yet. | **14 Dec 16:00 (chat Claude, David approved):** **9am: #099 Strawberry v7 +hold**: not built yet; stills first. | **#085 Bowling Ball v6.2** (6pm, chat Claude 10 Dec 21:00: the odd-shaped core): **not built yet**; round-1 stills go to chat Claude before the full render. Title `1 Cut vs 10,000 Cuts: Bowling Ball` | 8pm: #085 Bowling Ball bright |
| Mon 28 Dec | **#057 Red velvet cake slice v6** (chat Claude's pick, 5 Dec): preview stills first for chat Claude, then the full render (dark and bright, end card) after the 15 to 26 Dec videos. Not ready yet. | **14 Dec 16:00 (chat Claude, David approved):** **9am: #016 Avocado v7 dark +hold** (new full render): stills first. | **#086 Fig v6.2** (6pm, chat Claude 10 Dec 21:00: pink starburst inside): **not built yet**. Title `1 Cut vs 10,000 Cuts: Fig` | 8pm: #086 Fig bright |
| Tue 29 Dec | **v6.2 (all three platforms): #074 Watermelon v6.2**: **not built yet** |  | **#087 Candy-Stripe Beetroot v6.2** (6pm, chat Claude 10 Dec 21:00: pink and white rings): **not built yet**. Title `1 Cut vs 10,000 Cuts: Candy-Stripe Beetroot` | 8pm: #087 Candy-Stripe Beetroot bright |
| Wed 30 Dec | **v6.2 (all three platforms): #075 Horned Melon (Kiwano) v6.2** (spiky orange skin, bright green jelly and seeds): **not built yet** |  | **#088 Mooncake v6.2** (6pm, chat Claude 10 Dec 21:00: salted egg yolk inside): **not built yet**. Title `1 Cut vs 10,000 Cuts: Mooncake` | 8pm: #088 Mooncake bright |
| Thu 31 Dec | **v6.2 (all three platforms): #076 Battenberg Cake v6.2** (pink and yellow checkerboard): **not built yet** |  | **#089 Light Bulb v6.2** (6pm, chat Claude 10 Dec 21:00: glass and filament): **not built yet**; round-1 stills go to chat Claude before the full render. Title `1 Cut vs 10,000 Cuts: Light Bulb` | 8pm: #089 Light Bulb bright |
| Fri 1 Jan | **v6.2 (all three platforms): #093 Party Popper v6.2** (gold foil cone packed with confetti, for New Year; replaces #077 Disco Ball, failed twice, 11 Dec): **not rendered yet** |  | **#090 Starfruit v6.2** (6pm, chat Claude 10 Dec 21:00: star-shaped slices): **not built yet**. Title `1 Cut vs 10,000 Cuts: Starfruit` | 8pm: #090 Starfruit bright |
| Sat 2 Jan | **v6.2 (all three platforms): #078 Red Dragon Fruit v6.2** (magenta flesh, black seeds): **not built yet** |  | **#091 Crayon Bundle v6.2** (6pm, chat Claude 10 Dec 21:00: every colour): **not built yet**. Title `1 Cut vs 10,000 Cuts: Crayon Bundle` | 8pm: #091 Crayon Bundle bright |
| Sun 3 Jan | **v6.2 (all three platforms): #079 Baseball v6.2** (cork core, wool windings, red stitches): **not built yet** |  | **#092 Retro Flip Phone v6.2** (6pm, chat Claude 10 Dec 21:00: screen, keypad, circuit board and battery inside (chat Claude 10 Dec 21:05: no kinetic sand)): **not built yet**; round-1 stills go to chat Claude before the full render. Title `1 Cut vs 10,000 Cuts: Retro Flip Phone` | 8pm: #092 Retro Flip Phone bright |

The old one-a-day schedule of 28 Nov (re-cuts first, with open v5 slots) is replaced by this calendar. A copy of the old file is in `output/POSTING_backup_2026-11-28.md`.

Not scheduled: the v4 originals of these 14 (the re-cuts replace them), and #007 orange, #012 watermelon and #024 mango (no re-cut; v4 only). The old v4 strawberry is out of the schedule: **#018 strawberry v5 is posted** (YouTube and Instagram, 28 Nov; TikTok next).

**Dropped (26 Nov, your call): #002 kinetic sand is not posted on any platform.** Its video and captions stay below, unused.

**Posted so far:**
- #001 soap, #003 chocolate, #005 onion: all platforms.
- #006 lime: all platforms (YouTube 24 Nov, the full 1:09 version; Instagram and TikTok by you).
- #008 tomato: all platforms (YouTube and Instagram 25 Nov; TikTok by you).
- #009 cucumber: Instagram and TikTok on 25 Nov, YouTube on 26 Nov.


--- | --- | --- |
| Tue 25 Nov | #006 Lime | **Instagram and YouTube:** the 49 s short edit `output/2026-11-23/006_lime_vs_1000_cuts_short49.mp4`. **TikTok:** the full 69 s video `006_lime_vs_1000_cuts.mp4` (over 60 s, so it qualifies for Creator Rewards). Same captions and cover for both. |
| Wed 26 Nov | #002 Kinetic sand block | full video |
| Thu 27 Nov | #008 Tomato | full video |
| Fri 28 Nov | #007 Orange | full video |
| Sat 29 Nov | #009 Cucumber | full video |
| Sun 30 Nov | #010 Kiwi | full video (done 25 Nov, qc PASS) |
| Mon 1 Dec | #011 Hard-boiled egg | full video (done 24 Nov, qc PASS) |
| Tue 2 Dec | #012 Big watermelon | full video (done 25 Nov, qc PASS) |
| Wed 3 Dec | #013 Green apple | full video (done 25 Nov, qc PASS) |
| Thu 4 Dec | #014 Carrot | full video (done 25 Nov, qc PASS) |
| Fri 5 Dec | #015 Lemon | full video (done 25 Nov, qc PASS) |
| Sat 6 Dec | #016 Avocado | full video (done 26 Nov, qc PASS) |

Already posted: #001 soap, #003 chocolate, #005 onion (all platforms); #006 lime on YouTube only (the full 1:09 version, not the short edit; held back from the Shorts feed so far, 4 views as of 25 Nov).

---

Format (22 Nov 2026; from 24 Nov every caption ends with `What should we cut next? 👇`):
- TikTok and Instagram: `1 [object] vs 1,000 cuts 🔪 wait for the end`, a blank line, then the hashtags
- YouTube title: `1 [Object] vs 1,000 Cuts 🔪 #shorts #satisfying`
- YouTube description: `Cutting one [object] 10, 25, 50, 100, 250, then 1,000 times.`, a blank line, then the same hashtags

---

## #002 Kinetic Sand Block

**Dropped 26 Nov 2026: not posted on any platform** (file kept).

- Video: `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4` (70.3 s, 52 MB: re-mixed 24 Nov 2026 with the slice_only flat-cut sound, original ending kept; qc PASS)
- Cover: `output/2026-11-22/002_kinetic_sand_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 kinetic sand block vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #kineticsandcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Kinetic Sand Block vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one kinetic sand block 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #kineticsandcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #003 Chocolate Bar

- Video: `output/2026-11-23/003_chocolate_vs_1000_cuts_v4.mp4` (approved and **posted** 23 Nov 2026; v3 deleted)
- Cover: `output/2026-11-23/003_chocolate_vs_1000_cuts_v4_cover.jpg`

**TikTok and Instagram**

```
1 chocolate bar vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #chocolatecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Chocolate Bar vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one chocolate bar 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #chocolatecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #004 Chalk Block (dropped 22 Nov 2026: not rendered, nothing to post)

- The bar version was dropped; a chalk stick is paused in the plan (PROGRESS.md).

**TikTok and Instagram**

```
1 chalk block vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #chalkcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Chalk Block vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one chalk block 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #chalkcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #005 Red Onion

- Video: `output/2026-11-23/005_onion_vs_1000_cuts.mp4` (**68.2 s**, 67 MB: re-mixed 24 Nov 2026 with the slice_only flat-cut sound and no end scrape, qc PASS; ready to post)
- Cover: `output/2026-11-23/005_onion_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 red onion vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #onioncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Red Onion vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one red onion 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #onioncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #006 Lime

- Video: `output/2026-11-23/006_lime_vs_1000_cuts.mp4` (**68.2 s**, 71 MB: re-mixed 24 Nov 2026 with the slice_only flat-cut sound and no end scrape, qc PASS; approved, not posted yet)
- **Posted:** all platforms (YouTube 24 Nov 2026, Instagram and TikTok by you).
- Short edit: `output/2026-11-23/006_lime_vs_1000_cuts_short49.mp4` (49.2 s, qc PASS: rounds 1 to 4 sped up, every chop at its original pitch). **Instagram and YouTube get the 49 s version; TikTok gets the full 69 s version** (Creator Rewards needs over 60 s).
- Cover: `output/2026-11-23/006_lime_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 lime vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #limecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Lime vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one lime 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #limecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #007 Orange

- Video: `output/2026-11-23/007_orange_vs_1000_cuts.mp4` (**re-rendered 25 Nov 2026 with the v4.1 peel**: pores as dents, matte broken highlight, stem button; 69.3 s, 49 MB, qc PASS on all 32 checks, new ending, standard sounds; approved, post 28 Nov)
- Cover: `output/2026-11-23/007_orange_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 orange vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #orangecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Orange vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one orange 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #orangecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #008 Tomato

- Video: `output/2026-11-24/008_tomato_vs_1000_cuts.mp4` (69.3 s, 40 MB, qc PASS on all 32 checks, 24 Nov 2026; new ending, slice_only flat cuts; **approved 24 Nov**, post 27 Nov; 25 Nov: object-sound re-mixes tried and reverted, back to the standard sound as rendered, qc PASS, 69.3 s)
- **Posted:** all platforms (YouTube and Instagram 25 Nov 2026, TikTok by you).
- Cover: `output/2026-11-24/008_tomato_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 tomato vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #tomatocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Tomato vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one tomato 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #tomatocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #009 Cucumber

- Video: `output/2026-11-24/009_cucumber_vs_1000_cuts.mp4` (69.3 s, 37 MB, qc PASS on all 32 checks, 24 Nov 2026; first cylinder-family video, a 9.2 cm snack cucumber (the captions name no size); **approved 24 Nov**, post 29 Nov)
- **Posted:** Instagram and TikTok 25 Nov 2026, YouTube 26 Nov 2026.
- Cover: `output/2026-11-24/009_cucumber_vs_1000_cuts_cover.jpg`

**TikTok and Instagram**

```
1 cucumber vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #cucumbercutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Cucumber vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one cucumber 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #cucumbercutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #011 Boiled Egg

- Video: `output/2026-11-24/011_egg_vs_1000_cuts.mp4` (69.3 s, 36 MB, qc PASS on all 32 checks, 24 Nov 2026; hard-boiled egg in its shell, new egg-taper shape; pale cream powder accepted as realistic; post 1 Dec)
- Cover: `output/2026-11-24/011_egg_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 boiled egg vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #eggcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Boiled Egg vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one boiled egg 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #eggcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #012 Watermelon

- Video: `output/2026-11-24/012_watermelon_vs_1000_cuts.mp4` (69.3 s, 46 MB, qc PASS on all 32 checks, 25 Nov 2026; full-size watermelon (modelled at 1:3.33 with the knife, board and camera); object-sound layer test pending your pick; post 2 Dec)
- **Re-rendered 26 Nov 2026 with the new standard lighting** (overhead spot on black, rim light, no knife shadow before the first cut): 69.3 s, qc PASS on all 32 checks; the cover is the new frame 0.
- Cover: `output/2026-11-24/012_watermelon_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 watermelon vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #watermeloncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Watermelon vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one watermelon 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #watermeloncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #010 Kiwi

- Video: `output/2026-11-25/010_kiwi_vs_1000_cuts.mp4` (69.3 s, 42 MB, qc PASS on all 32 checks, 25 Nov 2026; kiwi v2.1 (real kiwi shape, fuzz sheen, coarser fibres); post 30 Nov)
- Cover: `output/2026-11-25/010_kiwi_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 kiwi vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #kiwicutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Kiwi vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one kiwi 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #kiwicutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #013 Green Apple

- Video: `output/2026-11-25/013_green_apple_vs_1000_cuts.mp4` (69.3 s, 36 MB, qc PASS on all 32 checks, 25 Nov 2026; Granny Smith, real core with 5 seed pockets; post 3 Dec)
- Cover: `output/2026-11-25/013_green_apple_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 green apple vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #applecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Green Apple vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one green apple 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #applecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #014 Carrot

- Video: `output/2026-11-25/014_carrot_vs_1000_cuts.mp4` (69.3 s, 34 MB, qc PASS on all 32 checks, 25 Nov 2026; tapered cylinder-family carrot (the captions name no size); post 4 Dec)
- Cover: `output/2026-11-25/014_carrot_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 carrot vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #carrotcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Carrot vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one carrot 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #carrotcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #015 Lemon

- Video: `output/2026-11-25/015_lemon_vs_1000_cuts.mp4` (69.3 s, 39 MB, qc PASS on all 32 checks, 25 Nov 2026; citrus segments, pointed nubs; post 5 Dec)
- Cover: `output/2026-11-25/015_lemon_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 lemon vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #lemoncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Lemon vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one lemon 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #lemoncutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #016 Avocado

- Video: `output/2026-11-25/016_avocado_vs_1000_cuts.mp4` (69.3 s, 42 MB, qc PASS on all 32 checks, 26 Nov 2026; Hass avocado with its pit; post 6 Dec)
- Cover: `output/2026-11-25/016_avocado_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 avocado vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #avocadocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Avocado vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one avocado 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #avocadocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #017 Swiss Cheese Block

- Video: `output/2026-11-26/017_swiss_cheese_vs_1000_cuts.mp4` (69.2 s, 36 MB, qc PASS on all checks, 26 Nov 2026; holes on every cut face; post 4 Dec)
- Cover: `output/2026-11-26/017_swiss_cheese_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 swiss cheese block vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #cheesecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Swiss Cheese Block vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one swiss cheese block 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #cheesecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #018 Strawberry

- Video: `output/2026-11-26/018_strawberry_vs_1000_cuts.mp4` (69.3 s, 38 MB, qc PASS on all 32 checks, 26 Nov 2026; post 5 Dec)
- Cover: `output/2026-11-26/018_strawberry_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 strawberry vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #strawberrycutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Strawberry vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one strawberry 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #strawberrycutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #019 Peach

- Video: `output/2026-11-26/019_peach_vs_1000_cuts.mp4` (69.3 s, 38 MB, qc PASS on all 32 checks, 26 Nov 2026; post 6 Dec)
- Cover: `output/2026-11-26/019_peach_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 peach vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #peachcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Peach vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one peach 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #peachcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #020 Butter Block

- Video: `output/2026-11-26/020_butter_vs_1000_cuts.mp4` (69.3 s, 35 MB, qc PASS on all 32 checks, 26 Nov 2026; post 7 Dec)
- Cover: `output/2026-11-26/020_butter_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 butter block vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #buttercutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Butter Block vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one butter block 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #buttercutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #021 Banana

- Video: `output/2026-11-26/021_banana_vs_1000_cuts.mp4` (69.3 s, 32 MB, qc PASS on all 32 checks, 26 Nov 2026; gentle curve (the captions name no size); post 8 Dec)
- Cover: `output/2026-11-26/021_banana_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 banana vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #bananacutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Banana vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one banana 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #bananacutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #022 Dragon Fruit

- Video: `output/2026-11-26/022_dragon_fruit_vs_1000_cuts.mp4` (69.3 s, 45 MB, qc PASS on all 32 checks, 26 Nov 2026; post 10 Dec)
- Cover: `output/2026-11-26/022_dragon_fruit_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 dragon fruit vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #dragonfruitcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Dragon Fruit vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one dragon fruit 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #dragonfruitcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #023 Coconut

- Video: `output/2026-11-26/023_coconut_vs_1000_cuts.mp4` (69.3 s, 46 MB, qc PASS on all 32 checks, 27 Nov 2026; new standard lighting; post 11 Dec)
- Cover: `output/2026-11-26/023_coconut_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 coconut vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #coconutcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Coconut vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one coconut 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #coconutcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #024 Mango

- Video: `output/2026-11-27/024_mango_vs_1000_cuts.mp4` (69.3 s, 39 MB, qc PASS on all 32 checks, 27 Nov 2026; new standard lighting; post 12 Dec)
- Cover: `output/2026-11-27/024_mango_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 mango vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #mangocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Mango vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one mango 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #mangocutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #025 Sushi Roll

- Video: `output/2026-11-27/025_sushi_roll_vs_1000_cuts.mp4` (69.3 s, 39 MB, qc PASS on all 32 checks, 27 Nov 2026; new standard lighting; post 13 Dec)
- Cover: `output/2026-11-27/025_sushi_roll_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 sushi roll vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #sushicutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Sushi Roll vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one sushi roll 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #sushicutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #026 Bread Loaf

- Video: `output/2026-11-27/026_bread_loaf_vs_1000_cuts.mp4` (69.3 s, 47 MB, qc PASS on all 32 checks, 27 Nov 2026; new standard lighting; post 14 Dec)
- Cover: `output/2026-11-27/026_bread_loaf_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 bread loaf vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #breadcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Bread Loaf vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one bread loaf 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #breadcutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

---

## #027 Layer Cake

- Video: `output/2026-11-27/027_layer_cake_vs_1000_cuts.mp4` (69.3 s, 48 MB, qc PASS on all 32 checks, 27 Nov 2026; new layer-stack family, new standard lighting; post 15 Dec)
- Cover: `output/2026-11-27/027_layer_cake_vs_1000_cuts_cover.jpg` (frame 0)

**TikTok and Instagram**

```
1 layer cake vs 1,000 cuts 🔪 wait for the end

#satisfying #asmr #cakecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

**YouTube title**

```
1 Layer Cake vs 1,000 Cuts 🔪 #shorts #satisfying
```

**YouTube description**

```
Cutting one layer cake 10, 25, 50, 100, 250, then 1,000 times.

#satisfying #asmr #cakecutting #oddlysatisfying #satisfyingvideos #3danimation #asmrsounds

What should we cut next? 👇
```

## Re-cuts (v4_recut)

Made 28 Nov 2026 from the finished MP4s with `scripts/recut.py` (no re-render; the originals are unchanged):
- the first cut lands on frame 2
- the 10- and 25-cut rounds play 1.5× faster
- the idle time between rounds is cut, keeping a 0.3 s settle

The sound is rebuilt from the re-timed cut log (v4 chops, slice_only on flat cuts). qc: `scripts/qc_recut.py`, PASS on every one (33 checks; the knife, powder and tag checks are skipped because the picture is reused). Each re-cut has a frame-0 cover next to it (`<name>_recut_cover.jpg`).

| Video | Re-cut | Length |
| --- | --- | --- |
| #011 Egg | `output/2026-11-24/011_egg_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #013 Green Apple | `output/2026-11-25/013_green_apple_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #014 Carrot | `output/2026-11-25/014_carrot_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #015 Lemon | `output/2026-11-25/015_lemon_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #016 Avocado | `output/2026-11-25/016_avocado_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #017 Swiss Cheese | `output/2026-11-26/017_swiss_cheese_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #019 Peach | `output/2026-11-26/019_peach_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #020 Butter Block | `output/2026-11-26/020_butter_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #021 Banana | `output/2026-11-26/021_banana_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #022 Dragon Fruit | `output/2026-11-26/022_dragon_fruit_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #023 Coconut | `output/2026-11-26/023_coconut_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #025 Sushi Roll | `output/2026-11-27/025_sushi_roll_vs_1000_cuts_recut_tp.mp4` | 61.7 s |
| #026 Bread Loaf | `output/2026-11-27/026_bread_loaf_vs_1000_cuts_recut_tp.mp4` | 61.8 s |
| #027 Layer Cake | `output/2026-11-27/027_layer_cake_vs_1000_cuts_recut_tp.mp4` | 61.7 s |

## #018 Strawberry, v5 pilot

- Video: `output/2026-11-28/018_strawberry_1_vs_10000_cuts.mp4` (66.0 s, qc PASS on all 30 checks, true peak +0.2 dBTP measured on the mp4 (the −1.29 was the pre-encode WAV; see DECISIONS.md, 28 Nov), 28 Nov 2026)
- Cover: `output/2026-11-28/018_strawberry_1_vs_10000_cuts_cover.jpg` (frame 0)
- Variant: **v5** (1 · 10 · 50 · 250 · 10K, the cut in frame 0, hold then collapse, the explosion finale, a rewind loop)
- Review files are in `output/previews/018_strawberry_v5/final/`: `preview_half_size.mp4`, `full_frame0.png` and `full_mid.png`.
- **Posted:** YouTube and Instagram (28 Nov 2026, by you). TikTok next.
- The old v4 strawberry (`output/2026-11-26/018_strawberry_vs_1000_cuts.mp4`) is kept but not scheduled.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Strawberry 🍓
```

**Caption (TikTok and Instagram)**

```
1 cut. Then 10. Then 50. Then 250. Then 10,000 🍓 wait for the explosion

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

**YouTube description**

```
One strawberry, cut 1, 10, 50, 250, then 10,000 times. 10,000 cuts makes about 17 billion cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```


## #028 Rainbow Jawbreaker (v5)

- Video: `output/2026-11-28/028_jawbreaker_1_vs_10000_cuts.mp4` (66.1 s, 73 MB, qc PASS on all 31 checks, v5 checklist PASS; audio −12.3 LUFS and −1.4 dBTP measured on the mp4; 28 Nov 2026, 17:44)
- **Suggested cover: the halving frame** (the rainbow cross-section): `output/2026-11-28/028_jawbreaker_1_vs_10000_cuts_cover_halving.jpg` (frame 30). The frame-0 cover is also saved as usual: `028_jawbreaker_1_vs_10000_cuts_cover.jpg`.
- Variant: **v5**. Own element: a dark walnut board.
- Final frames: `output/previews/028_jawbreaker_v5/final/` (`full_frame0.png`, `full_halving.png`, `full_mid.png`).
- Scheduled: Sun 29 Nov main post (SCHEDULE.md). Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Rainbow Jawbreaker 🍭
```

**Caption (TikTok and Instagram; SCHEDULE.md format)**

```
1 jawbreaker vs 10,000 cuts 🍭🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #jawbreaker #satisfyingvideos
```

**YouTube description**

```
One rainbow jawbreaker, cut 1, 10, 50, 250, then 10,000 times. 10,000 cuts makes about 19 billion cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

## #029 Jam Donut (v5_cubes)

- Video: `output/2026-11-28/029_jam_donut_1_vs_100_cuts.mp4` (66.0 s, 79 MB). qc PASS on all 31 checks; v5 checklist PASS. Audio −13.2 LUFS and −1.2 dBTP measured on the mp4. Done 28 Nov 2026, 23:21.
- **Suggested cover: the halving frame** (the red jam inside): `output/2026-11-28/029_jam_donut_1_vs_100_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `029_jam_donut_1_vs_100_cuts_cover.jpg`.
- Variant: **v5_cubes** (the one test video for 1 · 5 · 20 · 50 · 100). Own element: a warm brown background tone.
- Final frames are in `output/previews/029_jam_donut_v5_cubes/final/`: `full_frame0.png`, `full_halving.png`, `full_mid_50heap.png`, `full_finale.png` and `cover.jpg`.
- Scheduled: Mon 30 Nov, YouTube and Instagram only. TikTok gets the 016 avocado re-cut that day instead (29 Nov change); the donut's TikTok post is not scheduled. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 100 Cuts: Jam Donut 🍩
```

**Caption (TikTok and Instagram)**

```
1 jam donut vs 100 cuts 🍩🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #jamdonut #satisfyingvideos
```

**YouTube description**

```
One sugar-coated jam donut, cut 1, 5, 20, 50, then 100 times. 100 cuts makes about 21,000 cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

## #030 Amethyst Geode v6.2 (posts Fri 11 Dec)

- **Video (use this one, 7 Dec): `output/2026-12-07/030_geode_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.1 LUFS, -1.3 dBTP, finished 7 Dec 20:27; v6.2: closer camera, flat halving, rounds 2 to 4 never still, 10K knife smear with dust falling behind it into a low wide heap). qc PASS; v6.2 checklist PASS (30 checks, 0 fails).

- **Cover: the halving** (frame 24): `output/2026-12-07/030_geode_1_vs_10000_cuts_v62_cover_halving.jpg`.

- Title and caption: as the v5 entry below.

- Contact sheet: `output/previews/030_geode_v62/final/contact_sheet.jpg`.
- **Posted Fri 11 Dec (chat Claude 09:50, David home):** YouTube 12pm (on time), Instagram dark about 10am, TikTok bright at 4pm. The look test should count the YouTube post from 12pm.

## #030 Amethyst Geode v6 (backup, not posting unless v6.2 has a problem)

- Video: `output/2026-12-02/030_geode_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.5 dBTP, done 2 Dec 06:40; purple and grey patchy heap, ≈19.3 BILLION). qc PASS; v6 checklist PASS.

- **Cover: the halving** (frame 24): `030_geode_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/030_geode_v6/final/contact_sheet.jpg`. Not posted.

## #030 Amethyst Geode (v5, kept, not posting)

- Video: `output/2026-11-28/030_geode_1_vs_10000_cuts.mp4` (66.0 s, 70 MB). qc PASS; v5 checklist PASS. Audio −12.9 LUFS and −1.2 dBTP measured on the mp4. Done 29 Nov 2026, 01:51.
- **Suggested cover: the halving frame** (purple and white crystal inside): `output/2026-11-28/030_geode_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `030_geode_1_vs_10000_cuts_cover.jpg`.
- Own element: a violet background tone. First video with the new sharp frame 0 (knife resting on the object, no motion blur).
- Final frames are in `output/previews/030_geode_v5/final/`: `full_frame0.png`, `full_halving.png`, `full_mid_50heap.png`, `full_finale.png` and `cover.jpg`.
- Scheduled: Fri 11 Dec (moved from Thu 10 Dec on 8 Dec: the #064 mango took Wed 9 Dec), main post (moved from 1 Dec on 29 Nov). Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Amethyst Geode 💎
```

**Caption (TikTok and Instagram)**

```
1 geode vs 10,000 cuts 💎🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #geode #satisfyingvideos
```

**YouTube description**

```
One amethyst geode, cut 1, 10, 50, 250, then 10,000 times. 10,000 cuts makes about 19.3 billion cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

## #031 Rainbow Layer Cake v6 (posts Fri 4 Dec)

- Video: `output/2026-12-01/031_rainbow_cake_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.3 dBTP). qc PASS; v6 checklist PASS. Done 1 Dec 2026, 23:15. The 10K cake drops into a heap of rainbow patches (≈25.9 BILLION).

- **Cover: the halving** (frame 24): `031_rainbow_cake_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/031_rainbow_cake_v6/final/contact_sheet.jpg`. Not posted.

## #031 Rainbow Layer Cake (v5, kept, not posting)

- Video: `output/2026-11-29/031_rainbow_cake_1_vs_10000_cuts.mp4` (66.0 s, 68 MB). qc PASS; v5 checklist PASS. Audio −12.2 LUFS and −1.2 dBTP measured on the mp4. Done 29 Nov 2026, 22:08.
- **Suggested cover: the halving frame** (the rainbow layers inside the white frosting): `output/2026-11-29/031_rainbow_cake_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `031_rainbow_cake_1_vs_10000_cuts_cover.jpg`.
- Own element: a blush-pink background tone.
- Final frames are in `output/previews/031_rainbow_cake_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Fri 4 Dec, main post (moved from Tue 1 Dec on 30 Nov: the gingerbread took 1 Dec). Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Rainbow Layer Cake 🌈
```

**Caption (TikTok and Instagram)**

```
1 rainbow cake vs 10,000 cuts 🌈🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #rainbowcake #satisfyingvideos
```

**YouTube description**

```
One rainbow layer cake, cut 1, 10, 50, 250, then 10,000 times. 10,000 cuts makes about 25.9 billion cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

## #032 Chocolate Santa (v5)

- Video: `output/2026-11-30/032_chocolate_santa_1_vs_10000_cuts.mp4` (66.0 s, 59 MB). qc PASS; v5 checklist PASS. Done 30 Nov 2026, 07:31.
- **Suggested cover: the halving frame** (the candy-filled inside): `output/2026-11-30/032_chocolate_santa_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `032_chocolate_santa_1_vs_10000_cuts_cover.jpg`.
- Own element: a dark Christmas-green background tone. First video with no particles (hard object); the longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/032_chocolate_santa_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Wed 2 Dec, main post. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Chocolate Santa 🎅
```

**Caption (TikTok and Instagram)**

```
1 chocolate Santa vs 10,000 cuts 🎅🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #chocolatesanta #satisfyingvideos
```

**YouTube description**

```
One hollow chocolate Santa filled with candy, cut 1, 10, 50, 250, then 10,000 times. 10,000 cuts makes about 15.8 billion cubes.

#satisfying #oddlysatisfying #asmr

What should we cut next? 👇
```

## #033 Scotch Egg v6 (posts Thu 3 Dec)

- Video: `output/2026-12-01/033_scotch_egg_1_vs_10000_cuts_v6.mp4` (37.1 s, 36 MB, -12.4 LUFS, -1.3 dBTP). qc PASS; v6 checklist PASS. Done 1 Dec 2026, 21:48. Rounds 1 / 10 / 50 / 250 / 10K; the 10K egg holds 0.3 s, then drops straight down into a patchy orange, brown and white heap (≈18.6 BILLION), and the drop plays backwards into frame 0 for the loop.

- **Cover: the halving** (frame 24): `033_scotch_egg_1_vs_10000_cuts_v6_cover_halving.jpg`. Frame-0 cover: `033_scotch_egg_1_vs_10000_cuts_v6_cover.jpg`.

- Title: 1 Cut vs 10,000 Cuts: Scotch Egg 🥚

- Final frames: `output/previews/033_scotch_egg_v6/final/` (contact sheet, frame 0, halving, the hold, the heap, the last frame).

- Scheduled: Thu 3 Dec, all three platforms. Not posted.

## #033 Scotch Egg, first v6 (`_v6pour`, not posting: replaced by the corrected v6)

- Video: `output/2026-12-01/033_scotch_egg_1_vs_10000_cuts_v6pour.mp4` (33.7 s, 33 MB, -12.7 LUFS, -1.4 dBTP). qc PASS; v6 checklist PASS. Done 1 Dec 2026, 18:58 (renamed `_v6pour` the same evening). Rounds 1 / 10 / 50 / 100 / 10K with the top-down pour, which David replaced; it posts Thu 3 Dec only if the corrected v6 isn't ready by Wed 8pm.
- Title: 1 Cut vs 10,000 Cuts: Scotch Egg 🥚
- Suggested cover: the halving: `033_scotch_egg_1_vs_10000_cuts_v6pour_cover_halving.jpg`. Frame-0 cover: `033_scotch_egg_1_vs_10000_cuts_v6pour_cover.jpg`.
- Caption, hashtags and sound notes: as for the v5 entry below.
- Final frames: `output/previews/033_scotch_egg_v6pour/final/` (frame 0, halving, 50 and 100 heaps, the pour, the finale, contact sheet).

## #033 Scotch Egg (v5)

- Video: `output/2026-11-30/033_scotch_egg_1_vs_10000_cuts.mp4` (66.0 s, 66 MB, -12.2 LUFS, -1.3 dBTP). qc PASS; v5 checklist PASS. Re-rendered 1 Dec 2026, 10:24, with warmer colours (browner meat, orange yolk, less white in the heaps), per chat Claude's note 4; the 30 Nov version is replaced. Same file name. Finale ≈18.6 billion cubes.
- **Suggested cover: the halving frame** (crust, meat, egg white and yolk rings): `output/2026-11-30/033_scotch_egg_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `033_scotch_egg_1_vs_10000_cuts_cover.jpg`.
- Own element: a navy background tone. Crumbs particles; the longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/033_scotch_egg_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Thu 3 Dec, main post. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Scotch Egg 🥚
```

**Caption (TikTok and Instagram)**

```
1 scotch egg vs 10,000 cuts 🥚🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #scotchegg #satisfyingvideos
```

## #034 Gingerbread Man (v5)

- Video: `output/2026-11-30/034_gingerbread_man_1_vs_10000_cuts.mp4` (66.1 s, 59 MB, -12.2 LUFS, -1.2 dBTP). qc PASS; v5 checklist PASS. Done 30 Nov 2026, 12:14. Finale ≈6.2 billion cubes.
- **Suggested cover: frame 0** (the whole iced gingerbread man; it reads better than the halving here): `output/2026-11-30/034_gingerbread_man_1_vs_10000_cuts_cover.jpg`.
- Own element: a deep cranberry background tone. First cookie-cutter shape. The 50 and 250 heaps keep the man's outline, icing and buttons; the finale is speckled brown, white, red and green. Crumbs particles; the longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/034_gingerbread_man_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Tue 1 Dec (moved from Fri 4 Dec, 30 Nov notes). Chat Claude has scheduled it: YouTube and Instagram 9am, TikTok 4pm.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Gingerbread Man 🍪
```

**Caption (TikTok and Instagram)**

```
1 gingerbread man vs 10,000 cuts 🍪🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #gingerbreadman #satisfyingvideos
```

## #035 Pomegranate v6 (posts Sat 5 Dec)

- Video: `output/2026-12-01/035_pomegranate_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.5 dBTP, re-rendered 4 Dec 07:09 so the cut lines keep the red skin in the 250 and 10K rounds; heap in red and cream patches, ≈19.4 BILLION). qc PASS; v6 checklist PASS.

- **Cover: the halving** (frame 24): `035_pomegranate_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/035_pomegranate_v6/final/contact_sheet.jpg`. Not posted.

## #035 Pomegranate (v5, kept, not posting)

- Video: `output/2026-11-30/035_pomegranate_1_vs_10000_cuts.mp4` (66.0 s, 63 MB, -12.9 LUFS, -1.3 dBTP; finale ≈19.4 billion cubes). qc PASS; v5 checklist PASS. Done 30 Nov 2026.
- **Suggested cover: the halving frame** (jewel-red seeds in cream wedges): `output/2026-11-30/035_pomegranate_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `035_pomegranate_1_vs_10000_cuts_cover.jpg`.
- Own element: a dark teal background tone. Juice particles; the heaps stay red and cream. The longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/035_pomegranate_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Sat 5 Dec, main post. Not posted.
- There is no pomegranate emoji, so the title uses 💎 for the jewel seeds. Swap it if you prefer.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Pomegranate 💎
```

**Caption (TikTok and Instagram)**

```
1 pomegranate vs 10,000 cuts 💎🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #pomegranate #satisfyingvideos
```

## #036 Candy Cane v6 (posts Sun 6 Dec)

- Video: `output/2026-12-02/036_candy_cane_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.3 dBTP, re-rendered 4 Dec 09:50 so the cut lines keep the red and white stripes in the 250 and 10K rounds; red and white patchy heap, ≈5.4 BILLION). qc PASS; v6 checklist PASS.

- **Cover: the halving** (frame 24): `036_candy_cane_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/036_candy_cane_v6/final/contact_sheet.jpg`. Not posted.

## #036 Candy Cane (v5, kept, not posting)

- Video: `output/2026-11-30/036_candy_cane_1_vs_10000_cuts.mp4` (66.1 s, 54 MB, -12.2 LUFS, -1.2 dBTP; finale ≈5.4 billion cubes). qc PASS; v5 checklist PASS. Done 30 Nov 2026.
- **Suggested cover: frame 0** (the whole striped cane; it reads better than the halving): `output/2026-11-30/036_candy_cane_1_vs_10000_cuts_cover.jpg`.
- Own element: a deep plum background tone. Second cookie-cutter shape; stripes run through the whole candy, and the 50 heap keeps the J outline. The longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/036_candy_cane_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Sun 6 Dec, main post. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Candy Cane 🍬
```

**Caption (TikTok and Instagram)**

```
1 candy cane vs 10,000 cuts 🍬🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #candycane #satisfyingvideos
```

## #037 Golf Ball v6 (posts Mon 7 Dec)

- Video: `output/2026-12-02/037_golf_ball_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.1 LUFS, -1.2 dBTP, done 2 Dec 03:11; orange, yellow and blue patchy heap, ≈19.4 BILLION). qc PASS; v6 checklist PASS.

- **Cover: the halving** (frame 24): `037_golf_ball_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/037_golf_ball_v6/final/contact_sheet.jpg`. Not posted.

## #037 Golf Ball (v5, kept, not posting)

- Video: `output/2026-11-30/037_golf_ball_1_vs_10000_cuts.mp4` (66.1 s, 64 MB, -12.3 LUFS, -1.4 dBTP; finale ≈19.4 billion cubes). qc PASS; v5 checklist PASS. Done 30 Nov 2026.
- **Suggested cover: the halving frame** (blue, orange and yellow core rings): `output/2026-11-30/037_golf_ball_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `037_golf_ball_1_vs_10000_cuts_cover.jpg`.
- Own element: an olive fairway-green background and board tone. No particles; the heaps stay blue, orange, yellow and white. The longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/037_golf_ball_v5/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Mon 7 Dec, main post. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Golf Ball ⛳
```

**Caption (TikTok and Instagram)**

```
1 golf ball vs 10,000 cuts ⛳🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #golfball #satisfyingvideos
```

## #038 Television v6 (posts Tue 8 Dec)

- Video: `output/2026-12-02/038_television_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.3 dBTP, done 2 Dec 04:36; circuit-green and white patchy heap, ≈34.9 BILLION). qc PASS; v6 checklist PASS.

- **Cover: the halving** (frame 24): `038_television_1_vs_10000_cuts_v6_cover_halving.jpg`.

- Title: as the v5 entry below.

- Contact sheet: `output/previews/038_television_v6/final/contact_sheet.jpg`. Not posted.

## #038 Television (v5, kept, not posting), viewer request

- Video: `output/2026-12-01/038_television_1_vs_10000_cuts.mp4` (66.1 s, 52 MB, -12.9 LUFS, -2.0 dBTP; finale ≈34.9 billion cubes). qc PASS; v5 checklist PASS (including the 30 Nov sound fix: round 1 is the cut plus a soft thud). Done 1 Dec 2026.
- Requested by **usagijuhoonie** on TikTok (reply under the kiwi). No requested-by overlay on the video; credit them in a comment or reply if you like: "You asked, we cut it 📺 thanks @usagijuhoonie".
- **Suggested cover: the halving frame** (both halves still showing static, with the green board and red, yellow and blue wires inside): `output/2026-12-01/038_television_1_vs_10000_cuts_cover_halving.jpg`. The frame-0 cover is also saved: `038_television_1_vs_10000_cuts_cover.jpg`.
- Own element: a burnt-orange background, and the static that keeps flickering on both halves after the cut, then dies with a flash about 1 s later. The hiss stops with the screen. No particles; the heaps and the mound stay green, red, blue, yellow and cream. The longest stretch without visible change is 1.5 s.
- Final frames are in `output/previews/038_television/final/`: `full_frame0.jpg`, `full_halving.jpg`, `full_flash.jpg`, `full_screens_dead.jpg`, `full_mid_50heap.jpg`, `full_finale.jpg` and `cover.jpg`.
- Scheduled: Tue 8 Dec, main post. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Television 📺
```

**Caption (TikTok and Instagram)**

```
1 television vs 10,000 cuts 📺🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #television #satisfyingvideos
```

## Short-length test (1 Dec 2026): 15 to 25 s cuts, not in the calendar

Made from the finished mp4s with `scripts/make_short.py` (no re-render), for chat Claude to slot in. Each is qc PASS (`<name>_qc.txt` next to it): 1080 x 1920, 30 fps, -12.5 LUFS, true peak -1.9 to -3.5 dBTP, counters truthful (every join jumps to a later round; CUTS never goes down inside a round), last frame flows into frame 0. Frame-0 covers are `<name>_cover.jpg`.

### 018 Strawberry short (18.1 s)

- Video: `output/shorts/018_strawberry_short20.mp4`; cover `output/shorts/018_strawberry_short20_cover.jpg`.
- Cut: the halving from frame 0, then the end of the 50 round (CUTS 39 to 50 and the collapse), then the 10K run from CUTS 6,338, the explosion, the mound and the reversed loop back into frame 0.

```
1 Cut vs 10,000 Cuts: Strawberry 🍓 #shorts #satisfying
```

### 035 Pomegranate short (18.1 s)

- Video: `output/shorts/035_pomegranate_short20.mp4`; cover `output/shorts/035_pomegranate_short20_cover.jpg`.
- Cut: the same as the strawberry (halving, 50-round collapse, 10K explosion, mound and loop).

```
1 Cut vs 10,000 Cuts: Pomegranate 💎 #shorts #satisfying
```

### 024 Mango short (16.7 s, v4)

- Video: `output/shorts/024_mango_short20.mp4`; cover `output/shorts/024_mango_short20_cover.jpg`.
- Cut: the first cut lands on frame 2, round 1 to its chunky cubes, then the 250-round collapse (CUTS 164 to 250), then the 1,000 finale (CUTS 663 to 1,000) and the mound. v4 has no built-in loop, so the last 0.5 s dissolves into frame 0 (the old and new counter numbers cross-fade for those 15 frames).
- **Title note:** mango is a v4 video that ends at 1,000 cuts, so the title says 1,000. The pattern you asked for says 10,000, which would not be true for this one.

```
1 Cut vs 1,000 Cuts: Mango 🥭 #shorts #satisfying
```

## #040 Dubai Chocolate v6.2 (posts Sat 12 Dec)

- **v6.2 (use these): `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.1 LUFS, -1.4 dBTP, finished 8 Dec 11:14) and bright `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright.mp4` (finished 16:01). qc PASS; v6.2 checklist PASS (0 fails) on both. The round-1 halves lie flat (the first try on 8 Dec stood them on one edge; see ERRORS.md).
- **YouTube 12pm and Instagram 9am: the BRIGHT file** (look test, day 4). TikTok 4pm: bright.
- Covers: the halving `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_cover_halving.jpg` / `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright_cover_halving.jpg`, or the 10-cut cube heap `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_cover_cubes10.jpg` / `output/2026-12-08/040_dubai_chocolate_1_vs_10000_cuts_v62_bright_cover_cubes10.jpg`. **My pick is the heap**, because the green filling barely shows at the halving. Chat Claude's call.
- Contact sheets: `output/previews/040_dubai_chocolate_v62/final/contact_sheet.jpg` and `output/previews/040_dubai_chocolate_v62_bright/final/contact_sheet.jpg`.
- Backup, v6 (below):
- Video: `output/2026-12-02/040_dubai_chocolate_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.6 dBTP, done 2 Dec 10:06; green pistachio and brown heap, ≈25.0 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-02/040_dubai_chocolate_1_vs_10000_cuts_v6_cover_halving.jpg` (milk chocolate around green pistachio cream with golden strands). Frame-0 cover: `040_dubai_chocolate_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/040_dubai_chocolate_v6/v6stills/`. Contact sheet of the finished video: `output/previews/040_dubai_chocolate_v6/final/contact_sheet.jpg`.
- Scheduled: Sat 12 Dec (moved from Fri 11 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Dubai Chocolate 🍫
```

**Caption (TikTok and Instagram)**

```
1 Dubai chocolate bar vs 10,000 cuts 🍫🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #dubaichocolate #satisfyingvideos
```

## #041 Pizza Slice v6.2 (posts Sun 13 Dec)

- **v6.2 (use these): `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.1 LUFS, -1.5 dBTP, finished 8 Dec 17:37) and bright `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_bright.mp4` (finished 18:57). qc PASS; v6.2 checklist PASS (0 fails) on both; the round-1 halves lie flat.
- **YouTube 12pm and Instagram 9am: the DARK file** (look test, day 5). TikTok 4pm: bright.
- Covers: `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_cover_halving.jpg` and `output/2026-12-08/041_pizza_slice_1_vs_10000_cuts_v62_bright_cover_halving.jpg`. Contact sheets: `output/previews/041_pizza_slice_v62/final/contact_sheet.jpg` and `output/previews/041_pizza_slice_v62_bright/final/contact_sheet.jpg`.
- Backup, v6 (below):

- Video: `output/2026-12-02/041_pizza_slice_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.3 LUFS, -1.4 dBTP, re-rendered 4 Dec 20:34 so the cut lines keep the pepperoni red in the 250 and 10K rounds; cream, red and golden heap, ≈8.0 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-02/041_pizza_slice_1_vs_10000_cuts_v6_cover_halving.jpg` (dough, tomato and pepperoni in the cut face). Frame-0 cover: `041_pizza_slice_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/041_pizza_slice_v6/v6stills/`. Contact sheet of the finished video: `output/previews/041_pizza_slice_v6/final/contact_sheet.jpg`.
- Scheduled: Sun 13 Dec (moved from Sat 12 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Pizza Slice 🍕
```

**Caption (TikTok and Instagram)**

```
1 pepperoni pizza slice vs 10,000 cuts 🍕🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #pizza #satisfyingvideos
```

## #042 Macaron v6 (posts Mon 14 Dec)

- **v6.2 (8 Dec 23:12): `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.0 LUFS, -1.2 dBTP; qc PASS, v6.2 checklist 0 fails). Cover `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_cover_halving.jpg`. Contact sheet `output/previews/042_macaron_v62/final/contact_sheet.jpg` (for chat Claude's review). Bright v6.2: `output/2026-12-08/042_macaron_1_vs_10000_cuts_v62_bright.mp4` (9 Dec 00:43, qc PASS, checklist 0 fails), contact sheet `output/previews/042_macaron_v62_bright/final/contact_sheet.jpg`. The v6 below stays as the backup.
- Video: `output/2026-12-02/042_macaron_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 2 Dec 12:46; pink and cream heap, ≈20.3 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-02/042_macaron_1_vs_10000_cuts_v6_cover_halving.jpg` (pink shell, cream filling, pink shell). Frame-0 cover: `042_macaron_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/042_macaron_v6/v6stills/`. Contact sheet of the finished video: `output/previews/042_macaron_v6/final/contact_sheet.jpg`.
- Scheduled: Mon 14 Dec (moved from Sun 13 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Macaron 🩷
```

**Caption (TikTok and Instagram)**

```
1 pink macaron vs 10,000 cuts 🩷🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #macaron #satisfyingvideos
```

## #043 Game Controller v6 (posts Tue 15 Dec)

- **v6.2 (9 Dec 02:06): `output/2026-12-09/043_controller_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.1 LUFS, -1.2 dBTP; qc PASS, checklist 0 fails; second render, the first had the halves tipped on their edges). Cover `output/2026-12-09/043_controller_1_vs_10000_cuts_v62_cover_halving.jpg`. Contact sheet `output/previews/043_controller_v62/final/contact_sheet.jpg`. Bright v6.2: `output/2026-12-09/043_controller_1_vs_10000_cuts_v62_bright.mp4` (9 Dec 03:26, qc PASS, checklist 0 fails). The v6 below stays as the backup.
- Video: `output/2026-12-02/043_controller_1_vs_10000_cuts_v6.mp4` (37.1 s, -13.1 LUFS, -1.3 dBTP, done 2 Dec 14:06; blue and circuit-green heap, ≈15.6 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-02/043_controller_1_vs_10000_cuts_v6_cover_halving.jpg` (blue shell with a green circuit board inside). Frame-0 cover: `043_controller_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/043_controller_v6/v6stills/`. Contact sheet of the finished video: `output/previews/043_controller_v6/final/contact_sheet.jpg`.
- Scheduled: Tue 15 Dec (moved from Mon 14 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Game Controller 🎮
```

**Caption (TikTok and Instagram)**

```
1 game controller vs 10,000 cuts 🎮🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #gaming #satisfyingvideos
```

## 6pm slot entries (from Tue 15 Dec; YouTube 6pm dark, TikTok 8pm bright)

Written 10 Dec 2026. Every 6pm object is v6.2 (33.8 s). Not posted.

### #065 Orange v6.2 (6pm Tue 15 Dec)

- Video (YouTube 6pm): `output/2026-12-09/065_orange_1_vs_10000_cuts_v62.mp4`; cover (the halving) `output/2026-12-09/065_orange_1_vs_10000_cuts_v62_cover_halving.jpg`.
- Bright (TikTok 8pm): `output/2026-12-09/065_orange_1_vs_10000_cuts_v62_bright.mp4`; cover `output/2026-12-09/065_orange_1_vs_10000_cuts_v62_bright_cover_halving.jpg`.
- Contact sheet: `output/previews/065_orange_v62/final/contact_sheet.jpg`.
- Notes: re-rendered 10 Dec with the deeper heap colour (chat Claude 9 Dec 14:55): orange segments at the halving, an orange 250 heap, a warm tan-orange 10K heap; bright re-render in progress, the old bright file stays until it passes.

**Title**

```
1 Cut vs 10,000 Cuts: Orange 🍊
```

**Caption (TikTok)**

```
1 orange vs 10,000 cuts 🍊🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #orange #satisfyingvideos
```

### #066 Rubik's Cube v6.2 (6pm Wed 16 Dec)

- Video (YouTube 6pm): `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62.mp4`; cover (the halving) `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62_cover_halving.jpg`.
- Bright (TikTok 8pm): `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62_bright.mp4`; cover `output/2026-12-09/066_rubiks_cube_1_vs_10000_cuts_v62_bright_cover_halving.jpg`.
- Contact sheet: `output/previews/066_rubiks_cube_v62/final/contact_sheet.jpg`.
- Notes: coloured stickers on a black core; the 250 heap is the best payoff frame (chat Claude 9 Dec); dark qc flagged 'TAG on screen', a false alarm, finished by hand (ERRORS.md 9 Dec).

**Title**

```
1 Cut vs 10,000 Cuts: Rubik's Cube 🧩
```

**Caption (TikTok)**

```
1 Rubik's cube vs 10,000 cuts 🧩🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #rubikscube #satisfyingvideos
```

### #067 Lemon v6.2 (6pm Thu 17 Dec)

- Video (YouTube 6pm): `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62.mp4`; cover (the halving) `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62_cover_halving.jpg`.
- Bright (TikTok 8pm): `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62_bright.mp4`; cover `output/2026-12-09/067_lemon_1_vs_10000_cuts_v62_bright_cover_halving.jpg`.
- Contact sheet: `output/previews/067_lemon_v62/final/contact_sheet.jpg`.
- Notes: lemon segments at the halving; **re-render with the deeper colour queued** (chat Claude 9 Dec 14:55) after the orange; the old files stay until the new ones pass.

**Title**

```
1 Cut vs 10,000 Cuts: Lemon 🍋
```

**Caption (TikTok)**

```
1 lemon vs 10,000 cuts 🍋🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #lemon #satisfyingvideos
```

### #068 Ice Cream Sandwich v6.2 (6pm Fri 18 Dec)

- Video (YouTube 6pm): `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62.mp4`; cover (the halving) `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62_cover_halving.jpg`.
- Bright (TikTok 8pm): `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62_bright.mp4`; cover `output/2026-12-09/068_ice_cream_sandwich_1_vs_10000_cuts_v62_bright_cover_halving.jpg`.
- Contact sheet: `output/previews/068_ice_cream_sandwich_v62/final/contact_sheet.jpg`.
- Notes: chocolate biscuit and vanilla cream at the halving; the 10K heap reads grey (flagged 9 Dec).

**Title**

```
1 Cut vs 10,000 Cuts: Ice Cream Sandwich 🍦
```

**Caption (TikTok)**

```
1 ice cream sandwich vs 10,000 cuts 🍦🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #icecream #satisfyingvideos
```

### #061 Rainbow Jelly v6.2 (6pm Sat 19 Dec)

- Video (YouTube 6pm): `output/2026-12-09/061_rainbow_jelly_1_vs_10000_cuts_v62.mp4`; cover (the halving) `output/2026-12-09/061_rainbow_jelly_1_vs_10000_cuts_v62_cover_halving.jpg`.
- Bright (TikTok 8pm): `output/2026-12-10/061_rainbow_jelly_1_vs_10000_cuts_v62_bright.mp4`; cover `output/2026-12-10/061_rainbow_jelly_1_vs_10000_cuts_v62_bright_cover_halving.jpg`.
- Contact sheet: `output/previews/061_rainbow_jelly_v62/final/contact_sheet.jpg`.
- Notes: rainbow stripes at the halving, rainbow cubes and 250 heap; the 10K heap blends to olive (flagged 10 Dec).

**Title**

```
1 Cut vs 10,000 Cuts: Rainbow Jelly 🌈
```

**Caption (TikTok)**

```
1 rainbow jelly vs 10,000 cuts 🌈🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #jelly #satisfyingvideos
```

### #070 Tiramisu v6.2 (6pm Sun 20 Dec)

- Notes: **not rendered yet** (queued after the lemon, about 07:30 Thu 10): cream and coffee-sponge stripes, the halves lean back so the stripes face the camera.

**Title**

```
1 Cut vs 10,000 Cuts: Tiramisu ☕
```

**Caption (TikTok)**

```
1 tiramisu vs 10,000 cuts ☕🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #tiramisu #satisfyingvideos
```

---

## #064 Mango v6.2 (posts Wed 9 Dec; viewer request from @itz.zuni_9)

- **Video: `output/2026-12-07/064_mango_1_vs_10000_cuts_v62.mp4`** (33.8 s, -12.7 LUFS, -1.9 dBTP, finished 7 Dec 23:22; v6.2: orange flesh and a flat white stone at the halving, deep orange cubes with a green and red skin edge, low wide orange heap with a green rim, ≈18.1 BILLION). qc PASS; v6.2 checklist PASS (30 checks, 0 fails).
- **Cover: the halving** (frame 24): `output/2026-12-07/064_mango_1_vs_10000_cuts_v62_cover_halving.jpg`. Frame-0 cover: `064_mango_1_vs_10000_cuts_v62_cover.jpg`.
- Bright (TikTok 4pm): `output/2026-12-08/064_mango_1_vs_10000_cuts_v62_bright.mp4`, cover `output/2026-12-08/064_mango_1_vs_10000_cuts_v62_bright_cover_halving.jpg` (finished 8 Dec 07:59; qc PASS, checklist 0 fails). Contact sheet `output/previews/064_mango_v62_bright/final/contact_sheet.jpg`.
- YouTube 12pm and Instagram 9am: the dark file (look test, day 1).
- Contact sheet: `output/previews/064_mango_v62/final/contact_sheet.jpg`. Not posted.
- Scheduled: Wed 9 Dec, main post. **SCHEDULED by chat Claude (8 Dec 19:40):** YouTube 12pm dark, Instagram 9am dark, TikTok 4pm bright. Not posted yet.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Mango 🥭
```

**Caption (TikTok and Instagram)**

```
1 mango vs 10,000 cuts 🥭🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #mango #satisfyingvideos
```

*Optional:* credit the viewer, for example start the caption with "You asked for a mango, @itz.zuni_9 🥭", or reply to their comment with the video.

---

## #039 Giant Gummy Bear v6 (posts Thu 10 Dec)

- **Video (use this one, 7 Dec): `output/2026-12-06/039_gummy_bear_1_vs_10000_cuts_v62.mp4`** (33.8 s, v6.2 from chat Claude's 6 Dec note: closer camera, flat halving, rounds 2 to 4 never still, 10K knife smear with dust falling behind it from the first sweep into a low wide grainy heap, gentle pull back; qc PASS, v6.2 checklist PASS). Cover: the halving `output/2026-12-06/039_gummy_bear_1_vs_10000_cuts_v62_cover_halving.jpg`. Contact sheet: `output/previews/039_gummy_bear_v62/final/contact_sheet.jpg`.
- Previous choice (now the first backup): `output/2026-12-05/039_gummy_bear_1_vs_10000_cuts_v6fall.mp4` (37.3 s, "fall as you cut" test asked by chat Claude 4 Dec: pieces fall away as the knife passes in every round; everything else v6). qc PASS; v6 checklist PASS. Contact sheet: `output/previews/039_gummy_bear_v6fall/final/contact_sheet.jpg`.
- Backup (old v6, hold-then-drop): `output/2026-12-02/039_gummy_bear_1_vs_10000_cuts_v6.mp4` (37.1 s). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/039_gummy_bear_1_vs_10000_cuts_v6fall_cover_halving.jpg` (old v6 cover: `output/2026-12-02/039_gummy_bear_1_vs_10000_cuts_v6_cover_halving.jpg`) (the bear in two halves, stripes showing inside). Frame-0 cover: `039_gummy_bear_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/039_gummy_bear_v6/v6stills/`. Contact sheet of the finished video: `output/previews/039_gummy_bear_v6/final/contact_sheet.jpg`.
- Scheduled: Thu 10 Dec (moved from Wed 9 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Giant Gummy Bear 🧸
```

**Caption (TikTok and Instagram)**

```
1 giant gummy bear vs 10,000 cuts 🧸🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #gummybear #satisfyingvideos
```

## #044 Cheeseburger v6 (posts Wed 16 Dec)

- Video: `output/2026-12-05/044_cheeseburger_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.8 LUFS, -1.4 dBTP, done 5 Dec 06:16; bun, patty, cheese, tomato and lettuce heap, ≈22.0 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/044_cheeseburger_1_vs_10000_cuts_v6_cover_halving.jpg` (the burger in two halves, bun, patty, cheese, tomato and lettuce stripes showing). Frame-0 cover: `044_cheeseburger_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/044_cheeseburger_v6/v6stills/`. Contact sheet of the finished video: `output/previews/044_cheeseburger_v6/final/contact_sheet.jpg`.
- Scheduled: Wed 16 Dec (moved from Tue 15 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Cheeseburger 🍔
```

**Caption (TikTok and Instagram)**

```
1 cheeseburger vs 10,000 cuts 🍔🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #cheeseburger #satisfyingvideos
```

## #045 Lasagna Slice v6 (posts Thu 17 Dec)

- Video: `output/2026-12-05/045_lasagna_slice_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 5 Dec 09:20; pasta, sauce and cheese heap, ≈31.7 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/045_lasagna_slice_1_vs_10000_cuts_v6_cover_halving.jpg` (the slice in two halves, red sauce and cream pasta layers on the cut faces; the outer corners run slightly off the frame edges, the cut faces are fully in view). Frame-0 cover: `045_lasagna_slice_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/045_lasagna_slice_v6/v6stills/`. Contact sheet of the finished video: `output/previews/045_lasagna_slice_v6/final/contact_sheet.jpg`.
- Scheduled: Thu 17 Dec (moved from Wed 16 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Lasagna Slice 🍝
```

**Caption (TikTok and Instagram)**

```
1 lasagna slice vs 10,000 cuts 🍝🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #lasagna #satisfyingvideos
```

## #047 Strawberry Cheesecake v6 (posts Sat 19 Dec)

- Video: `output/2026-12-05/047_strawberry_cheesecake_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.2 LUFS, -1.2 dBTP, done 5 Dec 12:16; strawberry red and cream heap, ≈13.7 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/047_strawberry_cheesecake_1_vs_10000_cuts_v6_cover_halving.jpg` (the slice in two halves, red strawberry top over the cream filling and biscuit base). Frame-0 cover: `047_strawberry_cheesecake_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/047_strawberry_cheesecake_v6/v6stills/`. Contact sheet of the finished video: `output/previews/047_strawberry_cheesecake_v6/final/contact_sheet.jpg`.
- Scheduled: Sat 19 Dec (moved from Fri 18 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Strawberry Cheesecake 🍓
```

**Caption (TikTok and Instagram)**

```
1 strawberry cheesecake vs 10,000 cuts 🍓🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #cheesecake #satisfyingvideos
```

## #048 Present Cake v6 (posts Sun 20 Dec)

- Video: `output/2026-12-05/048_present_cake_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.6 LUFS, -1.4 dBTP, done 5 Dec 16:14; red wrapping outside, rainbow layers inside, rainbow heap ≈35.8 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/048_present_cake_1_vs_10000_cuts_v6_cover_halving.jpg` (the red present in two halves with the rainbow layers inside showing). Frame-0 cover: `048_present_cake_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/048_present_cake_v6/v6stills/`. Contact sheet of the finished video: `output/previews/048_present_cake_v6/final/contact_sheet.jpg`.
- Scheduled: Sun 20 Dec (moved from Sat 19 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Present Cake 🎁
```

**Caption (TikTok and Instagram)**

```
1 present cake vs 10,000 cuts 🎁🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmascake #satisfyingvideos
```

## #054 Christmas Pudding v6 (posts Sat 26 Dec)

- Video: `output/2026-12-05/054_christmas_pudding_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.3 dBTP, done 5 Dec 19:13; dark fruit pudding and white icing heap, ≈19.7 BILLION). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-05/054_christmas_pudding_1_vs_10000_cuts_v6_cover_halving.jpg` (the pudding in two halves, white icing and holly on top, fruit-flecked inside). Frame-0 cover: `054_christmas_pudding_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/054_christmas_pudding_v6/v6stills/`. Contact sheet of the finished video: `output/previews/054_christmas_pudding_v6/final/contact_sheet.jpg`.
- Scheduled: Sat 26 Dec (moved from Fri 25 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Christmas Pudding 🎄
```

**Caption (TikTok and Instagram)**

```
1 christmas pudding vs 10,000 cuts 🎄🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmaspudding #satisfyingvideos
```

## #046 Christmas Tree Cookie v6 (posts Fri 18 Dec)

- Video: `output/2026-12-06/046_tree_cookie_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.3 LUFS, -1.3 dBTP, done 6 Dec 01:38; green icing and gingerbread heap, ≈6.8 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/046_tree_cookie_1_vs_10000_cuts_v6_cover_halving.jpg` (the tree cookie split down the middle, green icing with white garlands and coloured baubles, gingerbread edge). Frame-0 cover: `046_tree_cookie_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/046_tree_cookie_v6/v6stills/`. Contact sheet of the finished video: `output/previews/046_tree_cookie_v6/final/contact_sheet.jpg`.
- Scheduled: Fri 18 Dec (moved from Thu 17 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Christmas Tree Cookie 🎄
```

**Caption (TikTok and Instagram)**

```
1 christmas tree cookie vs 10,000 cuts 🎄🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmascookies #satisfyingvideos
```

## #053 Christmas Stocking Cookie v6 (posts Fri 25 Dec)

- Video: `output/2026-12-06/053_stocking_cookie_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.3 LUFS, -1.4 dBTP, done 6 Dec 04:15; red icing and gingerbread heap, ≈9.4 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/053_stocking_cookie_1_vs_10000_cuts_v6_cover_halving.jpg` (the stocking cookie split down the middle, red icing with a white cuff and holly, gingerbread edge). Frame-0 cover: `053_stocking_cookie_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/053_stocking_cookie_v6/v6stills/`. Contact sheet of the finished video: `output/previews/053_stocking_cookie_v6/final/contact_sheet.jpg`.
- Scheduled: Fri 25 Dec (moved from Thu 24 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Christmas Stocking Cookie 🧦
```

**Caption (TikTok and Instagram)**

```
1 christmas stocking cookie vs 10,000 cuts 🧦🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmascookies #satisfyingvideos
```

## #049 Peppermint Swirl v6 (posts Mon 21 Dec)

- Video: `output/2026-12-06/049_peppermint_swirl_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.3 LUFS, -1.3 dBTP, done 6 Dec 07:49; red and white heap, ≈13.7 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/049_peppermint_swirl_1_vs_10000_cuts_v6_cover_halving.jpg` (the peppermint split in two, the red and white swirl running right through both halves). Frame-0 cover: `049_peppermint_swirl_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/049_peppermint_swirl_v6/v6stills/`. Contact sheet of the finished video: `output/previews/049_peppermint_swirl_v6/final/contact_sheet.jpg`.
- Scheduled: Mon 21 Dec (moved from Sun 20 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Peppermint Swirl 🍬
```

**Caption (TikTok and Instagram)**

```
1 peppermint swirl vs 10,000 cuts 🍬🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #peppermint #satisfyingvideos
```

## #056 Star Cookie v6 (posts Tue 22 Dec)

- Video: `output/2026-12-06/056_star_cookie_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.1 LUFS, -1.2 dBTP, done 6 Dec 10:34; golden sugar-cookie heap, ≈7.0 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/056_star_cookie_1_vs_10000_cuts_v6_cover_halving.jpg` (the star cookie split in two, golden cookie with white piped dots and silver dragées). Frame-0 cover: `056_star_cookie_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/056_star_cookie_v6/v6stills/`. Contact sheet of the finished video: `output/previews/056_star_cookie_v6/final/contact_sheet.jpg`.
- Scheduled: Tue 22 Dec (moved from Mon 21 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Star Cookie ⭐
```

**Caption (TikTok and Instagram)**

```
1 star cookie vs 10,000 cuts ⭐🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmascookies #satisfyingvideos
```

## #051 Chocolate Bauble v6 (posts Wed 23 Dec)

- Video: `output/2026-12-06/051_chocolate_bauble_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.8 LUFS, -1.4 dBTP, done 6 Dec 13:47; chocolate and red heap, ≈19.4 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/051_chocolate_bauble_1_vs_10000_cuts_v6_cover_halving.jpg` (the red bauble split in two: a red and gold shell, milk chocolate, and a white cream centre). Frame-0 cover: `051_chocolate_bauble_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/051_chocolate_bauble_v6/v6stills/`. Contact sheet of the finished video: `output/previews/051_chocolate_bauble_v6/final/contact_sheet.jpg`.
- Scheduled: Wed 23 Dec (moved from Tue 22 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Chocolate Bauble 🎄
```

**Caption (TikTok and Instagram)**

```
1 chocolate bauble vs 10,000 cuts 🎄🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmas #satisfyingvideos
```

## #052 Mince Pie v6 (posts Thu 24 Dec)

- Video: `output/2026-12-06/052_mince_pie_1_vs_10000_cuts_v6.mp4` (37.1 s, -12.4 LUFS, -1.5 dBTP, done 6 Dec 16:57; pastry and fruit-mince heap, ≈19.8 BILLION; end card). qc PASS; v6 checklist PASS.
- **Cover: the halving** (frame 24): `output/2026-12-06/052_mince_pie_1_vs_10000_cuts_v6_cover_halving.jpg` (the mince pie split in two: crumbly pastry, a pastry star on top, and dark fruit mince inside). Frame-0 cover: `052_mince_pie_1_vs_10000_cuts_v6_cover.jpg`.
- Stills (all rounds, for chat Claude): `output/previews/052_mince_pie_v6/v6stills/`. Contact sheet of the finished video: `output/previews/052_mince_pie_v6/final/contact_sheet.jpg`.
- Scheduled: Thu 24 Dec (moved from Wed 23 Dec on 8 Dec: the #064 mango took Wed 9 Dec), all three platforms. Not posted.

**Title (TikTok, Instagram, YouTube)**

```
1 Cut vs 10,000 Cuts: Mince Pie 🥧
```

**Caption (TikTok and Instagram)**

```
1 mince pie vs 10,000 cuts 🥧🔪 wait for the end. What should we cut next? 👇 #satisfying #oddlysatisfying #asmr #christmas #satisfyingvideos
```
