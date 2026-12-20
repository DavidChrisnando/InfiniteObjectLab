#!/bin/zsh
# Quick still check of a recipe fix before its full render (3 Dec 2026): frames of the 250 and 10K
# rounds, all five rounds rendered so the frame numbers match the video (late 250, the 250 heap, mid 10K, the 10K hold), rendered at full quality, no overlay.
#   scripts/fix_stills.sh <try name> <recipe> [<recipe> ...]   ->  output/previews/<recipe>/<try>/
P=$HOME/InfiniteObjectLab
cd $P
TRY=$1; shift
for rec in "$@"; do
  while pgrep -f "Blender.*(produce|rounds)\.py" >/dev/null; do sleep 60; done
  if ! pmset -g batt | grep -q "AC Power" && ! pmset -g batt | grep -qE "([3-9][0-9]|100)%"; then
    scripts/alert.sh "Stills paused: battery under 30%. Plug in the charger and $rec continues."
  fi
  until pmset -g batt | grep -q "AC Power" || pmset -g batt | grep -qE "([3-9][0-9]|100)%"; do sleep 60; done
  if ! /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 scripts/precheck.py recipes/queue/$rec.json > /tmp/precheck_$$.txt 2>&1; then
    echo "$(date '+%Y-%m-%d %H:%M') FIXSTILLS $rec $TRY FAIL: precheck: $(grep FAIL /tmp/precheck_$$.txt | tail -n +2 | head -2 | tr -s ' ' | tr '\n' ';')" >> output/queue.log
    continue
  fi
  D=output/previews/$rec/$TRY; mkdir -p $D
  /Applications/Blender.app/Contents/MacOS/Blender -b template/lab_template.blend --python scripts/rounds.py -- \
     recipes/queue/$rec.json --rounds 1,2,3,4,5 --stills ${STILLS:-1,760,822,1000,1050} --out $D > $D/stills.log 2>&1
  echo "$(date '+%Y-%m-%d %H:%M') FIXSTILLS $rec $TRY exit $?" >> output/queue.log
  rm -rf $D/frames $D/scene.blend $D/scene.blend1
  rm -f output/cache/fall_*.npz
done
echo "$(date '+%Y-%m-%d %H:%M') FIXSTILLS DONE $TRY" >> output/queue.log
