# 5G10.107 — Native mass Spell/Trap destruction

Opt-in variant of the existing reserved demo ID, stated only in card.toml.
Do not combine same-ID demo variants. Default make all keeps five HERO and
existing metadata demos. No new artwork/GIM is supplied.

No target callback is needed. One native mask includes both players' S/T and
Field positions, excluding a resolving source only if its current physical
identity matches. Same-name/card-ID copies remain separate. The alternate
instant policy is ctx:return_all_spells_traps_to_hand(); replace the method
call to request return instead of destruction.

This demonstrates a primitive, not the full Heavy Storm activation condition.
Empty non-source S/T set returns unavailable and stops following operations.
Native admission/replacements remain authoritative; a successful SDK status
means requested, not that every masked card moved. Current Lua bridge/game
animation and native batch completion are not PPSSPP-proven.

```
python3 tools/validate_cards.py examples/5G10_107_mass_spell_trap/cards
python3 tools/stage_cards.py --project examples/5G10_107_mass_spell_trap \
 --output build/mass-spell-trap-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_mass_spells_traps.py
python3 tests/test_mass_spells_traps_sdk.py
python3 tests/test_mass_spells_traps_mips.py
```

Manifest/staging and equivalent Lua/API/MIPS contracts are tested separately
from actual custom metadata/UI. Contract:
../../docs/CODEX_HANDOFF/LUA_MASS_SPELL_TRAP_ACTIONS.md.
