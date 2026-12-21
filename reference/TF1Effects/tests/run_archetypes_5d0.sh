#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
bin="$(mktemp /tmp/tf1_archetypes.XXXXXX)"
trap 'rm -f "$bin"' EXIT
cc -std=gnu99 -O2 -Wall -Wextra -Werror -Wno-error=type-limits -DTF1_HOST_TEST -Iinclude \
 src/tf1_new_card.c src/tf1_dynamic_cards.c src/tf1_archetypes.c \
 tests/test_archetypes_5d0.c -o "$bin"
"$bin"
python3 tests/test_archetypes_hook_static.py
