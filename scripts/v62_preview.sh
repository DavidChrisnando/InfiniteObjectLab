#!/bin/zsh
# v6.2 preview stills for chat Claude (6 Dec 2026, CHAT_NOTES.md): every round every 0.5 s, the final
# heap, a 10 fps strip of the first 2 s (round 1's halving) and of 2 s from the middle of the 10K round,
# and frame 0 / the halving / the final heap next to the current version's.
#   scripts/v62_preview.sh <recipe> <out dir> [<current mp4 to compare>]
# Rendered at full quality with no overlay (the counter isn't drawn on stills), all rounds, so the
# frame numbers match the finished video.
P=$HOME/InfiniteObjectLab
cd $P
PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
rec=$1; D=$2; CMP=$3
mkdir -p $D
while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 30; done
# frame lists from the plan
eval $($PY - <<EOF
import json, sys
sys.path.insert(0, "scripts")
import rounds_plan
r = json.load(open("recipes/queue/$rec.json"))
pl = rounds_plan.plan(r)
half = sorted({f for rd in pl for f in range(rd["start"], rd["end"] + 1, 15)} | {rd["end"] for rd in pl})
first = list(range(1, 61, 3))
f5 = pl[-1]
cuts = [c["frame"] for c in f5["cut_list"]]
mid = (cuts[0] + cuts[-1]) // 2
strip10k = list(range(mid - 30, mid + 30, 3))
heap = f5.get("loop_start", f5["end"]) - 1
allf = sorted(set(half) | set(first) | set(strip10k) | {heap, 24})
print("ALL=" + ",".join(map(str, allf)))
print("HALF=(" + " ".join(map(str, half)) + ")")
print("FIRST=(" + " ".join(map(str, first)) + ")")
print("MID=(" + " ".join(map(str, strip10k)) + ")")
print("HEAP=%d" % heap)
print("ROUNDS=(" + " ".join(f"{rd['start']}:{rd['end']}" for rd in pl) + ")")
EOF
)
if [[ -z $SHEETS_ONLY ]]; then      # SHEETS_ONLY=1: rebuild the sheets from stills already rendered
echo "$(date '+%Y-%m-%d %H:%M') NOTE v6.2 preview $rec: ${#${(s:,:)ALL}} stills" >> output/queue.log
/Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- \
   recipes/queue/$rec.json --rounds 1,2,3,4,5 --stills $ALL --out $D > $D/stills.log 2>&1
code=$?
rm -rf $D/frames $D/scene.blend $D/scene.blend1
rm -f output/cache/fall_*.npz
echo "$(date '+%Y-%m-%d %H:%M') NOTE v6.2 preview $rec exit $code" >> output/queue.log
fi
S() { printf "$D/still_%04d.png" $1; }
# one sheet per round (stills every 0.5 s)
n=1
for rr in $ROUNDS; do
  a=${rr%:*}; b=${rr#*:}
  args=(); for f in $HALF; do (( f >= a && f <= b )) && [[ -f $(S $f) ]] && args+=(-i $(S $f)); done
  k=$(( ${#args} / 2 ))
  (( k > 0 )) && ffmpeg -loglevel error -y $args -filter_complex "$(for i in $(seq 0 $((k-1))); do printf "[$i]scale=270:480[s$i];"; done)$(for i in $(seq 0 $((k-1))); do printf "[s$i]"; done)xstack=inputs=${k}:layout=$(for i in $(seq 0 $((k-1))); do c=$((i%8)); rr2=$((i/8)); printf "%s_%s" "$((c*270))" "$((rr2*480))"; (( i < k-1 )) && printf "|"; done):fill=black" $D/sheet_round${n}_every0.5s.jpg
  n=$((n+1))
done
strip() {
  local name=$1; shift; local args=(); for f in "$@"; do [[ -f $(S $f) ]] && args+=(-i $(S $f)); done
  local k=$(( ${#args} / 2 ))
  ffmpeg -loglevel error -y $args -filter_complex "$(for i in $(seq 0 $((k-1))); do printf "[$i]scale=216:384[s$i];"; done)$(for i in $(seq 0 $((k-1))); do printf "[s$i]"; done)xstack=inputs=${k}:layout=$(for i in $(seq 0 $((k-1))); do c=$((i%10)); rr2=$((i/10)); printf "%s_%s" "$((c*216))" "$((rr2*384))"; (( i < k-1 )) && printf "|"; done):fill=black" $D/$name
}
strip strip_first2s_10fps.jpg $FIRST
strip strip_10k_mid2s_10fps.jpg $MID
cp $(S $HEAP) $D/final_heap.png 2>/dev/null
if [[ -n $CMP && -f $CMP ]]; then
  # current version (top) vs v6.2 (bottom): frame 0, the halving (frame 24), the final heap
  NH=$(( $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $CMP) - 40 ))
  ffmpeg -loglevel error -y -i $CMP -vf "select='eq(n\,0)+eq(n\,23)+eq(n\,$NH)',scale=360:640,tile=3x1" -frames:v 1 $D/_cur.png
  ffmpeg -loglevel error -y -i $(S 1) -i $(S 24) -i $(S $HEAP) -filter_complex "[0]scale=360:640[a];[1]scale=360:640[b];[2]scale=360:640[c];[a][b][c]hstack=3" $D/_new.png
  ffmpeg -loglevel error -y -i $D/_cur.png -i $D/_new.png -filter_complex vstack $D/compare_current_top_v62_bottom.jpg
  rm -f $D/_cur.png $D/_new.png
fi
echo "$(date '+%Y-%m-%d %H:%M') NOTE v6.2 preview sheets done -> $D" >> output/queue.log
