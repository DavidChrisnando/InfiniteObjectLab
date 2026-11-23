#!/bin/zsh
# RETIRED 24 Nov 2026: replaced by scripts/previews.sh and scripts/full_render.sh (kept for the record; do not run).
# Runs on its own (no Claude needed): #007 orange previews, then the #007 orange full render
# with qc, cleanup and cover. Everything is logged to output/queue.log.
#
#   Start:  nohup caffeinate -i -s -m scripts/run_queue.sh > /dev/null 2>&1 &
#   Check:  tail -f output/queue.log          (progress lines, PASS/FAIL, DONE)
#   Stop:   pkill -f run_queue.sh; pkill -f "Blender.*007_orange"
#
# Rules it follows: one render at a time; disk check before the full render (peak about
# 3.8 GB of frames + 3 GB spare = 6.8 GB free, otherwise it skips and says so); --resume, so
# running it again after an interruption keeps the frames already made.
setopt NULL_GLOB
P=$HOME/InfiniteObjectLab
B=/Applications/Blender.app/Contents/MacOS/Blender
LOG=$P/output/queue.log
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $LOG; }

# wait for any render still running (one render at a time)
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done

# ---- 1. orange previews (new shape: about 1 h of new physics, cached for the full render)
rec=007_orange; D=$P/output/previews/$rec; mkdir -p $D
read LASTC DOWN DONE END <<< $(cd scripts && python3 -c "
import json, rounds_plan as R
rd = R.plan(json.load(open('../recipes/queue/$rec.json')))[-1]
print(rd['cut_list'][-1]['frame'], *R.scrape_frames(rd)[:2], rd['end'])")
RIDGE=$((LASTC + 10)); MID=$(( (DOWN + DONE) / 2 ))
log "orange previews: start (stills 1, 112c, 465, 825, 1180, $RIDGE, $MID, $END)"
$B -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/$rec.json --rounds 1,2,3,4,5,6 \
   --stills 1,112c,465,825,1180,$RIDGE,$MID,$END --out $D > $D/stills.log 2>&1
log "orange previews: stills exit $? ; checks: $(grep 'checks:' $D/stills.log | tail -1)"
(cd $D && mv still_0001.png preview_a_frame0.png; mv still_0112c.png preview_b_inside.png
 mv still_0465.png preview_c1_round2.png; mv still_0825.png preview_c_round3.png; mv still_1180.png preview_c2_round4.png
 mv still_$(printf %04d $RIDGE).png preview_d_ridge.png; mv still_$(printf %04d $MID).png preview_e_scrape.png
 mv still_$(printf %04d $END).png preview_f_final.png; rm -rf frames scene.blend scene.blend1 counter.json cutlog.json)
T=$P/output/previews/$rec/clip; rm -rf $T
$B -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/$rec.json --rounds 1 --frames 1-150 --out $T > $D/clip.log 2>&1
cp $T/$rec.mp4 $D/preview_clip.mp4 2>/dev/null; cp $T/qc_report.txt $D/preview_clip_qc.txt 2>/dev/null; rm -rf $T
log "orange previews: done ($(head -1 $D/preview_clip_qc.txt 2>/dev/null))"

# ---- 2. orange full render
free=$(df -k . | tail -1 | awk '{print $4/1048576}')
if (( free < 6.8 )); then log "orange full render SKIPPED: only $free GB free (needs 6.8)"; log "QUEUE DONE"; exit 0; fi
name=007_orange_vs_1000_cuts; O=$P/output/2026-11-23; V=$O/${name}_files; mkdir -p $V
log "orange full render: start ($free GB free)"
$B -b template/lab_template.blend --python scripts/produce.py -- recipes/queue/$rec.json --full --resume --out $V > $V/run.log 2>&1
log "orange full render: exit $? ; $(grep -m1 'QC report' $V/qc_report.txt 2>/dev/null)"
if grep -q ": PASS" $V/qc_report.txt 2>/dev/null && [ -f $V/$rec.mp4 ]; then
  mv $V/$rec.mp4 $O/$name.mp4 && rm -f $V/soundtrack.wav
  $B -b --factory-startup --python scripts/covers.py -- $O/$name.mp4 >> $LOG 2>&1
  log "orange: DONE -> output/2026-11-23/$name.mp4 + cover (qc PASS)"
else
  log "orange: qc did not pass; see $V/qc_report.txt (failed videos go to failed/)"
fi
log "QUEUE DONE"
