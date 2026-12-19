#!/bin/zsh
# Papaya pilot4 stills (19 Dec 2026, chat Claude 15:30, ChatGPT PR #2): f1, f40, f180 (cubes), f975 (10K heap) in
# Eevee and Cycles, then f40 with the halving focus (p4_dof). Stills only; takes the render lock and waits for
# any running render (production keeps priority, it is not interrupted).
P=$HOME/InfiniteObjectLab; cd $P; L=$P/output/.render_lock
until mkdir $L 2>/dev/null; do lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5; done
echo $$ > $L/pid; trap 'rm -rf $L' EXIT
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
B=/Applications/Blender.app/Contents/MacOS/Blender
D=output/previews/060_papaya_photo_pilot/pilot4; mkdir -p $D; rm -f $D/timing.txt
/usr/bin/time -l env STILL_HOOK=still_both STILL_CYCLES=1 $B -b template/lab_template.blend --python scripts/rounds.py -- \
  recipes/queue/060_papaya_photo_pilot4.json --rounds 1,2,3,4,5 --stills ${FRAMES:-1,40,180,975} --out $D > $D/stills.log 2>&1
e1=$?
D2=output/previews/060_papaya_photo_pilot/pilot4_dof; mkdir -p $D2; rm -f $D2/timing.txt
env STILL_HOOK=still_both $B -b template/lab_template.blend --python scripts/rounds.py -- \
  recipes/queue/060_papaya_photo_pilot4_dof.json --rounds 1,2 --stills 40 --out $D2 > $D2/stills.log 2>&1
echo "$(date '+%Y-%m-%d %H:%M') PILOT 060_papaya_photo_pilot pilot4 stills exit $e1 / dof exit $?" >> output/queue.log
