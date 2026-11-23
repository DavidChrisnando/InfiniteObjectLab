#!/bin/zsh
# Preview set for a recipe (23 Nov 2026, from run_queue.sh step 1): stills a to f and a
# round 1 clip with qc. Renders outside the iCloud-synced project (~/IOL_render), then copies
# the finished stills and clip to output/previews/<rec>/. Never starts a full render.
#   nohup caffeinate -i -s -m scripts/previews.sh 008_tomato > /dev/null 2>&1 &
# Last log line: "PREVIEWS DONE <rec> ...".
setopt NULL_GLOB
P=/Users/davidchrisnando/Documents/InfiniteObjectLab
B=/Applications/Blender.app/Contents/MacOS/Blender
LOG=$P/output/queue.log
cd $P
log() { echo "$(date '+%Y-%m-%d %H:%M') $*" >> $LOG; }
rec=$1; D=$P/output/previews/$rec; W=$HOME/IOL_render/previews_$rec
mkdir -p $D $W
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done

read LASTC DOWN DONE END <<< $(cd scripts && python3 -c "
import json, rounds_plan as R
rd = R.plan(json.load(open('../recipes/queue/$rec.json')))[-1]
print(rd['cut_list'][-1]['frame'], *R.scrape_frames(rd)[:2], rd['end'])")
RIDGE=$((LASTC + 10)); MID=$(( (DOWN + DONE) / 2 ))
log "$rec previews: start (stills 1, 112c, 465, 825, 1180, $RIDGE, $MID, $END)"
$B -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/$rec.json --rounds 1,2,3,4,5,6 \
   --stills 1,112c,465,825,1180,$RIDGE,$MID,$END --out $W > $D/stills.log 2>&1
log "$rec previews: stills exit $? ; $(grep 'checks:' $D/stills.log | tail -1)"
cp $W/still_0001.png $D/preview_a_frame0.png; cp $W/still_0112c.png $D/preview_b_inside.png
cp $W/still_0465.png $D/preview_c1_round2.png; cp $W/still_0825.png $D/preview_c_round3.png
cp $W/still_1180.png $D/preview_c2_round4.png; cp $W/still_$(printf %04d $RIDGE).png $D/preview_d_ridge.png
cp $W/still_$(printf %04d $MID).png $D/preview_e_scrape.png; cp $W/still_$(printf %04d $END).png $D/preview_f_final.png
T=$W/clip; rm -rf $T
$B -b template/lab_template.blend --python scripts/rounds.py -- recipes/queue/$rec.json --rounds 1 --frames 1-150 --out $T > $D/clip.log 2>&1
cp $T/$rec.mp4 $D/preview_clip.mp4 2>/dev/null; cp $T/qc_report.txt $D/preview_clip_qc.txt 2>/dev/null
rm -rf $W
log "PREVIEWS DONE $rec ($(head -1 $D/preview_clip_qc.txt 2>/dev/null || echo 'no clip qc report'))"
