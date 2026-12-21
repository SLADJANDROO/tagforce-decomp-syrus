# Known regressions, guardrails and pitfalls

## P0 — proven failure of 5G10.65 and fix in 5G10.66
PPSSPP logs from user showed:
```text
[TF1HERO] original effect-only loaded=5
[TF1NORMAL] install=0 site=1E684
[TF1OTHER] install=-3 site=1E45C observers=4
[TF1MULTI] native_hooks_ready=0
[TF1NORMAL] seen=1 matched=1
[TF1NORMAL] checks=0 resolves=0
```
Reason diagnosed in source: the observer installer compared live RAM JAL against original **disk** bytes, ignoring PSP `R_MIPS_26` relocation. `src/tf1_normal_observe.c` now computes the expected runtime JAL from `text_base + original_target`, checks the original delay slot and handles rollback. The readiness broker no longer requires optional observer success; self triggers survive other hook failures. Test: `tests/test_5g10_66_runtime_relocation.py`.

## Other known implementation contracts
- 5G10.60: a skipped non-subscribed hook (positive skip status) used to disable the whole broker; corrected per-needed-hook readiness. `EVENT` table was mutable; corrected with a read-only Lua proxy. See tests/test_5g10_60_audit.py.
- 5G10.61: packaging allowed 25 scripts while max runtime Lua count is 24, missing vanilla effect.lua and schema/mode mismatches; staging now fail-fast. C TOML parser and Python staging support both triple-quote multiline forms consistently.
- Existing `sceKernelPrintf` has an emulator `UNIMPL fmt` failure on long format lists; use short log calls (one or two arguments), repeat as necessary.
- Running many host suites *concurrently* can produce false regressions (they share `build/`). Run sequentially.
- PSPDEV Docker image doesn't guarantee Python; stage the cards on host (Makefile intentionally arranges this). Do not declare `make -n all` equal to a real PSP build.
- Default game card overrides vanilla HERO, no GIM required, but the staged `release/` tree MUST accompany updated `TF1Effects.prx` when installed. Do not treat sources `cards/4661`/`4665` as active HERO overrides.
- `script scan discovered=2 loaded=0 missing=2` on historical custom assets may coexist with `[TF1HERO] original effect-only loaded=5`; distinguish the two counters before diagnosing missing hero scripts.
- Original `libduel_eng.prx` is reference only: never overwrite it with TF1Effects.prx. Keep region/version-specific binary hashes.
- Do not blanket-enable trigger behavior for all other monster types without validating original G1 callback admission and scope. The Special adapter at `+0x200A0` may miss some methods.
- Always distinguish **own summon**, **another physical copy with the same printed ID**, opponent's summon, **Flip** vs **Normal**, and **generic Special** vs the real method used.

## Diagnostic command (Fedora PPSSPP Flatpak)
```bash
L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1(OBS|OTHER|MULTI|FLIP|NORMAL|SUM|HERO|SUB|BATTLE)\]' "$L" | tail -150
```
If host suites pass but no LP is gained, collect install status, `native_hooks_ready`, producer `seen`, `request/queued`, `checks/resolves`, and distinguish admission vs callback.

## 5G10.86 root descriptor strings

Root whitelist helpers5/6/7 must validate Lua key byte length as well as C
string content. A cost\0extra key was accepted by strcmp yet absent from
lua_getfield("cost"). Reproduced host failure and fixed; do not introduce
new strcmp-only key validators. Only fixed standalone native procedures can
currently suspend; do not expose unbalanced native batch begin/end or emulate
phase polling without native queue completion.

## 5G10.105–106 — checked off-field selection before physical-key requests

The base get_selected_off_field_card_in_zone resolves a native key and checks
zone/entry presence; it does not cross-check the resulting descriptor's split
serial against that key. Preserve that legacy contract, but new physical-key
operations should use get_revalidated_selected_off_field_card_in_zone (105),
which delegates existing checked_selected_entry and leaves output unchanged on
failure. Generic Spell/Trap Set (105) and public reveal (106) now use it.
Same printed card ID does not make a changed physical key acceptable. This
inconsistent mapping is a controlled host adversarial case, not a reported
native-runtime failure. Do not infer that all existing SDK users were migrated.
Reveal command2B forwards the physical parameter to UI event36 throughD6580;
other literal2B occurrences in F7588/48688 callers are different namespaces.
A handler test/command acceptance does not prove visual presentation or a
persistent visibility policy, and no new game evidence is inherited from the
historical user-reported C SDK probe.

## 5G10.108 — selected Special Summon query/constructor boundaries

Selected facedown SDK now checks descriptor/key before and after native permission
queries. Reject changed key/card/player/index/controller/effect ID; do not reuse
an old index-based GY/Banished approval after reindexing during a query. Other
SDK Summon helpers were not migrated implicitly. Lua only exposes standard
permission, no ignore-conditions option. Duplicate selected request is rejected
before reply dispatch because the constructor prepares shared native request
state; do not assume immediate relocation protects against duplicates.
Constructor219D8 can override requested face0 when E0F04(4957) is nonzero and
can exit on a negative slot. Existing SDK ignores constructor return; OK is
invocation/request, not successful field arrival. Native GY flag0x20 is not a
new reliable event.summon_method classifier across all paths/callers.

## 5G10.109 — common selected Summon seam and argument domains

Both face-up and facedown selected SDK methods now share108 pre/post-query
physical/owner checks. Other Summon helpers remain outside this migration.
Lua selects STANDARD_EFFECT only; legacy C ignore policy is not a script option.
One31/32 per reply, including mixed order, to avoid overwriting native request
state before placement.21BE4 fourth argument is flags; its own delay slot forces
position2. Verify a caller's last delay-slot write:7AB3C passesflags1,7C180 passes
flags0. Nearby zero literals/identical callee alone do not establish policy.
Native caller7C188 and SDK return request completion/status, not a successful
Summon receipt. Type-filtered candidate availability is not full native Special
Summon eligibility or original card activation feasibility.


### 5G10.110 — Deck Summon/shuffle continuation
Native procedures3/4 use80->7F->7E->0; legacy Set procedure2 retains80->7F->0.
Consume pending state before shuffle, preserve the selected source player before
SDK invocation, reject unexpected frame counts and clear stale selector state.
Retries must never repeat constructor/shuffle. SDK success means request dispatch,
not observed arrival; do not infer Fusion/Ritual provenance. See
[LUA_DECK_SUMMON_AND_SHUFFLE.md](LUA_DECK_SUMMON_AND_SHUFFLE.md).


### 5G10.111 — shuffle consumer lifecycle
CMD54 consumer D5568 preserves command stage1 after completion; it clears
10D8CC. The outer dispatcher owns further lifecycle. Never infer retry safety
by directly recalling stage1: it reinstalls packet seed and shuffles again.
110 private continuation guards remain necessary. Native Deck permutation swaps
full four-byte descriptors, not printed card IDs. See
[NATIVE_DECK_SHUFFLE_CONSUMER.md](NATIVE_DECK_SHUFFLE_CONSUMER.md).


### 5G10.112 — dispatch is not guaranteed queue admission
CD700 silently skips insertion in mode3 or unsigned count>=256. Return value
is not a proven receipt. Main pumpCE07C resets10D8D0 only on next-packet fetch;
its stage2 bit3 handshake prevents completed-consumer replay. Do not write native
phase globals from Lua or bypass rejected insertion through alternateCD7D8.
See [NATIVE_COMMAND_QUEUE_LIFECYCLE.md](NATIVE_COMMAND_QUEUE_LIFECYCLE.md).


### 5G10.113 — alternate mailbox is not a nested custom dispatcher
CD870 overwrites one8-byte mailbox; CDF90 shares active packet/consumer phase
with main FIFO. No proof of nested active-packet restoration. Native packet7/8
and counter bits15..18 are transport namespace, not Lua game events. Do not
expose raw packet builders or use them to bypass queue admission. See
[NATIVE_ALTERNATE_ACTION_DELIVERY.md](NATIVE_ALTERNATE_ACTION_DELIVERY.md).


### 5G10.114 — draw notifications and physical arrival differ
BEBFC schedules per-card CMD55 and prepares collector25 before movement;
requested>Deckcount skips collectors but schedules requests/returns0. Native
6092 is main group2, not evidence for generic custom Group1 draw admission.
Key spans descriptorbit13 plusbits22..29; bit28 is not an unrelated flag.
Do not infer Hand arrival from pop or SDKOK; native property redirects remain.
See [NATIVE_DRAW_TRANSFER_AND_SUBJECT.md](NATIVE_DRAW_TRANSFER_AND_SUBJECT.md).


### 5G10.115 — notification eligibility is not generic custom admission
Code25 eligibility AA0C0 only admits4947/5404; Watapon6092 uses separate
group2 queue.49520 missing-row acceptance is native convention, not permission
to bypass custom missing-owner guards. Shared prepare5C4D8 busy return is1
with phase unchanged; never replace native return semantics with guessed waits.
See [NATIVE_DRAW_ADMISSION_AND_PREPARE.md](NATIVE_DRAW_ADMISSION_AND_PREPARE.md).


### 5G10.116 — registry search upper limits are inclusive indices
48D74 constants764/454/175/213 correspond to765/455/176/214 rows. Do not
drop the last native card. Group2/event35 routesgroup0. Queue tests use keys>=2:
serial0/1 normalization remains separate. Payload+20 is not an owner singleton
or queue-entry handle. See
[NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md](NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md).


### 5G10.117 — ID fallback is not physical instance validation
Native serial0/1 fallback derives byID/preferred parity, may pick another
same-ID copy. No-match0 is not rejected by wrapper alone; insert may derive
again. Low16 fallback and9-bit storage masks differ (512/513 skip fallback
then store0/1). Custom owner/actor checks must not adopt these permissive rules.
See [NATIVE_SERIAL_NORMALIZATION.md](NATIVE_SERIAL_NORMALIZATION.md).

117 executed promotion boundary:4DE54 reachesactive16 while retaining
pending index15 (pendingn-15). Preserve native behavior until full scheduler/
filtered-promotion contract is understood; no queue rewrite justified.


### 5G10.118 — resolver second argument and key-only lookup
49744 forwards caller a1; it does not load opaque entry+20 automatically.
NativeDF088 key-only matching is not full custom ID/generation validation.
4DF78 promotes only first eligible entry/call, unlike4DE54 bulk path.
See [NATIVE_DRAW_QUEUE_TO_RESOLVER.md](NATIVE_DRAW_QUEUE_TO_RESOLVER.md).


### 5G10.119 — frame order and fixture skips
4BA48 selects lastactive and previouspointer;4AC60 outercursor selector is
a different layer. Do not infer full gameLIFO from the frame prologue.
Fixture's5/6->101 jumps do not authorize product phase writes or skipped
source cleanup. Native pop restarts remaining frame at1 without restoring
previous phase. See [NATIVE_DRAW_OUTER_FRAME_STAGES.md](NATIVE_DRAW_OUTER_FRAME_STAGES.md).


### 5G10.120 — nonzero prepare returns are signed outcomes
Native selector3 normalizes signed return>0;1 andFFFFFFFF diverge. Nonzero
111CB4 is not a proven busy flag.49690 checks row+10 prepare existence, not
row+14 callback. Cursor andframe/phase globals are distinct. See
[NATIVE_DRAW_ACTIVE_SELECTOR.md](NATIVE_DRAW_ACTIVE_SELECTOR.md).


### 5G10.121 — natural handoff has controlled reaction boundaries
ZeroAA7FC route1 early-return path proves bounded selector handoff,not
actual lack of responses in a duel. Field scan follows111C60;response
query order follows raw sourcecontroller(opposite then self). Do not conflate.
Positive6001 reaction can insert/restart selector;unexecuted here. See
[NATIVE_DRAW_NATURAL_HANDOFF.md](NATIVE_DRAW_NATURAL_HANDOFF.md).


### 5G10.122 — natural frame progression is still helper-bounded
Original0..6 transitions now execute without phase jumps,but65BF0/66ED0/
486FC/constructor are controlled. Do not infer native preflight/arrival or
nonzero-target/source-status behavior. Zero-target branches skip1 atdepth1
and fall2->3 internally;visible stage traces are not all executed instructions.
See [NATIVE_DRAW_NATURAL_FRAME_ENTRY.md](NATIVE_DRAW_NATURAL_FRAME_ENTRY.md).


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
