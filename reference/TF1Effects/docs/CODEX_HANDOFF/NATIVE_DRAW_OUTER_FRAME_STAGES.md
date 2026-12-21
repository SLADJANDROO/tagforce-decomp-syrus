# 5G10.119 — selected original outer-frame stages for queued Watapon entries

Local REA/readonly objdump and unchanged MIPS32 instructions under Unicorn24KF.
EU SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
No product C/Lua change, no new event or runtime proof. This replaces118 direct
49744 invocation with actual4BA48 frame entry/prologue at selected stages.
It DOES NOT execute one continuous complete scheduler lifecycle.

## Distinct native selection layers

New REA4AC60 overview reads active cursor10CE64 and computes current
activebase10CCE0+24*cursor, previous ifcursor>0; it also computes lastactive
and switches on10CF7C. That outer selector is NOT executed by this test.
No assertion of global FIFO/LIFO ordering in the game follows.

Actual4BA48 prologue (4BA78..4BAB0) independently computes s5=lastactive
from activecount10CE60-1; s1=previous activeentry when depth>=2,else0.
Switches10CF84. Test uses entries built by49E40/admission/real lookup/49BB0
and promoted by original4DE54. Two same-ID6092 entries hold keys258/511
and payload11112222/33334444. Last entry511 is selected by real frame code,
not by a test-picked dispatcher pointer.

## Selected-stage execution and explicit skips

The fixture directly arranges stage5, after UNEXECUTED stages0..4:

* Stage5:4D0BC sets current-context10CE6C=s5;4D0C8 phase10CF88=80hex;
  scratch10CF8C/90 zeroed. Actual49B6C owner gate executes. FC150 type,
 486FC bookkeeping and65BF0 preflight are controlled imports. Normal
 preflight1 advances stage6; controlled0 clears phase and jumpsstage7.
* Stage6: actual49B6C, then49744(s5,s1) at4D200/delay4D204. Native
 real lookup/9A8BC/DF088 find current Hand index bykey;21BE4 constructor
 endpoint controlled. Return0 is stored as phase0 at4D20C, stage advances7.
 Callback a1 is previous-entry pointer (or0), not opaque entry+20 payload.
* Owner deferral:49B6C returns0 if111C7C=0. Otherwise compares current
 side10C084 with contextcontroller XOR contextbyte3bit6. Mismatch returns1;
 stage6 remains6 with phase80hex, no resolver invocation across2 retries.
 Matching side allows resolution. Bothcontrollers/routebits tested.
* After resolution, the fixture explicitly setsstage101, SKIPPING7..100.
 Actual101 calls controlled47D40, decrements activecount. If depth remains,
 stage becomes1, phase is not restored per entry. Fixture then arrangesstage5
 again after UNEXECUTED1..4. Hand order is reversed before next resolution;
 selected remaining key258 resolves via current descriptor index.
* Last101 pop falls into102 in same original invocation. Sourceframe count
10CE68=0 and both players'11 fieldslots empty: real cleanup loops execute
without nonempty source obligations. Then103 waits controlledBCCF4 barrier;
 busy retains103/block10CFB4=1, idle clearsblock and advances104. Original
 default dispatch at104 clears10CF80. No nonempty cleanup semantics inferred.

This is a connected entry/phase/ownership/reindex/pop test with explicit
state arrangements. It is NOT evidence that native stages7..100 can be skipped
in game or by custom effects. No engine phases are written by product code.
Keep all previous per-effect/context guards and native scheduling behavior.

## Tests

`python3 tests/test_native_draw_outer_frame_mips.py`:12 two-entry cases
(2controllers x2routebits x3 Hand states:normal,reversed,missing511).
For each:stage5 initialization,2 owner-deferred retries,real stage6 resolver,
selected101 pop,second frame initialization/reindexed resolution,last pop/
empty102 cleanup,103 busy/idle,104 default. Two preflight0 negatives.

Checks original chosen entry, previous-pointer argument, physical pointer/
constructor request presence, phase/stage/counts, full unchanged24-byte entries,
and restored S0..S7/FP/SP. Initial allow-range ended before4BB0C; default104
continues remaining dispatch comparisons through4BB48. Extended fixture's
allowed prologue range to include actual instructions; no instruction patch.

All queue construction/lookup/condition/promotion/frame dispatch/Hand lookup
original. Controlled resource/type/capacity/permission,65BF0 preflight,486FC,
47D40 pophelper,BCCF4 barrier,constructor21BE4,zero/copy endpoints. Outer
4AC60, earlier0..4, intermediate7..100, native constructor arrival and actual
game scheduling remain unexecuted. Native6092 is group2, no generic custom
Group1 draw event introduced.

Full regression `bash scripts/codex/run_checks.sh --full`; build `make all`.
Private original needed for tests, excluded from archives.

## REA evidence

New119 records and matched prior frame records reused (complete/exit0,
original digest unchanged). Local readonly provider, no original uploads.

| Record | Evidence |
|---|---|
|119/rea-active-selection.json|`ev_6bba547de58667cdccbb7280cd5825ca1ba7d7de16f92ab2819476c18aa35673`|
|119/rea-frame-owner-gate.json|`ev_88e0488340815afb4014ec1d07effa85198558b2873dcd60891eb5466d6d13dc`|
|87/rea-native-frame-prologue.json reused|`ev_ed56bb591140c5e824658b3d3af95aba2e1e92db62a380a35c5432677e6674ee`|
|87/rea-native-resolver-frame.json reused|`ev_25022bea134cfd2fb082638e46969fbc3204ae7972bea2eff7d4d88238975f94`|
|87/rea-native-frame-epilogue.json reused|`ev_975aaaf6bbf1268b84b1599f4e9a9837354a83f133a1e1f8aede817d9316a8d4`|
|95/rea-frame-final-states.json reused|`ev_c475cfa2eed5bdf8a8f933712ebeb5d6a14a6799a2d6cdd7fed2b15d99c5ec7e`|

Logs under `build/evidence/5g10_119/`. Next: prove native selector/earlier
stages and source obligations in the missing intermediate stages, without
conflating these fixtures with runtime validation.
