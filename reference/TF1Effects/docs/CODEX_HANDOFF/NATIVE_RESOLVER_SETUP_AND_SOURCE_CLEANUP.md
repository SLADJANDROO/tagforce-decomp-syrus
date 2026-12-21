# Resolver setup and stage7 source gate — 5G10.91–92

Status: local REA original EU instructions + bounded original MIPS tests.
No game observation. This narrows the setup/cleanup unknowns from89–90;
it does not implement composable Lua continuations or complete stage7 cleanup.

## 91: actual486FC setup writes

The original routine first requires
`10C084 == ((context.byte2 & 1) XOR ((context.byte3 >> 6) & 1))`.
If false, no classification call or counter/flag write occurs. If true, it
queries FC0F0 and, in some branches, FC108. These DB imports are controlled in
the CPU test; their numeric results are NOT renamed into unproven categories.

All keys and type/code values in the following table are **decimal**:

| Observed branch | Original side effects |
|---|---|
|FC0F0=23|set key58 (packed bit4)|
|23, context group bits4..5 of byte3 =0|add1 to key33|
|above and FC108=1, relevant side differs|also add1 to key34|
|FC0F0=22|set key57 (packed bit3)|
|22, group=0|add1 to key31|
|above,111C60 equals10C084 XOR1 and FC108=5|also add1 to key32|
|other FC0F0 result|no setup writes on the inspected path|

For the23/FC108=1 side decision:
- Positive native index and previous frame's controller different from current
  makes the decision true immediately (previous frame is current-24bytes).
- Otherwise native card4804 uses111C60 versus current controller.
- Captured six-bit code31/32/33 uses context.byte21 bit1 versus controller,
  overriding the4804 decision on that later path. These are decimal codes;
  no new public EVENT labels or field names are introduced.

Original helpers execute unmodified in the test:
-48508 reads keys<53 at **10C2AC+4*key**; higher keys use packed10C380 bits
  indexed by key-54. The test uses only observed keys, not arbitrary indices.
-48574 writes the corresponding word or sets/clears a packed bit.
-48688 reads through48508, adds the requested value and writes through48574.

Repeat-call counterexample: running setup twice leaves key58 set but increments
key33 twice. A counter atFFFFFFFF wraps to0 on add1. The routine therefore is
not idempotent, not a once-per-turn gate and not a transaction rollback layer.
The phase/admission path calls setup before65BF0 (see90). Original engine call
ownership must be preserved; no public raw-key setter or retry loop is added.

## 92: first stage7 source gate, not full cleanup

At **4D240..4D2E8**, the source position comes from context.byte2 bits1..5.
Positions<11 enter the physical-signature comparison; >=11 skip this source
policy call. Side is byte2 bit0. Field address is
`10E4EC + side*FAC + position*20`.

The signature uses the same full9-bit representation observed at65BF0:
`(context.halfword4 >> 6) & 1FF` compared with
`((field.byte31 >> 5)&1) + 2*((field.halfword32 >> 6)&FF)`.
A mismatch skips4A6AC and C0B88 entirely, while the context card ID is held constant across matching/mismatching
cases. Matching calls original **4A6AC(context)**. If nonzero, the source
gate requests **C0B88(side,position,2,1)**. This callee is captured only; its
complete side effects/destination are NOT claimed by this milestone.

The actual4A6AC policy runs in CPU tests, with only FC150/FC108 imports controlled:
- Context group2 returns0 before later flags.
- Byte4 bit3 returns1 before property/classification checks.
- Otherwise FC150 nonzero returns0; FC108 values2/3/4 return0.
- Listed IDs including6761 return byte4 bit2. Other native IDs have exclusion
  branches (tested6819 and5120), while ordinary4348 accepts in the tested path.
- Byte4 bit1 does NOT bypass this initial source gate; stage7 checks it later.

This policy cannot be replaced by a generic check of card type or a new arbitrary
ID dictionary. The original code keeps its exceptions. Position10 is accepted
by this initial gate; no monster-only target contract follows from that fact.

The test ends at4D2E8/4D2EC, before later flag branches and both-player scans.
Those later scans contain card-specific calls and Allegrex EXT instructions;
this milestone does not execute or reconstruct them. No phase/frame release,
full cleanup, queue consumer or nested scratch-save guarantee is inferred.

## Evidence ledger

SHA256 of original libduel_eng.prx:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0 via local read-only PSPDEV objdump; reader network off.
All records complete/exit0/untruncated, original unchanged:

| Directory/file | Range | Evidence ID |
|---|---|---|
|91/rea-native-resolver-setup.json|486FC..48960|ev_6d8b394a186d75a8fd7574e95eed47199c314e94d590c2e302c1dc4a45935a2e|
|91/rea-setup-counter-writers.json|48574..486FC|ev_83662a59960e6b7ba4bb3cc382569b5914f86a0b7796e04f31926255aad6d290|
|91/rea-setup-counter-reader.json|48508..48574|ev_6bce4469d10de29d46e02a63488dc5cf10e7ddeb85eae1147b1f62a5d4cbb8ae|
|92/rea-stage7-cleanup.json|4D240..4D560|ev_4200ef4ec25c336ed06511677d6783084bb18d8f7ec2688336fd7d3210d11699|
|92/rea-stage7-source-policy.json|4A6AC..4A800|ev_ff6bc0aee5e354e00461db11c36761ddaff823e0334d0ebc421309b3eb763591|

Directory abbreviations mean `build/evidence/5g10_91/` and `5g10_92/`.

## Reproduce and exact test scope

```
python3 tests/test_native_resolver_setup_mips.py
python3 tests/test_native_stage7_source_gate_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

91:47 original-code setup scenarios, both sides/bit6 gates, group0/1/2,
previous-controller and payload-side branches,4804, repeat and32-bit wrap.
Only DB type/category imports are controlled; native counter readers/writers run.

92:84 original-code cases, both players, positions0/4/10 versus11,
signatures0/130/255/510/511, mismatches and native policy gates/exceptions.
DB queries and C0B88 endpoint are controlled. Context bytes and SP preserved.

Previous90 preparation fixture still mocks486FC;91 is a separate actual-code
fixture, not an assertion that a combined full admission/cleanup run was tested.
Production code is unchanged. Remaining local reverse work: downstream C0B88,
remaining stage7 branches/frame teardown and nested phase/scratch ownership.

## 93–94 follow-up

NATIVE_SOURCE_STATUS_AND_STAGE7_EXIT.md now reconstructs C0B88 as an immediate
status-bit write plus action2A request and tests its consumer separately. Native
request mode integrates92's source gate through the writer. Bounded full-stage7
paths reach100 without releasing frames; full cleanup/teardown remains open.
