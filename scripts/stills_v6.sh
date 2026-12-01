#!/bin/zsh
# Full-quality v6 stills of new recipes, all five rounds (2 Dec 2026): frame 0, the cut, the halves,
# the 10, 50 and 250 heaps, the 10K hold, the drop and the heap. Waits for any running render and
# for the chain to finish. Output: output/previews/<rec>/v6stills/still_*.png (kept for chat Claude).
#   scripts/stills_v6.sh 039_gummy_bear_v6 040_dubai_chocolate_v6 ...
P=$HOME/InfiniteObjectLab
cd $P
until grep -q "CHAIN DONE\|CHAIN STOP" output/queue.log 2>/dev/null && ! pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 60; done
for rec in "$@"; do
  until pmset -g batt | grep -q "AC Power" || pmset -g batt | grep -qE "([3-9][0-9]|100)%"; do sleep 60; done
  D=output/previews/$rec/v6stills; mkdir -p $D
  /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- \
     recipes/queue/$rec.json --stills 1,10,25,201,481,800,1046,1058,1068,1100 --out $D > $D/stills.log 2>&1
  echo "$(date '+%Y-%m-%d %H:%M') STILLS $rec exit $? ; $(grep -E 'STOPPED|checks:' $D/stills.log | tail -1)" >> output/queue.log
  rm -rf $D/frames $D/scene.blend $D/scene.blend1
  rm -f output/cache/fall_*.npz
done
echo "$(date '+%Y-%m-%d %H:%M') STILLS DONE" >> output/queue.log
