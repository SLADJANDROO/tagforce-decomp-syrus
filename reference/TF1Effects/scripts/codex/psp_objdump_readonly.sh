#!/usr/bin/env bash
# Cross-disassembly reader for REA_OBJDUMP_COMMAND. Never executes PSP code.
set -euo pipefail
tf1_project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
tf1_range=()
for tf1_kind in START STOP; do
    tf1_key="TF1_OBJDUMP_${tf1_kind}"
    tf1_value=${!tf1_key:-}
    if [[ -n "$tf1_value" ]]; then
        [[ "$tf1_value" =~ ^0[xX][0-9a-fA-F]+$ ]] || { echo "Invalid $tf1_key address" >&2; exit 2; }
        if [[ "$tf1_kind" == START ]]; then tf1_range+=("--start-address=$tf1_value");
        else tf1_range+=("--stop-address=$tf1_value"); fi
    fi
done
exec bash "$tf1_project/scripts/codex/container_engine.sh" run --rm \
    --network none --read-only --platform linux/amd64 \
    --volume "$tf1_project:$tf1_project:ro" --workdir "$tf1_project" \
    docker.io/pspdev/pspdev:latest psp-objdump "$@" "${tf1_range[@]}"
