# 5G10.130–139 — original state-query bodies and their integration

Scope: binary RE using official installed REA6.9.0/local readonly PSP objdump,
plus execution of unchanged original MIPS32 instructions under Unicorn24KF.
Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
No product C/Lua change, new event/API, custom Group1 contract or game proof.
Addresses/structure offsets are hexadecimal; positions/card IDs/counts are
decimal unless explicitly prefixed. Data fixtures are controlled, and do not
establish actual card DB classifications or every producer's reachable states.

## Ten concrete steps

| Step | Original entry | New focused scenarios |
|---|---|---:|
|130|E0F04 / global_count|530|
|131|E0988 / field_index|75|
|132|E0C90 / player_count|531|
|133|EA298 / hand_count|33|
|134|DAF9C / position_filter|60|
|135|E2354 / occupied_count|128|
|136|DDB88 / context_mask|36|
|137|DF3F0 / effective_id|130|
|138|DAB1C / record_query|201|
|139|query integrate / integrated_queries|86|

Total1810. Shared cases:tests/native_query_cases.py. Ten wrappers are included
in sequential run_checks.sh --full. Historical tests keep NATIVE_HELPERS empty
by default. No native code patches, copied query implementation or alternate
event dispatcher; assertions execute the original bodies with instruction/write
allowlists, ABI checks and explicit imported leaves.

## 130 — E0F04 returns a count over both players

E0F28:0C03F054 calls importedFC150. Controlled true selects slots0..4 on each
player. False callsFC108:2 selects dedicated slot10; other tested value0
selects5..9. Actual scan compares DF3F0 result to requested ID, then applies
this raw eligibility expression (not a newly named status):

`halfword(base+38+20*slot) & ~((word(base+40+20*slot)>>5)&1)
 & ~((word(base+40+20*slot)>>1)&1)`

It also excludes bit `slot+16*player` in110448. Base is10E4EC+FAC*player.
E0F64:0C037CFC callsDF3F0; E0FCC increments count, not a boolean early return.
530 tests cover every scanned slot, both sides, raw halfword0/1/2, flags0/2/32/34
and exclusion mask; two physical records sharing an ID count2. Mismatching ID
counts0. Crucial boundary: flag bits remove bit0 of the halfword, not every
nonzero raw value; halfword2 can still pass. No claim that real producers set2.
DF3F0 remains controlled in this isolated step and becomes original in137/139.

## 131 — E0988 returns first index or FFFFFFFF

Original scans positions5..10 inclusive (Field slot included), asksDF3F0 at
E09CC:0C037CFC, requires its result positive, exact ID and nonzero halfword+38.
Returns matching index, otherwiseFFFFFFFF. It does not use110448 or the flags
filtered in130/132.75 tests include all six slots, both sides, halfword0/1/2,
first duplicate, final slot10 and excluded slot4. Controlled getter remains
explicit here. Do not substitute130's count/eligibility contract for this one.

## 132 — E0C90 counts for one side with an index exclusion

Same controlled classification split and raw eligibility/mask as130, but one
player and an exclusion index parameter. Monster0..4 and ordinary5..9 loops
skip matching index; dedicated Field slot10 branch does not consult that
index.531 tests include both sides, all branch slots, positive/negative gates,
Field exclusion counterexample, same-ID copies and exclusion leaving one copy.
E0CFC:0C037CFC calls getter; E0D0C tests index, E0E50 starts dedicated branch.
No self/other event identity inferred: these are query results, not G1 actors.

## 133 — EA298 counts successful imported comparisons in Hand

Uses player&1, native Hand count at base+C and four-byte descriptors at+120.
Each descriptor ID is masked1FFF; the query parameter is narrowed to16 bits.
EA2E8:0C03F052 calls importedFC148 with `(maskedID, query16)` and counts each
nonzero result.33 cases include empty Hand, duplicate descriptors, both sides,
high descriptor bits, full query high bits and selective imported responses.
FC148 is NOT proven to be raw ID equality. Query4023 in snapshot guard remains
a numeric imported relation/property, not a fabricated event or card label.

## 134 — DAF9C forwards a field record head to its filter

Reads16-bit head from `base+3A+20*position`; DAFD8:0C036AC7 callsDAB1C with
`(head, requestedRuleID, requestedTag)` and normalizes nonzero pointer to1.
60 cases vary both players, positions0/4/5/10/11, head0/1/511 and leaf pointer
responses. In this isolated forwarding test leaf may respond nonzero even for
head0; this proves argument forwarding, not a valid native record match.
138/139 replace that leaf with the actual traversal, where head0 returns0.
Position11 is observed in47BB0 callers; no new general position legality API.

## 135 — E2354 counts occupied Monster records without activation filters

Original leaf loops five positions0..4, masks13-bit ID at base+30+20*slot and
counts nonzero. E2388:94630030 reads descriptor; E238C:30631FFF masks it.
128 checks cover all32 occupancy bitmaps and both sides, with flags/highbits,
zero activation halfwords and occupied positions5/10 as counterexamples.
It does not apply query eligibility,110448 or classification providers.
These are occupied raw records, not a generic legal-Summon capacity proof.

## 136 — DDB88 derives a two-bit mask, then native ID branches may override it

DDBAC:0C028C2B calls originalA30AC for each target count byte6. Decoder reads
first five inline halfwords at context+8; sixth uses original overflow ring
via context+12hex and10CE78. Position14 records OR1 for source-controller side
and2 for opposite side; other tested position13 contributes0. Duplicate targets
on the same side do not increment a count.36 cases include both sides, mixed
and duplicate targets, sixth target, and original constant/conditional ID
branches. Native branches6544->3,6644->2,6811->1,6805->0 override the accumulated
mask in tested cases;6825/group2 and6271/group1 add their observed bit.
These IDs come from original instructions, not an added per-card dictionary.
The mask is not physical identity and must not replace request actor keys.
No generalized meaning for target position14 or mask outside these callers.

## 137 — DF3F0 is an effective-ID getter, not always the printed ID

Ordinary IDs return low13 bits from field descriptor. Positions>=5 bypass
Monster identity exceptions. For Monster slots and eligible raw flags,
6588 can return6390 and6566 can return6393 when controlledE42EC returns0;
otherwise printed ID remains.6772 asks controlledDB098, remaps inherited
6588/6566 to6390/6393 and appliesE42EC; sentinelFFFFFFFF preserves6772.
130 cases cover both sides, every slot, flags, gate results and inherit values.
DF524:0C036C26 callsDB098; DF4AC:0C0390BB callsE42EC.
The inheritance/provider and comparison query bodies are still controlled;
no effect semantics or card names assigned to these native exceptions.

## 138 — DAB1C traverses linked eight-byte records

Record base is10E4EC+276C =110C58; head and next are16-bit indices, stride8.
Record layout observed: rule halfword+0, tag low nibble of byte+2, next halfword+6.
Loads next before testing current row; eligible low tag<6, exact rule and
exact requested tag return current pointer. Otherwise follows next; head0
returns0. High tag nibble is ignored.201 cases cover tags0..7/highnibble0/F,
requested tags0..5, mismatching rule, empty head, a multi-record chain through
index511, first-match precedence and actual DAF9C->DAB1C composition.
No record table capacity, arbitrary-head validity, cycle detection or ownership
of record allocation established. This test does not expose raw heads to Lua.

## 139 — native query bodies compose in the existing cycle and positive gates

Enable all nine above helpers, plus126–129 native preflight/bookkeeping/
snapshot/source routines.64 original outer-pump cases complete with previous
physical key/payload/Hand-reindex/phase/barrier guarantees.22 additional cases:

- Both players: actual47BB0 returns4 from active field5224 and records5271..5274
  found by nativeE0C90/E0988/DF3F0. Imported classification selects5..9 for5224;
  this is a controlled branch selection, not an assertion about real card DB.
- Both players: actual47BB0 returns6/7 from record rule5406/tag5 or5788/tag1 via
  nativeDAF9C/DAB1C.5406 uses nativeE2354 with one occupied Monster, writes110454.
- Sixteen source cases: native66ED0's5533 gate reads active field state via
  nativeE0F04/DF3F0, nativeDDB88 derives owner/opposite bit from a position14
  target, and nativeE0C90 finds or misses5515 on that side. Active5533 and missing
  allowing record rejects1; allowing record or inactive5533 returns0.

All nine helpers are executed across these integrations; not all nine execute
in every empty-field cycle. Getter/record query returns are no longer simulated
in139. Imported DB/classification/relation, constructor21BE4, busy barrier,
transport/UI and zero/copy primitives remain controlled. The full engine/game
is not executed; no card arrival, new draw Lua event or universal scheduler proof.

## Remaining external provider, with exact imports

Import descriptorFC934 nameslibehsys, function stubsFA218 and NID tableFCE1C.
Local metadata-only original-data check retained in130/leaf-import-links.json:

| Stub | Import index | NID |
|---|---:|---|
|FC0F0|987|98E07D26|
|FC108|990|A72D71BF|
|FC148|998|6F2C8118|
|FC150|999|E5738C32|
|FC158|1000|D934BB27|

All stub bytes03E00008/00000000 are unlinked imports.22 local module export
inventory72 contains no libehsys provider; original selection has no EBOOT.
No ISO/EBOOT was accessed in this binary-only continuation. Memory wrappers
F7644/F7650 were also inspected: tail callsFA278/FA288 (same absentlibehsys,
NIDs10F3BB61/AB7592FF). Executing those unlinked imports would not prove actual
zero/copy semantics, so this tempting path was not counted among the ten steps.

## REA evidence and reproduction

All new records: official local rea-agents6.9.0 CLI, objdump.command provider
using readonly PSPDEV Docker reader with networknone. Original digest unchanged,
exit0, complete/untruncated. Provider version remains unknown in REA metadata;
no decompiler/Ghidra analysis claimed. Caller records128/129 are reused.

- `build/evidence/5g10_130/rea-global-return.json`: `ev_e4f1dc1dd8006110374dafa86d9393f620bbdd86748271a2071c2ed4d005f7d7`.
- `build/evidence/5g10_130/rea-global-tail.json`: `ev_b03ad1f5e79608678edfd2500e0d962aa1590bad6398d75f85db959a37060e73`.
- `build/evidence/5g10_130/rea-memory.json`: `ev_4eda2ecc9c17b337ef065f422d0b02d1edafaae3861a94cccb0ecb49a1234758`.
- `build/evidence/5g10_130/rea-rule-global.json`: `ev_9a35fbd291a671fff585b87085aef8aa80eb10ec080e7b498b580c7c79b455b1`.
- `build/evidence/5g10_131/rea-field-index.json`: `ev_5fb9069782fae9a67fd31098c57aa86716b500d45a5787c1a79ad5dfd164cf3c`.
- `build/evidence/5g10_131/rea-index-return.json`: `ev_c80c89635bcf3e0fa29edae116cc7d0bc254ca81d73ee75cf3573abfd9773ee0`.
- `build/evidence/5g10_132/rea-field-predicate.json`: `ev_ef86998b7caa3a70f8f1f97abff58bd9f156efb921a00bf09dfb3597e0569a72`.
- `build/evidence/5g10_132/rea-predicate-tail.json`: `ev_517bd5a8ded1d61fd668f963ddb90884c9a03ec75a75760c2dc6198535ef97e5`.
- `build/evidence/5g10_133/rea-hand-query.json`: `ev_56b77b31ee3d78250686c72222e3bae4a0c75d3f08bca62ecf89bf62aa886d53`.
- `build/evidence/5g10_134/rea-field-filter.json`: `ev_908a8288088240c664fe979449ae8dcaa2816db8b0eebf3ccbb448d6f8ff4ba2`.
- `build/evidence/5g10_135/rea-player-count.json`: `ev_d212e211157f41d6d91c977a8ed3377893771f73750c338d7c63d2b34880ad05`.
- `build/evidence/5g10_136/rea-relation-middle.json`: `ev_c50c7958e3440e016cb27ad27616e9494f7e07fa0c0900c6eebaff1a8f0fb6cf`.
- `build/evidence/5g10_136/rea-relation-tail.json`: `ev_f940b05613031d4d6a817d32be9402ef81d90a76a1bf997144afd1d808c00995`.
- `build/evidence/5g10_136/rea-relation.json`: `ev_b3e2f3e861a5110a724a7b83c4cb258b6fc9cf6d867b8db814a8df6f6b8b6dc6`.
- `build/evidence/5g10_136/rea-target-get.json`: `ev_89f9b6d7425da813beff14d537c7b7ed970f0530c1135830c7b01456d4803264`.
- `build/evidence/5g10_136/rea-target-return.json`: `ev_f7409c1bc3242e9aa015536183df6e7dcfcc3e3bbbb821983eb95f5248195c70`.
- `build/evidence/5g10_137/rea-field-card.json`: `ev_6b567afdd5c9e662b72fe1d2edbd3e1b8349dc3e34795d67e7acdfbb9b1355f0`.
- `build/evidence/5g10_138/rea-record-query.json`: `ev_9f16ffb45365038ed29c35ec3d5a3cb125b4d9c6e471a8936b4242a226ed0b92`.

```bash
python3 tests/test_native_query_global_count_mips.py
python3 tests/test_native_query_field_index_mips.py
python3 tests/test_native_query_player_count_mips.py
python3 tests/test_native_query_hand_count_mips.py
python3 tests/test_native_query_position_filter_mips.py
python3 tests/test_native_query_occupied_count_mips.py
python3 tests/test_native_query_context_mask_mips.py
python3 tests/test_native_query_effective_id_mips.py
python3 tests/test_native_query_record_query_mips.py
python3 tests/test_native_query_integrated_queries_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

REA reproduce using installed official local CLI (select range for the question):

```bash
tf1_rea_home="$HOME/.local/share/tf1-rea-tools-6.9.0/node_modules"
TF1_OBJDUMP_START=0xE0F04 TF1_OBJDUMP_STOP=0xE1184 \
REA_OBJDUMP_COMMAND="$PWD/scripts/codex/psp_objdump_readonly.sh" \
"$tf1_rea_home/node/bin/node" "$tf1_rea_home/rea-agents/scripts/rea.mjs" \
 inspect-with-objdump "$PWD/originals/gmodule/libduel_eng.prx" \
 disassemble --format json
```

Next concrete boundary: constructor21BE4/movement or native consumers of
nonzero/targetful frames. Do not mistake raw field eligibility/count/ID getters
for legal timing, event admission or continuous-effect lifecycle. All-event,
all-primitive and reliable summon-method coverage remain incomplete.


Final130–139 cumulative validation: PASS1810 focused scenarios in ten separate
logs, PASS sequential full host regression suite
(`build/evidence/5g10_139/full-checks.log`), PASS incremental `make all`
(`make-all.log`), five HERO staged, no compiler warning/error text. Host checks
include handoff hashes,stage-cards,make dry-run,legacy67 observers/Lua,old native
paths and all ten new wrappers. Python compile checks PASS. No individual
clean PSP rebuild claim. No emulator,ISO,EBOOT or profile interaction.
Product PRX remains79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538;
186 product C/header/assembly files unchanged from129. EU reference hash
unchanged. Source/test fixture snapshots retained under139 evidence.
Delivery: TF1Effects_5G10_139_NATIVE_STATE_QUERIES.zip and cumulative patch
against129 in build/distributions; Makefile root,five HERO,only our own PRXs,
no original game modules/resources. Native tests require private originals.
