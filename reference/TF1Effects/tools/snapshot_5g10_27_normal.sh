#!/usr/bin/env bash
# Safe bounded snapshot of an actively growing PPSSPP log.
set -euo pipefail
if (( $# != 1 )); then echo 'Usage: bash tools/snapshot_5g10_27_normal.sh N_before|N_normal|N_reborn|N_breaker' >&2; exit 2; fi
case "$1" in N_before|N_normal|N_reborn|N_breaker) ;; *) echo "Invalid snapshot name" >&2; exit 2 ;; esac
log="${PPSSPP_DEBUG_LOG:-$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log}"
[[ -r "$log" ]] || { echo "No readable log: $log" >&2; exit 1; }
size=$(stat -c%s "$log")
head -c "$size" "$log" | grep -aE '\[TF1NORMAL\]|\[TF1TRIG\]|\[TF1AB\]|\[TF1M\] registry groups=' | grep -av 'sceKernelPrintf' > "$1.log" || true
printf 'Saved %s.log (first %s bytes of log)\n' "$1" "$size"
