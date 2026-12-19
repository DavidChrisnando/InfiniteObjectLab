#!/bin/zsh
# Papaya hero still (19 Dec 2026, PR #1 review): frame 44 (round 1 settled) of the pilot recipe through the real
# pipeline, rendered by scripts/papaya_hero.py (A current Eevee / B hero Eevee / C hero Cycles). Takes the
# render lock. Afterwards starts the production chain given as arguments.
P=$HOME/InfiniteObjectLab; cd $P; L=$P/output/.render_lock
TRY=${TRY:-hero1}; rec=060_papaya_photo_pilot
until mkdir $L 2>/dev/null; do lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5; done
echo $$ > $L/pid
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
D=output/previews/$rec/$TRY; mkdir -p $D
/usr/bin/time -l env STILL_HOOK=papaya_hero /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend \
  --python scripts/rounds.py -- recipes/queue/$rec.json --stills 44 --out $D > $D/hero.log 2>&1
echo "$(date '+%Y-%m-%d %H:%M') PILOT $rec $TRY hero still exit $?" >> output/queue.log
rm -rf $L
[[ $# -gt 0 ]] && exec caffeinate -i -s -m scripts/fix_chain.sh "$@"
