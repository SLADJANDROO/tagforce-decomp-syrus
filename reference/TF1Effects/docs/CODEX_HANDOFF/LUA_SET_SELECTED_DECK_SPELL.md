# 5G10.103 — Set a selected Deck Spell

Status: implemented Lua bridge, host/native packet tests and PSPDEV build
verification below. Not game-proven. No emulator/ISO used in this milestone.

```lua
return effect {
  target = {zone="deck", player="self", count=1, kind="nonfield_spell"},
  resolve = function(ctx)
    ctx:set_selected_deck_spell()
  end,
}
```

RESOLVE-only method with no extra arguments. Uses the existing native own-Deck
count1 selection, including its physical key, G0/G3 registration and native
predicate. Off-field selections do not fabricate ctx.targets field coordinates.
The native callback revalidates zone, owner, physical reference and optional
kind, then invokes the existing effect_set_selected_deck_spell(ctx,0) SDK.
The SDK checks the real current descriptor, requires a non-Field Spell and
chooses the first empty own S/T slot5..9. Full S/T field, Trap, Monster,
Field Spell, changed key, opponent selection or missing engine fail closed.
The optional filter improves selection; SDK type validation is mandatory even
without the filter. Append-only opcode26 preserves previous opcode values.
One Set per worker reply: duplicate calls raise a Lua error and discard that
reply before dispatch. Native placement is queued, so safety must not depend
on the selected card already moving before a second call.

This operation only requests Set. It does not install an activation lock or
schedule a shuffle. A standalone complete card that searches the Deck and
must shuffle after placement needs a native phased continuation; do not infer
that immediately calling shuffle_deck reproduces that continuation. Existing
SDK documentation explicitly requires yielding before that shuffle. This
milestone does not implement that scheduler or claim a full Ancient Gear Drill
clone. A successful SDK status is command acceptance, not observed placement.
Earlier accepted native actions are not rolled back by a later SDK rejection;
worker validation errors discard the unsubmitted operation reply.

## Binary evidence (private local original)

EU SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI inspect-with-objdump via local read-only PSPDEV wrapper; network
is disabled in the provider. Actual PRX type preserved; Ghidra not substituted
or claimed. Retained JSON in build/evidence/5g10_103/:

| Evidence | Range | REA id |
|---|---|---|
| rea-set-deck-spell.json | C440C..C4530 | ev_8b35a843ede46598b0d707aa73c43c76658f06b0e9559aa16d20dba4fbc6c465 |
| rea-native-drill.json | F19E0..F1D80 | ev_281ca0aa2faeabd026edcdf240084667686d4662cad619618a8076f16dfdd84a |

Both exit0, complete, untruncated, artifact unchanged. C440C masks and packs
seven PSP EABI arguments (a0..a3,t0,t1,t2), tail-jumps CD700 atC4454 with
opcode41 in its delay slotC4458 (24040041). Output:
(a0,a1,a2,a3)=(0x41,source_player|(zone<<1)|(key<<6),dest_player|(slot<<1),face|(flags<<8)).
Native serial field is10 bits; our existing selected-card identity is9 bits.
No invented new identity scheme or generic event code was introduced.

Native positive: original registration row for6574 Trivella-Ingranaggio Antico
has resolveF19E0. F1B20 sets sourceDeck13; F1B48 JALC440C (0C031103),
F1B44 t1=0 and delay slotF1B4C t2=0. F1B54 returns125. Next phaseF1B6C
callsC14B4 (activation restriction) separately, and phase100 callsC05F8 atF1BEC
(shuffle). Counterexample: the queued Set packet alone contains none of this
subsequent activation-lock/shuffle procedure. Range evidence includes later
unrelated function bytes; only the identified F19E0..F1C08 procedure is claimed.
Consumer41 placement/admission, activation timing and rendering remain untested.

## Reproducible verification

- python3 tests/test_lua_deck_set.py: real Lua, registry and scoped selector;
  G0/G3, both owners, reindex, optional nonfield filter, wrong owner/key/zone/
  counts/reference/arity/type, native rejection and stop of following LP;
  duplicate Set drops reply, no implicit shuffle.
- python3 tests/test_selected_deck_set_sdk.py: unchanged API/getter with x86
  import stubs, both controllers, all five first-free S/T positions, full zone,
  mandatory type check and identity/owner failures. Not original MIPS execution.
- python3 tests/test_selected_deck_set_mips.py: original C440C instructions,
  5120 cases (2 controllers *512 physical keys *5 destinations), CD700 captured.
  Checks packet, preserved stack and return. Queue consumer explicitly mocked.
- bash scripts/codex/run_checks.sh --full: sequential regression suite.
- python3 tests/test_5g5_runtime_context.py: runtime/cost compile variants.
- make all: default real PSPDEV build and unchanged five-HERO staging.

All original material stays local. Example syntax above is a primitive demo,
not a default staged card or a claim of complete Deck-search timing support.
