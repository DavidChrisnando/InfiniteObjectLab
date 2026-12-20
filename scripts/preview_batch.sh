#!/bin/zsh
# Batch preview runner (20 Dec 2026, papaya first; any object from 21 Dec). One Blender session renders every variant in a batch file at the
# chosen frames: the scene, physics (cached in output/cache) and frame are built once, and the variants are set in
# place by scripts/papaya_variants.py. Stills only; experiments are opt-in and production recipes are untouched.
#   scripts/preview_batch.sh <batch.json> [rounds] [frames]      (default rounds 1,2,3,4,5, frames 40,180,975)
# Priority: it takes output/.render_lock as soon as it is free, polling every 5 s, while full_render.sh polls every
# 30 s, so a waiting batch goes between two production renders; an active render is never interrupted.
# Output: output/previews/060_papaya_photo_pilot/<batch>/pv_<variant>_f<frame>.png, sheet_<batch>.png
P=$HOME/InfiniteObjectLab; cd $P; L=$P/output/.render_lock
BATCH=$1; ROUNDS=${2:-1,2,3,4,5}; FRAMES=${3:-40,180,975}
name=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['batch'])" $BATCH)
rec=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['recipe'])" $BATCH)
# 21 Dec 2026 (chat Claude 05:20: the batch runner for every new object's first stills): papaya batches keep their
# folder; any other recipe's go to output/previews/<recipe>/<batch>. Knobs that work on any object: light_scale,
# light_color, world_scale, heap_sat, heap_val (the papaya4 shader knobs only act on papaya4 materials).
if [[ $rec == 060_papaya* ]]; then D=output/previews/060_papaya_photo_pilot/$name; else D=output/previews/$rec/$name; fi
mkdir -p $D
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> output/queue.log; }
log "PREVIEW $name: waiting for the render lock"
if [[ $LOCK_HELD != 1 ]]; then      # LOCK_HELD=1: night_sequence.sh holds the lock
until mkdir $L 2>/dev/null; do lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5; done
echo $$ > $L/pid; trap 'rm -rf $L' EXIT
fi
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 10; done
B=/Applications/Blender.app/Contents/MacOS/Blender
t0=$(date +%s)
/usr/bin/time -l env STILL_HOOK=papaya_variants PV_FILE=$P/$BATCH PV_SKIP_DONE=1 $B -b template/lab_template.blend \
  --python scripts/rounds.py -- recipes/queue/$rec.json --rounds $ROUNDS --stills $FRAMES --out $D > $D/run.log 2>&1
rc=$?
rm -rf $D/frames $D/scene.blend $D/scene.blend1
mem=$(grep "maximum resident" $D/run.log | awk '{printf "%.2f GB", $1/1e9}')
log "PREVIEW $name: exit $rc in $(( ($(date +%s) - t0) / 60 )) min, peak $mem"
# labelled sheet: one row per variant; cut faces (f40), cubes (f180), heap (f975), cropped
python3 - $BATCH $D > $D/sheet.json <<'E'
import json, sys, os
b = json.load(open(sys.argv[1])); d = sys.argv[2]
cols = [("F40 CUT FACES", 40, [0.11, 0.354, 0.85, 0.583]), ("F180 CUBES", 180, [0.05, 0.40, 0.99, 0.73]),
        ("F975 HEAP", 975, [0.12, 0.38, 0.88, 0.62])]
rows = []
for v in b["variants"]:
    if v.get("res_pct", 50) != b.get("res_pct", 50):
        continue                       # full-res checks get their own sheet
    rows.append({"label": f"{v['name']} {v['about']}",
                 "images": [os.path.join(d, f"pv_{v['name']}_f{f:04d}.png") if (not v.get("frames") or f in v["frames"]) else ""
                            for _, f, _ in cols]})
print(json.dumps({"title": f"PAPAYA {b['batch']} EEVEE 24 SAMPLES {b.get('res_pct', 50)}% RES",
                  "cols": [c[0] for c in cols], "crops": [c[2] for c in cols], "rows": rows}))
E
$B -b --factory-startup --python scripts/pv_sheet.py -- $P/$D/sheet_$name.png 420 $P/$D/sheet.json > $D/sheet.log 2>&1
log "PREVIEW $name: sheet $D/sheet_$name.png"
