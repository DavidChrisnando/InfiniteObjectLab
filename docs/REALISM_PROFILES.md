# Realism profiles

Reusable bundles of the recipe settings that made an object look real. The next object can start from what worked, instead of starting from scratch. Built on 21 Dec 2026, after the papaya pilot7 batch.

## Use one
Add one line to a recipe. Nothing changes for recipes without it.
```json
"realism_profile": "papaya_v7"
```
- **Several profiles:** use a list, for example `["dry_cut_face", "organic_heap"]`. They are applied left to right.
- **Adjusting one setting:** use `"realism_profile_overrides": {"heap_dome.max_h": 0.3}`. Overrides win over every profile.
- **Precedence:** recipe < profiles < overrides.

`rounds.py` applies profiles right after it reads the recipe, so stills, clips, preview batches and full renders all see the same settings. The log line `[realism_profiles] ...` lists what was set, and the rendered recipe keeps the details in `_profile_applied`.

## Profiles (`recipes/realism_profiles/`)
| Profile | For | Sets |
| --- | --- | --- |
| `dry_cut_face` | Baked or dense insides (cake, pudding, bread) | No wet coat, inside specular 0.15, low SSS. Comes from the Christmas pudding fix3, where the softbox had turned a dark crumb pink. |
| `no_cut_glare` | Juicy fruit | Inside specular 0.15, soft wet coat 0.15 at roughness 0.40. Keeps a sheen without a white softbox mirror (papaya pilot3). |
| `organic_heap` | Any footprint-heap object | `heap_dome`: a rounded, off-centre 10K mound instead of a flat plateau, with the same volume and a peak up to 0.38 × length (pilot7 A4). |
| `warm_key` | Any object | `light_tweaks`: warmer spotlight and half the fill light. Gives richer warm colours and keeps the dark look (papaya w1). |
| `papaya_v7` | Papaya | Everything from pilot7. Inherits `warm_key` and `organic_heap`, and adds the papaya4 shader keys. |

## Make a new profile
Create `recipes/realism_profiles/<name>.json`:
```json
{"_about": "what it is for and where it was proven",
 "inherits": ["warm_key"],
 "set": {"material.inside.specular": 0.15, "realism.wet": 0.0}}
```
- **Paths:** `set` keys are dotted paths into the recipe. Any missing levels are created.
- **Inheritance:** a profile's `inherits` are applied first, then its own `set`.

## Check a profile
```
python3 scripts/realism_profiles.py --list
python3 scripts/realism_profiles.py recipes/queue/<recipe>.json      # shows each setting a profile changes, old -> new
python3 scripts/realism_profiles.py --check <recipe> <reference>      # regression: every profile path equals the reference
```
**Regression test, 21 Dec:** the old pilot3 recipe plus `papaya_v7` (`060_papaya_photo_pilot7p.json`) matches pilot7 on all 11 profile settings. The only other recipe differences are the end card and the profile key. Its renders at f40 and f975 match pilot7 to within 8-bit rounding: max difference 0.008, no pixel off by more than 0.02.

## Trying values before making a profile
Use the batch preview runner (`scripts/preview_batch.sh` + `scripts/papaya_variants.py`). It renders many variants from one built scene. Turn the winning values into a profile once they are validated at full resolution.
