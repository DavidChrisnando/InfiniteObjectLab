#!/bin/zsh
# Papaya photoreal pilot review renders (19 Dec 2026): stills at the review moments + a 3 s clip of round 1
# (contact, release, settling), production samples, no full render. Takes the render lock like full renders.
P=$HOME/InfiniteObjectLab; cd $P
rec=${1:-060_papaya_photo_pilot}; TRY=${2:-pilot1}
L=$P/output/.render_lock
until mkdir $L 2>/dev/null; do
  lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5
done
echo $$ > $L/pid; trap 'rm -rf $L' EXIT
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
STILLS=1,6,12,24,40,180,330,520,780,975,1014 scripts/fix_stills.sh $TRY $rec
D=output/previews/$rec/clip_$TRY; mkdir -p $D
/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- \
   recipes/queue/$rec.json --rounds 1,2,3,4,5 --frames 1-90 --out $D > $D/clip.log 2>&1
echo "$(date '+%Y-%m-%d %H:%M') PILOT $rec $TRY stills + clip exit $?" >> output/queue.log
