#!/bin/zsh
# Papaya pilot (19 Dec): f24/f40 of pilot2 with the knife's ReflectionCard hidden from reflections
# (recipe 060_papaya_photo_pilot_cardoff), to compare with pilot2's white cut face. Takes the render lock.
P=$HOME/InfiniteObjectLab; cd $P; L=$P/output/.render_lock
until mkdir $L 2>/dev/null; do lp=$(cat $L/pid 2>/dev/null); if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi; sleep 5; done
echo $$ > $L/pid; trap 'rm -rf $L' EXIT
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
STILLS=${STILLS:-40} scripts/fix_stills.sh ${2:-spec0} ${1:-060_papaya_photo_pilot_spec0}
echo "$(date '+%Y-%m-%d %H:%M') PILOT spec0 exit $?" >> output/queue.log
