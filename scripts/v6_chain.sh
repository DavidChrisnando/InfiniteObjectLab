#!/bin/zsh
# v6 re-renders one after another (1 Dec 2026). Waits for any render already running
# (full_render.sh does), clears the falling-physics cache after each video, stops if
# free disk drops under 8 GB or the Mac goes onto battery. Logs to output/queue.log.
#   caffeinate -i -s -m scripts/v6_chain.sh 035_pomegranate 036_candy_cane ...
P=$HOME/InfiniteObjectLab
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $P/output/queue.log; }
for base in "$@"; do
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done
  free=$(df -k . | tail -1 | awk '{print int($4/1048576)}')
  if (( free < 8 )); then log "CHAIN STOP: only $free GB free"; exit 0; fi
  if ! pmset -g batt | grep -q "AC Power"; then log "CHAIN STOP: on battery"; exit 0; fi
  num=${base%%_*}; obj=${base#*_}
  scripts/full_render.sh ${base}_v6 ${num}_${obj}_1_vs_10000_cuts_v6
  rm -f output/cache/fall_*.npz
  log "CHAIN: $base done ($(tail -1 output/queue.log | cut -c18-))"
done
log "CHAIN DONE"
