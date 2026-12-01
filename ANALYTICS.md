# Analytics (STRATEGY.md part 4)

Paste the numbers in after each check, one row per video per platform. Claude reads this table for the Sunday review and for the decision rule below.

**Decision rule:** a variant becomes the default when it reaches **70%+ stayed-to-watch** and **60%+ average viewed** on **2 of its 3 videos**.

**Variants:**
- **v4:** the original six rounds, 10 to 1,000 cuts, about 69 s.
- **v4_recut:** a v4 video re-cut with ffmpeg, with the first cut by frame 2, the 10- and 25-cut rounds at 1.5× speed and no idle time, about 61.7 s.
- **v5:** 1 · 10 · 50 · 250 · 10K, the cut in frame 0, hold then collapse, a loop ending, about 66 s.
- **v5_cubes:** 1 · 5 · 20 · 50 · 100, cubes only, about 66–70 s.

| Video | Variant | Platform | Posted time | 24h views | Stayed-to-watch % | Avg view duration | Avg % viewed | Likes | Comments | 72h views |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #001 soap | v4 | | | | | | | | | |
| #003 chocolate | v4 | | | | | | | | | |
| #005 onion | v4 | | | | | | | | | |
| #006 lime | v4 | | | | | | | | | |
| #008 tomato | v4 | | | | | | | | | |
| #009 cucumber | v4 | | | | | | | | | |

## Snapshot Mon 30 Nov 2026, 20:45 Melbourne (chat Claude)

Average view duration on YouTube is watch time divided by views (Studio shows hours only for new Shorts). Lifetime numbers at the time of reading.

| Video | Variant | Platform | Posted | Views | Stayed-to-watch % | Avg view duration | Avg % viewed | Likes | Comments |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #029 jam donut | v5_cubes | YouTube | 30 Nov 9:00 | 1,207 (12 h) | 61.7% | ~25 s (8.3 h) | ~37% | 16 | 1 |
| #028 jawbreaker | v5 | YouTube | 29 Nov 9:00 | 1,322 (36 h) | 55.2% | ~22 s (8.0 h) | ~33% | 9 | 0 |
| #018 strawberry | v5 | YouTube | 28 Nov 11:20 | 2,056 (57 h) | 66.2% | ~27 s (15.7 h) | ~42% | 15 | 1 |
| #024 mango | v4 | YouTube | 27 Nov 23:18 | 1,540 | 69.6% | ~23 s (10.0 h) | ~34% | 17 | 3 |
| #012 watermelon | v4 | YouTube | 27 Nov 1:04 | 1,894 | 66.7% | ~22 s (11.5 h) | ~32% | 15 | |
| #016 avocado (posted file is the 69 s v4 original, not the re-cut) | v4 | TikTok | 30 Nov 16:00 | 188 (5 h) | n/a | 11.1 s | full watch 3.1% | 6 | 0 |
| #028 jawbreaker | v5 | TikTok | 29 Nov 16:00 | 4 | n/a | 4.1 s | full watch 0% | 1 | 1 |
| #018 strawberry | v5 | TikTok | 28 Nov 11:22 | 47 | n/a | 10.9 s | full watch 1.7% | 2 | 1 |

Notes:
- No v4_recut has been posted on YouTube yet: the 29 Nov dragon fruit and 30 Nov coconut 12pm extras are not in Studio.
- No video has reached 70% stayed-to-watch. Best: mango v4 69.6%, then watermelon v4 66.7%, strawberry v5 66.2%, donut v5_cubes 61.7%, jawbreaker v5 55.2%.
- TikTok: most viewers leave at 0:01 to 0:02 on every post.

## Snapshot Tue 1 Dec 2026, about 20:40 Melbourne (chat Claude, nightly)

Lifetime numbers. YouTube average view duration = watch time / views.

| Video | Variant | Platform | Posted | Views | Stayed-to-watch % | Avg view duration | Avg % viewed | Likes | Comments |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #034 gingerbread man | v5 | YouTube | 1 Dec 9:00 | 630 (12 h, flat since ~10 am) | 69.9% | ~26 s (4.6 h) | ~40% | 7 | 0 |
| #029 jam donut | v5_cubes | YouTube | 30 Nov 9:00 | 1,494 (36 h) | 63.8% | ~25 s (10.5 h) | ~38% | 18 | 1 |
| #028 jawbreaker | v5 | YouTube | 29 Nov 9:00 | 1,347 (60 h) | 55.2% | ~22 s (8.1 h) | ~33% | 9 | 0 |
| #034 gingerbread man | v5 | TikTok | 1 Dec 16:00 | 1 | n/a | 1.2 s | full watch 0% | 0 | 0 |
| #016 avocado (v4 original) | v4 | TikTok | 30 Nov 16:00 | 211 | n/a | 10.9 s | full watch 2.7% | 6 | 0 |
| #028 jawbreaker | v5 | TikTok | 29 Nov 16:00 | 4 | n/a | 3.6 s | full watch 0% | 1 | 1 |

Notes:
- Still no v4_recut on YouTube: the 12pm extras have never been uploaded (Studio Videos tab is empty, Shorts tab has no re-cuts).
- Gingerbread is the closest yet to 70% stayed (69.9%) but got only ~630 views before the feed stopped pushing it.
- TikTok: gingerbread 1 view and jawbreaker 4 views after hours on For You; only the avocado got distribution (99.6% For You). Most viewers leave at 0:01 to 0:02.
- Wed 2 Dec chocolate Santa is already scheduled on YouTube (9am) and TikTok (4pm).
