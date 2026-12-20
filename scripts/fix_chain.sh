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
    scripts/alert.sh "Renders paused: the Mac is on battery. Plug in the charger and $rec starts by itself."
    until pmset -g batt | grep -q "AC Power"; do sleep 60; done
    echo "- $(date '+%Y-%m-%d %H:%M'): back on AC power; fix chain continues with $rec." >> MORNING.md
  fi
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done   # a preview may have started while waiting for AC
  num=${rec%%_*}; rest=${rec#*_}
  if [[ $rec == *_v7_26s* ]]; then      # v7 (13 Dec 2026): 063_croissant_v7_26s_hold -> 063_croissant_1_vs_10000_cuts_v7_hold
    obj=${rest%_v7_26s*}; suf=${rec#*_v7_26s}; name=${num}_${obj}_1_vs_10000_cuts_v7${suf}
  else
    obj=${rest%_v6*}; suf=${rec#*_v6}; name=${num}_${obj}_1_vs_10000_cuts_v6${suf}
  fi
  n0=$(wc -l < output/queue.log)
  scripts/full_render.sh $rec $name
  rm -f output/cache/fall_*.npz
  M=$(ls -t output/*/${name}.mp4 2>/dev/null | head -1)
  # this render's own JOB DONE line (other notes may land in the log after it, 4 Dec 2026)
  res=$(tail -n +$((n0+1)) output/queue.log | grep "JOB DONE ${rec} " | tail -1)
  if [[ $res == *PASS* ]] && [[ -n $M ]]; then
    ffmpeg -y -loglevel error -i $M -vf "select=eq(n\,24)" -frames:v 1 -q:v 2 ${M%.mp4}_cover_halving.jpg
    D=output/previews/$rec/final; mkdir -p $D
    if [[ $rec == *_v7_26s* ]]; then    # v7 (about 786 frames): the 1K and 10K rounds from frame 330
      CS="0 9 24 100 180 250 330 450 560 650 720 785"; A=330; Z=785
    elif [[ $rec == *_v62_60s* ]]; then   # the 60 s test (1,707 frames, 8 Dec 2026): rounds 5 and 6 from frame 1036
      CS="0 24 150 400 700 1000 1100 1300 1480 1560 1650 1706"; A=1036; Z=1706
    elif [[ $rec == *_v62* ]]; then   # v6.2 (1,015 frames, 7 Dec 2026): its own frame numbers
      CS="0 9 24 70 180 330 520 780 830 900 975 1014"; A=466; Z=1014
    else
      CS="0 9 24 200 480 800 1040 1049 1056 1066 1080 1112"; A=496; Z=1104
    fi
    sel=$(for n in ${=CS}; do printf "eq(n,%s)+" $n; done); sel=${sel%+}
    ffmpeg -y -loglevel error -i $M -vf "select='$sel',scale=270:480,tile=6x2" -frames:v 1 -fps_mode vfr $D/contact_sheet.jpg
    # 1 fps through the 250 and 10K rounds
    ffmpeg -y -loglevel error -i $M -vf "select='between(n,$A,$Z)*not(mod(n-$A,30))',scale=216:384,tile=7x3" -frames:v 1 -fps_mode vfr $D/sheet_1fps_250_10k.jpg
    $PY scripts/v5_checklist.py recipes/queue/$rec.json $M > $D/checklist.txt 2>&1
    fails=$(grep -c "^FAIL" $D/checklist.txt)
    log "FIX: $rec done, checklist fails $fails -> $M"
    if grep -qx "$rec" output/cold_list.txt 2>/dev/null; then   # +cold test (chat Claude 12 Dec 19:10): payoff-first opener
      python3 scripts/make_cold.py $M >> output/queue.log 2>&1 && log "FIX: $rec +cold version made"
    fi
  else
    log "FIX: $rec did not pass (${res:-no JOB DONE line}; last line: $(tail -1 output/queue.log | cut -c18-))"
  fi
done
log "FIX DONE"
