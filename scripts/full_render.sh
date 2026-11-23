#!/bin/zsh
# One full video from a recipe, the same steps as run_queue.sh step 2 (23 Nov 2026):
# disk check, render (--resume keeps frames already made), qc, cleanup, then the MP4 moved
# next to the other finished videos and its cover made. Logs to output/queue.log.
#
#   nohup caffeinate -i -s -m scripts/full_render.sh 007_orange 007_orange_vs_1000_cuts > /dev/null 2>&1 &
#
# A re-render of a finished video (e.g. 005_onion) only replaces the old MP4, cover and
# files folder once the new one passes qc.
# Last log line: "JOB DONE <rec> PASS" or "JOB DONE <rec> FAIL ..." or "JOB DONE <rec> SKIPPED ...".
setopt NULL_GLOB
P=/Users/davidchrisnando/Documents/InfiniteObjectLab
B=/Applications/Blender.app/Contents/MacOS/Blender
LOG=$P/output/queue.log
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $LOG; }
rec=$1; name=$2
O=$P/output/2026-11-23
[ -f recipes/queue/$rec.json ] || { log "JOB DONE $rec FAIL: no recipe recipes/queue/$rec.json"; exit 1; }

# one render at a time
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done

replace=0
[ -f $O/$name.mp4 ] && replace=1
# Frames are written OUTSIDE the project (23 Nov 2026): ~/Documents is synced to iCloud Drive,
# so 3.8 GB of frames there would be uploaded and could be moved to the cloud before the
# encoder reads them back. ~/IOL_render is not synced. Only the finished files come back.
W=$HOME/IOL_render; V=$W/${name}_files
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
  fi
  mv $V/$rec.mp4 $O/$name.mp4
  rm -rf $O/${name}_files; mv $V $O/${name}_files
  $B -b --factory-startup --python scripts/covers.py -- $O/$name.mp4 >> $LOG 2>&1
  log "JOB DONE $rec PASS -> output/2026-11-23/$name.mp4 + cover"
else
  log "JOB DONE $rec FAIL rc=$rc: see $V/qc_report.txt and $V/run.log"
fi
