# Native resolver continuation frame — 5G10.87

Status: EU binary REA disassembly + original MIPS execution of selected frame
paths. Not an emulator/game observation. This narrows 85–86's scheduler gap;
it does not establish admission, queue replay or general composable Lua yield.

## Verified ABI and phase ownership

Original frame function **4BA48**, selected stage6 path:

- Depth **10CE60** selects a **24-byte** frame: current context is
  `10CCE0 + 24*(depth-1)`. At depth1, second callback argument is0;
  at depth>=2 it is `current-24`, the previous native frame pointer.
  Instructions4BA78..4BAAC derive these values; no arbitrary Lua pointer is used.
- Stage **10CF84** dispatches5 at4BB04 to4D0BC,6 at4BAF8 to4D1EC,
  and7 at4BAEC to4D240. Branch-likely delay slots carry live context/base.
- Initialization4D0BC..4D0D8 writes current context to **10CE6C**, phase
  **10CF88=80**, and clears scratch **10CF8C/10CF90**. Further stage5
  preparation/admission calls are outside the executed initialization slice.
- Reentry4D1EC calls49B6C first. If not deferred,4D200 calls **49744**
  with `(current, previous)` and4D20C stores its exact32-bit return in10CF88.
- Nonzero phase retains stage6; zero increments10CF84 to7. Both outer paths
  return1. That outer return1 is therefore NOT the resolver's completion value.
  There is no observed normalization to boolean or automatic decrement.
-4DE24..4DE50 restore saved registers and SP through the original epilogue.

Dispatcher49744 uses48D74 to obtain a native row and calls row+4 (slot0)
with the same two arguments at497E4/497E8. Missing row or callback returns0.
This is a completion fallback, not a new activation or cancellation protocol.
The 6517 branch (flagbyte4 bit5 plus halfword24 ID6517) bypasses slot0:
when bit2 is clear it calls2DE4C, then sets bit3 and returns0. Its effect
semantics are not labeled here; preserving native dispatch retains the branch.

Second-argument provenance is now statically proven on stage6. The earlier
slice-only probe deliberately passes an arbitrary32-bit value to verify exact
forwarding; full-entry tests separately prove real previous-frame derivation.
This is no longer an unknown ABI on this path. Other callback slots need their
own provenance checks; their `previous` parameter names alone are no evidence.

## Deferred gate and counterexamples

49B6C returns0 when111C7C is0. Otherwise it returns whether
`10C084 != ((context.byte2 & 1) XOR ((context.byte3 >> 6) & 1))`.
Under that deferred result the stage6 path skips the local resolver and retains
the existing phase. This gate does not itself serialize a command; no network
semantics are inferred. All8 combinations of side/bit6/current-side are tested.

Nonzero returnFFFFFFFF remainsFFFFFFFF/stage6, not completion or an exception.
A missing registry row completes locally with0. Therefore resumable code must
preserve registry/lifetime availability; this evidence does not authorize
reloading/removing an active effect or a private polling loop. See85's explicit
no-consumer counterexample: calling7E without native movement completion repeats
the same key. Frame scheduling and movement completion are distinct obligations.
Native phase/scratch are shared globals on this observed path; per-frame save/
restore for arbitrary nested continuations has NOT been reconstructed here.

## Evidence ledger (local/private)

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0, PSPDEV cross-objdump read-only wrapper, network off.
All JSON files in `build/evidence/5g10_87/` are complete and original unchanged:

| File | Range | REA Evidence ID |
|---|---|---|
| rea-native-frame-prologue.json |4BA48..4BBC0|ev_ed56bb591140c5e824658b3d3af95aba2e1e92db62a380a35c5432677e6674ee|
| rea-native-resolver-frame.json |4CF80..4D280|ev_25022bea134cfd2fb082638e46969fbc3204ae7972bea2eff7d4d88238975f94|
| rea-native-resolver-dispatch.json |496C0..49B70|ev_691c5d0189a01ceb23c1b53956eda3a784925a7e006ced52d8b19fe8fe7f911e|
| rea-native-resolver-gate.json |49B6C..49C20|ev_19f92c741e7eb6d10bfdc27b10b18c784cfe75fbebcb0c3c456f0ddc685ff8a4|
| rea-native-frame-epilogue.json |4DE20..4DE70|ev_975aaaf6bbf1268b84b1599f4e9a9837354a83f133a1e1f8aede817d9316a8d4|
| rea-native-frame-entry.json |4BC00..4BE40|ev_dc4bb26b5b41369d8dd5acf678c7705fb6d1188bd8b23e9da243331e37e9e270|

The final range concerns a different internal stage branch; its `s1` writes
must NOT be substituted for the stage6 prologue's previous-frame pointer.

## Executed checks and explicit boundaries

`python3 tests/test_native_resolver_frame_mips.py`

Hash-gated original MIPS in Unicorn: init slice; actual49744/49B6C; exact returns
0/1/7D/7E/7F/80/FFFFFFFF; null row/callback;8 deferred cases;6517 branch;
SP/saved register preservation. Synthetic MIPS callback has explicit TB-cache
invalidation when its constant changes (otherwise Unicorn reuses stale code).

Then16 integrations execute **4BA48 at stage6 through original epilogue**, the
original dispatcher, full F30E4 and original C08C4/C0A10/C41B0/C05F8 producers:
depth1/2 x active0/1 x empty/one-sided/both piles. Native-derived current and
previous pointers, exact phases, movement order, one shuffle per nonempty pile
and batch closure verified.48D74 lookup, DF014/FC1C8 and queue enqueue imports
are controlled; pile mutation between invocations models the consumer explicitly.
Full native lookup, consumer/RNG, admission stages0–5, cleanup stage7 and nested
scheduler interleaving remain unexecuted. No game-runtime confirmation claimed.

## Next dependent work

Trace native frame enter/leave and phase/scratch save/restore before exposing
composable continuations or simultaneous effects. Then reconstruct selection
callback and cleanup lifetimes, rather than adding a Lua coroutine/event bus.

## 5G10.89–90 follow-up

[NATIVE_RESOLVER_COMMAND_REPLAY.md](NATIVE_RESOLVER_COMMAND_REPLAY.md) closes
the bounded local command18/19 consumer gap with original-code CPU tests,
including65BF0 physical signature gates. Actual transport, full setup/cleanup
and nested lifetime guarantees remain unresolved; no game proof is added.
