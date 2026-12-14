# Errors

Problems we hit and how we fixed them. Newest at the bottom.

| Date | Problem | Fix |
| --- | --- | --- |
| 2026-11-20 | First preview: object small and off-centre, pink looked white, 2 mm gaps invisible | Camera moved closer, lights dimmed (key 14→8 W), layout kept centred, gap raised to 4 mm for the newest cut. |
| 2026-11-20 | Pile planner put slices 1.5 m away | The landing search let a slice jump past the previous one. Fixed by starting the search from the previous slice's position. |
| 2026-11-20 | Render washed out to white after "brighter" lighting | World light and exposure too high; lowered (world 0.6 → 0.25, exposure 0.3 → 0, key light 16 → 9 W). |
| 2026-11-20 | Blade looked black | It was reflecting a near-black lower sky; changed the lower sky to warm mid-tone. |
| 2026-11-20 | Settled pile only showed pink | Only a thin top strip of each leaning slice is visible, which was all pink shell. Fixed with a steeper lean (62°), a thinner shell, and a camera turned more to the front. |

## 21 Nov 2026: qc failed both 1-minute test videos: "frozen" ending
- **What happened:** the last 149 frames (5 s) were identical: the pile had settled and the camera finished its pull-back about 1 s into the reveal, so nothing moved. A still picture looks like a stalled video.
- **Fix:** the camera keeps drifting slowly back (12% farther by the end) through the whole reveal (`produce.py`, recipe key `camera.reveal_drift`). The test #0002 preview passes: longest identical run 0 frames.

## 21 Nov 2026: Collapse force fields seemed to do nothing
- **What happened:** wind and turbulence fields had no effect on the falling cubes, and velocity handed from an animated cube to a physics cube was lost.
- **Fix:** the collapse is simulated in the main scene (fields don't act in a separate scene), field strengths are multiplied by 30 (they act about 30 times weaker than set), and cubes start slightly tilted and loosened so the middle of the stack collapses too.

## 21 Nov 2026: Counter zero looked like "θ"
- **What happened:** Blender's monospaced font draws 0 with a dot inside.
- **Fix:** the counter numbers use Inter, the same font as the labels.

## 21 Nov 2026: powder.py crashed on the Random Value node
- **What happened:** `NodeSocketInt.default_value expected an int type`. The node keeps hidden sockets for every data type, so picking sockets by number (or by name alone) can pick a hidden one.
- **Fix:** `_sock()` picks the visible socket with that name.

## 21 Nov 2026: Renders took 8.85 s per frame, twice the expected time
- **What happened:** the render itself took about 4.1 s; saving each PNG frame at compression level 90 took another 4.4 s.
- **Fix:** compression 15 (`rounds.py`, `render.py`). Frames are deleted after export, so their size barely matters. Also 24 samples instead of 32 (no visible difference).

## 21 Nov 2026: Zigzag seam on the side of the bar (round 2)
- **What happened:** a cut plane ran exactly through a row of the bar mesh's own vertices (half-way up), which made broken cap faces that showed as a white zigzag on the skin.
- **Fix:** every cut plane is nudged 2 micrometres off its exact position (`build_pieces`).

## 21 Nov 2026: Knife swept across the bar while turning between passes
- **What happened:** going from the horizontal pass to the cross pass, the 13 cm blade rotated next to the bar and passed over it.
- **Fix:** the knife first moves 8 cm in front of the bar, turns upright there, then moves over.

## 21 Nov 2026: Falling cubes spread out of frame
- **What happened:** rounded end pieces rolled away and the pile spread about 20 cm.
- **Fix:** friction 1.0, no bounce, more damping; all rows tip toward the pile; the camera is 20 cm wide and aimed 1.5 cm right.

## 21 Nov 2026: Round 2's heap was a flat carpet of cubes
- **What happened:** the heap was one or two cubes deep and spread to the frame edges (median height 3.6 mm).
- **Fix:** more physics steps per frame (40 for round 2, 20 for round 3), friction 3, and rows tipped only just past their balance point. Seven variants were measured; the finer steps made the biggest difference.

## 21 Nov 2026: A pull-to-the-middle force threw cubes metres away
- **What happened:** a continuous force field set with the old "30x weaker" correction (which was measured for short bursts) was far too strong; at gentle strengths without it, it did nothing measurable.
- **Fix:** removed; the heap is kept tight by the physics settings above instead.

## 21 Nov 2026: Setting a geometry-nodes modifier input from Python failed in Blender 5.3
- **What happened:** `modifier["Socket_N"] = value` gave "id properties not supported for this type".
- **Fix:** a Value node inside the node group, set per frame (`GrainSize` in `powder.scatter_grains`).

## 21 Nov 2026: Falling powder grains showed as a green blotch
- **What happened:** grains coloured by where they sat in the bar were mostly mint (the core), against a pink heap.
- **Fix:** falling grains use the same pink-heavy mix as the heap.

## 21 Nov 2026: Saved physics would never have been reused
- **What happened:** the cache name included a fingerprint of every cube's corners, but Blender lists a cut cube's corners in a different order on each run (same shape), so the name changed every time.
- **Fix:** corners are sorted before the fingerprint is made, and the key now only covers what the physics sees (cross-cut timing from the first cross cut, cube shapes, physics settings). The three saved simulations were renamed and load again.

## 21 Nov 2026: qc crashed saving its JSON report
- **What happened:** after every check passed, saving `qc_report.json` failed with "Object of type bool is not JSON serializable" (numpy true/false), so the frames were not deleted automatically.
- **Fix:** check results are turned into plain true/false before saving.

## 21 Nov 2026: Test clip crashed while mixing the sound
- **What happened:** chops spread over the last sweep fell just after the clip's last frame, past the end of the sound buffer ("operands could not be broadcast").
- **Fix:** chops outside the video are skipped. The sound check also takes the clip's frame range, so it works on a clip from the middle of a round.

## 21 Nov 2026: remix read the same frame back 2,108 times
- **What happened:** frames read back from the new MP4 for the frozen-frame check were rendered with frame_set on a scene that was not active, so every image was frame 1 and the check failed.
- **Fix:** they are read back with one animation render of that scene.

## 22 Nov 2026: First flat stroke of slow rounds finished a frame early
- **What happened:** in round 1, the knife-and-plan check failed ("first difference near frame 57"). The slide-in eased out into the first flat stroke, so the edge left the soap one frame before the cut's frame.
- **Fix:** the first flat stroke now speeds up into the cut (ease-in), like every other stroke.

## 22 Nov 2026: Knife-height check false alarms at the bar's curved edges
- **What happened:** the new check flagged the blade's tip arriving beside the rounded end, and a blade cutting right at the back edge, where the top curves down.
- **Fix:** it flags floating only when the knife's lowest point is above the soap over the top area (within 3 mm of full height), and a flat blade only above the top face (within 1.5 mm).

## 22 Nov 2026: Mac restarted during the #002 full render
- **What happened:** the render stopped after frame 1,407 of 2,108 ("command terminated abnormally" in run.log). All 1,407 saved frames were complete; frame 1,408 had not been written.
- **Fix:** new `--resume` option (rounds.py and produce.py) keeps complete frames and renders the rest; the render now runs under `caffeinate`.

## 22 Nov 2026: tag qc check read back black frames
- **What happened:** the new "TAG on screen" check rendered single frames from the qc scene after the finish render, and got all-black images (same Blender quirk as the remix frame_set problem above).
- **Fix:** the check reads frames back in a scene of its own with one-frame animation renders, like remix.py.

## 22 Nov 2026: not enough disk for #004 chalk
- **What happened:** free space fell from 9 GB to 5.8 GB during the #003 render, while the project stayed at about 0.6 GB (macOS update snapshot `MSUPrepareUpdate`, outside the project). A full video needs about 4.4 GB of frames plus 3 GB spare.
- **Fix:** none tonight. The #004 render was skipped per the disk rule. Freeing about 2 GB (installing the macOS update, or clearing Spotify's cache) unblocks it.

## 23 Nov 2026: onion preview crashed at the powder round
- **What happened:** at 12:42 AM the 005_onion stills run stopped while setting up round 5: `powder.py` line 125, `shell, cream, mint = _layer_colors(recipe)`, "too many values to unpack (expected 3)". The onion's inside has 22 rings (in 3 colours); the powder code assumed exactly 3 layers. Rounds 1 to 4's physics had already finished and was cached, so nothing was lost but the stills.
- **Fix:** `_layer_colors` takes the distinct inside colours from the outside in; with more than 3 it keeps the outermost plus the two that fill most of the inside (by volume), with fewer it repeats the last. A recipe can also set `material.powder_colors`. Every recipe checked: all others give exactly the same colours as before; the onion gets skin, purple edge, pale flesh (its shares 12/28/60 were written for that order).

## 23 Nov 2026: lime's knife missed 63 flat cuts (cut count 1,372 of 1,435)
- **What happened:** the lime preview's pre-render check reported "knife completes 1372 cuts; the plan has 1435". All misses were flat (horizontal) cuts in rounds 2 to 6. Between flat strokes the knife backs into the object only as far as keeps its 36 mm blade body inside; near the top and bottom of a round object the slice is narrower than that, so the "back" position landed in FRONT of the "out" position, the stroke ran backwards and the counter (which reads the knife's movement) missed it. Soap and chocolate are wide enough that it never happened (their counts were exact).
- **Fix:** every flat stroke now moves at least 2 mm forward (`rounds.py` y_back); on a narrow slice the blade's back pokes out behind, as a real one would. The chocolate's knife moves are unchanged.
- Also: a test clip's knife-height check flagged the lime's round 1 lengthwise strokes for lifting between cuts, which the full video's check rightly allows (only the very fast rounds keep the edge on the top). The clip check now follows the same rule.

## 23 Nov 2026: remix qc crashed on the tag check
- **What happened:** re-mixing #002 with the flat-cut sound options crashed in qc: the tag pixel check compared a full-size read-back with the remix's 10%-size check frames. The MP4s were fine.
- **Fix:** on a remix (picture reused) the tag check shows SKIP, like the knife and powder checks.

## 23 Nov 2026: project files moved to iCloud ("dataless"), git and reads stalled
- **What happened:** ~/Documents is synced to iCloud Drive (Desktop & Documents), with macOS storage optimisation on. With the disk nearly full and a big iCloud upload running, macOS replaced over 1,000 project files with cloud placeholders (`ls -lO` shows `compressed,dataless`): physics caches, sounds, scripts, previews, finished MP4s and `.git/objects`, even a recipe a minute after it was saved. Reading one waits for iCloud to download it, so `git diff` hung for about 5 minutes. Nothing was lost (only uploaded files are replaced).
- **Fix (for now):** renders write their frames to `~/IOL_render` (not synced) and only the finished MP4 and reports come back into the project (`scripts/full_render.sh`, `scripts/previews.sh`). Otherwise about 3.8 GB of frames per video would be uploaded and could be moved to the cloud before the encoder reads them.
- **Real fix (your call):** keep the project out of iCloud. Either move it to a folder that isn't synced (e.g. `~/InfiniteObjectLab`; the scripts' paths would then be updated), or turn off "Optimize Mac Storage" (System Settings → Apple Account → iCloud → Drive).
- **Side effect:** deleting the 18 unused physics caches (317 MB) freed no space on the Mac, because they were already cloud-only.
- **Resolved 24 Nov 2026:** the project moved to `~/InfiniteObjectLab` (not synced). During the move `brctl download` could not get the folder fully local: macOS evicted files again as fast as it downloaded them, and iCloud served **older versions** of 4 files (ERRORS.md, POSTING.md, the tomato recipe in the copy; PROGRESS.md in the original). The copy was checked against Git instead (`git status` clean after restoring those files from the last commit, `git fsck` OK) and every untracked file was matched by checksum. Lesson: never keep the project (or any Git repo) in an iCloud-synced folder.

## 24 Nov 2026, 03:35: the project folder was moved to the Desktop (iCloud-synced) during the tomato render
- **What happened:** `~/InfiniteObjectLab` turned up at `~/Desktop/InfiniteObjectLab` (cause unknown: nothing in this session moved it). The Desktop is synced to iCloud like Documents. The running tomato render kept its open files but wrote new frames to the fixed path `~/InfiniteObjectLab/...`, so Blender re-created an almost empty `~/InfiniteObjectLab/output/...` and the frames were split (1 to 414 on the Desktop, 415 on in the new folder).
- **Fix:** the empty folder was renamed, the project moved back to `~/InfiniteObjectLab` (same disk: an instant rename), the split frames merged (1 to 479 complete, none missing), the empty folder removed. Git was clean at the last commit and no file had been made cloud-only. The render carried on without stopping.
- **Rule:** the project stays in `~/InfiniteObjectLab` (DECISIONS.md, 24 Nov). Don't drag it onto the Desktop or into Documents.

## 24 Nov 2026, 13:21: the project folder moved again, to ~/Downloads
- **What happened:** after the morning report (nothing running), `~/InfiniteObjectLab` turned up at `~/Downloads/InfiniteObjectLab` (cause unknown again; nothing in Claude's session moved it). Downloads isn't iCloud-synced; no file was cloud-only and git was clean.
- **Fix:** moved back with an instant rename (`mv ~/Downloads/InfiniteObjectLab ~/InfiniteObjectLab`); git status and fsck OK.
- **Rule:** if a command says the project folder doesn't exist, look in ~/Desktop and ~/Downloads (`mdfind -name InfiniteObjectLab`) and move it back before anything else.

## 24 Nov 2026, 21:36 to 25 Nov 01:07: the Mac hibernated on battery during the watermelon render
- **What happened:** the charger wasn't connected; the battery ran down and macOS hibernated (woken at 01:07 by the trackpad, battery 1%). caffeinate can't prevent this. The render paused at about frame 1,330 and carried on after waking, with no frames lost. MORNING.md was written late because of it.
- **Rule:** keep the Mac on its charger during renders. Check with `pmset -g batt` ("AC Power").
- **Also 24 Nov, 13:35:** the project folder turned up in `~/Documents` (iCloud-synced) a third time; moved back to `~/InfiniteObjectLab` before any render.


## 28 Nov 2026: v5 strawberry full render, qc "TAG on screen" FAIL (fixed, not a video fault)

- **What happened:** qc looked for @infiniteobjectlab at the v4 position (y = 378). v5 puts the round tracker there and moves the tag to y = 440. The preview-size runs skip this check, so it only showed on the full render.
- **Fix:** `qc_rounds.py` reads the tag's real position. I re-rendered the 3 compared frames (1, 991, 1981) and compared them with the finished MP4 at y = 440: PASS (about 4,000 changed pixels in the tag area, 0–1 below it). Then I finished the video the same way `full_render.sh` does.

## 28 Nov 2026: donut preview failed the mp4 loudness check (fixed)

- **What happened:** to get the peak under −1 dBTP, the delivery trim lowered the audio 2.15 dB, which left −15.3 LUFS (needs −14 to −11).
- **Fix:** a 15 kHz high-cut before AAC instead of a volume trim (see DECISIONS.md, 28 Nov). The donut preview re-measured at −13.2 LUFS and −1.2 dBTP, qc PASS.
- **Also:** a still at frame 1981 crashed the stills run (StopIteration). The last frame of a 66 s video is 1980. Frames up to 1975 were saved; nothing else was affected.

## 28 Nov 2026: donut finale jam not as bold as the 50 heap (waiting for your call)

- Measured as the share of bold red in the reddest 300-pixel patch: 50 heap 76%; finale v3b 52%, v3c 63%, v3d 39%.
- v3c pushes the dough above the jam out past its edge, and is kept. v3d also pushed out the dough beside the jam: the jam spread and the dough fell back over it, so it was reverted.
- Side by side: `output/previews/029_jam_donut_v5_cubes/finale_compare_50heap_v3c_v3d.png`.
- Full render not started: the brief asked for "at least as good as the 50 heap".

## 1 Dec 2026: #038 television full render failed the mp4 loudness check (fixed)

- **What happened:** the mix was right before encoding (-15.1 LUFS), but the TV's bright plastic-and-glass crunch made AAC overshoot. `fit_delivered` needed a 3.6 dB peak trim on top of the 15 kHz high-cut, which left the mp4 at -14.6 LUFS (needs -14 to -11). Everything else passed.
- **Fix (try 1):** re-encoded only the audio from the saved soundtrack (picture copied): a 12 kHz high-cut plus a 1.5 dB peak trim gave -12.9 LUFS and -2.0 dBTP. Full qc re-run on the new mp4 (`qc_remix.py`): PASS; v5 checklist PASS.
- **Template:** `audio_mix.fit_delivered` now tries the 15 kHz cut alone, then 12 kHz alone, and searches any extra trim at 12 kHz. Phone speakers barely play above 12 kHz.


## 2 Dec 2026: #040 Dubai chocolate and #042 macaron stills self-check
- **Dubai chocolate:** the cut face read pale yellow, and the kataifi strands were too thin to see. Try 1 (deeper green, strands 1.4 mm, share 0.6) made the strands cover the face, so it read beige. Try 2 (strands 0.9 mm, share 0.22, darker gold) reads green with golden strands. Kept.
- **Macaron:** it read as a pink bun with a thin white line. Try 1 gave the filling 7.6 mm and macaron proportions (3.0 cm tall), but the inside shell washed out under the top light. Try 2 (inside shell 0.62/0.16/0.24) reads as pink shell, cream filling, pink shell. Kept.
- Also: `stills_v6.sh` first ran without `--rounds 1,2,3,4,5` (rounds.py defaults to rounds 1 and 2), so it only saved 4 stills; fixed and rerun.

## 2 Dec 2026, 22:30: bright TikTok versions, faint tracker and tag
- **What happened:** the first bright cake (`031_…_v6_bright.mp4`) passed qc and the checklist, but its contact sheet showed the tracker labels (1 · 10 · 50 · 250 · 10K) and @infiniteobjectlab, in white at 55 to 65%, almost invisible on the light wall.
- **Fix (try 1):** recipe key `overlay_light_bg` draws the tracker's unlit labels and the tag in dark warm grey with no shadow. The current round stays mint. Tested by drawing the counter over the bright cake's own frames: `output/previews/031_rainbow_cake_v6_bright/overlay_test/compare.jpg`. All 11 bright recipes have it, and the cake is being re-rendered.
- **Side note:** `cleanup.py` deletes test folders under `output/tests/` with the same recipe after a full render, as designed. Keep test sheets in `output/previews/` instead.
- **3 Dec 03:18, try 2 of the cake:** qc failed one check, "TAG settings: wrong: opacity, shadow", because qc still expected the white tag with a shadow. Every other check passed. qc now accepts the dark grey tag without a shadow on bright versions (`qc_rounds.py`). The cake renders once more after the chain finishes; the other 10 already get the fixed qc. Its first bright file (faint text, PASS) stays as a fallback.

## 3 Dec 2026, 08:20: television loop seam (v6) (fixed)
- **What happened:** the bright TV failed v6 checklist 7b, the loop seam: a 7.4 jump against a limit of 6.4. The screen's static is meant to come back on for the last 8 frames so the loop joins frame 1. Its `back_from`/`end` were still v5's 1975/1982, but the v6 video ends at frame 1114, so the static never came back. The dark v6 TV has the same flaw; it only just passed (5.3 against 6.6) because the dark room hides more of the pop.
- **Fix (try 1):** `back_from` 1107 and `end` 1114 in both TV v6 recipes. After the bright chain, the bright TV and then the dark TV are re-rendered; each replaces its file only on PASS. `to_v6.py` doesn't rescale screen frames, so check this when another object with a screen gets a v6.
- **Result:** the bright TV re-render (18:24) passes: seam 5.61 against 6.41, and the static is back on the last frame. The dark TV re-render (19:47) passes too: seam 4.81 (was 5.30), v6 checklist 0 fails; it replaced the old file and its halving cover was remade.

## 3 Dec 2026, 23:50: #040 Dubai chocolate goes solid pistachio in the 250 and 10K rounds (two tries, not fixed)
- **What happened (chat Claude's note):** from the 250 round the bar's outside turns solid pistachio green instead of milk-chocolate brown. The score lines are thinner than a pixel and blend into the surface, and pistachio is about 8 times brighter than the chocolate, so even partial line cover reads as green.
- **Try 1** (line width 1.3, 10K band 0.3, inside green): the top was still solid green in the 250 round.
- **Try 2** (width 0.8, band 0.25, dark green lines [0.06, 0.17, 0.02]): the 250 round went olive-khaki instead of green (still not brown), and the 10K hold was solid speckled green on top, the same as before. Stills: `output/previews/040_dubai_chocolate_v6{,_bright}/try1|try2/`.
- **Decision:** two tries, so the dark v6 file stays as it is and the recipe is back to its original lines. The bright version is still re-rendered, for the teal text and the brighter pistachio chat Claude asked for (bright green, not olive), with the original lines.
- **Likely cause, for a later fix:** in the 10K round the fine band draws the inside colour across the whole top, whatever the line colour. A real fix needs the 10K band to blend toward the skin colour (like "outer") rather than turning it off. Not tried, because of the two-try rule.

## 4 Dec 2026, 11:30: #050 Swiss roll fails the frame-0 rule (two preview rounds, swapped out)
- **Preview 1** (camera turned 30° so the spiral end faces the camera): it stopped before rendering. On 14 cross cuts the knife went partly out of shot, because the camera was turned too far for the knife's path.
- **Preview 2** (turned 18°, pulling back to 20 cm): the knife stayed in shot, but frame 0 failed LOOK check 3e. From outside it's a plain beige log that could be a cork or a sponge. The spiral shows only once it's cut, and at 18° the end faces away from the camera. Stills: `output/previews/050_swiss_roll_v6{,_bright}/preview2/`.
- **Decision:** two rounds used, so it isn't rendered. Mon 21 Dec gets **#056 star cookie** instead: the cookie-cutter family, which is reliable and our best for watch time. The snow globe, the listed first swap, was passed over because glass doesn't render reliably here.
- **For a later fix:** the spiral end has to face the camera, but the knife's path needs the roll lying across the frame. A short, fat roll standing on its end (spiral on top, cut like the peppermint) would show the spiral on frame 0. The skin also needs to be a darker baked brown.

## 6 Dec 2026, 00:30: #063 honeycomb fails the frame-0 rule (two preview rounds, swapped out)
- **Preview 1** (a diamond grid of cells): it read as a checkered orange box with pale cut faces.
- **Preview 2** (8 mm cells with thin wax walls, deep amber eyes, darker honey inside): it still read as an orange checkered box. The halves were plain amber with no cells, because the inside has no cell pattern. Stills: `output/previews/063_honeycomb_v6{,_bright}/p1/` and `output/previews/063_honeycomb_v6/p2/`.
- **Decision:** two rounds used, so it isn't rendered. Sat 2 Jan gets **#063 croissant** (chat Claude's backup 1), built 6 Dec in scripts/new_batch2.py.
- **For a later fix:** honeycomb needs real hexagon cells, both on top and right through the inside (a hexagon pattern in materials.py, not the diamonds), and probably a glossy see-through amber.

## 8 Dec 2026: Dubai chocolate v6.2 halves stood on one edge (round 1)
- What happened: the v6.2 dark render passed qc and the checklist, but at the halving both bar halves leaned back about 40 degrees and stood propped on one edge, which looked like hovering. That breaks chat Claude's 6 Dec rule (bars and slices: halves stay flat and slide apart).
- Cause: rounds.py treats an object as flat only when its height is under 35% of its width. The bar is 55%, so it got the lean meant for round objects, which rest on a curved back.
- Fix: `"halves_flat": true` in round 1 for box and wedge shapes (rounded_box, pizza_slice), set by make_v62.py and added to the existing v6.2 recipes (040, 041, 045, 047, 048, 057, 058, 059, 062). Round-1 stills checked. The failed video is in `failed/040_dubai_v62_tipped_halves/`.
- Side effect: with flat halves the Dubai's green inside barely shows at the halving, so its suggested cover is a frame of the 10-cut cube heap instead.

## 8 Dec 2026: macaron v6.2 stopped before rendering (knife tip out of frame)

- **What happened:** the 042 macaron v6.2 dark stopped after its 28-minute setup: "blade or cut point out of frame on 7 cut frames (first 426)". All seven were cross cuts near the far end in the 50 and 250 rounds. Nothing was rendered.
- **Why:** v6.2's closer camera pulls back for the cube rounds to 1.3 x the frame-0 width. The macaron is the smallest object (5.6 cm), so it only pulled back to 11.6 cm, while every object that passed was at 13.4 cm or wider. The knife is the same length on every object, so at 11.6 cm its tip leaves the picture on the far-end cuts.
- **Fix:** the macaron pull-back is now 13.4 cm (the geode's, the smallest that passed), and `scripts/make_v62.py` now never goes below 13.4 cm. The other queued v6.2 recipes are already 13.4 cm or wider. The chain restarted from the macaron dark at 19:28. Log: `failed/042_macaron_v62_knife_out_of_frame/run.log`.
- **Try 2 (8 Dec 19:56) failed too, by a hair:** at 13.4 cm one cut (frame 426, round 3) still had the knife tip at 0.9% from the left edge, where the check needs 1%. Measured in the saved scene. Try 3 (the last under the two-fix-tries rule) uses 14.0 cm (the gummy's), which leaves about 3%, and `make_v62.py`'s floor is now 14.0 cm. If it fails, Mon 14 Dec posts the v6 macaron. The bright try 2 was stopped before it reached the same check, and the chain went on to the controller.

## 9 Dec 2026: #066 Rubik's cube v6.2 dark, qc "TAG on screen" FAIL (false alarm, fixed)

- **What happened:** on the last frame (1015) the knife swings in for the loop, motion-blurred, through the strip just below the @infiniteobjectlab tag. qc wants that strip quiet (at most 150 changed pixels) to prove the tag isn't compression noise; it had 272. The tag itself had 3,845 (needs 1,000). The bright version passed because there the knife missed the strip.
- **Fix:** checked frames 1006 to 1015 by eye (nothing wrong; the blue is the blade reflecting the cube), finished the video by hand like `full_render.sh` (covers, contact sheet, checklist) and noted it in its qc_report.txt. `qc_rounds.py` now allows the strip up to 1/8 of the tag's count, so a knife there no longer fails a video with a clear tag.

## 10 Dec 2026: #065 orange and #067 lemon v6.2, 10K heap still muted after two colour tries (shipped try 2)

- **Problem:** chat Claude (9 Dec 14:55): the 250 and 10K heaps read beige or tan (orange) and pale (lemon).
- **Try 1** (scripts/heap_colour_fix.py): deeper grain colours. The orange 250 heap turned orange; the 10K orange stayed peach and both lemon heaps stayed pale.
- **Cause found:** each grain takes the powder colour nearest to where it sat in the fruit, so the white pith became near-white grains, which mix with the coloured ones into tan at phone size.
- **Try 2:** no near-white grain at all (the pith grain is a light orange / yellow), main grains deeper, lemon flesh deeper. Better: the 250 heaps and lemon halving read clearly orange and yellow. The 10K heaps are still a little muted (tan-orange; olive-yellow). Stills: output/previews/065_orange_v62/heap_try2/, output/previews/067_lemon_v62/heap_try2/.
- **Shipped:** try 2 (two tries rule). Likely remaining cause: the matte grain shading under the spot light darkens the fine dust; a shader change (lower grain roughness or a touch of sheen on the 10K dust) would be the next thing to test, for every object, not just these two.

## 10 Dec 2026: every 60 s test (v62_60s) failed qc "COUNTER every frame" (fixed)

- **Problem:** croissant dark and bright and caramel dark all failed: "knife completes 11311 cuts, cut log has 11311" and "209 frames wrong, first: frame 1043". 507 cuts of the 1,000 round were counted a frame early.
- **Cause:** the 1K round has 2-frame strokes with "smear": 1, so the extra in-between down stroke landed on a whole frame, with the knife on the board halfway between two planes. knife_contacts reads the plane from the knife's position and rounded it up to the next cut. (The 10K round's in-between strokes fall on half frames, so it never happened there.)
- **Fix:** rounds.py knife_keys: an in-between down stroke that would land on a whole frame moves a quarter step later. Checked before rendering: caramel 1K round "knife and plan agree on all 1000 cuts"; caramel 10K and cheeseburger v6.2 10K rounds unchanged (all 10000 agree).
- The three failed files stay in their _files folders and failed/; the 60 s tests re-render.

## 11 Dec 2026: #077 disco ball failed two preview tries (swapped)
- Try 1: the mirror tiles (metallic, roughness 0.04) reflected the dark room, so the ball read as black chrome with no tiles. The inside (foam) was a plain pale disc.
- Try 2: rougher, tinted tiles with wider seams. It reads as a lit chrome ball, but the tile grid still doesn't show at this size, and the plain foam inside is a weak reveal even when right.
- Action: swapped for #093 party popper (cone family, confetti inside) for Fri 1 Jan 12pm, as chat Claude's 21:00 note says. The disco ball recipes are kept, unrendered.

## 13 Dec 2026: the disk stop emptied the whole render queue
- **What:** at 05:14 free space fell to 7 GB. `fix_chain.sh` stops under 8 GB, but `order_chain.sh` had already marked each recipe "tried", so it ran through all 51 remaining lines in one minute and nothing rendered for 8 hours.
- **Fix:** `order_chain.sh` now checks free space itself before taking a line: under 10 GB it logs "CHAIN WAIT" once and checks again every 5 minutes, marking nothing. The 51 lines were un-marked (old list: `output/render_tried_before_diskfix.txt`).

## 13 Dec 2026: knife lay flat across the object in the v7 +hold 100 round
- **What:** chat Claude saw a flat horizontal blade over the croissant for cuts ~27 to 47. +hold turned off the 0.8 s squeeze of the lengthwise and flat passes, so the flat (horizontal) pass played at normal speed.
- **Fix:** the +hold cube rounds are now "cross_led" (upright cross strokes only, flat and lengthwise cuts counted along with them, as the 1K/10K rounds already do), same CUBES total. Preview checked on the croissant (`output/previews/063_croissant_knife_xl`). Applied to 50 queued recipes; `make_hold.py` adds it to new ones.

## 14 Dec 2026: #080 passion fruit v7 +hold failed qc (counter off by 2 in round 1)
- **What happened:** "knife completes 11108 cuts, cut log has 11110" and "COUNTER every frame: 100 frames wrong, first: frame 9". Two cuts in the 10-cut round were not completed by the knife's movement, so the counter (which reads the knife) fell 2 behind for 100 frames. All other checks passed.
- Likely the same family as the 23 Nov lime fix (a stroke on a narrow slice of a round object running backwards). It's the first failure for this recipe, so it gets one fix try before it counts as failing twice.
- The mp4 stays in its _files folder; it is not posted. Investigating after the realism test 2 stills (top priority).
- **Fix (14 Dec, 1 try):** the 10-cut round's lengthwise pass got 0.9 s instead of 0.6 s, so each flat cut has its own stroke. Pre-render check: knife and plan agree on all 10 cuts. The re-render passed qc (12:28).
- **Same bug caught before rendering:** red cabbage, bowling ball, watermelon, candy beetroot and baseball (all round, all 0.6 s) failed the same pre-render check (8 of 10). Fixed the same way, and all now agree on 10 of 10. Fig was already fine.
- **Rule for new round objects:** run `rounds.py <recipe> --rounds 1 --no-render` and look for "knife and plan agree" before queueing; use lengthwise_s 0.9 if it doesn't.
