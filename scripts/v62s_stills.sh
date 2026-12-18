#!/bin/zsh
# 16 Dec 2026: round stills of v6.2 34 s (+ new look) recipes for chat Claude (21:12 note: stills first).
# Takes the render lock (output/.render_lock) like full_render.sh, so stills slot in between full renders.
#   scripts/v62s_stills.sh <try name> <recipe> ...  ->  output/previews/for_chat_claude/v62s_<recipe>_<try>.jpg
P=$HOME/InfiniteObjectLab; cd $P
TRY=$1; shift
L=$P/output/.render_lock
for rec in "$@"; do
  until mkdir $L 2>/dev/null; do
    lp=$(cat $L/pid 2>/dev/null)
    if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi
    sleep 5
  done
  echo $$ > $L/pid
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 15; done
  STILLS=1,24,180,330,520,780,975,1014 scripts/fix_stills.sh $TRY $rec
  rm -rf $L
  D=output/previews/$rec/$TRY
  if ls $D/still_*.png >/dev/null 2>&1; then
    ffmpeg -y -loglevel error -framerate 1 -pattern_type glob -i "$D/still_*.png" -vf "scale=270:480,tile=4x2" -frames:v 1 output/previews/for_chat_claude/v62s_${rec%_v62s}_${TRY}.jpg
  else
    echo "$(date '+%Y-%m-%d %H:%M') V62S STILLS $rec $TRY: $(grep -h STOPPED $D/stills.log | cut -c1-200)" >> output/queue.log
  fi
done
