#!/bin/zsh
# Alert (21 Dec 2026, chat Claude 05:20): renders paused (on battery), a failed pre-check, ... A macOS notification
# on David's screen, plus a line in output/ALERTS.md and NIGHTLY.md so chat Claude sees it in the next review.
#   scripts/alert.sh "<message>"
P=$HOME/InfiniteObjectLab
msg="$*"
osascript -e "display notification \"${msg//\"/'}\" with title \"Infinite Object Lab\" sound name \"Submarine\"" >/dev/null 2>&1
echo "- $(date '+%Y-%m-%d %H:%M') ALERT: $msg" >> $P/output/ALERTS.md
echo "- $(date '+%H:%M') ALERT: $msg" >> $P/output/NIGHTLY.md
echo "$(date '+%Y-%m-%d %H:%M') ALERT: $msg" >> $P/output/queue.log
