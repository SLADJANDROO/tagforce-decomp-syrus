# 5G10.105 — Set a Trap from own Graveyard

Opt-in alternative for the existing reserved demo slot in card.toml. Do not
combine same-ID variants101/102/104/105. Default make all still stages the same
five HERO and existing metadata demos. No artwork/new GIM supplied.

The native own-GY selector retains physical identity. The Lua method accepts
own Hand or GY, Trap or non-Field Spell, first free own S/T position. This
example restricts the pool to Traps. No extra ID/index is passed to Lua.
No implicit shuffle, source-card activation lock or permission to activate a
newly Set Trap in the same turn is supplied. Consumer placement/timing and
custom metadata/UI remain unproved in-game.

```
python3 tools/validate_cards.py examples/5G10_105_spell_trap_set/cards
python3 tools/stage_cards.py --project examples/5G10_105_spell_trap_set \
 --output build/spell-trap-set-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_spell_trap_set.py
python3 tests/test_selected_spell_trap_set_sdk.py
python3 tests/test_selected_spell_trap_set_mips.py
```

Tests exercise equivalent Lua descriptors separately from manifest schema/staging.
Contract:../../docs/CODEX_HANDOFF/LUA_SET_SELECTED_SPELL_TRAP.md.
