#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
./tests/run_archetypes_5d0.sh
bin="$(mktemp /tmp/tf1_arch_5d2.XXXXXX)"
trap 'rm -f "$bin"' EXIT
cc -std=gnu99 -O2 -Wall -Wextra -Werror -Wno-error=type-limits \
  -fno-pie -no-pie -DTF1_HOST_TEST -DTF1_NATIVE_ARCHETYPES -Iinclude \
  src/tf1_new_card.c src/tf1_dynamic_cards.c src/tf1_archetypes.c \
  tests/test_archetypes_native_5d2.c -o "$bin"
"$bin"
if [ "${1:-}" != "" ]; then python3 tests/test_archetypes_prx_5d2.py "$1"; fi
