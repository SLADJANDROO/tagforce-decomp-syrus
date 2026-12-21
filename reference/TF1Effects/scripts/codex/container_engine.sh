#!/usr/bin/env bash
# Host-only build launcher. Never changes Docker contexts, permissions or labels.
set -euo pipefail

if command -v docker >/dev/null 2>&1 && docker version >/dev/null 2>&1; then
    exec docker "$@"
fi

# Only rootless Podman is an automatic fallback. No daemon startup or install.
if command -v podman >/dev/null 2>&1 &&
   tf1_rootless=$(podman info --format '{{.Host.Security.Rootless}}' 2>/dev/null) &&
   [[ "$tf1_rootless" == true ]]; then
    if [[ "${1:-}" == run ]]; then
        shift
        # keep-id makes --user UID:GID and generated files match the host user.
        # Disable SELinux container separation for this local build only: avoid
        # relabeling the user's entire source tree with :z/:Z.
        exec podman run --userns=keep-id --security-opt label=disable "$@"
    fi
    exec podman "$@"
fi

echo '[TF1BUILD] No working Docker or rootless Podman; explicit DOCKER overrides are supported.' >&2
exit 1
