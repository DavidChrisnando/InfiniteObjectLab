# Morning report: 22 Nov 2026

Nothing was posted anywhere. The Mac was kept awake with caffeinate all night.

## Videos

| Video | Status | qc | File |
| --- | --- | --- | --- |
| #002 Kinetic Sand Block vs 1,000 Cuts | **Done** | **PASS, 29/29** (incl. the 2 new tag checks) | `output/2026-11-22/002_kinetic_sand_vs_1000_cuts.mp4` (70.3 s, 52 MB) |
| #003 Chocolate Bar vs 1,000 Cuts | **Done** | **PASS, 29/29** | `output/2026-11-22/003_chocolate_vs_1000_cuts.mp4` (70.3 s, 45 MB) |
| #004 Chalk Block vs 1,000 Cuts | **Skipped: not enough disk space** (previews done) | n/a | not rendered |

Each finished video has two covers next to it: `*_cover.jpg` (frame 1, the brief's cover) and `*_cover_end.jpg` (the final powder pile).

**#002:** the restart stopped it at frame 1,407 of 2,108. Every saved frame was complete, so it resumed from frame 1,408 instead of starting over (saved about 75 minutes).

**#003 chocolate:** previews in `output/previews/003_chocolate/`. The first version read as caramel or terracotta clay (too orange and too light). Fix 1 made it a darker, less orange milk chocolate with a stronger satin sheen, which reads as chocolate at phone size. The cocoa finale is dark brown, matte and has no sparkle.

## Skipped: #004 chalk full render

- A full video needs about **4.4 GB of frames** (measured on #002) plus your 3 GB spare: about **7.5 GB**.
- Free space after #003 was **5.8 GB**. It dropped from 9 GB during the night while the project stayed at about 0.6 GB. The space went **outside the project**: macOS is preparing a system update (snapshot `MSUPrepareUpdate`), which is probably also what restarted the Mac last night. I didn't touch anything outside the project.
- Everything deletable inside the project came to about 0.03 GB, so I skipped the render as your rule says.
- **To render it:** free about 2 GB (or let the macOS update install), then I run one command (below).

## Chalk previews (`output/previews/004_chalk/`)

Two fixes made, per your limit:
1. v1 was washed out (pale foam or ice). Fix 1 gave it a deeper, saturated sky blue.
2. The cut faces looked too smooth. Fix 2 gave them a coarser grain.

Verdict after fix 2:
- **Colour and both piles pass:** the round 3 pile reads as blue chalk cubes, and the finale as blue chalk dust.
- **Cut faces still read a little smooth** (more foam board than powdery chalk), so it's not quite chalk yet.
- **No real dust puff:** landing cubes leave chalk crumbs on the board, but there's no airborne puff. That needs a new effect, which I didn't want to add untested overnight.

## What was deleted

- #002 and #003 frames: automatic cleanup after each video passed qc (about 4.4 GB each, freed again after each video)
- Spare soundtrack.wav files for #002 and #003 (13 MB each), as was done for #001
- #002's first-run log
- Preview leftovers (frames, scene files)

Nothing on the keep list was touched.

## Free disk space now

**5.9 GB.**

## Also new overnight

- **@infiniteobjectlab tag** on every video, just under the CUTS number, plus 2 qc checks for it.
- **`--resume`** for interrupted renders.
- **`scripts/covers.py`** makes the two cover stills.
- **Close-up option for preview stills** (`--stills 112c`).
- **POSTING.md** has captions for #002, #003 and #004.

## For you to decide

1. **Free about 2 GB for #004.** Install the pending macOS update, or clear Spotify's cache (3.5 GB, in Spotify's settings). Then tell me "render #004" (it takes about 2 h 10 min).
2. **The chalk cut faces:** OK as they are, or should I try a dustier, chalkier cut face first? And do you want a real dust puff when cubes land? That's a new effect, about one session of work.
3. **Captions:** your message was cut off after `TikTok and Instagram: "1 [object]`, and video #1's caption isn't saved anywhere in the project. Please check the format in POSTING.md, or paste the full instruction and I'll redo them.

Also: `output/2026-11-21/001_soap_vs_1000_cuts_tag.mp4` (77 MB) was made at 01:15 last night and isn't mentioned in any note. I've kept it, since it may be a tagged version of #001. Tell me if it can go.
