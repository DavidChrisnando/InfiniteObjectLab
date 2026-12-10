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
touch $ORDER $TRIED
while true; do
  next=""
  for rec in $(sed 's/#.*//' $ORDER | awk 'NF{print $1}'); do
    grep -qx "$rec" $TRIED && continue
    [[ -f recipes/queue/$rec.json ]] || continue
    next=$rec; break
  done
  if [[ -z $next ]]; then sleep 300; continue; fi
  echo $next >> $TRIED
  scripts/fix_chain.sh $next
done
