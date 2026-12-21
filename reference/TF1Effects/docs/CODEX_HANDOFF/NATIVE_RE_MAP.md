# Reverse engineering notebook — ORIGINAL EU libduel_eng.prx

**Authoritative original**: `originals/gmodule/libduel_eng.prx` — size 1,470,794 bytes, SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Offsets here are **module-relative offsets used by the existing source/tests**, *not* absolute runtime addresses. In the on-disk PRX, several tests read instructions at `offset + 0x60` (ELF segment/file offset mapping); preserve this distinction. At runtime check loader relocation: use live `text_base+offset` when checking MIPS JAL target, not the raw on-disk instruction word.

| Event | Native code | Native evidence | Level |
|---|---:|---|---|
| Standby | `0x02` | native producer around `+0x3FD9C`; original `record+0x38` gate at `+0x3FE54` | Real PPSSPP LP observed (selected). |
| End Phase | `0x05` | producer `+0x3B664`, admission gate at `+0x3B710`, queue path `+0x3B76C→+0x49E40` | Host/static. |
| Normal Summon | `0x06` | original self producer `+0x1D910`; self hook `+0x1E684`; observer collector JAL `+0x1E45C→+0xB97F4` | Self PPSSPP proven; new scope preliminary. |
| Flip Summon | `0x07` | JAL to *same* native observer collector `+0x1ED68→+0xB97F4` | Self PPSSPP proven; other host-only 5G10.67. |
| Special Summon | `0x08` | native queue path `+0x200A0→+0x49E40` | Self PPSSPP proven; other path and coverage host/static only. |
| Attack declared | `0x12` | native queue `+0x34658`, publisher hook `+0x34870`; attacker side/slot `+0x10C5A0/+0x10C5BC` | Lua adapter host-tested in 5G10.255. |
| Damage Step started | `0x14` | publisher hook `+0x35800`; two low payload bytes carry attacker side/slot | Lua adapter host-tested in 5G10.255. |
| Battle destroyed | `0x16` | `+0x37DAC/+0x38A2C → +0xCAAD0 → +0xCABA0`; subject key/side/slot in payload, before `+0xC8844` | Lua adapter host-tested in 5G10.256. |
| Field departure preparation | `0x1B` | `+0xC9D1C → +0xA9E94` before `+0xC9D3C → +0xC8844` | Lua adapter host-tested in 5G10.257. |

## Group 1 native engine
- Queue `+0x49E40`, originally referenced by e.g. observer `+0xB98D4`; inspect owner and `event_payload` (the bridge copies a 32-bit tag at context `+0x14` in some paths).
- Native observer collector `+0xB97F4` runs on Normal *and* Flip calls. Example vanilla `Burattinaio Misterioso` card ID `4172` (`0x104C`), G1 slot0 around `+0x79CE4`. Collector scans both players, five positions and deliberately omits the summoned subject's position. It queues G1 for other observer(s), unlike Breaker self.
- The same collector is invoked from both Normal and Flip; an observer's event **must know originating caller**. Do not treat generic collector code as Normal by default.
- Vanilla collector route and native queue must continue being called **exactly once** with original arguments and delay semantics; new wrappers are incremental.

## Exact original instruction proof points
From `RAPPORTO_5G10_67.md` and test `tests/test_5g10_67_scoped.py`:
```text
module offset   disk MIPS word   note
+0x1E45C        0x0C02E5FD      Normal observer JAL -> B97F4
+0x1E460        0x00022F02      Normal original delay slot
+0x1ED68        0x0C02E5FD      Flip observer JAL -> B97F4
+0x1ED6C        0x00022F02      Flip original delay slot
+0x200A0        0x0C012790      Special queue JAL -> 49E40
+0x200A4        0x304501FF      Special original delay slot
+0xB98D4        0x0C012790      native observer -> G1 queue
+0x49DB0        0xAE120014      G1 queue copies context payload
```
The on-disk original JAL is **not** the relocated live word. Previous 5G10.65 failed runtime with `[TF1OTHER] install=-3 site=1E45C`; see `KNOWN_BUGS_AND_GUARDS.md` for fix in 5G10.66.

## Important negative evidence
- Native `0x08` is generic Special: it does **not** prove Fusion, Ritual, revival or Special-from-Deck. A revived Fusion monster must not be marked Fusion Summoned.
- A native queue call does **not** guarantee the custom card is admitted by the G1 registry; native gates such as `record+0x38` remain relevant.
- A card ID is **not** physical identity; card ID, field slot and controller alone do not make a stable identity across movement/copies. Existing 5G10.65–67 uses event-specific actor context plus serial; test duplicate IDs, long chains, both players and reset between duels.

## Recommended reverse-engineering method
1. Verify original byte SHA and exact region first. Consult code `tests/test_5g10_67_scoped.py`, `tests/test_5g10_64_battle.py` for signatures.
2. Draw native producer → original caller/branch → original G1 record/gate → queue → slot condition/prepare → Lua callback and resolution. Confirm A/B with a native vanilla card that both triggers and does not trigger.
3. Add a reversible *diagnostic-only* hook if necessary, keep original call/delay, and log compact structured fields (`code`, `owner`, `subject`, `serial`, `admit`, `resolve`). Never make arbitrary source assumptions.
4. Distinguish **static proof**, **host synthetic test**, **PPSSPP smoke**, and **fully observed in-game** in every milestone report.

## 2026-11-14 follow-up: bounded queue inventory
See [NATIVE_SPECIAL_QUEUE_AUDIT.md](NATIVE_SPECIAL_QUEUE_AUDIT.md) and the
hash-gated `scripts/codex/inventory_native_queue.py`. 146 aligned direct JAL
words target +0x49E40 in .text. Crucially, Special +0x200A0 is after the
summoned card's own native predicate: +0x1FF1C skips it when v1 is zero.
This is a demonstrated static coverage limit, not an exhaustive method map.
REA 6.9.0/Ghidra explicitly refuses Allegrex PRX (only static ET_EXEC admitted);
no REA decompilation of this module is claimed. Exact original bytes and local
Capstone provide the evidence in this follow-up.

## 5G10.72 — bounded additions

F68AC command staging, F69F8 readback; FC858/FC868 import NIDs
0CEF10F0/82249188 in libehsys. Four readback slots are not queue capacity.
C4248/C4250 Deck-to-Hand and C3C08 GY-to-Hand share notification1A with
distinct G1 admission gates. See NATIVE_DEFERRED_COMMAND_STORAGE.md and
NATIVE_TO_HAND_PATHS.md for exact signatures, REA records and limitations.

## 5G10.73 — native consumer CPU verification

See NATIVE_NOTIFICATION_ELIGIBILITY.md and root RAPPORTO_5G10_73.md.
AA0C0 skips1A, table34/native card gates mapped. A9E94 saturation replaces
slot31; command9 replay re-enters publisher. Local Unicorn2.1.2 executes
16490 consumer calls and94 publisher/replay cases with controlled memory.
Imported submission explicitly mocked; no game/runtime/G1 proof.
Runner --full now requires installed Python Unicorn; absence is not PASS.
Production plugin unchanged; no new event alias or optional hook.

## 5G10.74–75

B8958..B89B4 native Deck candidate copy and zone0D; C4248/C4250 movement
contract now exposed through narrow own-Deck Lua selector. C40F4 selected GY
banish sends CMD33/source0E with boolean opposingCause; C4140 raw flags remain
separate. Details/REA IDs: NATIVE_TO_HAND_PATHS.md and
SELECTED_GRAVEYARD_BANISH_LUA.md. No new event/summon_method inference.

## 5G10.76–77

C3068 Hand-index return, C310C physical-key GY return, mode1 followed by
SDK native shuffle; alternate destination policy retained. Original4310
registration(file10794C) uses callback7B714->C310C. C39D4 Hand banish rawflag80,
CMD33/source11 and subsequent1E retained. New Lua command22/23 contracts:
SELECTED_SHUFFLE_LUA.md and SELECTED_HAND_FACEDOWN_LUA.md.

## 5G10.78–79 kind filters

ADBCC/ADC20 FC150 monster gate before separate revival legality; AD5E0/AD624
FC0F0 base-type22 Spell gate, original bindings4434/5354. Shared native
predicates reused in Lua pool and selected-card revalidation. REA IDs and
exact proof boundaries:OFFFIELD_KIND_FILTERS.md.

## 5G10.80–81

B1010/B1054/B105C Trap base23; original5520 binding at file10B418.
F1AA8/F1AB4/F1ABC distinguishes Field2, routes to slot10 rather than rejecting.
SDK filters require Spell22 before subtype2 test. Evidence IDs and exact CPU
limits:TRAP_FIELD_KIND_FILTERS.md. Parser82 fix is host/source evidence only.

## 5G10.83–84

C3E40 Banished recovery(ctx,player,descriptor), DF014 key existence and
FC1C8 native alternate destination;9676C direct caller/Primal Seed5846.
B8A18 pool raw descriptor/zone0F, DEB74 identity output0F. C41B0 two-argument
Banished-to-Deck leaf; F31D4/F31E4 original phased move/shuffle. Actual REA
IDs, byte anchors, tests and limitations:BANISHED_SELECTION_LUA.md.

## 5G10.85 phase/batch map

F30E4 is Electrum6639 original full both-player procedure; registration
file1074B4. Native phases80/7F/7E/7D and CF8C side, last-entry removal then
shuffle. C08C4/C0A10 batch depth CFA8, first-open resets CFB0/D064 and
increments CFAC. Batch block-before-defer differs from A9E94 publication.
Native close underflows on unmatched invocation. No public Lua begin/end.
Exact REA IDs, controlled CPU scenarios:NATIVE_PHASED_BANISHED_PROCEDURE.md.

## 5G10.87 — original continuation frame

See [NATIVE_RESOLVER_CONTINUATIONS.md](NATIVE_RESOLVER_CONTINUATIONS.md).
4BA48 stage6 derives current/previous24-byte frame pointers;49744 dispatches
slot0;4D20C stores exact phase, zero-only advances stage. Original-code tests
include16 integrated stage6/F30E4 scenarios; imports/consumer controlled.
No full scheduler/admission/cleanup or gameplay claim; nested phase ownership
remains open. Reproduce: `python3 tests/test_native_resolver_frame_mips.py`.

## 5G10.88 — deferred completion ownership

See [NATIVE_DEFERRED_RESOLVER_PROTOCOL.md](NATIVE_DEFERRED_RESOLVER_PROTOCOL.md).
Original2F7B8/2F8B0 bit6 path CPU-executed: first/resume/next-call completion,
command0x19 payload24/48, caller clears work bit to avoid resubmission. This is
not Lua opcode19; consumer/other priority paths remain unexecuted. Reproduce:
`python3 tests/test_native_deferred_resolver_mips.py`. No new production API.

## 5G10.89–90 — resolver command consumers and admission

See [NATIVE_RESOLVER_COMMAND_REPLAY.md](NATIVE_RESOLVER_COMMAND_REPLAY.md).
Original command18/F01FC,65BF0/49808 and command19/F0328 now have bounded
CPU evidence: prepare/index/signature gate, work-bit handshake, exact envelope,
last-frame restore and phase clear. Controlled transport/setup/classification
imports remain; no game proof or public Lua coverage increase. Source signature
is9bits (field high8 + low1), including high-value positive/negative tests.
Tests: test_native_resolver_command_replay_mips.py and
test_native_resolver_prepare_mips.py, both included in run_checks.sh --full.
Native frame topology/lifetime, setup486FC, cleanup and nested phase ownership
remain open before general composable continuations.

## 5G10.91–92 — setup writes and initial cleanup source gate

See [NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md](NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md).
Original486FC + counter helpers:47 CPU cases; original stage7 source gate +4A6AC:
84 cases. DB imports/C0B88 endpoint controlled. Setup is not idempotent, and
source cleanup is gated by9-bit physical identity plus native policy. No full
cleanup, nested lifetime or game proof; no new public Lua primitive claimed.
Tests:test_native_resolver_setup_mips.py and test_native_stage7_source_gate_mips.py.

## 5G10.93–94 — source status request and stage7 exit

See [NATIVE_SOURCE_STATUS_AND_STAGE7_EXIT.md](NATIVE_SOURCE_STATUS_AND_STAGE7_EXIT.md).
C0B88/D8044/action2A/D5E0C status-bit path:72 CPU cases plus84 integrated
source-gate cases. It is not proven movement.24 bounded full stage7 frame paths
reach100 without frame release. Queue/DB/signal imports controlled; other scans
and later teardown remain open. Tests integrated in run_checks.sh --full; no
public Lua feature or game proof added.

## 5G10.95–96 — final frame lifecycle and action39

See [NATIVE_FRAME_RELEASE_AND_ACTION39.md](NATIVE_FRAME_RELEASE_AND_ACTION39.md).
Actual states100–104 and action39 consumer tested with explicit CPU24Kc,
executing original standard EXT without rewriting.101 pops/restarts remaining
frames at1; last pop executes102, then103 barrier/104 latch clear. Shared
scratch not restored on observed pop. Actual action39 clears occupied wait bit
and enables101; queue/busy/record/DB/signal endpoints controlled. No full game
scheduler or composable Lua continuation claim. Test_native_frame_release_mips.py
(default and --consume39) is included in full runner.

## 5G10.97–98 — keyed cleanup and actual unlink

See [NATIVE_CLEANUP_RECORD_WALKERS.md](NATIVE_CLEANUP_RECORD_WALKERS.md).
C16C8 lookup and action37 select matching low-class<6 records;64 mixed-class
cases/negative lists verified. --native-unlink executes D8AE0 alias scans and
zero/repair, including0/511 boundaries and adjacent removals.72 CA8C8 descriptor
cases stop at controlledC9D80. Queue/zero/signal endpoints controlled; allocator,
class durations/full cleanup/game remain open. No generic remover/Lua API added.
Full runner includes test_native_cleanup_records_mips.py in both modes.

## 5G10.99–100 — masked actions and actual admission

See [NATIVE_MASKED_ACTION_AND_ADMISSION.md](NATIVE_MASKED_ACTION_AND_ADMISSION.md).
C9D80/C7A50/native batch execute192 matrix cases per mode. Native-admission mode
also runs C77F4 and DADC0/DAAC8 guard5395. Source-side conventions,flags,order,
conversion/XOR tracker and no-op batch counterexamples documented. C7B2C/C9564
remain controlled, so no full movement/replacement/rollback/game or new Lua
primitive claim. Full runner includes both test_native_masked_action_mips.py modes.

## 5G10.101 — implemented Lua resolution release

See [LUA_RELEASE_TARGET.md](LUA_RELEASE_TARGET.md). New RESOLVE
`ctx:release(ctx.targets[1])`, opcode24 ->actual release SDK,real context,
identity/gate revalidation and0E/1000 native lowering. Legacy COST release(int)
preserved. Exact manifest-only example,G0 registry and SDK host integration
tested; native30-case ABI test. No game proof/G1 selector/new cost semantics.
Default five HERO unchanged; optional custom Normal Spell demo variant included.

## 5G10.102 — implemented selected Deck face-down banish

See [LUA_SELECTED_DECK_FACEDOWN_BANISH.md](LUA_SELECTED_DECK_FACEDOWN_BANISH.md).
New `ctx:banish_selected_deck_facedown()`, own native Deck/count1 G0/G3,opcode25,
real API key revalidation ->BF72C(player,key,80hex). No Capsule delayed return
or implicit shuffle. Host Lua/actual SDK and4096 original-MIPS cases verified;
consumer/game remains unproven. Optional demo and default five HERO preserved.

## 5G10.103 — Lua selected Deck Spell Set

Implemented opcode26 ctx:set_selected_deck_spell(), native own Deck/count1,
physical identity and mandatory non-Field Spell/type/owner/free-S/T guards.
One Set per reply; native C440C packet verified in5120 original-MIPS cases.
Separate activation lock and deferred shuffle are not supplied by this primitive.
Host/static+PSPDEV verification; no game proof. Details and reproducible tests:
[LUA_SET_SELECTED_DECK_SPELL.md](LUA_SET_SELECTED_DECK_SPELL.md).

## 5G10.104 — specific Set/shuffle continuation

Implemented resolve={native="set_deck_spell_and_shuffle"}, mandatory own Deck/
count1/nonfield_spell. Native selector and G0/G3 reused; per-context pending
marker,80->7F->0, no worker replay/duplicate commands. Original Drill phases
and C05F8 shuffle packet verified; no activation lock supplied. Host/static+
PSPDEV scope, consumer/game completion unproven.
[LUA_SET_DECK_SPELL_AND_SHUFFLE.md](LUA_SET_DECK_SPELL_AND_SHUFFLE.md).

## 5G10.105 — Lua Hand/GY Spell or Trap Set

Added ctx:set_selected_spell_trap(),operation27,own Hand/GY count1,G0/G3.
Native type/owner/free-S/T checks plus new checked selected getter prevent a
same-ID/stale-key SDK request. Duplicate Set reply rejected before dispatch.
16 Lua combinations,48 actual SDK requests and10240 MIPS packet cases tested.
No implicit shuffle/Trap timing override; native consumer remains unproven.
[LUA_SET_SELECTED_SPELL_TRAP.md](LUA_SET_SELECTED_SPELL_TRAP.md).

## 5G10.106 — Selected off-field reveal request

Added ctx:reveal_selected(),operation28,own Hand/GY/Deck/Banished count1,G0/G3.
SDK now uses105 checked physical getter. Native command table2B->CDBAC->D6580
forwards first parameter to UI event36;512 original-handler cases tested.
Matching literal2B in other UI calls is explicitly a different namespace.
Lua/API host tests and PSPDEV validation; no new game visibility/admission proof.
[LUA_REVEAL_SELECTED_OFFFIELD.md](LUA_REVEAL_SELECTED_OFFFIELD.md).

## 5G10.107 — Two mass Spell/Trap operations

Added return_all_spells_traps_to_hand()/destroy_all_spells_traps(),opcodes29/30.
Real SDK builds one both-player S/T+Field mask, excludes matching live source;
same-ID replacements remain included. Empty set stops following operations.
CA5FC/CA0C0 preserve C9D80 destination/flags and real ctx. Host/native-wrapper
validation + PSPDEV scope, no game batch completion/replacement proof.
[LUA_MASS_SPELL_TRAP_ACTIONS.md](LUA_MASS_SPELL_TRAP_ACTIONS.md).

## 5G10.108 — Selected standard Special Summon request

Added ctx:special_summon_selected_facedown(),operation31,own four-zone/count1
selector,mandatory Monster and standard native permission gates. Checked
physical selection before/after queries; duplicate request per reply rejected.
Native219D8 may override face0; negative slot is a separate constructor exit.
17 SDK invocations/120 rejected states and288 original constructor cases tested.
No proper Fusion/Ritual label, success receipt or new observer proof.
[LUA_SELECTED_SPECIAL_FACEDOWN.md](LUA_SELECTED_SPECIAL_FACEDOWN.md).

## 5G10.109 — Face-up Special Summon with native position policy

Added ctx:special_summon_selected(),opcode32,existing own four-zone/count1
selector. Lua uses standard authorization and21BE4 face1/flags0/position2.
Shared checked/query seam preserves108 facedown behavior. Mixed31/32 duplicate
reply rejected; advanced C authorization not exposed to Lua. Host/SDK/288 native
wrapper-constructor cases; no actual position UI/arrival/proper-method proof.
[LUA_SELECTED_SPECIAL_FACEUP.md](LUA_SELECTED_SPECIAL_FACEUP.md).

## 5G10.110 — Deck Summon / shuffle native sequences

Added native special_summon_deck_and_shuffle and
special_summon_deck_facedown_and_shuffle (procedures3/4). Strict ownDeck/count1/
Monster; shared per-context state,80->7F->7E->0, one request/one shuffle attempt.
Legacy Set2 keeps80->7F->0. Original32 native phase chains +12 enumerator
cases establish source/timing comparisons, not queue drain/arrival. Standard
SDK reused; no named-card mode1/filter/activation policy or proper method tag.
[LUA_DECK_SUMMON_AND_SHUFFLE.md](LUA_DECK_SUMMON_AND_SHUFFLE.md).


## 5G10.111 — native Deck shuffle consumer and RNG

CMD54 table->CDE3C->D5568, UI wait, packet seed, DF794 permutation,
DE650 original COP1 descriptor swap and47884/478B8 original RNG now tested.
144 scenarios+2 unknown-stage negatives PASS;36 unmocked-RNG scenarios
(24 reach RNG), opposite player/tail/physical descriptors protected.
No new Lua operation; C/SDK contract unchanged. UI controlled, isolated MIPS
consumer execution is not game/outer-dispatcher proof. Initial24KC COP1 trap
resolved by24KF/CU1 for unchanged original instructions. Details:
[NATIVE_DECK_SHUFFLE_CONSUMER.md](NATIVE_DECK_SHUFFLE_CONSUMER.md).


## 5G10.112 — action queue lifecycle and integrated shuffle

REA verified CD700 admission (mode3 suppression/count<256/halfword payload),
CE07C FIFO fetch/compaction/reset, CD8C4 real dispatch and CMD54 consumer.
Five two-command scenarios, global/consumer busy retries, full256 compaction,
bit3 completion handshake, no replay, count/mode/truncation negatives PASS.
Original RNG/swap execute; UI/copy/packet-callback endpoints controlled.
No product changes or game proof. Alternate transport not covered. Details:
[NATIVE_COMMAND_QUEUE_LIFECYCLE.md](NATIVE_COMMAND_QUEUE_LIFECYCLE.md).


## 5G10.113 — alternate action mailbox and framing

REA+original-MIPS tests cover CD870->CE07C/CDF90->dispatcher/consumer,
outgoing header7, completion8 and original EF8DC/EFA80/EF910 framing/counter.
10 received+6 outgoing cases, busy/handshake/no replay, local FIFO preservation,
mailbox overwrite/truncation and96 counter cases PASS. Product unchanged;
transport/UI endpoints controlled, no network/game proof. Details:
[NATIVE_ALTERNATE_ACTION_DELIVERY.md](NATIVE_ALTERNATE_ACTION_DELIVERY.md).


## 5G10.114 — native draw movement and physical trigger subject

REA+original MIPS: BEBFC/BE2B8 request,CMD55/D4CBC consumer,DFAD0/DF934
Deck pop,E9E0C Hand append,DE644 word copy.192 consumer combinations,
40 producer cases,prevention/shortfall/property/redirect negatives PASS.
Watapon6092 group2 record and9A8BC/DF088 physical-key resolver:16 cases PASS.
Collector25 is prepared before movement, not arrival receipt; admission controlled.
No generic custom draw trigger/API added; product unchanged. Details:
[NATIVE_DRAW_TRANSFER_AND_SUBJECT.md](NATIVE_DRAW_TRANSFER_AND_SUBJECT.md).


## 5G10.115 — draw eligibility and native Watapon admission/prepare

Original65AE0->654B0->49520->678B8/6779C tested with real group2 row;
72 cases preserve event25/location16/key/payload and XOR effectiveplayer.
Shared5C4D8 prepare phases, exact0/1/FFFFFFFF returns and A8C30 callback
covered. Notification eligibility25 exhaustively limited to IDs4947/5404.
Lookup/gates/UI controlled; no custom Group1 draw trigger or game proof.
[NATIVE_DRAW_ADMISSION_AND_PREPARE.md](NATIVE_DRAW_ADMISSION_AND_PREPARE.md).


## 5G10.116 — real registry lookup and pending draw request insertion

48D74 binary search tested across65536 group/event/ID combinations; native
lookup bounds are last indices (765/455/176/214 actual rows). Group2/event35
routesgroup0.72 original49E40->admission->lookup->condition->49BB0 cases
and2 same-ID queue sequences preserve full24-byte context/key/payload.
No simulated lookup/insertion on this path; native resource/gate/zeroing imports
remain controlled. No new custom Group1 event or game proof.
[NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md](NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md).


## 5G10.117 — native serial0/1 fallback identity

DEDA4 real ID-table search:preferred side first,then other;lowest matching
index per side,no location/liveness proof.1024 direct searches+96 queue
cases and boundary/duplicate cases PASS.49E40/49BB0 can derive twice and
no-match0 may still insert under allowed gates. Rawplayer vs route-XOR
condition separated. No native permissive fallback adopted for custom identity.
[NATIVE_SERIAL_NORMALIZATION.md](NATIVE_SERIAL_NORMALIZATION.md).

117 additional native test:4DE54 bulk promotion with actual constructed
queue entries,7 counts0/1/2/15/16/17/32. Full key/payload copied; native
16-limit retains last copied entry pending (n-15), confirming71 static finding.
Copy endpoint controlled; scheduler/filtered promotion remain unproved.
Details in [NATIVE_SERIAL_NORMALIZATION.md](NATIVE_SERIAL_NORMALIZATION.md).


## 5G10.118 — promoted draw entry to physical resolver

Actual49E40/admission/lookup/insertion->4DE54->49744->9A8BC/DF088
verified with two same-ID requests and separate keys/payloads.18 cases include
reorder between resolutions,missing/replaced cards,player routing and gates.
Four filtered4DF78 cases show at most one selected entry/call. Constructor/
queries/copy/filter predicate controlled; full scheduler/game not executed.
[NATIVE_DRAW_QUEUE_TO_RESOLVER.md](NATIVE_DRAW_QUEUE_TO_RESOLVER.md).


## 5G10.119 — original outer-frame selected stages

Real4BA48 frame prologue selects last activeentry, passes previouspointer;
stages5/6 ownership/phase/Watapon resolution linked to constructed queue.
12 two-entry cases+2 preflight negatives,101 pop/empty102/103 barrier/104
default PASS. Earlier0..4 and7..100 explicitly fixture-skipped;4AC60 outer
selector only statically inspected. No full scheduler or game/custom-event proof.
[NATIVE_DRAW_OUTER_FRAME_STAGES.md](NATIVE_DRAW_OUTER_FRAME_STAGES.md).


## 5G10.120 — active selector and prepare-result correction

Actual4AC60 stages0..3,real49690/49644/5C4D8/registry/condition:16
controller/route/cursor/outcome combinations+blocker+4 arranged handoffs PASS.
Caller treats prepare1 positively,FFFFFFFF negatively;111CB4 is not simply
busy.115 description corrected, native measured results unchanged. Initial
subtest stops3; natural extension below covers selected0..8.11..14/UI
acquisition/group0 scan remain unexecuted; no new Lua event.
[NATIVE_DRAW_ACTIVE_SELECTOR.md](NATIVE_DRAW_ACTIVE_SELECTOR.md).

120 natural extension:16 additional two-entry cases follow original0..8 with
actual cursor advance/keep-or-remove compaction/postprepare callback and
key/payload flags;stop11 or all-rejected exit. No cursor/terminal arrangement
in this extension. Action12 submission and blockers remain controlled;11..14
not executed. See NATIVE_DRAW_ACTIVE_SELECTOR.md natural-extension section.


## 5G10.121 — natural late-selector handoff to frame0

32 sourceplayer/routebit/turnplayer/outcome combinations follow original
selector0..8/11..15 to frame0 or all-rejected exit. Actual4A524/4A800
entry/earlyreturn; fixed routeword1 and controlled responsequery0. Field scan
turnplayer order separate from opposite/self response query order. Key/payload
preserved. No arranged cursor/terminal/frame phase in natural test.
[NATIVE_DRAW_NATURAL_HANDOFF.md](NATIVE_DRAW_NATURAL_HANDOFF.md).


## 5G10.122 — natural selector to first frame resolver

64 sourceplayer/routebit/turnplayer/outcome/Hand-order combinations connect
actual selector to actual4BA48 stages0..6,real dispatcher/Hand lookup,reach7
without arranged phases/cursor. Zero-target/source-unmarked path,controlled
66ED0/486FC/65BF0/constructor and other query/UI boundaries remain explicit.
All-negative exit andlast-retained key/payload/previouspointer verified.
[NATIVE_DRAW_NATURAL_FRAME_ENTRY.md](NATIVE_DRAW_NATURAL_FRAME_ENTRY.md).


## Continuation123–125: bounded original draw-frame cycle

Three steps completed:123 follows frame7 to100 (position16, group2, zero
targets, FC108=0);124 verifies busy/idle100->101 with original47D40 on
zero snapshots;125 executes native pop/restart1, remaining physical Hand
lookup, empty102 cleanup,103/104 completion and original outer pump4E0A0
through idle0. Four focused64-case matrices PASS; final sequential full
suite and make all PASS. Five HERO scripts remain staged.

REA original EU disassembly and instruction/field evidence are indexed in
[NATIVE_DRAW_COMPLETE_FRAME_CYCLE.md](NATIVE_DRAW_COMPLETE_FRAME_CYCLE.md),
with separate stage7/barrier documents. This is host execution of original
MIPS with controlled imports, not a complete native draw implementation or
PPSSPP proof. Constructor21BE4 remains a nonmutating capture; source,
preflight, query, UI, command, busy and snapshot endpoints remain controlled.
No new Lua API/event and no product C/header/assembly modification.
Next priority: replace controlled dependencies with evidenced native paths,
then extend independently proven event families; all-event/all-primitive
coverage remains incomplete. Reproduce with the four test_native_draw_*
completion/cycle wrappers listed in the linked document, then
`bash scripts/codex/run_checks.sh --full` and `make all` sequentially.


## Continuation126–129: four native dependencies integrated

Actual65BF0/49808 preflight,486FC bookkeeping,47BB0 with47A90/47B1C guards,
and66ED0 source policy now execute cumulatively in the bounded natural draw
outer-pump cycle.384 focused cycles and109 boundary cases PASS. The new
source-policy and snapshot cases include positive/negative branches, actual
packed writes and110454 side effect. Classification and rule-query providers
remain controlled; constructor does not mutate state. No new product C/Lua
API or game proof. Existing123–125 tests retain dependency level0 by default.
Detailed addresses/opcodes/callers, REA IDs, explicit remaining mocks and
reproduction: [NATIVE_DRAW_NATIVE_DEPENDENCIES.md](NATIVE_DRAW_NATIVE_DEPENDENCIES.md).
Final cumulative regression/build status is recorded in CODEX_PROGRESS.md.


## Continuation130–139: nine native query bodies and integrated state tests

Ten reverse steps completed,1810 focused scenarios PASS: global countE0F04,
first-indexE0988,per-player countE0C90,Hand predicate countEA298,position
filterDAF9C,occupied Monster countE2354,target/context maskDDB88,effective
field IDDF3F0,linked-record traversalDAB1C,then integration.64 natural cycles
and22 native snapshot/source integrations are part of that total. Distinct
return/filter/exclusion semantics and native ID branches are preserved;
count/index/mask/effective ID are not interchangeable with physical actor keys.

Detailed contract, addresses/opcodes/callers, counterexamples, controlled
providers, REA identities and reproduction:
[NATIVE_STATE_QUERY_HELPERS.md](NATIVE_STATE_QUERY_HELPERS.md).
Original DB/property leavesFC0F0/FC108/FC148/FC150/FC158 remain unresolved
libehsys imports; no provider among22 supplied PRXs. Exact NIDs recorded.
Constructor21BE4,UI/transport/busy/zero/copy remain controlled. No new product
C/Lua change or game proof; all-event/all-primitive coverage stays incomplete.
Cumulative full-suite/build result is recorded in CODEX_PROGRESS.md.


## Continuation140–149: constructor and protocol boundaries

Ten reverse steps,8744 focused scenarios PASS (8192 are the small1D54C
ID-domain test;552 cover other routes). Native slot policy/preference,physical
locator,constructor,side-inversion predicate,player flag writer/submission,
protocol15/16 receiver and action22 consumer tested. Integrated149 runs48
natural cycles with <=1 accepted request per independent case and16 controlled
constructor/record/receiver paths. Native action remains pending after G1 pump
idle0; this does NOT prove movement/source removal/Summon arrival.

Details,opcode/offset/caller evidence,positive/negative cases and REA IDs:
[NATIVE_CONSTRUCTOR_AND_PROTOCOL.md](NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Provider leaves,transport/UI,busy and zero/copy remain controlled. No C/Lua
product change or new event/API;physical identity remains separate from IDs.
Next boundary is the pending-action consumer/movement state machine, not more
nominal frame completion tests. Full cumulative suite/build result in progress.


## Continuation150–159: native Hand-to-Monster memory transfer

Ten reverse steps,732 focused scenarios PASS. Actual pending scheduler20530
routes constructor kind3 to1F324; Special phases0/1/2 produce0x60/0x2D.
Native descriptor getter/copy/equality,Hand deletion/compaction,source wrapper,
Monster placement and actual0x2D consumerCC428 now execute with identity intact.
Integrated159 captures the native move packet,reindexes Hand,delivers it through
originalCD8C4/CC428 and verifies requested6092 key258/511 on field while the
other same-ID copy remains in Hand. Source count2->1 and descriptor shifts are
native mutations; final tail zero is performed by a controlled imported leaf.

Limits:CD700 enqueue/delivery,DB/UI/busy/zero/copy leaves remain controlled;
other emitted actions0x60/0x45 are not consumed. Stop at Special phase9,
before collector/G1 admission/0x200A0. No game or generic observer proof,no
public Lua/API or product C change. Same-controller Hand->Monster only.
Detailed offsets/opcodes/callers/REA/positive-negatives/reproduction:
[NATIVE_PENDING_MOVEMENT.md](NATIVE_PENDING_MOVEMENT.md).
Next priorities:phase9 admission,actual native FIFO ordering,other source zones.
Full cumulative regressions/build status is in CODEX_PROGRESS.md.

## Binary RE continuation160–179 (2026-11-18)

Twenty steps and1041 focused scenarios are documented in
[NATIVE_POST_MOVE_G1_AND_FIFO.md](NATIVE_POST_MOVE_G1_AND_FIFO.md) and
[report179](../STORICO/RAPPORTI_175.md#rapporto-5g10-179). Native FIFO/dispatch and commands
22/60/2D/45 now compose with five source arrays and original Special producer
into G1 pending insertion. Condition leaves D8914/B8C28 remain controlled; no
resolve,all-event coverage,Fusion/Ritual provenance or game proof follows.
Native array deletion,field admission,record queries and cleanup selection
were tested separately.169 adds a pointer-alias counterexample after GY/banish
compaction: controlled free receives the next/stale descriptor's matching
record. Preserve pointer ownership explicitly in future primitives; do not
label this a reachable game defect without caller and runtime evidence.
No product C/Lua changes. Current scope remains binary RE,not PPSSPP.

## Binary RE continuation180–183 (2026-11-18)

[NATIVE_G1_CONDITION_QUERIES.md](NATIVE_G1_CONDITION_QUERIES.md):542 focused
scenarios across side/rule gate D8914, original table lookup B8B58, query B8C28
and callback6550 B64DC, appender B88B4, and native G1 admission. Whole-function
D8914/B8C28 stubs removed from the183 path only; inner rule queries and imported
classification remain controlled. Counter restore is not buffer rollback;
saturation511 still writes cell511. Lookup sentinel65535 is index364.
No product C/Lua change, prepare/resolve or game proof. See progress for final
cumulative regression/build results. The179 five-source integration is retained
as its own test;183 extends the condition boundary rather than that entire FIFO.

## Binary RE continuation184–186 (2026-11-18)

[NATIVE_FIELD_RULE_G1_PROMOTION.md](NATIVE_FIELD_RULE_G1_PROMOTION.md):1504
focused cases execute E0C90/E0F04/DF3F0 inside original6550 condition and
admission,then promote two admitted copies with original4DE54. All48 record
bytes and distinct actor keys258/511 survive,same/different owners. A changed
terrain predicate is not rerun by this promotion;later checks remain unstudied.
Catalog FC150/FC108/FC0F0 imports remain controlled:stub jr-ra/nop is not the
provider. Rechecked22 local modules,no libehsys export. No ISO/EBOOT interaction.
No product C/Lua change,prepare/resolve or game proof. Final verification in
CODEX_PROGRESS.md. This is composition of known query/promotion bodies with the
new condition path,not first discovery of those functions.

187 adds30 direct originalA5A54 stage0–3 tests,total184–187=1534. Native
slot4 registry verified at VA1072A4/file107304. UI/selection/A300C controlled;
no actual scheduler entry or completed effect. See the same boundary report.

## Binary RE continuation188–191 (2026-11-18)

[NATIVE_SELECTION_OPERANDS_AND_FIFO.md](NATIVE_SELECTION_OPERANDS_AND_FIFO.md):
262 focused cases,original47820 ranked getter,A300C/A2E18 operand,C45C8
request,stage3 up to actualCD700 queue and470F0 initializer with B8BC8 query.
Getter miss returns one-past-count,notNULL. Context operands truncate low9 key
and low4 zone while packets retain low16;these helpers are not bounds-safe
custom API entrypoints. Ranking and UI replies remain test inputs. UI/catalog/
imported zero and F7468 remain controlled. No command29 consumer,actual movement
or completed effect proof. All four wrappers registered before full regression;
final status in CODEX_PROGRESS.md. Product C/Lua unchanged.

## Binary RE continuation192–195 (2026-11-18)

[NATIVE_COMMAND29_SOURCE_REORDER.md](NATIVE_COMMAND29_SOURCE_REORDER.md):136
focused cases execute full9-bit source lookup, GY/banish reorder with sidecar,
consumerD1D80 phases and native stage3->FIFO->dispatch29 composition. Source
counts stay unchanged;no banishment or completed effect proof. Earlier prose
using bits22..27/7bit was incorrect:shift18/24 extracts8bit,bits22..29;owner
bit13 gives9bit. Four added high-bit scenarios verify distinct references.
UI/notifies/imports remain controlled. A missing subject can still notify16,
so consumer is not sufficient validation for a future custom API. Final suite
status (including retained initial FAIL) is in CODEX_PROGRESS.md. Product C/Lua
unchanged; no PPSSPP within current binary-only scope.

## 5G10.196 — Risoluzione 6550 fino alla coda

Venti verifiche host attraversano il dispatcher originale, le fasi 127/128
e i produttori di 0x33 e 0x36. La fixture controlla regola e posizione.
Il consumer 0x33 è mappato fino a D3710 e il consumo resta da testare.
[Rapporto, offset e riproduzione](../../RAPPORTO_5G10_196.md)

## 5G10.197–198 — Consumer 0x36 e 0x33

56 casi host verificano dispatch e record di tipo 3 per 0x36. Quattro
casi eseguono la fase 2 di 0x33, compresi rimozione GY e inserimento banish
quando la richiesta è pronta. Il lettore del bonus ATK e il percorso composto
con FIFO e scheduler restano aperti. [Evidenze e riproduzione](NATIVE_6550_CONSUMERS.md)

## 5G10.199–200 — Bonus ATK della carta 6550

48 casi dal consumer 0x36 all’accumulatore ATK nativo e 8 casi di
selezione dei record da rimuovere. [Evidenze, offset e limiti](NATIVE_6550_BONUS_READER.md)
