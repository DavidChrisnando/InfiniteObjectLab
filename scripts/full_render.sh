#!/bin/zsh
# One full video from a recipe (23 Nov 2026): disk check, render (--resume keeps frames
# already made), qc, cleanup, then the MP4 moved next to the other finished videos (today's
# date folder) and its cover made. Logs to output/queue.log.
#
#   nohup caffeinate -i -s -m scripts/full_render.sh 008_tomato 008_tomato_vs_1000_cuts > /dev/null 2>&1 &
#
# A re-render of a finished video (its MP4 already in the date folder) renders into
# <name>_new_files and only replaces the old MP4, cover and files folder once the new one
# passes qc. The project lives in ~/InfiniteObjectLab (moved out of iCloud 24 Nov 2026), so
# frames are written inside the project again.
# Last log line: "JOB DONE <rec> PASS" or "JOB DONE <rec> FAIL ..." or "JOB DONE <rec> SKIPPED ...".
setopt NULL_GLOB
P=$HOME/InfiniteObjectLab
B=/Applications/Blender.app/Contents/MacOS/Blender
LOG=$P/output/queue.log
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $LOG; }
rec=$1; name=$2
[ -f recipes/queue/$rec.json ] || { log "JOB DONE $rec FAIL: no recipe recipes/queue/$rec.json"; exit 1; }
# recipe pre-check (21 Dec 2026): powder shares, heap_mix, shape, profiles, teaser rule; before taking the lock
if ! /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/precheck.py recipes/queue/$rec.json > /tmp/precheck_$$.txt 2>&1; then
  log "JOB DONE $rec FAIL: precheck: $(grep FAIL /tmp/precheck_$$.txt | tail -n +2 | head -2 | tr -s ' ' | tr '\n' ';')"
  scripts/alert.sh "$rec not rendered: recipe pre-check failed (see queue.log)"
  exit 1
fi

# one render at a time (7 Dec 2026, chat Claude: a lock, so two chains can never both start a
# render in the same few seconds). mkdir is atomic: only one script can make the lock folder.
# A lock left by a script that has died (its PID is gone) is cleared.
L=$P/output/.render_lock
# LOCK_HELD=1 (20 Dec 2026): a sequence runner (night_sequence.sh) already holds the lock for its whole list
if [[ $LOCK_HELD != 1 ]]; then
until mkdir $L 2>/dev/null; do
  lp=$(cat $L/pid 2>/dev/null)
  if [[ -n $lp ]] && ! kill -0 $lp 2>/dev/null; then rm -rf $L; continue; fi
  sleep 30
done
echo $$ > $L/pid
trap 'rm -rf $L' EXIT
fi
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done

# a re-render keeps the date folder of the video it replaces; a new video goes in today's
old=($P/output/20*/$name.mp4)
if (( ${#old} )); then replace=1; O=${old[-1]:h}; V=$O/${name}_new_files
else replace=0; O=$P/output/$(date +%F); V=$O/${name}_files; fi
mkdir -p $V

# disk rule: peak about 3.8 GB of frames + 3 GB spare (frames already saved by --resume count as used)
done_gb=$(du -sk $V 2>/dev/null | awk '{print $1/1048576}')
free=$(df -k . | tail -1 | awk '{print $4/1048576}')
need=$(( 6.8 - done_gb ))
if (( free < need )); then log "JOB DONE $rec SKIPPED: only $free GB free (needs $need)"; exit 0; fi
log "$rec full render: start ($free GB free, needs $need; replace=$replace)"

$B -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/$rec.json --full --resume --out $V > $V/run.log 2>&1
rc=$?
log "$rec full render: exit $rc ; $(grep -m1 'QC report' $V/qc_report.txt 2>/dev/null)"
if grep -q ": PASS" $V/qc_report.txt 2>/dev/null && [ -f $V/$rec.mp4 ]; then
  rm -rf $V/soundtrack.wav $V/frames $V/qc_frames $V/scene.blend $V/scene.blend1
  if (( replace )); then
    rm -rf $O/${name}_files $O/$name.mp4 $O/${name}_cover.jpg      # the old version, only now
    mv $V $O/${name}_files; V=$O/${name}_files
  fi
  mv $V/$rec.mp4 $O/$name.mp4
  $B -b --factory-startup --python scripts/covers.py -- $O/$name.mp4 >> $LOG 2>&1
  log "JOB DONE $rec PASS -> ${O#$P/}/$name.mp4 + cover"
else
  log "JOB DONE $rec FAIL rc=$rc: see $V/qc_report.txt and $V/run.log"
fi
