#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
./tests/run_dynamic_5a1.sh
bin="$(mktemp /tmp/tf1_5a2.XXXXXX)"
trap 'rm -f "$bin"' EXIT
cc -std=gnu99 -O1 -g -Wall -Wextra -DTF1_HOST_TEST -DTF1_DYNAMIC_CARDS \
   -DTF1_THUMB_DIRECT_GIM -DTF1_GRAPHICS_RAM_ALIAS \
   -Iinclude -Itests/fixtures/psp_scanner \
   src/tf1_new_card.c src/tf1_dynamic_cards.c src/tf1_archetypes.c src/tf1_graphics.c \
   src/tf1_graphics_native.c src/tf1_graphics_external.c \
   src/tf1_graphics_ram.c src/tf1_thumbnail_alias.c \
   tests/test_dynamic_multi_5a2.c -o "$bin"
"$bin"
"$bin" --missing-medium
python3 - <<'PYCODE'
from pathlib import Path
p=Path('src/tf1_rental_index_bridge.S').read_text()
assert 'g_tf1_custom_card_state_count' in p
assert 'g_tf1_custom_card_states' in p
assert 'addiu $t0, $t0, 8' in p
q=Path('src/tf1_thumbnail_alias_bridge.S').read_text()
assert 'g_tf1_thumb_texture_by_id' in q
assert 'g_tf1_thumb_registered_by_id' in q
assert r'sw $v0, \slot($v1)' in q
print('5A2 MIPS bridge source invariant checks: OK')
PYCODE
