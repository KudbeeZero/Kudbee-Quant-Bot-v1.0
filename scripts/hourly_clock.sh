#!/usr/bin/env bash
# Start the paper scan at :02 every hour, without Cloudflare (§100).
#
# GitHub drops ~80% of `schedule:` runs, but a job that is already running can wait and
# start other workflows on time with its built-in token. So this waits for each hour,
# starts the scan, and after ~5h20m (GitHub ends jobs at 6h) hands over to a fresh copy
# of itself. If the chain ever breaks, hourly-clock.yml's cron restarts it.
#
# Each hour it also starts the Telegram command poll, so slash commands get answered (§103).
#
# It only starts workflows. It never trades, scans or writes data itself.
# To stop it: GitHub -> Actions -> "Hourly scan clock" -> ... -> Disable workflow,
# then cancel the run in progress.
set -uo pipefail

REPO="${GITHUB_REPOSITORY:?}"
SCAN="${CLOCK_SCAN_WORKFLOW:-paper-trade-confluence.yml}"
SELF="${CLOCK_SELF_WORKFLOW:-hourly-clock.yml}"
POLL="${CLOCK_POLL_WORKFLOW:-telegram-poll.yml}"
MAX_SECONDS="${CLOCK_MAX_SECONDS:-19200}"
MAX_MISSES=3          # hours in a row we may fail to start a scan before giving up
export TZ=UTC

now() { date +%s; }

dispatch() {
  local try
  for try in 1 2 3; do
    gh api -X POST "repos/$REPO/actions/workflows/$1/dispatches" -f ref=main && return 0
    sleep "$((try * 20))"
  done
  return 1
}

scanned_this_hour() {
  local last
  last="$(gh api "repos/$REPO/actions/workflows/$SCAN/runs?per_page=1" \
          --jq '.workflow_runs[0].created_at')" || return 1
  [ "${last:0:13}" = "$(printf '%(%Y-%m-%dT%H)T' "$(now)")" ]
}

# One try only: a failed poll must never delay a scan or stop the clock.
poll() {
  gh api -X POST "repos/$REPO/actions/workflows/$POLL/dispatches" -f ref=main \
    || echo "::warning::could not start the Telegram poll"
}

misses=0
scan() {
  if dispatch "$SCAN"; then
    misses=0; echo "$(printf '%(%F %H:%M)T' "$(now)") UTC: scan started"
    poll
  else
    misses=$((misses + 1)); echo "::warning::could not start the scan ($misses in a row)"
    # Exit red WITHOUT handing over, so a broken token can't loop. The cron retries later.
    [ "$misses" -lt "$MAX_MISSES" ] || { echo "::error::giving up"; exit 1; }
  fi
}

begin="$(now)"
scanned_this_hour || scan      # after a handover, the previous copy usually did this hour
while :; do
  t="$(now)"
  next=$(( (t / 3600 + 1) * 3600 + 120 ))
  [ $((next - begin)) -le "$MAX_SECONDS" ] || break
  sleep $((next - t))
  scan
done

# The backup cron may already have a copy waiting; it starts as soon as this one ends.
waiting="$(gh api "repos/$REPO/actions/workflows/$SELF/runs?status=pending&per_page=1" \
           --jq '.total_count')" || waiting=0
if [ "${waiting:-0}" -gt 0 ]; then echo "A waiting copy takes over."; exit 0; fi

dispatch "$SELF" || { echo "::error::handover failed; the cron will restart the clock"; exit 1; }
echo "Handed over to the next clock run."
