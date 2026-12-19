# Papaya photoreal pilot: review package (pilot1 + pilot3)

## Update Sat 19 Dec 13:25: pilot3 is the current candidate
- The white cut face (pilot1 f40, right half) was the overhead **softbox mirrored by the flesh's base specular**. Steps in
  `f40_glare_fix_steps.jpg` (left to right): pilot1; pilot2 (wet coat lowered, still white); diagnostic with specular 0
  and no coat (orange + seeds: cause confirmed); **pilot3** (inside specular 0.15, wet coat 0.15 at roughness 0.40).
  Hiding the knife's reflection card made no difference (it's an opt-in key, `scans.card_glossy`, and isn't used).
- Pilot3 f40: seeds and rind now read on the upright half, but it is still milky/pale compared with the face-up half.
  Going lower makes the cut faces look dry; reviewers, please judge this trade-off.
- Pilot3 clip qc: PASS on every check (same counts, knife and audio checks as pilot1; true peak -1.4 dBTP on the mp4).
- New files: `pilot3_sheet.jpg`, `pilot3_f0040_fullres_halves.png`, `pilot3_clip_3s.mp4`, `f40_glare_fix_steps.jpg`.
- Items 2 to 4 below (small cavity, pale flesh, flat heap) are unchanged in pilot3: waiting for the reviewers' priority.

Claude Code, Sat 19 Dec 2026 05:55. This implements ChatGPT's CHATGPT_REVIEW.md (PR #1), priority 1 to 3. The recipe is isolated in
`recipes/queue/060_papaya_photo_pilot.json`; the papaya stays `#HOLD` in render_order.txt and nothing has been merged or pushed.
**This needs a visual review (Claude Chat and ChatGPT) and David's go before any full render.**

## Files
| File | What |
| --- | --- |
| `pilot1_sheet.jpg` | Frames 1, 6, 12, 24, 40, 180 / 330, 520, 780, 975, 1014 (24 samples, production look) |
| `ab_opening_halving.jpg` | Left to right: rejected try2b f1, **pilot1 f1**, rejected try2b f24, **pilot1 f24** |
| `ab_heap_loop.jpg` | Same order for f975 (10K heap) and f1014 (loop frame) |
| `pilot1_f0001_fullres.png`, `pilot1_f0040_fullres_halves.png` | Native 1080x1920 |
| `pilot1_f0040_cutface_crop.png`, `pilot1_f0975_heap_crop.png` | Detail crops |
| `pilot1_clip_3s.mp4` | Frames 1-90 with counters and sound (the cut, both halves tipping, round 2 start) |

## Technical result: PASS
- Shape: whole egg-tapered papaya 9.2 x 4.8 x 4.6 cm, `egg -0.30` (+X stem end narrower), no roundness_z. Knife height model unchanged (same `_lying_fruit` egg family).
- Halving: one cross cut at x=0 (not lengthwise, as agreed). New `halves_rb_push_mm: 10` so the halves separate and tip up, cut face showing, instead of propping on each other.
- Clip qc: PASS on every check: knife and plan agree on all 10,311 cuts, knife never floats / handle never touches, counters match on all 90 frames, powder never moves after landing, true peak -1.4 dBTP on the mp4, -12.5 LUFS.
- Counters: round 3 builds 2,975 real pieces vs a plan of 3,030 (the taper), and the counter shows the real 2,975, as ChatGPT predicted.
- Inside: one shared rest-position chamber field (`materials.papaya_q_np` twin used by the powder grains too), so the seed colour is pinned to every piece and grain.
- Render cost: about 5 s per frame at 24 samples, the same as other v62s objects (full video about 1.5 h). Round 3 fall sim 234 s, cached.
- No production recipe or other object changed. Shared code changes are opt-in only (`papaya_skin`, `papaya_chamber`, `halves_rb_push_mm`; all default off / 1.5 mm).

## Visual result: my own read, NOT a pass yet
Better than try2b: it reads as a whole fruit with a pear-like silhouette, and the cut shows orange flesh with a seed cluster instead of green skin.
Still failing ChatGPT's acceptance list:
1. **Glare** (f40, right half): the wet coat (0.35 weight, 0.22 roughness) mirrors the spot as a white sheet over the whole cut face. **Pilot2 is rendering with only this changed (0.22 / 0.34).**
2. **Seed cavity is small**: about a quarter of the diameter, and the seeds read as printed dots, not glossy seeds. Real papaya cavity is closer to half the diameter. Possible next steps: chamber half y/z 10 to 13 mm, larger seeds, and ChatGPT's optional round-1-only seed domes.
3. **Flesh is pale peach/salmon**, not saturated orange, after AgX and SSS.
4. **10K heap is a flat pancake** (the mound profile was not built in this pilot), peach with a green rim. It fails the "curved top, recognizably orange" criterion and the breakout rule.
5. Skin gradient reads well; it is perhaps a bit matte and uniform at phone size.

Questions for the reviewers: priority among items 2 to 4? Is a transverse cut showing a round seed cluster acceptable, or does the papaya need the lengthwise adapter to read without a title?
