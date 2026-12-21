# 5G10.116 — original registry lookup and pending Watapon request insertion

Scope: local REA/readonly PSP objdump and original MIPS32 instruction tests
under Unicorn24KF. Product C/Lua unchanged, no new event or hook.
EU libduel_eng SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This replaces controlled registry lookup/insertion boundaries in115 for the
bounded Watapon path. It is not full game-frame execution.

## Native lookup bounds are last indices

48D74 reads group from context byte3 bits4..5, cardID at+0, and for group2
only reads combined event bits6..11. Group2/event35decimal uses GROUP0
table instead of its normal group2 table. No semantic label for35 inferred.
The original constants are inclusive final indices, NOT counts:

| Group | Virtual base | Last index | Rows | Final row / cardID |
|---|---|---:|---:|---|
|0|100644|764|765|104DE4 /6825|
|1|104DFC|454|455|10788C /6957|
|2|1078A4|175|176|10890C /6957|
|3|108924|213|214|109D1C /6816|

Each row24 bytes. Binary search48E0C..48E50 converges to lower bound
including final index, then48E64/68 checks actual ID and returns row or0.
No plugin table patch or copied MIPS probe. Native addresses loaded using actual
ELF sections; original data tables unmodified.

New exhaustive test: each group, events25/35, all8192 IDs =>65536 calls.
Compare actual native lookup to independent linear map of all original rows.
Table keys unique; exact pointer checked for every valid ID, zero for absent.
Group2/event25/6092 returns1082F4; group2/event35/6092 returns0 as it
usesgroup0. This is a real lookup result, not the controlled result from115.
Initial fixture interpreted constants as counts; native returned104DE4 for
6825, exposing omitted last row. Corrected fixture to last+1; no product
regression found. Adjacent table spacing independently agrees for groups0..2.

## Admission to actual pending queue

Executed chain:
`49E40 ->65AE0 ->654B0 ->49520 ->48D74 ->678B8/6779C
 ->49BB0 -> pending entry`

115 reconstruction fields/condition proof reused.72 cases:
2controllers x2routebits x3 physical keys2/258/511 x6 states
(allowed,capacityfail,permissionfail,earlyblock,cost8000,cost8001).
Native query64C28,5B564,FC150,E2BB0,D8574 remain controlled imports; both
players resource8000. Real table lookup and indirect condition dispatch run.
Current-context global10CE6C and S0..S5/SP restored on all cases.

On admitted path49EA8 calls original49BB0(mode0,packed_request,key,payload).
Mode0 appends at10C9E0 + pendingcount10CE70*24.49CD4 callsF7644(ptr,24),
modeled as24-byte zeroing, then original instruction stores fields:

* cardID+0 from packedrequestlow16.
* controller/location/event/group/route in+2/+3 exactly as admission context.
* physical key&511 at halfword+4 bits6..14.
* opaque payload unchanged at+20 via49DB0 (delay of49DAC).
* increments pendingcount at49DDC, leaves activecount10CE60 unchanged.

Full24 bytes of inserted entry equal captured admission context. A5 sentinel
next entry untouched. Rejection leaves pendingcount0 and queue bytes untouched.
Two sequential same-ID6092 requests keep keys258/511 and payloads11112222/
33334444 in distinct entries; a rejected third request leaves both unchanged.
Original49E40 returns boolean1/0, not a pointer/entry token.

Key0/1 normalization viaDEDA4 is deliberately outside these queue tests;
keys2/258/511 avoid that branch at49E64 and49BE4. Do not transfer115 direct
65AE0 key1 results into an assertion about wrapper-normalized key1.
Optional111C7C routing/command14 transport, insertionmode1/active queue,
capacity under malformed counts, promotion/filtering and resolver scheduling
are outside this test. Existing separate evidence remains referenced, not
implicitly promoted to full game proof.

## Reproducible verification

`python3 tests/test_native_watapon_queue_insertion_mips.py`:65536 lookup
cases,72 request/admission/lookup/condition/insertion cases,2 consecutive
queue sequences PASS. Real registry search/admission/insert code unpatched.
F7644 zeroing plus resource/type/capacity/permission imports controlled.
No UI, emulator, plugin hook, game saves, network or native scheduler executed.
Original49E40 epilogue's JR delay slot49EC8 included in execution; an initial
fixture range ended before it and was corrected (no instruction replacement).

Full suite `bash scripts/codex/run_checks.sh --full`; default build `make all`.
Private original PRX required for native tests, never included in release ZIP.
No generic custom Group1 draw trigger yet; native6092 is group2. Exact
normalization/promotion/condition/subject contracts still matter for a safe bridge.

## REA evidence

New original lookup/epilogue records local under `build/evidence/5g10_116/`.
Original71 insertion/admission range reused instead of repeating unchanged
provider analysis. All complete/exit0/unchanged digest; local readonly reader.

| Record | Evidence |
|---|---|
|116/rea-enqueue-epilogue.json|`ev_239590d514023646a8af51ee75c9f06defd64aa8e5ea53d1fd09a847f21eb8cf`|
|116/rea-registry-lookup.json|`ev_6e17cd21e95f25731f9e7273e52a1f3a1dba6a4945a4498f53e10388ab872977`|
|71/rea-queue-insertion.json (reused)|`ev_c38a5e63c4bc9c6aa4186b97bddb9410dfd06fa80690b28dcee1862938aeb287`|

Next: serial0/1 normalization and pending-entry promotion/resolve association;
then decide whether a bounded draw-event bridge is supportable without replacing
the original dispatcher or weakening existing custom owner guards.
