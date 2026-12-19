#!/bin/zsh
# Papaya pilot5a glare-fix still (19 Dec 2026 18:45, chat Claude + ChatGPT numbers): f40 Eevee only, then a
# side-by-side with pilot4 f40. Takes the render lock and waits for any running render (production is not interrupted).
P=$HOME/InfiniteObjectLab; cd $P; L=$P/output/.render_lock
until mkdir $L 2>/dev/null; do lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5; done
echo $$ > $L/pid; trap 'rm -rf $L' EXIT
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
B=/Applications/Blender.app/Contents/MacOS/Blender
D=output/previews/060_papaya_photo_pilot/pilot5a; mkdir -p $D; rm -f $D/timing.txt
env STILL_HOOK=still_both $B -b template/lab_template.blend --python scripts/rounds.py -- \
  recipes/queue/060_papaya_photo_pilot5a.json --rounds 1 --stills 40 --out $D > $D/stills.log 2>&1
e1=$?
O=output/previews/for_chat_claude/papaya_pilot
ffmpeg -v error -y -i output/previews/060_papaya_photo_pilot/pilot4/still_0040.png -i $D/still_0040.png \
  -filter_complex "[0][1]hstack" $O/pilot5a_f40_glare.png
ffmpeg -v error -y -i output/previews/060_papaya_photo_pilot/pilot4/still_0040.png -i $D/still_0040.png \
  -filter_complex "[0]crop=800:440:120:680[a];[1]crop=800:440:120:680[b];[a][b]vstack" $O/pilot5a_f40_cutface_crop.png
echo "$(date '+%Y-%m-%d %H:%M') PILOT 060_papaya_photo_pilot pilot5a f40 exit $e1" >> output/queue.log
