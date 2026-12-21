# Native off-field kind filters — 5G10.78–79

Status: static original REA, isolated original MIPS functions and real C/Lua
host integration. No PPSSPP or complete-game admission/selection proof.

## Author contract

```lua
return effect {
    target = {zone="graveyard", player="self", count=1, kind="spell"},
    resolve = function(ctx) ctx:selected_to_hand() end,
}
```

`kind="monster"` is also supported. Kind omitted preserves the existing all-card
selection. Applies to own Hand/GY/Deck and count1/manual G0/G3 only. No arbitrary
Lua filter callback, opponent zone, trap kind, cost, G1 selector or multi-choice
support is implied. Unknown values, booleans, functions, numbers and embedded
NUL strings are rejected. These are exact strings, not a prefix match.

The existing scoped candidate registry supplies the native C predicate to
candidates_add_from_zone. No carrier-ID callback fallback or new pool is added.
Counts and list-building use the same predicate. Actual selection and each
resolution recheck the predicate together with native physical CardRef,
player/zone/counts. A forged or stale choice that does not match is rejected;
same printed ID does not replace physical identity. No hidden card table is
exported as ctx.targets. No main-thread author Lua callback is introduced.

The plan field is appended after the existing off_field_zone. It is internal
C metadata, not a change to the game's native queue layout or Lua IPC message.
Unknown internal kind fails closed. A native property getter determines kind;
no invented card-ID dictionary or printed summon-type inference is used.

## Original positive and negative examples

Monster: Monster Reborn4842 candidate ADBCC calls FC150 atADC20, rejecting false
before its separate revival authorization E9A88 atADC38. B88B4 insertion atADC50
uses source GY0E. Its native two-player loop is not copied into the custom own-
zone contract, nor is its summon authorization copied into a generic kind filter.
Exact4842 registration at file10119C is checked by the CPU test.

Spell: shared enumerator AD5E0 calls FC0F0 atAD624 and compares returned native
base type22 atAD62C. A nonmatching result branches atAD630, skipping insertion
AD640. It enumerates only own GY. Original candidate bindings at file10B0B8
[4434,AD5E0] and10B350 [5354,AD5E0] are exact-byte checked: Mago della Fede and
Riproduzione Magica in the local original mapping. Costs, native Group1 timing
and effect-specific activation rules are not imported into Lua G0/G3.
Existing SDK condition_card_is_monster and condition_card_is_spell reuse these
same native getter offsets/semantics; imported implementations remain outside
this module, as documented in NATIVE_DEFERRED_COMMAND_STORAGE.md.

## Actual REA evidence

Read-only local PSPDEV objdump through official REA6.9.0, no reader network.
Original EU SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

- ADBCC..ADC90, build/evidence/5g10_78/rea-monster-predicate.json,
  ev_4c1b99dcac216147c10cdb93f2908e09199be0cded6fc77d246dbc01b3e7cd54.
- AD5D0..AD690, build/evidence/5g10_79/rea-spell-predicate.json,
  ev_11181c03ecde1a8d6ed759b45a4ee99baf9a528cc217303d5927c8618d20f67e.

Both complete exit0/no truncation/unchanged original.

## Reproduction and evidence limits

```
python3 tests/test_lua_offfield_selection.py
python3 tests/test_offfield_monster_predicate_sdk.py
python3 tests/test_native_monster_enumerator_mips.py
python3 tests/test_native_spell_enumerator_mips.py
bash scripts/codex/run_checks.sh --full
```

Lua test links actual worker/native bridge/candidate registry, checks both
kinds, both controllers, legacy no-kind behavior, mixed candidate counts,
revalidation after changed selected kind, wrong-kind selection, malformed DSL
and failure isolation. Native effects and property values use counted mocks.
SDK test links real tf1_api.c and its native property/pool adapters; disposable
x86 ABI stubs replace only imported property/insert calls. It verifies positive
and negative predicates, zero-ID skip, no-filter compatibility on all3 zones
and both players, and missing-engine fail closed.

CPU tests execute original enumerator instructions in local Unicorn2.1.2.
Monster test keeps property and revival gates separate; Spell test checks exact
base-type22 comparison and own-zone iteration. Imported getters/gates and native
pool insertion are explicitly mocked. These tests do not establish original
property contents, UI timing, queue admission or gameplay behavior. No universal
notification collector or new event alias follows from kind filtering.

## 5G10.80–82 extension

Earlier Trap/subtype limits are superseded by kind=trap,field_spell,
nonfield_spell. Same own-zone/count1/manual contract; spell remains all Spells.
TRAP_FIELD_KIND_FILTERS.md has current evidence; LUA_DESCRIPTOR_BYTE_VALIDATION.md
records exact NUL key/value rejection and reproduced parser regression.
