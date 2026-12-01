#!/bin/zsh
# Quick preview stills (round 1 only: frame 0, the cut, the halves) for new recipes, once the
# v6 render chain has finished (1 Dec 2026). Output: output/previews/<rec>/r1/still_*.png
P=$HOME/InfiniteObjectLab
cd $P
until grep -q "CHAIN DONE\|CHAIN STOP" output/queue.log 2>/dev/null && ! pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 60; done
for rec in "$@"; do
  D=output/previews/$rec/r1; mkdir -p $D
  /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- \
     recipes/queue/$rec.json --rounds 1 --stills 1,10,40 --out $D > $D/stills.log 2>&1
  echo "$(date '+%Y-%m-%d %H:%M') STILLS $rec exit $? ; $(grep -E 'STOPPED|checks:' $D/stills.log | tail -1)" >> output/queue.log
  rm -rf $D/frames $D/scene.blend $D/scene.blend1
done
echo "$(date '+%Y-%m-%d %H:%M') STILLS DONE" >> output/queue.log
