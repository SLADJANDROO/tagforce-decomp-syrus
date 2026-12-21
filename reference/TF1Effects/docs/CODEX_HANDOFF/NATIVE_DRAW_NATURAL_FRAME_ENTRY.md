# 5G10.122 — natural selector to first native frame resolver

Local REA/readonly PSP objdump and original MIPS32 instructions under
Unicorn24KF. EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Research/test-only; no new Lua event/API or product modification. Extends121
natural frame0 handoff into original first-frame stages0..6 and reaches7.
No arranged selectorcursor,terminalphase,framephase or synthetic callbackentry.

## Connected original path

`49E40/admission/registry/49BB0 ->4DE54 ->4AC60 local selector
 ->natural frame0 handoff ->4BA48 stages0..6 ->49744/lookup
 ->9A8BC/DF088 ->controlled21BE4 request ->frame7`

Source requests6092/keys258,511 have payloads11112222/33334444. Selector
positive/negative preparation follows120/121,including original active
compaction. Bothroutewords1 fixed before selector;3B24/111CB4 result acquisition
and AA7FC zero-response queries controlled. All-negative exits with no frame.
Other patterns naturally set frameactive10CF80=1/framestage10CF84=0.

## Actual frame0..4 now executed

Original4BA48 chooses LAST retained activeentry,previouspointer if depth>=2.
No test setter chooses that frame or writes its phase. Selected original paths:

*0:clears notificationcount10CFB0 and10D064. Depth1 advances directly2;
 depth2 calls controlledC08B0(30decimal),advances1. No claim that hidden
 command/batch bookkeeping or actual command draining was executed.
*1(depth2):original4BBE4 submits CMD13hex with sourceplayerbit15,position16,
 frameindex+1,zero. CD700 captured,not consumed. Advances2.
*2:local111C7C=0 skips optionalEF8DC transport. Sets10CE64=activecount-1,
 advances3 and falls through source checks in same invocation.
*3:original66ED0 call controlled0 leaves sourceflagbit2 clear; alternative
 nonzero marking/C4790 path unexecuted. Clears scratch10CF8C/90 and
 halfword111D1C;entry targetcountbyte+6=0 so A32E0 target loop is skipped.
 This is zero-target native Watapon path,not generalized target preparation.
*4:sourceflagbits1/2 clear cause direct4D088 zero-target termination: increments
 scanindex,compares targetcount0 and advances5. Nonzero target/source-status
 branches4BDC8..4D088 are NOT executed. No semantic names for these flags
 beyond observed bits introduced.

## First resolver and retained identity

Original5 sets currentcontext10CE6C=lastentry,callbackphase10CF88=80hex,
clears scratch;real49B6C gate executes(local path),FC150 typequery controlled,
486FC bookkeeping controlled0,65BF0 preflight controlled1. No claim to have
executed65BF0 internal liveness/source checks. These are explicit remaining
helper boundaries despite natural stage progression.

Original6 calls real49744(lastentry,previousentry),real table lookup and
9A8BC/DF088 Hand-key search. Capture at49744 verifies phase128. Constructor
21BE4 controlled;exact pointer chooses current Hand index for key of last
retained request. Both normal and reversed Hand order tested. Native callback
returns0,stored as phase0;frame advances7. No explicit phase jump in test.

Opaque payload+20 still matches selected physicalrequest;previousentry pointer
is distinct from payload. Other player/turn/route roles remain separate.
With two positive retained entries only FIRST native frame(lastentry511) is
resolved here;remaining frame/pop is not executed. If only first retained,
selected258 hasprevious0. These results do not prove summoned-card arrival.

## Reproducible checks

`python3 tests/test_native_draw_natural_frame_entry_mips.py`:64 combinations
(2sourceplayers x2routebits x2turnplayers x4outcome pairs x2Hand orders).
All-negative cases no frame;positive/partial cases selector->frame0..6->7
without manually setting cursor/phase. Check selected key/pointer/cardword,
phase80 initialization,phase0 aftercallback,previouspointer,payload and
currentcontext. S0..S7/FP/SP restored. No instruction patch or PPSSPP/PSP gameplay execution.

Original selector/registry/admission/condition/queue/promotion/frame entry,
prologue,stage paths,dispatcher and Hand lookup execute. Controlled:
resource/type/capacity/permission,sourcegate/query helpers,reactionquery,
UIchoice,zero/copy,command submission,C08B0,66ED0,486FC,65BF0,constructor.
No positive reactions/transport/other routes,nonzero target/frame flags,
frame7..100/pop/actual gameplay. Earlier119 separately exercised arranged
pop/empty cleanup; it is not silently joined as a continuous full run.

Full suite:`bash scripts/codex/run_checks.sh --full`;build:`make all`.
Private original needed for tests,excluded from archive. No generic custom
Group1 draw-admission claim;native6092 remains group2.

## REA evidence

New local records in `build/evidence/5g10_122/`,complete/exit0/untruncated,
original unchanged.119/87 frame prologue,phase5/6,epilogue records and121
selector/response evidence reused for unchanged paths. Provider readonly and
local,no originals uploaded.

| Record | Evidence |
|---|---|
|rea-frame-early.json|`ev_7636b1b327f37fcfc1d6620bcb6b5b26420277f1c7e9f30eb64c78d0bfc857e2`|
|rea-frame-target-entry.json|`ev_a8463ac3949bfc382b5d004a12b6cb21c988209717cece0c1bab7079df9d07a0`|

Next: original frame7 and later source/target obligations to completion,
then replace remaining helper boundaries only where evidence supports it.
