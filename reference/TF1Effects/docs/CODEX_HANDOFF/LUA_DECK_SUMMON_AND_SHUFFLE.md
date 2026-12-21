# 5G10.110 — Selected Deck Summon / shuffle sequences

Implemented two declarative procedures, plugin IDs3/4 (no new operation code):

```lua
return effect {
  target={zone="deck",player="self",count=1,kind="monster"},
  resolve={native="special_summon_deck_and_shuffle"},
}
```

The alternate native name is special_summon_deck_facedown_and_shuffle. It requests
face-down Defense using108; the first uses109 face-up/native position policy2.
Both retain standard native capacity/Monster/player/Hand-Deck permission and
physical/query/owner checks. No ignore policy, arbitrary position, proper
Fusion/Ritual/event method or G1 target support is added.

Strict topology: G0/G3, own Deck, exactly one CardRef, mandatory Monster kind.
Costs, conditions, on/observe, function target, missing/wrong kind, other zones,
extra resolve keys and unknown procedure names reject. This is not a whole
named-card effect/activation condition or a generic Lua coroutine interface.
The pool keeps existing type filtering; eligibility is rechecked on resolution.
No automatic Special-legality candidate enumerator is inferred from pool count.

## Per-context continuation

104's shared selected-Deck resolver now handles Set2, face-up Summon3 and
facedown Summon4. Original Set semantics/log stay80->7F->0. New sequences use:

1. Phase80: checked own Deck selection, submit existing standard SDK request,
   save private pending tag/controller in unused inline operand4, return7F.
2. Phase7F: consume pending state before shuffle request. On SDK acceptance,
   save private completion tag/controller and return7E; on failure, finish0.
3. Phase7E: clear completion state and finish0 without another command.

Reentry80/7F with pending/completion state returns the expected next phase and
does not replay constructor/shuffle. Selection clears stale private state for
all three supported procedures. Counts must remain1/1; invalid context/module,
changed controller or unexpected phase consumes matching state and fails closed.
The source Deck player is captured before SDK invocation from the selected card,
so a controller change during dispatch cannot redirect shuffle to a wrong Deck.
No per-effect global, last summoned singleton, CardRef discard, borrowed pointer
or native global phase write. Engine owns10CF88 and records callback returns.

Tags5354(Set),5356(face-up),5358(facedown), plus10hex for completion, are private
plugin values, not invented native bits. Controller is low bit. Operand0 and
counts stay intact. The actor/event owner separation and G1 broker are unchanged.
A supplied previous-frame pointer is preserved. Live reload of active effects
or arbitrary nested-frame phase restoration is not proven by this helper.

SDK status is request/invocation, not placement success. In particular108/109
still ignore constructor return. A dispatched request schedules shuffle even
if no arrival was observed; native rules may override requested face/position.
A preflight rejection finishes without shuffle. The extra resume sequences
commands but does not prove queue drain, visible arrival, RNG outcome or UI
completion. No success-contingent LP reward or post-Summon target object is
returned. Real in-game confirmation remains excluded by current user scope.

## Native comparative evidence (REA/local, EU only)

SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI with read-only local PSPDEV objdump, no upload/ELF modification.
Records in build/evidence/5g10_110; complete/exit0/untruncated/unchanged:

| Record | Range | Evidence ID |
|---|---|---|
| rea-facedown-shuffle.json | 8271C..827A0 | ev_c13b302127d7958665735db36ea095609cccbe0da8f5466273e0a635a739bf25 |
| rea-faceup-shuffle.json | 7B9A0..7BA38 | ev_faa510a4a65c7e14ba6ee34881f67daafb4ceab299148d6e45c1ba62504d718d |
| rea-recruit-phase-dispatch.json | 82460..824E0 | ev_09d159f422a95897cf7b457ddbe3565ff63cc1c6db11b969803e3ef9e0b3204d |
| rea-shuffle-return.json | 82784..827AC | ev_13577ba59ca6335031be3e4f14a3e7d42587cabcdaa09d8ec352deb3c4d327f5 |
| rea-native-deck-selection.json | 8257C..82614 | ev_090c940c780c27fd3d03fde8eee60f4227a89c0742939c01d72533a3f3538ca9 |
| rea-native-deck-enumerator.json | AE25C..AE2F0 | ev_a0c3aa2cc7d057fb79e725f8afabb126ae37d08d994c1fbe8a280250fe3ce0a4 |
| rea-native-deck-enumerator-tail.json | AE2F0..AE390 | ev_fd59c4e9f6e8596c83061c05cbd383b65d175fe89c54d1fb392aa755d46dde7a |
| rea-native-enumerator-return.json | AE36C..AE394 | ev_e52ad57bd1adec36dc6675b1ace067b13ef83107068a696d7e23e13bb31946fd |

First short return ranges are completed by separate epilogue records. Adjacent
functions/branches are not all classified. Original native mapping:

- Main row file107B14 contains(4915,82460); candidate row virtual10B0F0 contains
  (4915,AE25C). This independently ties one actual original effect to its
  enumerator; it is not inferred from printed type/name alone.
- AE25C reads player Deck array3A0/count10hex. AE34C loads zone13, AE350 calls
  B88B4 with index in delayAE354. Original native pool therefore comes from Deck.
  Property predicates include Monster, ATK<=1500, matching source attribute,
  D85B8 mode1 and an exclusion queryDAF0C(player,11,4769,serial). The11 here is
  not assumed a zone label; exact predicate args are recorded without naming
  an unproven effect. New generic Lua policy does not borrow this card's filters
  or mode1; it explicitly uses standard SDK mode0.
- Native82460 reads phase10CF88, table109E6C entries120..128; entry120=82784.
  Byte3 bit6 XORs its routed player; byte4 bit2 can suppress this callback.
  These are original path facts, not universal logical-controller/negation rules
  imposed on new G0/G3 procedures.
-82734 requests219D8 face0/position1/flags0;8275C requestsface1/position0/flags0.
  Both paths return120 at82764..8276C. Full original entry atphase120 calls
  C05F8 at82784 (delay supplies routed player) and returns100 at82790; next
  original entry withphase100 completes0 outside the120..128 table.
-7B9CC calls21BE4 (face1 with other effect-specific flags), returns125;
  another phase callsC05F8 at7B9DC, returns1. This is another separate-call
  sequence, not an exact donor policy. The new face-up API retains109's zero
  flags/position2 instead of inheriting8275C Attack or7B9CC flags.

These observations justify a post-shuffle continuation for the new procedures.
They do not prove the whole original admission/cursor UI or new script's native
arrival. Existing frame evidence in NATIVE_RESOLVER_CONTINUATIONS.md establishes
initial80/exact nonzero return storage/stage6 retention; new code uses that
mechanism, not a substitute dispatcher or polling loop.

## Tests / reproducible commands

- python3 tests/test_lua_special_deck_shuffle.py: real compiler/registry/scoped
  selector and production continuation with controlled SDK endpoints. Both faces,
  G0/G3/both controllers, stale marker reset, reindex, repeated80/7F/completion,
  same-ID/different-key copied contexts, source-controller capture, wrong key/
  owner/type/zone/ref/count/phase/engine, rejected schemas and failed shuffle.
- python3 tests/test_native_deck_summon_shuffle_phases.py: unchanged original
  callback construction slices (supplied frame), full native120/100 entries,
  C05F8 and AE25C enumerator.32 request/shuffle/completion chains include both
  raw routing flags and constructor result counterexamples;12 native Deck pool
  cases verify positive and Monster/ATK/attribute/permission/exclusion negatives.
  Imports/cursor/constructor/command endpoint are controlled; queue drain/actual
  move/RNG/game admission excluded.24Kc executes standard MIPS32r2 EXT unchanged.
-104 Set sequence,108/109 SDK/MIPS/Lua regressions; runtime/cost flags; full
  sequential host suite; make all and fresh extracted source build.

Current evidence is host/static+PSPDEV, not PPSSPP. Default five HERO unchanged.
