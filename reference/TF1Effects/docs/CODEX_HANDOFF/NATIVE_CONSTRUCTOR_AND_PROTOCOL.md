# 5G10.140–149 — native constructor, physical locator and action protocols

Status: original EU MIPS32 instructions executed under Unicorn24KF, plus
local official REA6.9.0/readonly PSP objdump evidence. No game/emulator/ISO
interaction, no product C/Lua change, no new public API/event. Reference SHA:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses/offsets hexadecimal; IDs,positions,scenario counts decimal. Protocol
and action codes explicitly shown in hexadecimal. Game data stays private.

This replaces constructor21BE4 and submission213DC interception for a bounded
cycle. It does not execute subsequent action movement or establish Summon
arrival. Previous isolated constructor81/82 tests remain; these steps integrate
native slot/locator/query dependencies and follow the downstream record paths.

## Ten verified steps

| Step | Original body / contract | Scenarios |
|---|---|---:|
|140|E2AC4 / E2778 / slot_gate|110|
|141|E2D00 / slot_order|64|
|142|DEA14 / locator|131|
|143|21BE4 /219D8 / constructor|66|
|144|1D54C / origin_policy|8192|
|145|C0AF4 /D7FD0 / flag_producer|24|
|146|213DC / submission|26|
|147|EFB1C /EFC64 / receive15|18|
|148|CD8C4 /D5D50 / flag_consumer|49|
|149|constructor integrato / integrated_constructor|64|

Total8744. Of these8192 are exhaustive IDs for the small four-comparison leaf144;
count is not a measure of engine completion. Other552 cover independent routes.
Shared tests:native_constructor_cases.py. Wrappers and historical regressions
run sequentially. Original instructions/tables are loaded by ELF virtual address,
not replaced by copied implementations. DB/UI/transport/copy remain controlled.

## 140 — slot availability includes native reservations and ongoing effects

E2AC4 rejects nonzero low13-bit ID at base+30+14*slot, where base10E4EC+FAC*p.
Native instructions multiply slot by decimal20 (hex14); do not confuse slot
stride with target zone14decimal. With110444 bit0 set it checks battle snapshots
C5A0/C5BC/C664 and C5A4/C5C0/C678 for player/slot/nonzero descriptor. Then
E2B98:0C0389DE callsE2778 and normalizes its result.

110 cases for Monster slots0..4:occupied/empty, first battle reservation gate,
wrong-player reservation and positive/negative linked tag6 inhibition.
OriginalE2778 loops both players' record heads at base+116. A tag6 record's
halfword0 is interpreted here as `(sourceSlot<<8)|sourcePlayer`, not a ruleID.
The getter DF3F0 is controlled in this isolated test. IDs6126/5170 with matching
bit `destinationSlot+16*destinationPlayer` in source field+3C and positive raw
eligibility can block; ordinary6092/inactive source does not in these cases.
This is an observed native continuous zone restriction path, not a complete
continuous-effect lifecycle or a new Lua zone-lock primitive. S/T policy branch
for positions>=5 is disassembled but unexecuted here. Other inhibition paths
and both battle-snapshot branches are not universally proven.

## 141 — native slot preference is not left-to-right

E2D00 reads original array10A430: `[2,3,1,4,0]`. E2D34:0C038AB1 callsE2AC4
in that order, returns first allowed slot, otherwiseFFFFFFFF.64 cases cover
all32 Monster occupancy bitmaps and both players, with actualE2AC4/E2778.
This is available-slot choice, not full card-specific summon legality.

## 142 — DEA14 locates by full physical9-bit key

Original first scans11 field records for both players, requiring nonzero cardID,
then each player's arrays in native order:

| Count offset | Array offset | Returned position code |
|---|---|---:|
|14|710|14|
|1C|A80|15|
|10|3A0|13|
|18|620|12|
|C|120|11 (Hand)|

Counts/offsets in left columns are hex; position codes decimal. These arrays
use four-byte descriptors. Field/array physical key is descriptor bit13 plus
2*descriptor bits22..29. Card ID equality is not the identity predicate.
Return lowbyte=player, nextbyte=position, upper16=index for arrays. Field index
is the position byte. Final battle-snapshot fallback returns upper16=FFFF;
not-found sentinel1000 is a distinct value, not a successful ordinary location.

131 cases:both players,every field position,keys0/258/511, five arrays at three
indices,two high keys,not-found,field precedence,zero-ID differences and battle
fallback. Field skips ID0; counted off-field descriptors do not independently
check ID0. Empty battle snapshots with key0 yieldFFFF0000 in controlled cleared
state:caller validity/count/context still matters. No guarantee that arbitrary
stale keys are meaningful or that sentinel1000 is a valid location.
No Fusion/Ritual provenance inferred from zone or physical lookup.

## 143 — original constructor with original slot/locator/field-rule query

21BE4:00E04021 moves caller flags a3 to t0;21BE8:08008676 jumps219D8,
delay21BEC:24070002 selects policy2.219D8 asks nativeE2D00; negative slot
returnsFFFFFFFF before action writes. ActualE0F04/DF3F0 look for4957 in field;
presence forces face bit1. FC150=1 deliberately selects the Monster scan in
these synthetic4957 field fixtures; actual4957 DB classification/legal placement
is not established by this test. ActualDEA14 locates the descriptor's physical key.
213DC remains controlled ONLY for this isolated constructor step.

66 cases:vary player,Hand/position14 arrays,keys258/511,face0/1,flags/origin,
actual4957 field presence and full-field rejection. Descriptor stays unchanged.
Record layout at10D0A4 observed/checked:

- byte0 bit0 player,bits1..4 slot,bit5 face,bits6..7 policy2;
- word0 bits8..20 cardID13; halfword+2 bits7..15 physicalkey9;
- halfword+4 raw flags OR4, plus20hex when locator position14;
- halfword+6 caller flags high16 (native origin input, not summon-method proof);
- bytes+8/+9 zeroed; byte+17hex low3 bits become3.

Other bits are not assigned invented meanings. Full-field cases preserve a
poison-filled28-byte record and never call213DC. Entry capture is an attempted
constructor call, not acceptance or completed Special Summon. Constructor uses
locator position for a flag; do not infer comprehensive source authentication
from this narrow constructor alone. Existing checked source getters stay required.

## 144 — original four-ID side-inversion predicate

1D54C returns1 for6802,6644,5738,5496 and0 for all other tested13-bit IDs.
8192 calls verify the entire ID domain. This predicate is consumed by213DC to
XOR destination player for its flag request. It is not Fusion/Ritual/revival
classification and must not become event.summon_method or an arbitrary ID map.
Comparisons remain original native code; no production dictionary added.

## 145 — player flag writes are immediate, then the original action is queued

C0AF4 reads bit a1 from player record base+11C. If already equal a2, it returns
without mutation or packet. Otherwise C0B44:0C035FF4 calls originalD7FD0,
which sets/clears the bit, then C0B68:0C0335C0 requests controlledCD700 with
`(0x22|(player<<15), bit, value, 0)`.
24 scenarios across both players,bits0/16/31,old/new0/1. Other player's state
and unrelated sentinel bits preserved. Repeating same requested value emits
nothing. Queue endpoint remains controlled; immediate mutation is original.
This is not global once-per-turn/rollback or a complete player continuous API.

## 146 — original213DC submission and target-key snapshots

Original clears action+18hex..+1Bhex, sets action+16hex bit6, clears bit7.
For target count at+8 it reads packed player/field-position refs at+10hex,
snapshots current9-bit field identities into halfwords beginning+0A.
Two-target cases check physical keys258 and511 from different players.
No arbitrary target-count safety or capacity inferred.

When face bit or flags mask0x0004 is set, actual1D54C/C0AF4/D7FD0 request bit16
for `action.player XOR predicate(origin)`. Native mutation/emission are retained.
If10C088[player]==2, sets action+16hex bit7 and calls controlled
`EFA80(0x15,-1,action,28)` at21580:0C03BEA0, then clears10C9D0 bit1.
Modes0/1 do not emit that protocol packet in these cases.26 scenarios include
both players,ordinary/inverting origins,send result0/1 and live target snapshots.
Send result0 does not undo prepared flags/player mutation: no transactional
rollback or actual transport acknowledgement proven.

## 147 — native protocol0x15 reception differs from0x16

Original dispatch table10A5D0 maps15hex toEFC64 and16hex toEFC8C. Actual
EFB1C calls controlledF69F8, originalEF910 accounting, then original switch.
EFC74:0C03DD94 copies28 bytes from10C6D2 to action; EFC7C:0C00856E calls
215B8. That routine clears action+18..+1B, sets both high flag bits6/7.
Adjacent0x16 copies28 bytes without this pending-state initializer.
18 cases:vary input flag bytes and payload seeds,both headers,global receive
block and a controlled short-read counterexample. Copy primitive is controlled
but now uses its actual length argument24/28; an initial test-fixture hardcoded
24-byte copy was corrected while adding28-byte support (not a product defect).

The receiver tests only nonzero backend read result before fixed28-byte copy.
A backend returning2 with just0x15 header accepts controlled staleA5 bytes from
staging. This proves absence of a length check in this local receiver path;
it does not prove such short frames can reach it through the unavailable real
transport provider. Do not label the native protocol generally safe for arbitrary
payloads or implement a raw Lua packet interface from this test.

## 148 — native action0x22 consumer applies player flag state

Original action table10A21C entry22hex ->CDB1C, opcode0C035754 ->D5D50.
ActualCD8C4 dispatcher reads packet at10D0C0; handler selects player from header
bit15,bit index from+2,value from+4. Nonzero value sets;zero clears player+11C.
UI/request endpointF7588 is controlled and called with(0x24,0,0,0). Original
handler clears10D8CC afterward.49 cases cover both players,bits0/16/31/32,
zero/nonzero values,previous state and invalid dispatch header0FFF.
MIPS variable shift wraps index32 tobit0; this is a native precondition/boundary,
not permission to expose arbitrary indices to card scripts.
Repeated consumer packet leaves same bit state but repeats the UI/request call;
producer145 suppresses same-value repeats earlier. Do not conflate those layers.
0x15/0x22 are protocol/action codes, not Group1 event labels.

## 149 — constructor inside natural cycle, plus controlled protocol roundtrip

All139 query bodies,126–129 native dependencies and140–146 constructor/submit
bodies are enabled together.48 independent natural cycles use three prepare
outcomes(only first/only second/neither accepted),both players/route bits/
current players/Hand orders. At most one accepted constructor per scenario;
no assertion that fake busy barriers consume two consecutive pending actions.
Initial host data reset is before each native queue insertion,not a native
completion/rollback operation. No frame/cursor stage jump is introduced.

For32 accepted scenarios, constructor record keeps correct physical key/card,
player flag bit16 is set and action flag40hex remains pending AFTER the original
G1 frame pump returns idle0. Sixteen all-rejected cases leave action record empty.
Thus G1-frame idle is not proof of action completion or arrival. The original
pending-action consumer/movement has not executed and remains the next boundary.

Sixteen more cases vary players,origin IDs,Hand/position14 andphysical258/511:
actual constructor/submission produce a28-byte0x15 record; controlled I/O delivers
it into actual EFB1C/EF910/EFC64/215B8, preserving fields and source descriptor.
Real transport,UI,DB predicates,zero/copy and busy endpoints remain controlled.
No source removal/destination placement/animation or game proof. No public Lua
feature added in this binary-only tranche.

## Local REA evidence

Official installed rea-agents6.9.0 CLI / objdump.command with project readonly
PSPDEV reader,network none. Each record complete,exit0,untruncated,original
EU digest unchanged. Provider version unknown in metadata; no Ghidra/decompiler
claim. Original registry/preferences and dispatch tables also read from exact
hash-gated ELF sections,not fabricated table fixtures.

- `build/evidence/5g10_140/rea-slot-gate.json`: `ev_8b53132681a4095fb4c2f800af92c5c85eaad96b8f7cc3b20b4c00700088f186`.
- `build/evidence/5g10_140/rea-slot-policy-tail.json`: `ev_325dc3d861d878f3e37d1841b7a682615a2ed5d45c26ab520a68c683f5041843`.
- `build/evidence/5g10_140/rea-slot-policy.json`: `ev_87c06942a58f0de0cea78f72eb80bde7f6d19d40b7326ca68a35baabbe8fbb9b`.
- `build/evidence/5g10_141/rea-slot.json`: `ev_a9eda33f6fcbfa77491fce910cc1cb006a929feff00dac802ce0c5f1c16946cc`.
- `build/evidence/5g10_142/rea-locator-tail.json`: `ev_964f85dcecb621ab2d3cfb6a85294eea282bbb1f10a16ef78e5f51a91b51c04e`.
- `build/evidence/5g10_142/rea-locator.json`: `ev_4bdb7715c1b937894994ba45843229ecc902174083dc94c13af1f7ad98675b1f`.
- `build/evidence/5g10_143/rea-constructor.json`: `ev_dfec898026c3735b301981d5f6045fd58b70dd48c41105c6e8f583c11cfb4f0b`.
- `build/evidence/5g10_144/rea-origin-policy.json`: `ev_7fe7f6f57491309bc85399120c59dd6b72124c3eeba077d27ba7981e4587ace5`.
- `build/evidence/5g10_145/rea-flag-context.json`: `ev_771a342d9311327768b3914d5a53c0aab7de644961e3696424d40f1622dc7541`.
- `build/evidence/5g10_145/rea-flag-leaf-tail.json`: `ev_7772422d585f03593cca185d3bb2bfe06c00cdb5d1573985d5ab95a2217f62e4`.
- `build/evidence/5g10_145/rea-player-flags.json`: `ev_38a9c1ee9f01ac22b53a525c559426707cf094507ef2c9522986592b5b97a242`.
- `build/evidence/5g10_146/rea-submit.json`: `ev_1019e4683313c23fdb101e4d850d2a7beb8dd3257956998c884a9bde8d43baba`.
- `build/evidence/5g10_147/rea-protocol-accounting.json`: `ev_3fff9fd8e71b4418360036e50276db7e2943315e03358217933a6002a89486f8`.
- `build/evidence/5g10_147/rea-protocol-dispatch.json`: `ev_0e5163270b82f3d0ca57412470687d014533308c6132f53ae513c44c8b560e89`.
- `build/evidence/5g10_147/rea-receive-epilogue.json`: `ev_16dfb1e065b2e786f5a2984cff11ff581ed8fa7c2169c077ee8e28bee13330f5`.
- `build/evidence/5g10_147/rea-receive15.json`: `ev_8c9dbf8c32a39efc696f816c6357b43755e967afeb6e42e9f0bfecde16ed06ad`.
- `build/evidence/5g10_148/rea-action-dispatch.json`: `ev_ae364520c79c1d8ee314a311eaaf965148cb8d641cc6f23eb7d8ce61cf21dc4f`.
- `build/evidence/5g10_148/rea-action-epilogue.json`: `ev_779f002fa61041fd20c6d87d3b4113acb6be34535d6aab591aea9e378cf034b9`.
- `build/evidence/5g10_148/rea-flag-consumer-return.json`: `ev_03b3ceeb5b723ed6de14a714d98e247d2f16e14719d0b1a99c42ffcb374ca6e3`.
- `build/evidence/5g10_148/rea-flag-consumer.json`: `ev_7dc11d591cb53d59396a529139de81dfb1b644267cbe23ff7c0c261946cd2370`.
- `build/evidence/5g10_148/rea-flag-decode-tail.json`: `ev_6fec28800f07728edebfb4608025fc8608a47160926e6415d84698930a8f9f7e`.
- `build/evidence/5g10_148/rea-flag-decode.json`: `ev_d3f4f7617fd216935a152181df4edf16052ccc2582e6a4f4553dac936a6aedc6`.

## Reproduce

```bash
python3 tests/test_native_constructor_slot_gate_mips.py
python3 tests/test_native_constructor_slot_order_mips.py
python3 tests/test_native_constructor_locator_mips.py
python3 tests/test_native_constructor_constructor_mips.py
python3 tests/test_native_constructor_origin_policy_mips.py
python3 tests/test_native_constructor_flag_producer_mips.py
python3 tests/test_native_constructor_submission_mips.py
python3 tests/test_native_constructor_receive15_mips.py
python3 tests/test_native_constructor_flag_consumer_mips.py
python3 tests/test_native_constructor_integrated_constructor_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

REA example (choose the documented function's address range):

```bash
tf1_rea_home="$HOME/.local/share/tf1-rea-tools-6.9.0/node_modules"
TF1_OBJDUMP_START=0x219D8 TF1_OBJDUMP_STOP=0x21C30 \
REA_OBJDUMP_COMMAND="$PWD/scripts/codex/psp_objdump_readonly.sh" \
"$tf1_rea_home/node/bin/node" "$tf1_rea_home/rea-agents/scripts/rea.mjs" \
 inspect-with-objdump "$PWD/originals/gmodule/libduel_eng.prx" \
 disassemble --format json
```

Next native boundary:pending-action consumer/state machine and its source
removal/destination mutation,with physical identity,ownership and native trigger
producers preserved. No additional nominal frame stages are needed to claim
constructor arrival:that claim requires those missing transitions. All-event/
all-primitive coverage,proper Summon method provenance and continuous lifecycle
remain incomplete. Original materials stay local and out of release ZIPs.


Final140–149 cumulative validation:8744 focused scenarios PASS in ten separate
logs;8192 of these are the ID-domain leaf test. PASS full sequential host suite
(`build/evidence/5g10_149/full-checks.log`), PASS incremental `make all`
(`make-all.log`), five HERO staged, no compiler warning/error text. Suite includes
handoff/staging/dry-run,legacy67 tests,all ten new wrappers and prior native
regressions. Python compile checks PASS. No separate clean rebuild claim.
186 product C/header/assembly files byte-identical to139; PRX unchanged
79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538.
Original EU hash unchanged. No PPSSPP/ISO/profile or remote binary service used.
Fixture snapshots retained under149 evidence. Deliverable:
TF1Effects_5G10_149_NATIVE_CONSTRUCTOR_PROTOCOL.zip and cumulative patch from139,
under build/distributions,root Makefile,five HERO,own PRXs only,no proprietary
game modules/assets. Native tests require private original binaries.
