#!/usr/bin/env bash
# Cumulative, read-only snapshot of PPSSPP's still-growing log.
set -euo pipefail
case "${1:-}" in
  before|fusion|graveyard|reborn) dest="$1.log" ;;
  *) echo 'Usage: tools/snapshot_summon_route.sh before|fusion|graveyard|reborn' >&2; exit 2 ;;
esac
log="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"
[[ -f "$log" ]] || { echo "No PPSSPP log: $log" >&2; exit 1; }
# Stat establishes an upper byte bound; head never follows appended writes.
head -c "$(stat -c%s "$log")" "$log" |
  grep -aE '\[TF1ROUTE\]|\[TF1ORIGIN\]|\[TF1EVT\]|\[TF1TRIG\]' |
  grep -av 'sceKernelPrintf' > "$dest" || true
printf 'Saved %s (%s lines)\n' "$dest" "$(wc -l < "$dest")"
