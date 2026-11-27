# Channel strategy v5 (from 28 Nov 2026)

Your brief of 27–28 Nov 2026. Template v4 (six rounds, 10 to 1,000 cuts) keeps working alongside it.

## Why

- Our Shorts stall at about 1k views.
- Stayed-to-watch is 63–67%; the target is 70%+.
- Viewers watch about 20 s of 69 s (about 30%). Retention halves in the first 15 s, during the slow early rounds.
- The top channels run the same ~72 s length (Cut Count lime 13M, InfiniteSlice chicken 9.1M), so length isn't the problem. Pacing, payoff timing and the missing twist are.
- Past about 100–150 cuts, the cubes are smaller than a pixel on a phone, so the higher rounds all look like the same dust. **Every round must look visibly different.**

## Part 1: template v5 (a new template; v4 keeps working)

1. **Frame 0 is the first cut already happening.** The knife is moving with motion blur and CUTS reads 1 within the first 3 frames. No static opening.
2. **Hold, then collapse.** During a round the object keeps its shape while the knife scores visible cut lines into it, and CUBES stays 0. At the end of the round the whole object collapses into cubes in one burst, with a crumble sound, and CUBES jumps to the count. A fresh, whole object then appears for the next round.
3. **Rounds and timing**, 66–70 s in total so it stays over 60 s for TikTok:

   | Round | Cuts | Time | What it shows |
   | --- | --- | --- | --- |
   | 1 | 1 | 0–3 s | The cut happens in frame 0 and splits the object in half, showing the cross-section at once. This is the hook. |
   | 2 | 10 | 3–10 s | Big chunks |
   | 3 | 50 | 10–24 s | Clearly readable cubes. This round gets the most screen time. |
   | 4 | 250 | 24–38 s | Fine cubes |
   | 5 | 10,000 | 38–62 s | The finale has to look different from 250, not just finer dust. The object holds its shape like kinetic sand while it's sliced, then slumps and flows into a heap. CUBES climbs into the billions, calculated properly from the cuts per axis. |
   | Loop | | 62–66 s | The heap reassembles into the whole object, and the last frame matches frame 0 exactly so the replay is seamless. A subtle reverse-crunch sound. |

   There are never more than 8–10 s without a payoff.
4. **Round tracker:** a small row under the CUTS counter reading 1 · 10 · 50 · 250 · 10K, with the current round highlighted. It uses the same font and colours as the counters.
5. **Keep** the approved spotlight lighting, the screen-sized pool, no knife shadow before the first cut, and the current cut sounds (the v4 chop, slice_only). **Add** one collapse sound per round.
6. **Optional overlay:** "requested by @handle" in small text under @infiniteobjectlab. It comes from a recipe field and is hidden when the field is empty.
7. **Feasibility check only (don't build yet):** a 1–2 s macro push-in during the 250 round, showing the dust is still tiny cubes. Report the render cost before adding it.
8. **Test variant "v5_cubes":** rounds of 1 · 5 · 20 · 50 · 100, all with clearly readable cubes and no dust. Same structure (the cut in frame 0, hold then collapse, a round tracker with those labels, the loop ending), 66–70 s in total. It's used for one video only, to compare with v5.
9. **Pilot v5 on the strawberry** with the v2d model. Stop the old-template strawberry render if it's still running: the strawberry is the first v5 video, requested by a viewer (recipe field requested_by = TBC; you'll give me the handle). Show previews first: frame 0, the 1-cut halving, the round 1 collapse, the 50-cut cubes, the 10,000 sand finale and the loop seam. **No full render until you approve.**

## Part 2: re-cut the backlog (no re-render)

Every finished, unposted video gets a re-cut made from its existing MP4 with ffmpeg:

- 011 egg, 013 green apple, 014 carrot, 015 lemon, 016 avocado, 017 swiss cheese, 019 peach
- 020 butter, 021 banana, 022 dragon fruit, 023 coconut, 025 sushi roll, 026 bread loaf, 027 layer cake

For each re-cut:

- Trim the start so the first cut lands within frames 0–3.
- Speed up the 10- and 25-cut rounds by 1.5× and remove any idle time between rounds.
- Keep the total length over 61 s.
- Keep the audio in sync with the cuts (rebuild it with the remix script if needed).
- Save it as `NNN_<object>_vs_1000_cuts_recut.mp4` next to the original. Never overwrite the originals.
- Run qc on each and list the new lengths.

The re-cuts run while the Mac would otherwise be idle and never block the strawberry previews.

## Part 3: the new object queue (v5 only, after the strawberry pilot is approved)

Priorities: food with a surprise inside, Christmas-season food and viewer requests. Avoid plain fruit already done by Cut Count or InfiniteSlice unless there's a twist.

The starting list, in order:

1. rainbow-layer jawbreaker
2. jam-filled glazed donut
3. hollow chocolate Santa
4. scotch egg
5. gingerbread man
6. lasagna slice
7. Christmas pudding
8. geode rock with crystals inside

One of the first three is the v5_cubes test. Each gets a frame 0 and a cross-section realism preview before rendering, as usual.

Each video has at least one element of its own (board surface, knife style or background tone), so the channel doesn't read as one template mass-produced. The counters, spotlight and branding stay the same.

## Part 4: testing workflow

1. Every recipe gets a "variant" field (v4, v4_recut, v5, v5_cubes). ANALYTICS.md holds the numbers you paste in after each check.
2. POSTING.md gets a suggested title and caption for each video:
   - v5 title: "1 Cut vs 10,000 Cuts: <Object> <emoji>"
   - v5_cubes title: "1 Cut vs 100 Cuts: <Object> <emoji>"
   - Hashtags: #satisfying #oddlysatisfying #asmr
   - Captions end with "What should we cut next? 👇"
3. **Decision rule:** a variant becomes the default when it reaches 70%+ stayed-to-watch **and** 60%+ average viewed on 2 of its 3 videos.

## Standing rules

- Never post anything.
- One render at a time.
- Keep the charger plugged in.
