# Deferred resolver continuation producer — 5G10.88

Evidence: original EU REA disassembly and bounded original CPU execution.
No game execution, transport attribution or command19 replay-consumer proof.
This is a second continuation driver, not evidence of arbitrary nesting safety.

## Original 2F7B8 protocol

Current context is `10CCE0 + 24*10CE64`. The word10CE64 here is a
zero-based index, unlike10CE60's count in4BA48. Previous context is current-24
when index>0, otherwise0.2F7F8 reads protocol byte **10C9DF**:

| State | Observed action | Outer return |
|---|---|---|
|0|Set10CF88=80, clear10CF8C/10CF90, set protocol1, fall through to resolver|as state1|
|1|Set10CE6C=current; call49744(current,previous); store exact result to10CF88. Nonzero keeps1; zero changes protocol to2|0|
|2|Call EFA80(command19,a1=-1,payload,length). Payload is current/24bytes if no previous, otherwise previous/48bytes|1|

Command **0x19** is decimal25. It is distinct from Lua worker opcode19
(decimal SELECTED_TO_HAND); these command spaces must not be conflated. State2 does not call the resolver, reset the
protocol byte or clear phase. Serialization occurs on the invocation AFTER
state1 returns0: its store to state2 does not fall through to serialization.
No application-level name or network behavior is inferred from that command.
The producer's payload pointer is transient; tests capture bytes during EFA80,
not a promise that the downstream queue keeps that pointer. See the earlier
native deferred storage analysis for the separate storage obligation.

## Caller and ownership

Aligned direct-JAL inventory over the executable .text finds one call to2F7B8:
**2F9BC**, opcode **0C00BDEE**, delay00000000, original file2FA1C.
Indirect callers remain unenumerated. In2F8B0, branch2F9B0 tests bit6 of
10C9D1 after higher-priority branches. When producer returns0,2F9C4 branches
out without the completion-bit clearing path. A nonzero return reaches
2F9CC..2F9EC, clearing bit6. The full caller bit6 path is also CPU-executed with other priority flags clear;
its other branches remain unexecuted. Other priority branches,
protocol initialization/reset and full command19 consumer remain unresolved.

Counterexample: calling state2 twice emits command19 twice with identical bytes.
State2 is not idempotent and has no self-contained cleanup. A private Lua loop
or arbitrary retry would violate the native caller's completion ownership.
PhaseFFFFFFFF remains suspended/state1, not an error/completion tag.
A missing registry row inherits49744's return0 and advances to state2.
These are observed paths, not a new public Lua API or permission to suppress
native completion. Nothing here establishes per-frame phase/scratch save/restore.

## REA ledger

Official retained REA6.9.0; local PSPDEV objdump reader, readonly/no network.
SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

-2F780..2F8B0: `build/evidence/5g10_88/rea-native-phase-access.json`,
 ev_3fc01d1890f8ade22512b9f31b0e8d5d5ae88cd2bfcc204ba5f7e8aa6d149985.
-2F8B0..2F9E0: `rea-native-phase-driver.json`,
 ev_6c44710a197ba6a767715d559da11c2466f0925c8daa51f463ee88902fd03a60.
- Caller bit-clear tail2F9E0..2FA08: `rea-native-phase-driver-tail.json`,
 ev_5136b976538aae37a91c448f341bec64979e0a25e2ec7cef1a9fd78526f3bc68.
- `callers-2f7b8.json`: hash-gated direct aligned JAL inventory; not value flow.

## Reproduce and boundaries

```
python3 tests/test_native_deferred_resolver_mips.py
python3 scripts/codex/inventory_native_queue.py \
  --original originals/gmodule/libduel_eng.prx --target 0x2F7B8
```

Unchanged original2F7B8 and49744 execute in Unicorn. Lookup48D74 and serializer
EFA80 are controlled imports; an explicit four-instruction MIPS probe returns
7E/FFFFFFFF/0. Checks index0/1/3, current/previous pointers, first-entry reset,
resume scratch preservation, exact phase, missing-row behavior,24/48byte payload,
next-invocation serialization and repeated-completion counterexample. No native
consumer, other caller priority branches, real effect admission or game claimed.
The full2F8B0 bit6 path additionally verifies suspension keeps bit6, completion
serializes only on next invocation and clears bit6, preventing repeat submission.

## 5G10.89–90 follow-up

[NATIVE_RESOLVER_COMMAND_REPLAY.md](NATIVE_RESOLVER_COMMAND_REPLAY.md) closes
the bounded local command18/19 consumer gap with original-code CPU tests,
including65BF0 physical signature gates. Actual transport, full setup/cleanup
and nested lifetime guarantees remain unresolved; no game proof is added.
