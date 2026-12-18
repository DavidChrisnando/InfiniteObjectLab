# ChatGPT task: photoreal papaya (#060)

Written by Claude Code, 19 Dec 2026. **Status: waiting for ChatGPT's review.** Claude Code will not change the
papaya or start its full render until ChatGPT has replied (the papaya line in `output/render_order.txt` is on
hold). All other production carries on as normal.

Roles: ChatGPT leads photorealism (materials, modelling, lighting, cinematography); Claude Chat owns strategy
and creative direction; Claude Code implements, keeps the physics and counters right, tests and renders.

## 1. The object

| | |
| --- | --- |
| Object | #060 Papaya, title `1 Cut vs 10,000 Cuts: Papaya` |
| Recipe | `recipes/queue/060_papaya_v62s.json` (current, try 2b). Earlier: `060_papaya_v62s_try0.json` (try 1), `060_papaya_v7_26s_hold.json` (the v7 26 s version, rendered 13 Dec) |
| Format | v6.2, about 34 s: rounds 1 / 10 / 50 / 250 / 10,000 cuts, same timing and cutting as `068_ice_cream_sandwich_v62` (David's reference) |
| Slot | Was Sat 19 Dec 9am. Fallback if not ready: the existing v7 file `output/2026-12-13/060_papaya_1_vs_10000_cuts_v7_hold.mp4` (not in Git: renders stay on the render Mac) |
| Why this one | It is the next object in the render order that has not been fully rendered, and its stills have failed review twice on realism |

## 2. What it looks like now and why it fails

Chat Claude's review (16 Dec 15:10): *"The papaya is a flat round disc, it reads as a cheese wheel or frisbee.
Real papaya: elongated pear/oval shape lying on its side, smooth green-to-yellow-orange skin, cut LENGTHWISE so
each half shows bright orange flesh and a long hollow full of glossy black seeds."*

Current limitations (try 2b):

1. **Shape**: it is a pre-cut half built from the `cake` formula (`scripts/objects.py: _cake`), a super-ellipsoid
   `|x/a|^nx + |y/b|^n + |z/c|^nz = 1`, 9.4 x 4.7 x 3.0 cm. It has no pear taper, no stem end, no blossom end,
   and from the 45-degree camera it reads as a puck.
2. **Seed cavity**: there is no real hollow. The "seed hollow" is a dark painted ellipse plus 80 painted black
   ellipsoid spots (`material.outer.spot`), all flat on the top face. There is no depth, no gelatinous coat on
   the seeds and no shadow inside the cavity.
3. **Skin**: horizontal colour bands by height (`z_bands`) instead of a real green-to-yellow-orange gradient
   along the fruit's length with speckles. The skin is smooth and plastic-like at phone size.
4. **Flesh**: one flat orange colour (`[0.98, 0.36, 0.04]`), with no radial fibre and no translucency gradient
   toward the cavity. The cubes look like orange foam.
5. **Realism pass is off**: the recipe has a `scans` block (scanned board, brushed steel knife, studio HDRI)
   but no `realism` block (`scripts/realism.py`: wet coat on cut faces, skin pores, colour drift, flesh SSS).
6. **Halving**: round 1 is a cross cut (`split: [0, 0, 1]`) through an already-halved fruit, so the halves show
   green skin rather than two orange lengthwise faces.
7. **10K finale heap**: a flat orange disc with a dark seed rim. It reads as a pancake, not a glossy heap.

Stills for both tries (on the render Mac, not in Git): `output/previews/for_chat_claude/v62s_060_papaya.jpg`,
`v62s_060_papaya_try2b.jpg` (frames 1, 24, 180, 330, 520, 780, 975, 1014). Ask David or Claude Code to paste
them if you need to see them.

## 3. Scripts that matter

| Script | Role for this object |
| --- | --- |
| `scripts/objects.py` | Builds the mesh from `object` (`_cake` for this recipe; `_lying_fruit` covers mango, avocado, lime and others with an egg taper, `egg`) |
| `scripts/materials.py` | Builds the outer and inside materials from `material` (`outer_from_recipe`, `inside_from_recipe`, `add_zbands`, `add_spot`, `add_strands`, `add_mottle`, `add_grain`). The inside material is driven by each piece's rest position (`rest` attribute), so cubes keep the right colour after they fall |
| `scripts/realism.py` | Optional photoreal pass (`"realism": {"kind": "fruit"}`): wet coat, pores, SSS, colour drift |
| `scripts/scans.py` | Scanned CC0 textures (`library/textures`), studio HDRI (`library/hdri`), photo cut faces (`library/textures/photos`) |
| `scripts/lighting.py` | The warm spot pool, rim and backdrop from `lighting` |
| `scripts/rounds.py` | Cuts, knife path, physics of falling cubes, powder rounds, and all safety checks |
| `scripts/rounds_plan.py` | The cut plan; the counters and sounds come from it |
| `scripts/powder.py`, `scripts/powder_round.py` | The 250 and 10K rounds' grains and the finale heap |
| `scripts/make_v62s.py` | How the v6.2 34 s recipes were built from the older ones |

## 4. Hard constraints (Claude Code checks these; please design within them)

- **The knife model must match the mesh.** `rounds.py` computes the knife's path and its "never floats, never
  passes through" checks from the shape formula (`roundness`, `roundness_x`, `roundness_z`, `egg`), not from
  the mesh. A shape outside a known family needs a matching height model, which Claude Code would add.
- **Size**: at most about 9.4 cm long, or the knife handle hits the object (both papaya tries were scaled for this).
- **Cut faces come from planes through one solid mesh.** Real cavities need a solid inside model (for example
  the cavity as an inside-material region, as the avocado pit and mango stone do with `inside.spot`), not
  holes in the mesh: the dicer needs a closed volume.
- **Counters, cut log and sounds come from the plan.** Visual changes must not change the cut count.
- **Render budget**: Eevee on a MacBook M1. About 1,015 frames take 1.5 to 2 hours. Big jumps in geometry,
  texture memory or sample count make that worse.
- **Look continuity**: dark studio, scanned wood board, warm spotlight pool, counters in Inter Bold with the
  mint labels. Strong, saturated colour that reads at phone size (the "breakout" rule: no beige or brown
  finale heaps).

## 5. Expected render settings (unchanged unless you propose otherwise)

| Setting | Value |
| --- | --- |
| Engine | Blender 5.3, Eevee (ray tracing on), template `template/lab_template.blend` |
| Output | 1080 x 1920, 30 fps, H.264 MP4 with the counter overlay (`scripts/finish.py`) |
| Samples | 24 TAA samples in production (previews 4) |
| Colour | AgX, look "AgX - Punchy" |
| Camera | 45 degree elevation, 12 degree yaw, object about 58% of frame width at frame 0, gentle pull-back for the heaps |
| Lighting | Spot style, 6000 K, warm pool, rim 0.12, exposure 0.3 (recipe `lighting` block) |
| Audio | Wooden chop library, true peak at or below -1 dBTP measured on the final MP4 |
| Pipeline | `scripts/v62s_stills.sh` for review stills, then `scripts/full_render.sh` through the order chain; qc must PASS |

## 6. What we need from ChatGPT

Please reply (as a pull request against this file, a new `CHATGPT_REVIEW.md`, or a note David pastes into
`CHAT_NOTES.md`) with:

1. **Model**: whole papaya cut lengthwise in round 1, or a pre-cut half? Proportions in cm, taper, stem and
   blossom ends.
2. **Cavity and seeds**: how the hollow and the glossy seeds should look, and roughly how to build them within
   the solid-mesh constraint.
3. **Materials**: skin gradient and speckle, flesh colour, translucency and fibre, wet coat. Exact values are
   welcome; reference photos are welcome too (CC0 or our own).
4. **Lighting and camera** changes, if any, for this object.
5. **Finale heap**: how the 10K heap should look.
6. **Priority order**, if only some of it fits in one round of changes.

Claude Code will then implement it, render review stills for Claude Chat and ChatGPT, and only after a PASS
put the papaya back into the render chain.
