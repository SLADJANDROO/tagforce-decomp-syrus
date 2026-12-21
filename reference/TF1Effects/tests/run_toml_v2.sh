#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
out="$(mktemp /tmp/tf1_tomlv2.XXXXXX)"
trap 'rm -f "$out"' EXIT
cc -std=gnu99 -O2 -Wall -Wextra -Werror -Wno-error=type-limits \
  -DTF1_HOST_TEST -Iinclude src/tf1_new_card.c src/tf1_dynamic_cards.c \
  src/tf1_archetypes.c tests/test_toml_v2.c -o "$out"
"$out"
python3 tools/validate_cards.py tests/fixtures/cards
