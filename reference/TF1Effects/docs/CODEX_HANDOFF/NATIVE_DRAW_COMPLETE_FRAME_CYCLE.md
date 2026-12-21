# 5G10.125 — step3/3: natural remaining frames and original outer pump

Local REA/readonly PSP objdump and unchanged MIPS32 under Unicorn24KF.
EU SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Product C/Lua unchanged. This closes the configured local/group2/zero-target
fixture cycle;not universal scheduler or gameplay proof.

## Three incremental boundaries

123:64 cases natural firstframe7->100.
124:64 cases100 held twice then idle->101,entries/counts/phase preserved.
125:64 component-cycle cases plus64 original-outer-pump cases naturally
execute101 pop,remaining frame1..7/100/101,empty102 cleanup,103 barrier,
104 default completion. Every case starts with original native requests and
selector;no cursor,frame phase or terminal phase is arranged.16 all-rejected
cases per64 exit before frame;kept cases resolve exactly0/1/2 requests as
selected. No invented frames8..99 traversed:stage7 stores100 directly.

## Native completion/pop and second physical request

Original100 BCCF4 helper controlled busy twice,no resolver replay,then idle
advances101. Actual47D40 localpath executes at101 with47BB0 snapshot0/
110454=0. Original101 decrements activecount. If one remains,stage becomes1
(not5/not6),callbackphase0 not restored from popped record. Subsequent
original1..5 recompute source/currentcontext and initialize phase80hex
before original6 resolves remaining physical key.

Two accepted6092 entries resolve in reverse active-array order(511 then258)
on this configured path. Hand fixture is reversed after FIRST native pop
to prove fresh physical lookup;this is controlled state change,not a model
or observation of actual constructor arrival. Constructor21BE4 remains
captured/non-mutating. Check descriptor pointer,full descriptorword,player,
flags,physicalkey,per-entry payload and previous-entrypointer for each request.
Exactly one constructor request per retained key,no duplicates during100
waits or103 waits. Missing/extra request counts fail.

Last101 pop falls through102 originally. Saved sourcecount1/2 entries have
position16 so fieldsource cleanup skipped;all22 fieldslots empty. Both
original loops execute under these conditions;nonempty cleanup not inferred.
103 holds twice under controlled busy barrier with block1,then idle clears
block and advances104. Original default104 clears frameactive10CF80.
Counts endactive0/pending0,phase0,stage104;record bytes/payloads are not
erased and must not be used as a live actor outside count/context validity.

## Original4E0A0 drives the final extension

Component-cycle wrapper still invokes native selector/frame entry as before.
Stronger final wrapper directs EVERY host selector/frame tick to original
4E0A0 (host invoke-entry selection only,no native instruction patch).
It also starts from pendingrequests and lets original4E0A0 call4DE54,
instead of directly calling promotion. Native control flow:

*10CF78 nonzero ->4AC60 selector (JAL4E0B8).
*Else10CF80 nonzero ->4BA48 frame (JAL4E0D4).
*ElseBCCF4 busy ->return1.
*Elsepending10CE70 nonzero ->4DE54 promotion (JAL4E108).
*Else10D064 nonzero ->AAD84 (UNEXECUTED notification path).
*Else return0 at4E120/delay,verified after EVERY completed/all-rejected case.

This removes host choice between native promotion/selector/frame for the
final64 cases. Actual callback/registry/queue bodies execute,including native
ownership/phase/context fields. It is still only the no-extra-reactions/local
branch with multiple important helpers controlled. Idle0 does NOT prove game
queues drained or a duel became idle. Commands13/12 and constructor requests
are captured;their consumers/real effects are not executed.

## Reproduce

```bash
python3 tests/test_native_draw_stage7_completion_mips.py
python3 tests/test_native_draw_completion_barrier_mips.py
python3 tests/test_native_draw_full_frame_cycle_mips.py
python3 tests/test_native_draw_outer_pump_cycle_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Shared fixture:`tests/native_draw_completion_fixture.py`.64 scenarios per
mode(2sourceplayers x2routebits x2turnplayers x4prepare outcomes x2Hand
orders). Both old boundaries regress with enhanced fixture;separate local
123/124 snapshots retain exact earlier fixture versions.

Controlled imports:resource/type/capacity/permission,FC108=0,source66ED0,
486FC bookkeeping,65BF0 preflight,UIchoice/response/reaction queries,
constructor,command submission,zero/copy,47BB0 snapshots andBCCF4 barrier.
Actual47D40 body executes. No nonzero-target/nonempty-field/extra reaction/
transport/notification branch,actual construction/movement or gameplay proof.
No new Lua event/API,proper-summon-method label or custom Group1 draw claim.

## REA ledger

New outerpump record (complete/exit0/unchanged original):
`build/evidence/5g10_125/rea-outer-pump.json`,
`ev_9ed6699b4405b38c726d5e5dedb43ed93dd912f6b724bc7d6e5eb6f3e63440a0`.
Matched95 finalstate and47D40 records reused,as documented124;123 new
stage7 and124 intermediate-range records retained. Provider local readonly,
network disabled in binary reader;no game files uploaded. Private originals
required for tests,excluded from release archive.

Next independent work:replace controlled preflight/source/DB/constructor
boundaries only with evidence,or expand other native event families. The
configured structural cycle is closed;whole-engine/event coverage is not.
