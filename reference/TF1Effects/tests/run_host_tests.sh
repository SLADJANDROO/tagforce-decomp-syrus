#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p build
# Read-only graphics groundwork: does not mutate the original CIP/CPM archives.
gfx_tmp=$(mktemp /tmp/tf1-graphics.XXXXXX)
cc -std=c99 -Wall -Wextra -Werror -Iinclude \
  tests/test_tf1_graphics.c src/tf1_graphics.c -o "$gfx_tmp"
"$gfx_tmp"
rm -f "$gfx_tmp"
python3 tests/test_psp_build_config.py
python3 tests/test_ownership_guard_static.py
python3 tests/test_rental_state_native_path.py
# Two independent custom IDs, restrictions and unlock bits (no PSP toolchain).
restr_tmp=$(mktemp -d /tmp/tf1-restrictions.XXXXXX)
printf 'TF1_NEW_CARD_ID(4661)\nTF1_NEW_CARD_ID(4662)\nTF1_NEW_CARD_ID(4663)\nTF1_NEW_CARD_ID(4664)\n' > "$restr_tmp/tf1_new_cards.inc"
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
  -I"$restr_tmp" -Iinclude tests/test_custom_restrictions.c src/new_cards/card_4661.c \
  src/tf1_new_card.c src/tf1_custom_card_state.c -o "$restr_tmp/verify"
"$restr_tmp/verify"
rm -rf "$restr_tmp"
echo "custom card banlist: 3,1,2,0; independent session states: OK"
python3 tools/generate_spell_group_map.py
python3 tools/generate_card_group_map.py
python3 tools/generate_secondary_map.py
python3 tests/test_existing_spell_gate.py
python3 tests/test_existing_card_gate.py
python3 tools/validate_existing_card_ids.py
printf '%s\n' src/cards/card_*.c \
  | sed -E 's#src/cards/card_([0-9]+)\.c#TF1_CARD(\1)#' \
  > build/tf1_cards.inc

cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_HOST_TEST \
  -Itests/host_psp -Iinclude -Ibuild \
  tests/test_registry.c tests/host_stat_operations.c src/tf1_registry.c src/tf1_candidate_registry.c \
  src/tf1_api.c src/tf1_filters.c src/tf1_spells.c src/tf1_spell_program.c src/cards/card_*.c \
  -o /tmp/tf1_registry_test
/tmp/tf1_registry_test
cc -std=gnu99 -Wall -Wextra -Werror -Itests/fixtures/registry_bindings -Iinclude \
  tests/test_registry_bindings.c src/tf1_registry.c -o /tmp/tf1_registry_bindings_test
/tmp/tf1_registry_bindings_test
echo "multi-group registry binding validation host test: OK"

cc -std=gnu99 -O0 -Wall -Wextra -Werror -fno-pie -no-pie -DTF1_HOST_TEST \
  -Itests/host_psp -Iinclude -Ibuild \
  tests/test_candidate_registry.c tests/host_stat_operations.c src/tf1_candidate_registry.c src/cards/card_*.c \
  src/tf1_api.c src/tf1_filters.c src/tf1_spells.c src/tf1_spell_program.c \
  -o /tmp/tf1_candidate_registry_test
/tmp/tf1_candidate_registry_test

cc -std=gnu99 -O0 -Wall -Wextra -Werror \
  -Iinclude tests/test_filters.c src/tf1_filters.c \
  -o /tmp/tf1_filters_test
/tmp/tf1_filters_test

cc -std=gnu99 -O0 -Wall -Wextra -Werror -fno-pie -no-pie \
  -Iinclude -Ibuild tests/test_spell_authoring.c src/tf1_spells.c src/tf1_filters.c src/tf1_spell_program.c \
  src/cards/card_*.c -o /tmp/tf1_spell_authoring_test
/tmp/tf1_spell_authoring_test

# Illustrative replacement for an existing Spell ID: compile-only, not linked.
cc -std=gnu99 -Wall -Wextra -Werror -fsyntax-only -Iinclude -Ibuild \
  examples/card_4348_discard_cost_variant.c examples/card_4348_no_target_variant.c

# New-card metadata and effectless registration isolated from vanilla fixtures.
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
  -Itests/fixtures/new_card -Iinclude \
  tests/test_new_card.c tests/fixtures/new_card/card_4661.c \
  src/tf1_new_card.c src/tf1_registry.c -o /tmp/tf1_new_card_test
/tmp/tf1_new_card_test
echo "new-card registry, properties, tags, Fusion/Ritual and fallback: OK"

cc -std=gnu99 -Wall -Wextra -Werror -Iinclude tests/test_image_probe.c src/tf1_image_probe.c -o /tmp/tf1_image_probe_test
/tmp/tf1_image_probe_test
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_IMAGE_SWAP_TEST -Iinclude tests/test_image_probe.c src/tf1_image_probe.c -o /tmp/tf1_image_probe_swap_test
/tmp/tf1_image_probe_swap_test
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_IMAGE_NEW_CARD_DONOR -Iinclude \
    tests/test_image_probe.c src/tf1_image_probe.c -o /tmp/tf1_image_new_donor_test
/tmp/tf1_image_new_donor_test

# Native password decoder and hook regression, using isolated card fixture.
for mode in observe donor; do
  opts=(-DTF1_ENABLE_NEW_CARDS -DTF1_PASSWORD_PROBE)
  if [ "$mode" = donor ]; then opts+=(-DTF1_PASSWORD_DONOR_TEST); fi
  cc -std=gnu99 -Wall -Wextra -Werror "${opts[@]}" -DTF1_HOST_TEST \
    -Itests/fixtures/new_card -Iinclude \
    tests/test_password_probe.c tests/fixtures/new_card/card_4661.c \
    src/tf1_new_card.c src/tf1_password_probe.c -o "/tmp/tf1_password_${mode}_test"
  "/tmp/tf1_password_${mode}_test"
done

# Same routing code against the actual embedded 4661 descriptor and 22222222u.
python3 tools/prepare_new_card_list.py 4661
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_TEST_REAL_CARD \
  -DTF1_ENABLE_NEW_CARDS -DTF1_PASSWORD_PROBE -DTF1_PASSWORD_DONOR_TEST \
  -DTF1_HOST_TEST -Iinclude -Ibuild \
  tests/test_password_probe.c src/new_cards/card_4661.c \
  src/tf1_new_card.c src/tf1_password_probe.c -o /tmp/tf1_password_real_test
/tmp/tf1_password_real_test

python3 tools/audit_existing_spell_coverage.py --output /tmp/tf1_spell_inventory_test.csv >/tmp/tf1_spell_inventory_test.log
# Multi-context fixture is isolated from compiled game cards.
program_tmp=$(mktemp -d /tmp/tf1-card-program.XXXXXX)
trap 'rm -rf "$program_tmp"' EXIT
printf 'TF1_CARD(4468)\nTF1_CARD(4335)\n' > "$program_tmp/tf1_cards.inc"
cc -std=gnu99 -O0 -Wall -Wextra -Werror -Iinclude -I"$program_tmp" -Ibuild \
  tests/test_card_program.c src/tf1_registry.c -o "$program_tmp/test"
"$program_tmp/test"
echo "multi-context card program host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -fno-pie -no-pie \
  -Itests/host_psp -Iinclude -Ibuild tests/test_secondary_registry.c \
  src/tf1_secondary_registry.c -o "$program_tmp/secondary_test"
"$program_tmp/secondary_test"
echo "ordered secondary registry host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude \
  tests/test_relations.c src/tf1_relations.c -o "$program_tmp/relation_test"
"$program_tmp/relation_test"
echo "field identity and relation dispatch host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Itests/host_psp -Iinclude \
  tests/test_stats.c src/tf1_stats.c -o "$program_tmp/stats_test"
"$program_tmp/stats_test"
echo "additive stat backend host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude \
  tests/test_chain.c src/tf1_chain.c -o "$program_tmp/chain_test"
"$program_tmp/chain_test"
echo "chain adapter host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude \
  tests/test_resolution.c src/tf1_resolution.c -o "$program_tmp/resolution_test"
"$program_tmp/resolution_test"
echo "resumable resolution sequence host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude \
  tests/test_damage.c src/tf1_damage.c -o "$program_tmp/damage_test"
"$program_tmp/damage_test"
echo "effect damage router adapter host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude \
  tests/test_stat_formula.c src/tf1_stat_formula.c -o "$program_tmp/stat_formula_test"
"$program_tmp/stat_formula_test"
echo "source stat formula evaluator host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Itests/host_psp -Iinclude \
  tests/test_stat_formula_backend.c src/tf1_stat_formula.c src/tf1_stat_formula_backend.c src/tf1_equipment_formula.c -o "$program_tmp/stat_formula_backend_test"
"$program_tmp/stat_formula_backend_test"
echo "continuous stat formula binding/dispatch host test: OK"
python3 tools/validate_existing_card_ids.py probes/counter_response/cards/card_4863.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild \
  tests/test_counter_probe.c probes/counter_response/cards/card_4863.c -o "$program_tmp/counter_test"
"$program_tmp/counter_test"
echo "counter Trap probe composition host test: OK"
python3 tools/validate_existing_card_ids.py probes/onlyface_stats/cards/card_4348.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild \
  tests/test_onlyface_probe.c probes/onlyface_stats/cards/card_4348.c -o "$program_tmp/onlyface_test"
"$program_tmp/onlyface_test"
echo "ONLYFACE probe composition host test: OK"
python3 tools/validate_existing_card_ids.py probes/monster_flip/cards/card_4434.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild \
  tests/test_monster_flip_probe.c probes/monster_flip/cards/card_4434.c -o "$program_tmp/monster_flip_test"
"$program_tmp/monster_flip_test"
echo "Monster Flip probe composition host test: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude tests/test_continuous_formula_probe.c -o "$program_tmp/continuous_formula_probe_test"
"$program_tmp/continuous_formula_probe_test"
echo "continuous formula probe composition: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude tests/test_dynamic_formula_probe.c -o "$program_tmp/dynamic_formula_probe_test"
"$program_tmp/dynamic_formula_probe_test"
echo "dynamic formula probe: all 1024 field occupancy combinations OK"
python3 tools/validate_existing_card_ids.py probes/integration/cards/card_4348.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild tests/test_integration_damage_probe.c probes/integration/cards/card_4348.c -o "$program_tmp/integration_damage_test"
"$program_tmp/integration_damage_test"
echo "new damage/recovery probe composition OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_position.c src/tf1_position.c -o "$program_tmp/position_test"
"$program_tmp/position_test"
echo "face-down position adapter: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_control.c src/tf1_control.c -o "$program_tmp/control_test"
"$program_tmp/control_test"
echo "native control policy adapter: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude -Itests/host_psp tests/test_new_operations.c src/tf1_counters.c src/tf1_attack.c -o "$program_tmp/new_operations_test"
"$program_tmp/new_operations_test"
echo "counters and temporary attack restriction: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_field_set.c src/tf1_field_set.c -o "$program_tmp/field_set_test"
"$program_tmp/field_set_test"
echo "field-set operations and Deck shuffle: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_st_targeting.c src/tf1_targeting.c -o "$program_tmp/st_targeting_test"
"$program_tmp/st_targeting_test"
echo "Spell/Trap targeting gate: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_usage.c src/tf1_usage.c -o "$program_tmp/usage_test"
"$program_tmp/usage_test"
echo "usage quotas by card and physical identity: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude -Itests/host_psp tests/test_restrictions.c src/tf1_restrictions.c src/tf1_hand.c -o "$program_tmp/restrictions_test"
"$program_tmp/restrictions_test"
echo "six restriction gates and Hand to Graveyard dispatch: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude -Ibuild tests/test_choices_deck.c src/tf1_modes.c src/tf1_deck_tools.c src/tf1_exchange.c probes/choices_deck/cards/card_4348.c -o "$program_tmp/choices_deck_test"
"$program_tmp/choices_deck_test"
echo "mode persistence, branch masks, Deck operations and exchange guards: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_monster_rules.c src/tf1_monster_rules.c -o "$program_tmp/monster_rules_test"
"$program_tmp/monster_rules_test"
echo "native stat/type/attack dispatch policies and face/identity/timestamp guards: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_resolution_inputs.c src/tf1_resolution_inputs.c src/tf1_field_roles.c src/tf1_modes.c -o "$program_tmp/resolution_inputs_test"
"$program_tmp/resolution_inputs_test"
echo "resolution inputs, random discard, Deck/GY swap, ordered roles and resolution menu: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/resolution_inputs/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_turn_procedures.c src/tf1_player_rules.c src/tf1_native_procedures.c -o "$program_tmp/turn_procedures_test"
"$program_tmp/turn_procedures_test"
echo "player rules, token lifecycle, hand snapshots/redraw, inspection and delayed return guards: OK"
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/turn_procedures/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_mixed_monster_tools.c src/tf1_monster_tools.c probes/mixed_monsters/provider.c -o "$program_tmp/mixed_tools_test"
"$program_tmp/mixed_tools_test"
cc -std=gnu99 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -Wl,--gc-sections -fno-pie -no-pie -DTF1_HOST_TEST -Iinclude tests/test_monster_api_extensions.c src/tf1_api.c src/tf1_extended_tools.c -o "$program_tmp/monster_api_test"
"$program_tmp/monster_api_test"
python3 tools/validate_existing_card_ids.py probes/mixed_monsters/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/mixed_monsters/cards/*.c
echo "mixed Monster counter costs/policy guards, source GY identity and face-down summon ABI: OK"
python3 tools/validate_existing_card_ids.py probes/deck_cost_hidden/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/deck_cost_hidden/cards/*.c
echo "Deck mill cost, hidden banish and split source identity: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_extended_tools.c src/tf1_extended_tools.c -o "$program_tmp/extended_tools_test"
"$program_tmp/extended_tools_test"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -DTF1_EXTENDED_PROVIDER_TEST -Iinclude tests/test_mixed_monster_tools.c src/tf1_monster_tools.c probes/extended_mixed/provider.c -o "$program_tmp/extended_provider_test"
"$program_tmp/extended_provider_test"
python3 tools/validate_existing_card_ids.py probes/extended_mixed/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/extended_mixed/cards/*.c
echo "extended mixed rules, physical off-field moves, actual summon destination and policy admission: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_expansion_tools.c src/tf1_expansion_tools.c -o "$program_tmp/expansion_tools_test"
"$program_tmp/expansion_tools_test"
python3 tools/validate_existing_card_ids.py probes/expansion_two/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/expansion_two/cards/*.c probes/expansion_two/provider.c
echo "expansion two corrected mill/masks, native name input, permanent rules, Token sequencing and off-field procedures: OK"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude -ffunction-sections -fdata-sections -Wl,--gc-sections tests/test_composition_tools.c src/tf1_composition_tools.c -o "$program_tmp/composition_test"
"$program_tmp/composition_test"
cc -std=gnu99 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -Wl,--gc-sections -Iinclude -Ibuild tests/test_custom_white.c probes/custom_composition/cards/card_5648.c probes/custom_composition/provider.c src/tf1_composition_tools.c -o "$program_tmp/custom_white_test"
"$program_tmp/custom_white_test"
python3 tools/validate_existing_card_ids.py probes/custom_composition/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/custom_composition/cards/*.c
 echo "custom compositions: configurable Token batch, physical-arrival gates, count formulas, variable cost snapshot: OK"
cc -std=gnu99 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -Wl,--gc-sections -Iinclude -Ibuild tests/test_field_algorithms.c src/tf1_field_algorithms.c probes/field_algorithms/cards/card_4349.c probes/field_algorithms/cards/card_4507.c probes/field_algorithms/cards/card_5648.c probes/field_algorithms/cards/card_5649.c probes/field_algorithms/cards/card_6599.c -o "$program_tmp/field_algorithms_test"
"$program_tmp/field_algorithms_test"
python3 tools/validate_existing_card_ids.py probes/field_algorithms/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/field_algorithms/cards/*.c probes/field_algorithms/provider.c
echo "field algorithms: ties, stale identities, sums, bounded Hand convergence and observed movement: OK"
cc -std=gnu99 -Wall -Wextra -Werror -fno-pie -no-pie -DTF1_HOST_TEST -DTF1_HOST_TEST_RELOCATIONS -Itests/host_psp -Iinclude tests/test_advanced_effects.c src/tf1_advanced_effects.c -o "$program_tmp/advanced_effects_test"
"$program_tmp/advanced_effects_test"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_distinct_modes.c src/tf1_modes.c -o "$program_tmp/distinct_modes_test"
"$program_tmp/distinct_modes_test"
python3 tests/test_advanced_battle_bridges.py
python3 tools/validate_existing_card_ids.py probes/backend_expansion/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/backend_expansion/cards/*.c probes/backend_expansion/provider.c
echo "advanced backend: temporary battle protocol grants, ownership/rollback, transforms, distinct choices and13 source routes PASS"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_primitive_extensions.c src/tf1_state.c src/tf1_counters.c src/tf1_field_set.c -o "$program_tmp/primitive_extensions_test"
"$program_tmp/primitive_extensions_test"
echo "primitive extensions: native effective snapshot, counter transfer and effect-release preflight PASS"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -ffunction-sections -fdata-sections -Wl,--gc-sections -Iinclude tests/test_backend_resources.c src/tf1_monster_tools.c probes/backend_expansion/provider.c -o "$program_tmp/backend_resources_test"
"$program_tmp/backend_resources_test"
echo "independent resource-card payment and matching secondary admission PASS"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_authoring_protocols.c src/tf1_authoring_protocols.c src/tf1_modes.c -o "$program_tmp/authoring_protocols_test"
"$program_tmp/authoring_protocols_test"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Iinclude tests/test_invocation.c src/tf1_invocation.c -o "$program_tmp/invocation_test"
"$program_tmp/invocation_test"
python3 tools/validate_existing_card_ids.py probes/authoring_protocols/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/authoring_protocols/cards/*.c probes/authoring_protocols/provider.c
echo "authoring protocols: ordered modes, mixed CardRefs, aggregate preflight, physical receipts, independent invocations and13 source routes PASS"
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -Itests/host_psp -Iinclude tests/test_capability_extensions.c src/tf1_capability_extensions.c -o "$program_tmp/capability_extensions_test"
"$program_tmp/capability_extensions_test"
python3 tools/validate_existing_card_ids.py probes/capability_gaps/cards/*.c
cc -std=gnu99 -Wall -Wextra -Werror -Iinclude -Ibuild -fsyntax-only probes/capability_gaps/cards/*.c probes/capability_gaps/provider.c
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -ffunction-sections -fdata-sections -Wl,--gc-sections -Iinclude -Ibuild tests/test_capability_modes.c probes/capability_gaps/cards/card_4347.c src/tf1_modes.c src/tf1_field_roles.c -o "$program_tmp/capability_modes_test"
"$program_tmp/capability_modes_test"
echo "capability gaps: atomic three-site ownership, field Level/Type, individual piercing and13 original carrier routes PASS"
cc -std=gnu99 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -Wl,--gc-sections -Iinclude -Ibuild tests/test_dependent_selection.c src/tf1_dependent_selection.c probes/capability_gaps/cards/card_4345.c -o "$program_tmp/dependent_selection_test"
"$program_tmp/dependent_selection_test"
echo "dependent selection: completion search, dead-end pruning, native refs, duplicate exclusion, relational revalidation and no operations on invalid pairs PASS"
echo "all host tests: OK"

# Native card DB RAM overlay fixture, using the real authored 4661 descriptor.
python3 tools/prepare_new_card_list.py 4661
cc -std=gnu99 -Wall -Wextra -Werror -DTF1_HOST_TEST -DTF1_ENABLE_NEW_CARDS \
    -Iinclude -Ibuild \
    tests/test_card_db_overlay.c src/tf1_card_db_overlay.c \
    src/new_cards/card_4661.c src/tf1_new_card.c \
    -o /tmp/tf1_card_db_overlay_test
# Compile the PSP-only allocation branch with fake PSP kernel exports; this
# checks exact sizing, pointer alignment, all six languages and allocation
# failure without a real PSPSDK installation.
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
    -Itests/fixtures/psp_card_db_arena -Iinclude -Ibuild \
    tests/test_psp_card_db_arena.c src/tf1_card_db_overlay.c \
    src/new_cards/card_4661.c src/tf1_new_card.c \
    -o /tmp/tf1_card_db_arena_test
/tmp/tf1_card_db_arena_test
# Regression: native overlay must never use malloc/newlib _sbrk (huge heap).
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
    -Itests/fixtures/psp_card_db_arena -Iinclude -Ibuild \
    -c src/tf1_card_db_overlay.c -o /tmp/tf1_card_db_arena_native.o
if nm -u /tmp/tf1_card_db_arena_native.o | grep -E '[[:space:]](malloc|calloc|realloc|free|_sbrk)$'; then
    echo 'ERROR: native CardInfo overlay references newlib allocator' >&2
    exit 1
fi
/tmp/tf1_card_db_overlay_test
# Compile the PSP-only allocation branch with fake PSP kernel exports; this
# checks exact sizing, pointer alignment, all six languages and allocation
# failure without a real PSPSDK installation.
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
    -Itests/fixtures/psp_card_db_arena -Iinclude -Ibuild \
    tests/test_psp_card_db_arena.c src/tf1_card_db_overlay.c \
    src/new_cards/card_4661.c src/tf1_new_card.c \
    -o /tmp/tf1_card_db_arena_test
/tmp/tf1_card_db_arena_test
# Regression: native overlay must never use malloc/newlib _sbrk (huge heap).
cc -std=gnu99 -O0 -Wall -Wextra -Werror -DTF1_ENABLE_NEW_CARDS \
    -Itests/fixtures/psp_card_db_arena -Iinclude -Ibuild \
    -c src/tf1_card_db_overlay.c -o /tmp/tf1_card_db_arena_native.o
if nm -u /tmp/tf1_card_db_arena_native.o | grep -E '[[:space:]](malloc|calloc|realloc|free|_sbrk)$'; then
    echo 'ERROR: native CardInfo overlay references newlib allocator' >&2
    exit 1
fi

# Shared Lua collection helpers, isolated sandbox and real worker resolution.
python3 tests/test_5g6_collections.py
# New read-only field-query wrappers and multi-scenario batch test.
python3 tests/test_5g6_3_api.py
