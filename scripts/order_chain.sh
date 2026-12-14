#!/bin/zsh
# The render queue as a file (10 Dec 2026, chat Claude's 21:00 note: render by posting date while new
# objects are still being built). output/render_order.txt lists recipe names (recipes/queue/<name>.json),
# one per line, in posting-date order; "#" starts a comment. Each turn this script re-reads the file
# and renders the first name that is not in output/render_tried.txt and whose recipe exists, through
# fix_chain.sh (same rules: one render at a time, AC power, 8 GB floor, covers, sheets, checklist).
# A name is tried once; a failed one needs a fix and a new line (or removing it from render_tried.txt).
# With nothing to render it waits and checks again every 5 minutes, so lines can be added any time.
#   caffeinate -i -s -m scripts/order_chain.sh
P=$HOME/InfiniteObjectLab
cd $P
ORDER=output/render_order.txt
TRIED=output/render_tried.txt
# 14 Dec 2026 quality bar (chat Claude 16:00, David approved): no full render without a stills PASS.
# output/stills_pass.txt lists object names (e.g. 094_kiwi), one per line, added when chat Claude passes that
# object's round-1 stills; a recipe renders only if its object (the name before "_v<n>") is listed.
PASS=output/stills_pass.txt
touch $ORDER $TRIED $PASS
while true; do
  next=""
  for rec in $(sed 's/#.*//' $ORDER | awk 'NF{print $1}'); do
    grep -qx "$rec" $TRIED && continue
    [[ -f recipes/queue/$rec.json ]] || continue
    grep -qx "${rec%%_v[0-9]*}" $PASS || continue
    next=$rec; break
  done
  if [[ -z $next ]]; then sleep 300; continue; fi
  # 13 Dec 2026: low disk used to mark the whole queue "tried" in one minute (05:14). Now it waits instead:
  # under 10 GB free, log once, then check again every 5 minutes without touching render_tried.txt.
  free=$(df -k . | tail -1 | awk '{print int($4/1048576)}')
  if (( free < 10 )); then
    [[ $waiting == 1 ]] || echo "$(date '+%Y-%m-%d %H:%M') CHAIN WAIT: only $free GB free (needs 10), checking every 5 min" >> output/queue.log
    waiting=1; sleep 300; continue
  fi
  waiting=0
  echo $next >> $TRIED
  scripts/fix_chain.sh $next
done
