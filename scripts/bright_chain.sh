#!/bin/zsh
# TikTok-only bright v6 versions, one after another (2 Dec 2026). Same rules as v6_chain.sh:
# waits for any running render, stops under 8 GB free, waits for mains power before each render,
# clears the falling-physics cache after each. After a PASS it makes the halving cover (frame 24),
# runs the v6 checklist and a contact sheet. Logs to output/queue.log.
#   caffeinate -i -s -m scripts/bright_chain.sh 031_rainbow_cake 035_pomegranate ...
P=$HOME/InfiniteObjectLab
cd $P
PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $P/output/queue.log; }
for base in "$@"; do
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done
  free=$(df -k . | tail -1 | awk '{print int($4/1048576)}')
  if (( free < 8 )); then log "BRIGHT STOP: only $free GB free"; exit 0; fi
  if ! pmset -g batt | grep -q "AC Power"; then
    log "BRIGHT: $base waiting for AC power"
    until pmset -g batt | grep -q "AC Power"; do sleep 60; done
    echo "- $(date '+%Y-%m-%d %H:%M'): back on AC power; bright chain continues with $base." >> MORNING.md
  fi
  num=${base%%_*}; obj=${base#*_}; name=${num}_${obj}_1_vs_10000_cuts_v6_bright
  scripts/full_render.sh ${base}_v6_bright $name
  rm -f output/cache/fall_*.npz
  M=$(ls -t output/*/${name}.mp4 2>/dev/null | head -1)
  if tail -1 output/queue.log | grep -q "PASS" && [[ -n $M ]]; then
    ffmpeg -y -loglevel error -i $M -vf "select=eq(n\,24)" -frames:v 1 -q:v 2 ${M%.mp4}_cover_halving.jpg
    D=output/previews/${base}_v6_bright/final; mkdir -p $D
    ffmpeg -y -loglevel error -i $M -vf "select='eq(n,0)+eq(n,9)+eq(n,24)+eq(n,200)+eq(n,480)+eq(n,800)+eq(n,1040)+eq(n,1049)+eq(n,1056)+eq(n,1066)+eq(n,1080)+eq(n,1112)',scale=270:480,tile=6x2" -frames:v 1 -fps_mode vfr $D/contact_sheet.jpg
    $PY scripts/v5_checklist.py recipes/queue/${base}_v6_bright.json $M > $D/checklist.txt 2>&1
    fails=$(grep -c "^FAIL" $D/checklist.txt)
    log "BRIGHT: $base done, checklist fails $fails -> $M"
  else
    log "BRIGHT: $base did not pass ($(tail -1 output/queue.log | cut -c18-))"
  fi
done
log "BRIGHT DONE"
