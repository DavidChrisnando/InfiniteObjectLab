#!/bin/zsh
# Full render that waits for mains power first (1 Dec 2026): logs the wait and the start.
#   caffeinate -i -s -m scripts/render_on_ac.sh <rec> <name>
P=$HOME/InfiniteObjectLab
cd $P
if ! pmset -g batt | grep -q "AC Power"; then
  echo "$(date '+%Y-%m-%d %H:%M') $1 waiting for AC power" >> output/queue.log
  until pmset -g batt | grep -q "AC Power"; do sleep 60; done
  echo "- $(date '+%Y-%m-%d %H:%M'): back on AC power; $1 full render started." >> MORNING.md
fi
scripts/full_render.sh "$1" "$2"
