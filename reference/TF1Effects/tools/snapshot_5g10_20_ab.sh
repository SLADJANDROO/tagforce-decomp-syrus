#!/usr/bin/env bash
# Bounded snapshot of PPSSPP Flatpak's growing log. No mutation of live log.
set -euo pipefail
if (( $# != 1 )); then echo "Usage: bash tools/snapshot_5g10_20_ab.sh A_before|A_fusion|A_reborn|B_before|B_fusion|B_reborn" >&2; exit 2; fi
label=$1
case "$label" in A_before|A_fusion|A_reborn|B_before|B_fusion|B_reborn) ;; *) echo 'Invalid label' >&2; exit 2;; esac
log="${PPSSPP_DEBUG_LOG:-$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log}"
[[ -r "$log" ]] || { echo "Cannot read $log" >&2; exit 1; }
size=$(stat -c%s "$log")
head -c "$size" "$log" | grep -aE '\[TF1AB\]|\[TF1TRIG\]|\[TF1ORIGIN\]|\[TF1EVT\]' | grep -av 'sceKernelPrintf' > "${label}.log" || true
printf 'Saved %s.log (%s bytes read from PPSSPP log)\n' "$label" "$size"
