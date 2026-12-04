#!/bin/zsh
# Re-renders after a fix (3 Dec 2026), one after another, dark or bright: same rules as v6_chain.sh
# (waits for any running render, stops under 8 GB free, waits for mains power, clears the falling
# cache). A re-render replaces the old file only on qc PASS (full_render.sh). After a PASS: the
# halving cover, the contact sheet, a 1 fps sheet of the 250 and 10K rounds, and the v6 checklist.
#   caffeinate -i -s -m scripts/fix_chain.sh 035_pomegranate_v6 035_pomegranate_v6_bright ...
P=$HOME/InfiniteObjectLab
cd $P
PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $P/output/queue.log; }
for rec in "$@"; do
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done
  free=$(df -k . | tail -1 | awk '{print int($4/1048576)}')
  if (( free < 8 )); then log "FIX STOP: only $free GB free"; exit 0; fi
  if ! pmset -g batt | grep -q "AC Power"; then
    log "FIX: $rec waiting for AC power"
    until pmset -g batt | grep -q "AC Power"; do sleep 60; done
    echo "- $(date '+%Y-%m-%d %H:%M'): back on AC power; fix chain continues with $rec." >> MORNING.md
  fi
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done   # a preview may have started while waiting for AC
  num=${rec%%_*}; rest=${rec#*_}; obj=${rest%_v6*}; suf=${rec#*_v6}
  name=${num}_${obj}_1_vs_10000_cuts_v6${suf}
  n0=$(wc -l < output/queue.log)
  scripts/full_render.sh $rec $name
  rm -f output/cache/fall_*.npz
  M=$(ls -t output/*/${name}.mp4 2>/dev/null | head -1)
  # this render's own JOB DONE line (other notes may land in the log after it, 4 Dec 2026)
  res=$(tail -n +$((n0+1)) output/queue.log | grep "JOB DONE ${rec} " | tail -1)
  if [[ $res == *PASS* ]] && [[ -n $M ]]; then
    ffmpeg -y -loglevel error -i $M -vf "select=eq(n\,24)" -frames:v 1 -q:v 2 ${M%.mp4}_cover_halving.jpg
    D=output/previews/$rec/final; mkdir -p $D
    ffmpeg -y -loglevel error -i $M -vf "select='eq(n,0)+eq(n,9)+eq(n,24)+eq(n,200)+eq(n,480)+eq(n,800)+eq(n,1040)+eq(n,1049)+eq(n,1056)+eq(n,1066)+eq(n,1080)+eq(n,1112)',scale=270:480,tile=6x2" -frames:v 1 -fps_mode vfr $D/contact_sheet.jpg
    # 1 fps through the 250 and 10K rounds (frames 496 to 1104)
    ffmpeg -y -loglevel error -i $M -vf "select='between(n,496,1104)*not(mod(n-496,30))',scale=216:384,tile=7x3" -frames:v 1 -fps_mode vfr $D/sheet_1fps_250_10k.jpg
    $PY scripts/v5_checklist.py recipes/queue/$rec.json $M > $D/checklist.txt 2>&1
    fails=$(grep -c "^FAIL" $D/checklist.txt)
    log "FIX: $rec done, checklist fails $fails -> $M"
  else
    log "FIX: $rec did not pass (${res:-no JOB DONE line}; last line: $(tail -1 output/queue.log | cut -c18-))"
  fi
done
log "FIX DONE"
