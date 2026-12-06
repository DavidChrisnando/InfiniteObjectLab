#!/bin/zsh
# Full renders wait for mains power (SCHEDULE.md). A render that is already running when the Mac goes
# onto battery is frozen (kill -STOP, nothing lost) and carried on (kill -CONT) once it is back on AC.
# Previews (rounds.py) are allowed on battery and are left alone. Each change goes into MORNING.md.
#   scripts/power_guard.sh &      (runs until stopped)
cd $HOME/InfiniteObjectLab
frozen=()
while true; do
  if pmset -g batt | grep -q "AC Power"; then
    if (( ${#frozen} )); then
      for p in $frozen; do kill -CONT $p 2>/dev/null; done
      echo "- $(date '+%a %-d %b %H:%M'): back on AC power; the full render carries on (power_guard)." >> MORNING.md
      frozen=()
    fi
  else
    ps=($(pgrep -f "Blender.*produce\.py"))
    new=()
    for p in $ps; do (( ${frozen[(Ie)$p]} )) || new+=($p); done
    if (( ${#new} )); then
      for p in $new; do kill -STOP $p; done
      frozen+=($new)
      echo "- $(date '+%a %-d %b %H:%M'): on battery power ($(pmset -g batt | grep -o '[0-9]*%')); full render frozen until AC (power_guard)." >> MORNING.md
    fi
  fi
  sleep 20
done
