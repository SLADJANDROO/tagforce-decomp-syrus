#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp="$(mktemp /tmp/tf1_5a1.XXXXXX)"
trap 'rm -f "$tmp"' EXIT
cc -std=gnu99 -Wall -Wextra -O1 -g -DTF1_HOST_TEST -DTF1_DYNAMIC_CARDS -Iinclude \
  src/tf1_new_card.c src/tf1_dynamic_cards.c src/tf1_archetypes.c src/tf1_card_db_overlay.c \
  tests/test_dynamic_metadata_5a1.c -o "$tmp"
"$tmp" tests/fixtures/cards
cc -std=gnu99 -Wall -Wextra -O1 -g -DTF1_DYNAMIC_CARDS \
  -Itests/fixtures/psp_scanner -Iinclude \
  src/tf1_new_card.c src/tf1_dynamic_cards.c src/tf1_archetypes.c tests/test_scanner_5a1.c -o "$tmp"
"$tmp" tests/fixtures/cards
python3 tools/validate_cards.py tests/fixtures/cards
