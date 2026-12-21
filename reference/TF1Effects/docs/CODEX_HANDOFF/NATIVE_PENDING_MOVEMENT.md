# 5G10.150–159 — pending Special scheduler and real Hand-to-field mutations

Status: local official REA6.9.0/readonly PSP objdump and original MIPS32
instructions under Unicorn24KF (CU1 enabled for COP1 loads/stores). No Allegrex/
VFPU/game/emulator proof. Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses/structure offsets hex; card IDs,slots,counts decimal. Protocol/action
codes explicitly hex. No product C/Lua change or public API/event added.

The important advance over149: original code now changes Hand count/contents,
compacts remaining descriptors and inserts the selected physical descriptor in
a Monster field slot. Constructor-only pending state was not enough. Current
controlled delivery does not execute every queued command or finish Special G1
admission; those limits remain explicit.

## Ten incremental steps

| Step | Original body | Focused scenarios |
|---|---|---:|
|150|20530 / scheduler|66|
|151|1F324 phase0 / choice_stage|64|
|152|1F324 phase1/2 / emit_stages|256|
|153|D761C / zone_pointer|52|
|154|DE644 /DE650 /DE664 / descriptor_ops|36|
|155|E9ED8 / hand_remove|25|
|156|E0650 / remove_wrapper|6|
|157|E07F8 /DE6CC / place_field|161|
|158|CC428 / move_consumer|48|
|159|percorso integrato / integrated_move|18|

732 scenarios total. Shared tests:tests/native_pending_cases.py, using the
existing hash-gated fixture. Ten wrappers are included in run_checks.sh --full.
Historical defaults stay unchanged:extra zero lengths,code regions and writes
are used only by the new fixtures. No original instruction or table is patched.

## 150 — the actual pending scheduler and its routing

Original20530 reads action+16hex flagbyte:bit0 enters controlled2AD94 handshake;
bit6 absent returns0;bit7 plus opposite current player and missing receive bit
holds. Action+17 low3 selects1D910 for1,1E9EC for2,1F324 for3,200D0 for4.
20680:0C007CC9 is the kind3 call. Constructor21BE4 writes kind3, therefore its
route is1F324. Normal/release machinery1D910/1D590 is NOT substituted for it.
Earlier exploratory disassembly of those functions is retained as comparison,
not counted as executed Special flow.

66 cases vary both players/current players,kind1..4,ready/remote flags and the
bit0 handshake. Route bodies are controlled0 in this isolated dispatch test.
The scheduler holds action pending for those returns. Actual1F324 is enabled
in151/152/159. Post-phase9 scheduler completion/side effects are unexecuted.

## 151 — native Special phase0 choice boundary

1F324 dispatches action+18hex. At phase0,policy2 can call controlledD82B4;
false clears policy, true with player mode1 calls controlledB030. Original
1F3FC:0C002C0C passes player,card ID,face,target count (plus native extra args),
stores response111CB4 and advances phase1. Other tested policies bypass choice.
64 cases vary both players,policy0..3,permission0/1,response0..3. These responses
are checked at this boundary; not all are claimed to be legal UI outcomes or
executed through phase1. In159 nativeD82B4 body executes with controlledDADC0
rule6683 query absent; B030 response1 remains controlled. No invented labels
for policy values or imported rule properties.

## 152 — phase1 animation request and phase2 physical move packet

Native phase1 with tested policy1 leaves face unchanged, uses actual1D54C
side-inversion predicate and emits0x60 only when face bit is set. At1F5B8:
0C0335C0 calls controlledCD700 with
`(0x60|((player XOR inversion)<<15), cardID, policy, 5+(flags&1))`.
Phase becomes2. Sixteen cases vary player,face,ordinary/inverting origin,flags.

Phase2 with importedFC160=0 and ordinary6092 emits at1F730:0C0335C0:
`(0x2D, player|(destinationSlot<<8), physicalKey9, face|(policy<<8))`.
It stores phase8 directly; no invented phases3..7 traversed.240 cases cover
both players,all five Monster destinations,keys0/258/511,face0/1,policy0..3.
FC160-positive and card-specific auxiliary branches remain disassembled-only.
These are action packets, not EVENT codes or proof of Fusion/Ritual provenance.
In particular0x4F belongs to the compared Normal/Hand path, not this Special
producer. No movement occurs in these packet-emission-only tests.

## 153 — D761C is a pointer calculation, not authentication

Original maps player&1 and `(position,index)` to descriptor pointer. Array
positions11/12/13/14/15 use base+120/620/3A0/710/A80 with stride4; positions
0..10 with index0 map field base+30+14*position (hex14 =20bytes).
52 cases cover both players,all these field slots and array indices0/1/4.
No count,ID,capacity or key validation is performed by this address getter.
Array counts can be0 while it still returns a pointer. Existing checked source
getters must remain the public authentication boundary; do not expose raw pointers.

## 154 — original descriptor copy/swap/equality preserve all bits

DE644:C4A00000 loads a word through COP1 and delayDE64C:E4800000 stores it.
DE650 swaps two words via COP1; DE664 compares full32-bit equality via XOR.
36 pairs cover zero,two6092 descriptors with distinct physical keys,NaN bit
pattern7FC00001,FFFFFFFF and80000000. Every pair checks equality,copy and swap.
These are actual unmodified instructions,not a Python memcpy substitute.
CU1/MIPS32 execution is host evidence only. No Allegrex FPU runtime claim.

## 155 — native E9ED8 deletes one exact Hand descriptor

Loops the current Hand count,compares each word through originalDE664; first
match decrements count,compacts following words through originalDE644 and
clears final four-byte slot through controlledF7644. Missing returns0;found1.
E9F20:0C037999 comparison; E9F60:0C037991 compaction;
E9F8C:0C03DD91 final zero.25 cases cover both players,counts0/1/2/5,every
removal position and missing item. Same card/key with another bit changed is
not full descriptor equality and is not removed. Therefore an ID-only delete
or an unvalidated stale descriptor is not an equivalent primitive.
Tail zero implementation remains controlled; the decrement/loop/copies are native.

## 156 — native E0650 Hand wrapper uses the current address

E0670:0C035D87 resolves source viaD761C; Hand position11 routes at
E0710:0C03A7B6 to actualE9ED8. Six cases across both players/three indices
check count,exact retained words and cleared tail. Wrapper takes an index,
not physical key; correct callers must resolve the key after reindexing.
Other array/field removal branches are mapped in REA but not executed here.
No arbitrary-index safety or generic all-zone deletion completion inferred.

## 157 — native E07F8/DE6CC writes Monster field state

For destination<5,E08CC:0C0379B3 callsDE6CC. ControlledF7644 zeroes20 bytes;
originalDE644 copies the descriptor. Native code increments111C5C timestamp,
writes low16 to field+4,policy to+6,face to+8 and native flags to+10hex.
ActualD8044 sets flag7 from face and flag0 from descriptor owner bit versus
destination side,with original additional bit21. Key/ID stay intact.

Per-key generation metadata is byte `base+1F6D+4*key`; its two-bit lane5..6
increments modulo4 while other bits remain.161 cases cover both sides,all five
slots,keys258/511,face0/1,policy0..3 and five repeated generation updates.
Poison-filled destination is overwritten:placement itself is not a free-slot
legality check or transaction. Timestamp/generation observations are not a
continuous-effect duration/once-per-turn model. Public legality needs earlier
slot checks and native ordering. S/T placementDE84C is not tested.

## 158 — actual0x2D consumer removes Hand source and places it

Original action table10A21C entry2D ->CDBCC,opcode0C03310A ->CC428.
ActualCD8C4 dispatches. Consumer reads destination(player,slot),physical key,
face/policy from packet. Its stage10D8D0:

-0:controlledF75D0 busy holds without mutation; idle uses actualDEA14 for a
 fresh location,actualD761C,clears selected descriptor status bits,originalDE644
 snapshots it,then nativeE0650/E9ED8 removes source and nativeE07F8/DE6CC
 places destination. Emits controlled UI request0x18; advances1.
-1:tested absent rule5575 query via controlledDADC0; updates field/player
 state and emits controlled UI request0x34; advances2.
-2:controlledF75D0 busy holds; idle clears10D8CC (consumer inactive).

48 scenarios:same-controller Hand->Monster,both players,slots0/2/4,keys258/511,
two Hand orders and face0/1. Count decreases once,the other same-ID copy stays,
field gets selected key; busy holds do not repeat removal. Actual source paths
other than Hand,cross-controller moves,missing keys and occupied destination
legality are not established here. Source flag predicatesD7BA0/D7C70 and the
record queryDADC0 remain controlled. CC730/E0650 andCC760/E07F8 are native.
The compared0x4F consumerD6E50 is disassembled only,not counted as this test.

## 159 — constructor -> actual Special scheduler -> physical transfer

Sixteen integrations vary both players,keys258/511,initial Hand order and face.
Actual constructor21BE4/219D8 chooses slot2 via native preference and prepares
the action; actual213DC sets pending state. Three real20530 ticks dispatch
native1F324 phase0,1,2. UI response1 fixes tested policy1 and actual packet
is `(0x2D,player|(2<<8),key,face|(1<<8))`.

The host then reverses Hand order before controlled delivery of that captured
packet into originalCD8C4/CC428 stages0..2. No host routine performs removal
or field placement. Source count goes2->1,remaining descriptor is the other
6092 physical copy,tail becomes0 and field slot2 contains requested key with
policy/face fields. This replaces149's nonmutating constructor-only endpoint.

Next actual scheduler tick runs Special phase8, sees destination nonzero,
emits0x45(player,slot,flags,targetCount),advances9 and still holds pending flag.
Two additional empty-destination phase8 negatives return1 without emission;
nonempty-ID check alone does not prove the correct physical actor is present.
Therefore it is not yet a safe generic observer checkpoint without identity/
timing/admission evidence. No phase9/native collector/0x200A0/G1 resolve proof.

Controlled boundaries remain:CD700 enqueue endpoint and manual packet handoff
(native FIFO ordering not tested here),other emitted actions0x60/0x45 not
consumed,DB/classification/rule/choice/UI/busy providers and zero/copy imports.
Physical mutations/compaction/placement themselves execute original MIPS.
No full duel/Special arrival/animation/G1 observer or Lua feature claimed.

## Evidence and reproducibility

REA CLI6.9.0,local objdump.command/project PSPDEV reader,readonly/network none.
All records complete,exit0,untruncated,original EU hash unchanged. Metadata
provider version unknown; no Ghidra/decompiler claim. Initial exploratory
Normal/0x4F disassembly retained explicitly as counter-route evidence.

- `build/evidence/5g10_150/rea-action-tail.json`: `ev_6001d561362c6a0b726955eedec84d19dd15f13d26670bf6f820c245532abf1c`.
- `build/evidence/5g10_150/rea-scheduler-tail.json`: `ev_cf021743cf6a24ce0df7dda4ba468339e2bb213f8676582878c994ea5b45a6fc`.
- `build/evidence/5g10_150/rea-scheduler.json`: `ev_e3c853bb3cae4a1eb6518767f44695913c1aa5270940b6da2e3ed42d639147ee`.
- `build/evidence/5g10_151/rea-gate-choice.json`: `ev_bfbe7c06cfc56bc2f9ef594b4b6e7ecdb67a0196bf089b5bc3bdfd702590492f`.
- `build/evidence/5g10_151/rea-late-machine.json`: `ev_efa87b2877b9925179e605cf40778ce8e56a82651af744d56ed3bcffb41a405f`.
- `build/evidence/5g10_151/rea-pending.json`: `ev_91f53e8cd453bb373738bde1ac0d771b52407c8a20890320bec104d42659ad86`.
- `build/evidence/5g10_152/rea-action60.json`: `ev_de64c576d013da05e0bf4d661ee5cc75c31d2cc5115e06634e508edbfdc88a7e`.
- `build/evidence/5g10_152/rea-special-early.json`: `ev_8c2946e7a438f46d169ffbdb74f73acb22dea943a8bd94bb442b91cfd1c9e435`.
- `build/evidence/5g10_153/rea-zone-index-tail.json`: `ev_a5d79dc909bfa6e69b4ea29f3bcb5a8c4954171c028ad2d44b1c9e705f480f32`.
- `build/evidence/5g10_153/rea-zone-index.json`: `ev_f7e8af7bd6197907e380e3003698bbb3f7965d1c23ba0e9c2e4f1294e8d95e6f`.
- `build/evidence/5g10_154/rea-descriptor-copy.json`: `ev_55cc7d9668a2ed6b3bb61ec5fd4cccf76e641383615112370879f8f57472fc38`.
- `build/evidence/5g10_155/rea-hand-remove-tail.json`: `ev_581c9c30fbe0b471741f20fd615f2449f31f7ddae586239e231b443ebb096ada`.
- `build/evidence/5g10_155/rea-hand-remove.json`: `ev_378542e69d16b4e18850e6293040294ca926e29136b61e62cc1982c1ca71ea9b`.
- `build/evidence/5g10_156/rea-source-remove.json`: `ev_c21dd12324e9330d5ad3548e04e0ebf1e85f8814c9a661da10ae5dc6dd07d26c`.
- `build/evidence/5g10_157/rea-field-flags.json`: `ev_012328b6c9b0739c3c226fb84b994038ddcb70c85b10eee7efe069d26bc0ce20`.
- `build/evidence/5g10_157/rea-field-place.json`: `ev_404319ee905bcf05a2e35762b78cac9a1dc661a5dfaafccec17316c1798c6857`.
- `build/evidence/5g10_157/rea-place-dispatch-end.json`: `ev_be34853233793d54efd49c9c5457d6e7b77f9e3bcb659e645585e26c72b2efab`.
- `build/evidence/5g10_157/rea-place-dispatch-tail.json`: `ev_dcff6dd3ccc8d657080b93d3c3b738373d40c71d0a8eb5c16737fb96eeae0106`.
- `build/evidence/5g10_157/rea-place-tail.json`: `ev_445ba5ce144f9edadea7ebaa5f1699d57023aa6edc7ba11965964e25c5c61e9d`.
- `build/evidence/5g10_158/rea-action4f.json`: `ev_6dfc91c21b307dfeb3640e27714494a3565538f575ce3879d650dcfb4411e42f`.
- `build/evidence/5g10_158/rea-generic-move.json`: `ev_06e721f2a6c0fb6eecbee7b0202b06047b6331c90f44dc2010118023014e40c3`.
- `build/evidence/5g10_158/rea-move-consumer.json`: `ev_9831af5f67f157d1f8b275d85a2a4b2ac87e6499c13373501134d50b09ac3437`.
- `build/evidence/5g10_159/rea-later-special.json`: `ev_36280fd81a6d84c510f1e5d836bef7f15ea994d2e17d9708e7711307a9fd7751`.
- `build/evidence/5g10_159/rea-special-move-request.json`: `ev_00f18d887ab9a1ac694ccf8bd5b4e40a393cf39c8e6609dae11c8d89339eabf6`.
- `build/evidence/5g10_159/rea-special-return.json`: `ev_a0a202ee4c0e2a5a2347822a2a2af0be9b58a2ff7ff861f83f11bceea95c1850`.

```bash
python3 tests/test_native_pending_scheduler_mips.py
python3 tests/test_native_pending_choice_stage_mips.py
python3 tests/test_native_pending_emit_stages_mips.py
python3 tests/test_native_pending_zone_pointer_mips.py
python3 tests/test_native_pending_descriptor_ops_mips.py
python3 tests/test_native_pending_hand_remove_mips.py
python3 tests/test_native_pending_remove_wrapper_mips.py
python3 tests/test_native_pending_place_field_mips.py
python3 tests/test_native_pending_move_consumer_mips.py
python3 tests/test_native_pending_integrated_move_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

REA example:

```bash
tf1_rea_home="$HOME/.local/share/tf1-rea-tools-6.9.0/node_modules"
TF1_OBJDUMP_START=0xCC428 TF1_OBJDUMP_STOP=0xCC980 \
REA_OBJDUMP_COMMAND="$PWD/scripts/codex/psp_objdump_readonly.sh" \
"$tf1_rea_home/node/bin/node" "$tf1_rea_home/rea-agents/scripts/rea.mjs" \
 inspect-with-objdump "$PWD/originals/gmodule/libduel_eng.prx" \
 disassemble --format json
```

Next meaningful boundaries:Special phase9/collector admission after movement,
actual native queue ordering across these packets,and other source zones.
Do not jump from RAM placement to general self/other/any Special observer
coverage or proper Fusion/Ritual method classification. All-event/all-primitive
and continuous-effect lifecycle goals remain open. Originals stay private.


Final150–159 validation:732 focused scenarios PASS in ten separate logs;
full sequential host regressions PASS (`build/evidence/5g10_159/full-checks.log`),
incremental `make all` PASS (`make-all.log`),five HERO staged. No individual
clean rebuild claim. Handoff/staging/dry-run,legacy67 and all historical/native
regressions included. Python compile checks PASS. Product C/Lua unchanged;
186 C/header/assembly files equal149 and PRX remains
79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538.
Original EU hash unchanged. No emulator/ISO/profile or remote binary upload.
Deliverable:TF1Effects_5G10_159_NATIVE_PENDING_MOVEMENT.zip and cumulative patch
from149 under build/distributions,root Makefile,five HERO,own PRXs only,private
game modules/assets excluded. Native tests require private original binaries.
