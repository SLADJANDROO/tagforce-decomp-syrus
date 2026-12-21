# Final native frame states and action39 — 5G10.95–96

Status: original EU REA disassembly and original MIPS function execution, with
explicit controlled imports. No PPSSPP or full native queue/scheduler proof.
These findings narrow frame-release ownership; no composable Lua API is added.

## CPU route: original EXT executes without code rewriting

Unicorn's default4Kc CPU rejects original standard MIPS32r2 EXT. Explicit
**UC_CPU_MIPS32_24KC** executes it. A focused check of original word7C420040
(EXT v0,v0,1,1) with input2 returned1 on24Kc;4Kc raised UC_ERR_EXCEPTION.
The tests now use24Kc and execute original EXT at **4DB84/4DCC0** unchanged.
This is a shared-instruction CPU model, NOT an Allegrex/VFPU/PSP emulator claim.
No ELF-type modification, instruction replacement or software EXT hook is used.

## 95: states100–104

All state numbers here are decimal. The same native4BA48 frame function owns
these paths; its prologue and epilogue execute in the tests.

| State | Observed native path |
|---|---|
|100|For source position<11, inspect field word+40hex bit1. If set, request action39hex(side-bit15,position,0,0), return1, retain100. Otherwise call BCCF4: nonzero retains100; zero advances101.|
|101|Call47D40, then decrement active count10CE60. If nonzero remains, set stage10CF84=1 and return. Last pop falls through102 in the same invocation.|
|102|Set block10CFB4=1; process saved source frames in reverse using10CE68, then scan both players'11 positions; advance103.|
|103|BCCF4 nonzero retains103/block. Zero clears10CFB4 and advances104.|
|104|Default dispatcher branch clears10CF80; it does not increment stage or zero frame bytes.|

BCCF4 is controlled as a busy/idle result; its complete implementation and
actual queue completion are not executed. Native return1 is an outer progress
value, not proof that a callback or the entire lifecycle completed.

### Pop and shared scratch

At4DBF8..4DC18, active count is decremented before branching. Remaining frames
restart at stage1, **not** their old stage6. Last-frame exit advances from101 to102
and executes102 immediately; there is no intervening plugin callback required.
The observed pop keeps phase10CF88 and scratch10CF8C/10CF90 unchanged and does
not erase frame bytes. No saved per-frame phase is restored by this code.
This rejects treating this active array as a ready-made Lua coroutine stack;
it does not prove that no save/restore exists elsewhere in the engine.

47D40 is executed unchanged in the test. Its47BB0 reads are controlled0 and
110454 is0, taking its ordinary no-additional-state path. The routine also
contains111C7C/route2 and other state branches; these are statically visible
but not covered here. It is not labeled as a destructor or assumed side-effect-free
in general. Native101 decrements the active count after the call.

### Actual nonempty102 obligations tested

First loop walks `10CE68-1..0`, reading original source frames' side/position.
For a valid position and occupied field record with status bit2:
- nonzero field halfword+38hex requests CA8C8(side,position,0,0);
- zero halfword+38hex calls original C0B88(side,position,2,0), immediately
  clearing bit2 and requesting action2A as documented93.

The loop does not reproduce stage7's serial comparison on this observed path.
Original topology/field ordering therefore remains an engine obligation.
A controlled fixture proves reverse order over two sources, including actual
C0B88/D8044 on the clear branch; CA8C8 is captured, not executed.

Second loop scans both players' positions0..10. It uses DF3F0 and requests
C16C8 with keys5658 and5400; IDs5526/5528 also request key5526. Tested fixture
uses one ordinary6312 and one5528 source. These are exact native calls, not
invented semantic labels for records, effects or durations. Record helper and
DB lookup are controlled; complete record removal/lifetime is still unresolved.

Repeated state100 without consuming action39 emits the same request again.
This is a bounded counterexample to private polling, not evidence of a real
native duplicate bug. Tests explicitly retain the native sequencing requirement.

## 96: action39 consumer D1794

Original action-table10A21C slot39hex contains **CDC8C**, instruction
**0C0345E5**, calling **D1794**. Table/call words are hash-gated locally.

The consumer derives side from command bit15 and position from the next BYTE.
If field ID (halfword+30hex masked1FFF) is nonzero, it:
1. increments global **111C5C** as32 bits;
2. stores the low16 bits to field **+34hex**;
3. calls original D8044(side,position,1,0), clearing the source wait bit;
4. invokes F7588(36decimal,0,0,0).

It then clears10D8CC, including for an empty slot. Empty skips counter/stamp,
bit clear and F7588. The full gameplay meaning of this global/stamp and F7588
request is not assigned. No public timestamp/serial setter is introduced.

`--consume39` mode connects actual stage100 -> controlled dequeue -> actual
D1794/D8044 -> actual stage100: clearing bit1 allows the idle barrier to advance101.
It tests18 occupied-source paths (three depths x two sides x three positions),
32-bit counter wrap and16-bit stamp truncation. An extra replay stamps again
even when bit1 already cleared; an empty-slot negative leaves bit1 set.
No serial revalidation or replay idempotence is invented for this consumer.

## REA ledger

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0, local read-only PSPDEV objdump, reader network off.
Complete/exit0/untruncated, original unchanged:

| Directory/file | Range | Evidence ID |
|---|---|---|
|95/rea-frame-final-states.json|4DB38..4DE54|ev_c475cfa2eed5bdf8a8f933712ebeb5d6a14a6799a2d6cdd7fed2b15d99c5ec7e|
|95/rea-frame-pop-side-effects.json|47D40..47E80|ev_6d1f963e2456e272b41af94fae612932b852c6ef66b267ea6e41943975b154c8|
|96/rea-action39-consumer.json|D1794..D18D0|ev_eb108e4f4b22ae3a31b438473f56b483d2089f6231a0f016333e299f1d6b591d|

Directory abbreviations mean build/evidence/5g10_95 and5g10_96. The middle
filename is a research locator, not a claim that47D40 itself pops the frame.

## Reproduce / remaining work

```
python3 tests/test_native_frame_release_mips.py
python3 tests/test_native_frame_release_mips.py --consume39
bash scripts/codex/run_checks.sh --full
make all
```

Original frame function runs at states100–104, with24 source configurations,
busy/idle barriers, remaining/last pops, reverse nonempty cleanup and native
bit clear. Mode96 adds actual action39 consumer integration. Queue, BCCF4,
47BB0 snapshots, DF3F0, CA8C8/C16C8 and F7588 remain controlled endpoints.
Earlier stage0–7 admission/scans are separate fixtures, not one full game run.

Production behavior is unchanged. Next: actual record/removal and busy/queue
contracts, remaining stage7 scans now accessible for shared EXT instructions,
and external/per-frame state ownership before arbitrary Lua action composition.
No generic Lua polling/event bus, raw bit/record API or game-runtime claim added.

## 97–98 follow-up

NATIVE_CLEANUP_RECORD_WALKERS.md reconstructs/testing C16C8 low-class key
selection and actual D8AE0 unlink scans, separately from102's captured endpoints.
CA8C8 descriptor is tested but C9D80 remains open; no full combined teardown or
allocator/lifetime proof is added.
