# Trap and Field/nonfield Spell filters — 5G10.80–81

Evidence: original EU REA, isolated original MIPS and actual API/Lua host tests.
No game/PPSSPP proof. Existing manual own-zone/count1 G0/G3 topology retained.

```lua
return effect {
    target = {zone="deck", player="self", count=1, kind="trap"},
    resolve = function(ctx)
        ctx:selected_to_hand()
        ctx:shuffle_deck()
    end,
}
```

Also accepted: kind="field_spell" or "nonfield_spell". Existing monster/spell
filters remain compatible; spell includes both Field and other native Spells.
Kind omitted remains ANY. These subset names are internal DSL predicates, not
new numeric game card kinds or event codes. No top/fusion/ritual provenance,
cost/filter callback, opponent/G1 selection or activation policy added.

## Native evidence and boundaries

Trap: original enumerator B1010 calls FC0F0 atB1054, compares23 atB105C,
rejects mismatch atB1060 and inserts own Deck viaB88B4 atB1070. Candidate table
file10B418 holds [5520,B1010], matching Un Gatto della Sfortuna in local mapping.
Native base type23 is reused by new SDK condition_card_is_trap, not an ID list.
Original effect timing/top-of-Deck policy are not copied into the Lua selector.

Field classification: original set branch F1AA8 gets selected printed ID and
calls FC108 atF1AB4; comparison2 atF1ABC selects dedicated Field slot10 and
CA12C atF1AD8. Nonmatching subtype calls E381C atF1AF0 for a free S/T position.
This is **routing, not rejection of Field cards**. Earlier prospective inference
of a nonfield-only original branch is invalid. No original placement policy
is patched or reused by a mere kind filter.

The SDK's existing nonfield predicate and new Field predicate both first check
FC0F0==22, then FC108!=2 / ==2. The second getter is the existing named
TF1_DUEL_CARD_ICON_OFFSET. A Trap whose mocked icon is2 does not become a Field
Spell. Native property classification is read at candidate construction and
revalidated after selection and before resolution, together with physical key,
player, zone and counts. No secret data or new author Lua callback enters the
main native thread. Already dispatched operations have no generic rollback.

## Actual REA records

Local official REA6.9.0 + read-only PSPDEV objdump, reader network disabled.
Original SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
All records complete exit0/no truncation/original unchanged, evidence80:

| File | Range | Evidence ID |
|---|---|---|
|rea-trap-enumerator-entry.json|B0FF0..B10E0|ev_87eda72f6bccc17d7fa1e8ba6f3d1ea7a96b279a703360a02cd66fa9a5f23d27|
|rea-nonfield-policy.json|F1AA8..F1BC0|ev_4bd9140eef01e5ff29b3e1db0834c13ab93f2230c1f221be8623899c94922f41|

Exploratory records retained separately:rea-trap-predicate.json B0600..B06C0
(ev_0011b46cfba4a11532bdea07c92ee2a879999b90e3c9006ea12051e6216a3a89)
shows another type23 branch but its containing mode contract was not generalized;
rea-spell-subtype.json AE510..AE5C0
(ev_d8c9e15b449edd36b707dce6c391e4ae80b59deabc47ed02dad54a19458f671d)
compares raw subtype6, with no public subtype label inferred;
rea-trap-enumerator.json B10E0..B1140
(ev_ade1e9474b19e41ac967e37ff4a86be8149329021c72f5d8fb6c0ca9455d0cf0)
is a different tail containing extra native eligibility logic. Only the complete
B1010 property-only enumerator underlies the Trap classifier proof above.

## Tests

```
python3 tests/test_native_trap_enumerator_mips.py
python3 tests/test_native_field_routing_mips.py
python3 tests/test_offfield_monster_predicate_sdk.py
python3 tests/test_lua_offfield_selection.py
bash scripts/codex/run_checks.sh --full
make all
```

Trap CPU test executes original full enumerator for both players on mixed
Monster/Spell/Trap data, verifies type comparison and original5520 binding;
imported property and pool insertion explicitly mocked. Field CPU test executes
six original fragments for players0/1 and raw subtypes0/2/6, stops explicitly
atF1B00 before the next parent continuation. Selected-entry/subtype/placement
helpers mocked. Neither CPU test executes final native pool/game mutations.

SDK test links actual tf1_api.c, predicates and bounded candidate enumeration:
all five predicates and ANY over Hand/GY/Deck/both players, zero IDs and absent
engine, type guard before subtype access, legacy behavior. Only imported getter
and insert endpoints are disposable x86 ABI stubs. Lua test uses actual parser,
worker, native bridge and scoped candidate registry; verifies both controllers,
correct pool filter, kind changes after selection, invalid kind/argument types
and existing failure isolation. Native getters/effects have controlled mocks.
Instruction-level execution does not establish UI/queue admission or gameplay.
