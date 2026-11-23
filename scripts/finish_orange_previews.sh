#!/bin/zsh
# RETIRED 24 Nov 2026: replaced by scripts/previews.sh and scripts/full_render.sh (kept for the record; do not run).
# One-off (23 Nov 2026): the rest of run_queue.sh's step 1 for the #007 orange, after its
# wrapper was stopped so the full render would NOT start before Claude checks the previews.
# Waits for the running stills job, names the stills, renders the round 1 clip, then stops.
#   Start: nohup caffeinate -i -s -m scripts/finish_orange_previews.sh > /dev/null 2>&1 &
setopt NULL_GLOB
P=$HOME/InfiniteObjectLab
B=/Applications/Blender.app/Contents/MacOS/Blender
LOG=$P/output/queue.log
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $LOG; }
rec=007_orange; D=$P/output/previews/$rec
RIDGE=2011; MID=2038; END=2137

while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 20; done
log "orange previews: stills finished; checks: $(grep 'checks:' $D/stills.log | tail -1)"
(cd $D && mv still_0001.png preview_a_frame0.png; mv still_0112c.png preview_b_inside.png
 mv still_0465.png preview_c1_round2.png; mv still_0825.png preview_c_round3.png; mv still_1180.png preview_c2_round4.png
 mv still_$(printf %04d $RIDGE).png preview_d_ridge.png; mv still_$(printf %04d $MID).png preview_e_scrape.png
 mv still_$(printf %04d $END).png preview_f_final.png; rm -rf frames scene.blend scene.blend1 counter.json cutlog.json)
T=$D/clip; rm -rf $T
$B -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/$rec.json --rounds 1 --frames 1-150 --out $T > $D/clip.log 2>&1
cp $T/$rec.mp4 $D/preview_clip.mp4 2>/dev/null; cp $T/qc_report.txt $D/preview_clip_qc.txt 2>/dev/null; rm -rf $T
log "orange previews: done ($(head -1 $D/preview_clip_qc.txt 2>/dev/null)); full render waits for Claude's check"
log "PREVIEWS DONE"
