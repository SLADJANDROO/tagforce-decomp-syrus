# Original phased Banished procedure — 5G10.85–86

Status: original EU REA, bounded original MIPS, actual C/Lua registry/bridge host
verification and PSPDEV build. No PPSSPP/common-game-scheduler execution proof.

## Author contract

```lua
return effect {
    resolve = {native="shuffle_all_banished"},
}
```

Standalone manual G0/G3 only. Both players' Banished piles are processed in the
original active-player order, with original alternate destinations and native
shuffle. It delegates original F30E4; no plugin state machine, worker coroutine,
selected-card singleton, manual queue or copied event dispatcher is introduced.
No cost, condition, target, on, observe, array operations or other actions may
be combined with this descriptor. Each must be absent, not an empty cost table.
One registry row/card; slot0 uses the existing native resolver, slots1..4 zero.
Original effect admission/Fusion condition76C34 is **not** imported or renamed
summon provenance. Builtin name/entry are fixed; Lua cannot supply offsets.

This is one complete native procedure, not generic Lua yield/continuation,
G1 targeting, overlapping effects or arbitrary action-sequence suspension.
Manual native entry contexts must have no operands/CardRefs. The bridge returns
the original phase integer unchanged; it never reruns an author Lua callback on
resume. Missing production module base or invalid plan/context fails closed.
Engine-owned phase/global frame lifecycle remains required. No cancellation or
generic rollback contract is added. Ready log uses two format arguments:
[TF1M] native procedure READY card=... id=1.

## Original protocol

Original Electrum6639 registration at **file**1074B4:
[6639,F30E4,0,76C34,0,0]. Callback ignores its input Card ID and reads native
active player111C60, phase10CF88 and side scratch10CF8C.

-80: reset side0; native begin C08C4; return7F.
-7F: if that side's Banished pile empty, return7D without shuffle; otherwise
  process its last entry through C41B0(player,physicalKey), return7E.
-7E: repeat last-entry movement until native count is0; then C05F8(player),7D.
-7D: advance side; return7F for second player or C0A10/end and0 after both.

The new path keeps original code and phase values. The previous single-card
selected_to_hand/shuffle_selected_into_deck batch adapters remain unchanged;
their documented inter-command timing limitation is not retroactively fixed.

CPU counterexample: invoking7E again without applying the previous queued
movement re-emits the same key. Correct continuation therefore depends on the
native engine's queue-completion discipline. The bridge propagates phases to
that engine; it does not call the callback repeatedly in a private loop.

## Batch and notification boundaries

C08C4/C0A10 execute native depth10CFA8. First open resets pending count10CFB0,
clears10D064 and increments epoch10CFAC; nested open increments depth without
clearing existing pending notifications. Close decrements depth and does not
itself scan/resolve Group1. An invalid unmatched close underflows toFFFFFFFF.
This is original behavior; no public Lua begin/end pair is exposed.

Both batch endpoints test block10CFB4 **before** native deferred route checks.
That differs from A9E94 publication, whose deferred route precedes local block
(see NATIVE_NOTIFICATION_ELIGIBILITY.md). Under active111C7C and route2, begin/
end serialize command10 with two-byte payload1/0; local depth does not change
until native replay. No inferred public route names or network semantics.
The full original procedure preserves these gates and batch calls; generic
plugin batching would need an ownership/deferred-lifetime contract not found here.

## Genuine REA evidence

Official REA6.9.0, read-only local PSPDEV objdump, reader network disabled.
Original SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

- F30B0..F3230, build/evidence/5g10_85/rea-phased-banished-return.json,
  ev_2e6c0fd8c950cf5dcc9e6b4f86312a9f30932a00fec7414bccd5ef91b2181933.
- C08C4..C0B88, rea-native-batch-boundaries.json,
  ev_b5ba9c2751a7a44d766f66b06d985f3243fa3255d002b96e8524b321d72c3a04.

Both complete exit0/no truncation/original unchanged. Native raw table words
and callback instructions hash-gated in tests. Group0 phased-return precedent:
Primal Seed5846 resolver96700 returns suspended phase80 after its native recovery
loop step; see BANISHED_SELECTION_LUA.md. Host registry tests establish G0/G3
row topology/phase propagation, not observed in-game activation of the new form.

## Tests and limits

```
python3 tests/test_native_banished_procedure_mips.py
python3 tests/test_native_batch_boundaries_mips.py
python3 tests/test_lua_native_procedure.py
bash scripts/codex/run_checks.sh --full
make all
```

First CPU test executes original F30E4, C08C4/C0A10, C41B0 and C05F8 bodies.
8 complete controlled scenarios cover active players0/1, empty/both/one-sided
piles, reverse entry order and exactly one shuffle per nonempty processed pile.
Imported lookup/type getter and enqueue are explicit mocks. Applying movement
between callbacks is an explicitly modeled consumer, not the original scheduler.
The no-completion counterexample deliberately omits that model step.

Batch CPU test executes original normal/nested/blocked/deferred branches for
both players, captures only EFA80 command serialization, and records invalid
unmatched-close underflow. Original consumer, RNG/shuffle permutation, final
card legality and arbitrary nested scheduler behavior remain unexecuted.

Real parser/registry/native bridge test covers G0/G3, exact phase returns,
missing/invalid context, unknown names, mixed descriptors, unsupported cost/
condition/target and NUL strings. It needs no worker callback replay; native
delegation is captured by a counted host hook. PSPDEV checks direct production
entry-call compilation; only a future game test could establish actual G0/G3
admission and frame timing. No such game result is claimed.

## 5G10.87 follow-up

[NATIVE_RESOLVER_CONTINUATIONS.md](NATIVE_RESOLVER_CONTINUATIONS.md) now proves
stage6 current/previous argument derivation and exact phase storage with actual
frame-function entry/epilogue plus F30E4 in16 controlled CPU scenarios. Native
lookup/admission, consumer and cleanup remain unexecuted; this narrows the
scheduler gap without upgrading the feature to game-runtime proven.

## 5G10.89–90 follow-up

[NATIVE_RESOLVER_COMMAND_REPLAY.md](NATIVE_RESOLVER_COMMAND_REPLAY.md) closes
the bounded local command18/19 consumer gap with original-code CPU tests,
including65BF0 physical signature gates. Actual transport, full setup/cleanup
and nested lifetime guarantees remain unresolved; no game proof is added.
