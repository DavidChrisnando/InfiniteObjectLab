# Papaya photoreal pilot: review package

## Update Mon 21 Dec 00:45: pilot7 (ChatGPT batch), labelled sheet `papaya_pilot7_compare.png`
Pilot6 is the baseline. All changes opt-in, papaya only; stills + one QC clip, no full render.

| | What | Result |
| --- | --- | --- |
| A1 / A2 | `heap_dome` (powder_round._footprint_heap): rounded, off-centre profile, volume-normalised | still capped at 20 mm by the low-and-wide rule (FP_MAX_H 0.22): the domes only spread wider |
| A3 / **A4** | same + `max_h` lifts the cap for this heap only (0.32 / 0.38 x length) | **A4 chosen**: rounded off-centre mound up to 33.7 mm (pilot6: flat 20 mm), same volume |
| B | flesh specular 0.05, coat 0.025 at roughness 0.45 | **rejected**: grey glints return in the face-up cavity (saturation 0.48 -> 0.45) |
| C1 / **C2** | render-only seed depth (`p4_seed_relief`): contact shadow at each seed, darker cavity floor, stronger relief; no geometry or physics change | **C2 chosen** (0.9 / 0.7 / x2): seeds sit deeper, white 0% |
| **D = pilot7** | pilot6 + C2 + A4 (`060_papaya_photo_pilot7.json`), full res f1 / 40 / 180 / 975 / 1015 | see below |

- **Technical QC**, clip f930-1015 (end of the 10K round, heap hold, loop): PASS on every check, including "powder stays where it
  falls" (settled particles never move), counter and knife on all 86 frames, -12.1 LUFS and -2.2 dBTP on the mp4.
- **Loop continuity:** f1015 vs f1 differ by exactly as much as pilot6's (4.5% of pixels, mean 0.0145: the knife's return), so the
  heap change does not touch the loop seam.
- Papaya stays on HOLD: no full render until approved.

## Update Sun 20 Dec 15:35: pilot6 (w1 as recipe keys + chat Claude's two fixes) and the 3 s clip
- `060_papaya_photo_pilot6.json`: w1 as recipe keys (`p4_color` rim 0.20, `p4_flesh`, `p4_seeds`, `p4_light`, `p4_heap_sat`).
- **Seeds only on cavity cubes:** rounds 2+ use a smaller seed cavity (`p4_cube_cavity` x 0.55 / r 0.16); outer cubes are
  plain orange (`papaya_batch_b3_sheet.png`, f180).
- **Face-up half:** batch b3 showed the studio HDRI, SSS and top softbox change nothing; batch b4 found the cause: the
  flesh's own specular + coat and the seed gel's 0.98 coat, seen at a grazing angle. Flesh specular 0, coat 0, gel coat 0.3:
  the face-up cavity is orange-brown like the upright half, no grey bumps (`papaya_batch_b4_sheet.png`). Trade-off: drier
  than pilot5a's wet sheen.
- **3 s clip** `pilot6_clip_3s.mp4` (frames 1-90): qc PASS on every check, true peak -1.4 dBTP on the mp4, -12.5 LUFS.
  The old follow line in its last second is a clip artefact (the card sits on a clip's last 30 frames); recipe now "next".
- Still open: the flat heap. Papaya stays on HOLD: no full render until approved.

## Update Sun 20 Dec 08:30: pilot5b + batch preview runner (labelled sheet: `papaya_batch_compare_5a_5b_w1.png`)
Stills only. Papaya stays `#HOLD`; physics, geometry and camera unchanged; every experiment is opt-in.

- **pilot5b** = ChatGPT's flesh colours (dark 0.82/0.065/0.012, bright 1.0/0.205/0.035, fibre 1.0/0.27/0.045,
  rim 1.0/0.34/0.065, pale rim mix 0.38), recipe `060_papaya_photo_pilot5b.json` (`p4_color`). Full res f40 + f180:
  `pilot5a_vs_5b_f0040.png`, `pilot5a_vs_5b_f0180.png` and crops.
- **Batch runner:** `scripts/preview_batch.sh` + `scripts/papaya_variants.py` render many variants in one Blender session,
  setting values in place on the built scene (cached physics, no rebuild). Batch b1: 14 variants (flesh colour,
  moisture, seeds, lighting, heap) at 50% in 16 min (about 1.5 s a still). 50% previews measure the same as full res.
- **Winner w1** (batch b2, validated at full res) = 5b + rim mix 0.20 + drier flesh (coat 0.04, roughness 0.30) +
  smaller denser seeds (Voronoi 430, gel 0.52-0.69) + warmer spot (1, 0.9, 0.8) and fill light x0.5 + heap saturation x1.3.
- **Measured** (face-up half's cut face, f40 full res, `scripts/pv_metrics.py`):

| | near-white px | warm flesh px | mean hue |
| --- | --- | --- | --- |
| pilot5a | 0.33% | 53% | 27.1 |
| pilot5b | 0.33% | 61% | 25.6 |
| **w1** | **0.09%** | **85%** | **23.9** |

- Still open: the heap is a flat disc (the saturation boost barely shows); seeds still print on most cubes.
- w1's lighting, seed and heap changes exist only as batch knobs so far; they become recipe keys once approved.
- In the sheet the pilot5a heap tile is the 50% preview; every other tile is full res.


## Update Sat 19 Dec 18:45: pilot4 (ChatGPT PR #2, CHATGPT_REALISM_V2.md) stills, Eevee vs Cycles
Stills only. The papaya stays `#HOLD`; no animation or full render. Cutting physics and geometry are unchanged
(same cutlog and counts as pilot3).

| File | What |
| --- | --- |
| `pilot4_compare.jpg` | Columns: try2b, pilot3, **pilot4 Eevee**, **pilot4 Cycles**. Rows: f1, f40 (try2b has no f40, so its f24 is shown) |
| `pilot4_compare_cubes_heap.jpg` | Same columns at f180 (round 2 cubes) and f975 (10K heap) |
| `pilot4_skin_f1_eevee_vs_cycles.png` | Skin close-up, Eevee on top, Cycles below |
| `pilot4_cutface_f40_eevee_vs_cycles.png` | Cut faces and seeds, Eevee on top, Cycles below |
| `pilot4_cutface_eevee_vs_dof.png` | Cut faces, Eevee on top, the `p4_dof` shallow-DOF version below |
| `pilot4_f0040_eevee_fullres.png`, `pilot4_f0040_cycles_fullres.png` | Native 1080x1920 |
| `pilot4_timing.txt` | Raw timing lines |

**Cost per still (1080x1920, M1):**
| Frame | Eevee (24 samples) | Cycles Metal (adaptive 8-32, OIDN) |
| --- | --- | --- |
| f1 | 9.1 s (includes shader compile) | 19.8 s |
| f40 | 4.5 s | 17.4 s |
| f180 | 4.5 s | 21.1 s |
| f975 | 4.9 s | 21.8 s |

Peak process memory was 2.18 GB (Cycles at f975); Eevee peaked at 1.72 GB. Eevee is about 4.5 s per frame, under the
9 s gate. Cycles is about 4x slower, which would make a full video about 6 h instead of about 1.5 h. With the denoiser on,
Cycles looks almost identical to Eevee here, so **I recommend Eevee** for this object.

**My read (not a pass):**
- **Better:** seed cavity. It is about 60% of the face diameter, roughly 40% of the face area, which is inside the 40-50%
  target. The seeds are glossy, seated and dark. Skin micro-detail (pores, speckles, yellow-to-green blend) reads well at
  phone size. Cubes now show seeds and salmon flesh. The heap is salmon with seed flecks; it used to be peach with a green rim.
- **Still failing 1:** the upright half at f40 (facing the camera) has a **white/grey cut face**: the flesh ring is
  near-white and the cavity behind the seeds is pale grey. It is the same glare problem pilot1 had, now in both engines,
  so it is a material or lighting issue, not an Eevee one. The face-up half is fine.
- **Still failing 2:** flesh on the face-up half reads pink-salmon with a pale rim, not saturated orange.
- **Still failing 3:** the 10K heap is still a flat pancake (no mound profile). This is the lowest priority, as agreed.
- DOF (`p4_dof`) makes almost no visible difference at this framing.

Suggested next step, one change at a time: make the inside specular and coat match on both halves, or check whether the
upright face is lit by the softbox's mirror angle. Then re-render f40 only.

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
