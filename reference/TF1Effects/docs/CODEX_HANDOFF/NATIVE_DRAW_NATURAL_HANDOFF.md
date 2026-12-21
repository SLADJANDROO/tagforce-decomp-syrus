# 5G10.121 — natural late-selector path and frame handoff

Local REA/readonly PSP objdump and unchanged MIPS32 instructions under
Unicorn24KF. EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
No new product C/Lua operation/event. Extends120 from stopping before11
to natural late-selector handoff with fixed routeword1/zero response-query.
No complete frame scheduler,UI/network or gameplay execution claim.

## Natural chain, with fewer arranged boundaries

Original49E40/admission/real registry/condition/49BB0 builds two6092
requests(keys258/511,payloads11112222/33334444),4DE54 promotes them.
Both routewords10C088/8C are configured1 BEFORE selector0 begins and stay
fixed. Choice acquisition3B24/111CB4 remains controlled. Original selector
keeps/compacts requests naturally through0..8 as in120. No cursor,selector
terminal phase or frame phase is arranged to force handoff in this test.

Accepted requests reach11 naturally; if all rejected, original6 disables
selector/frame and returns without reaction/handoff. Local tested path uses
0..8 then11..15;9/10 are not naturally visited (same default handoff block
was separately arranged/tested120). Some stages fall through internally.

## Original11: reaction gate and scan

4B658 first compares activecount<16. Actual4A524 then checks sourceevent/
cardID/group.6092/group2/event25 passes. Event34 immediately fails; several
other named IDs/group2 and4738/event2 have separate branches. Those other
gate branches/capacity16 boundary are static observations,not executed tests.

ControlledFC150 identifies source Monster. Actual loop visits five Monster
positions for turnplayer111C60,then turnplayer XOR1; DF3F0 IDquery controlled0
(no6001 returned). Two proxy/saved-card checks use10C5A0/C5A4 with DF584
controlled0. No additional reaction entry is inserted. The original code has
6001 occupied/status checks,65AE0 admission,49BB0 mode1 and selector
restart1 on inserted reactions. The later 5G10.338 matrix executes positive and negative cases with controlled leaf predicates. See NATIVE_EVENT_REQUEST_AUDIT.md.
The REA DF3F0 range is an exploratory prefix; function not emulated as real.

When no inserted reaction, original11 clears10D058/10D068,advances12 and
falls through. This state transition is original,not arranged in fixture.

## Actual4A800 route1 response entry

Stage12 calls4A800(lastactive,1-sourcecontroller) via4B918/91C. Original
4A800 zero responsephase10D058 advances1,reads routeword1 and calls
controlledAA7FC(context,side,1). Returned0 takes early-return1 at4A8CC/
8D0,without constructing UI choices. This is called the no-response path
here by its control flow; actual response eligibility function is not executed.

Selector sees returned1/10D068=0 and advances13. Original13 clears
10D058/68,advances14 and falls through4A800(lastactive,sourcecontroller);
same route1/query0 path.14 advances15. At next original selector call,
bounds>=15 reaches4B9D4:selectoractive10CF78=0,frameactive10CF80=1,
framestage10CF84=0,sourcecount10CE68=activecount;clears10CFB4,
10CFB0,10D064. Thus frame0 initialization is now naturally reached, not
just the arranged120 terminal test. Actual frame0..4 still NOT executed.

With accepted entries, verify query order opposite/source controller,
independent of turnplayer/routebit; the field scan order follows turnplayer
instead. Callback argument is the last retained active entry,not an erased
one. Field/action queries,routeword modes and current-context player must
not be merged into one arbitrary actor field.

## Automatic tests and controlled imports

`python3 tests/test_native_draw_selector_handoff_mips.py`:32 natural cases
(2sourceplayers x2routebits x2turnplayers x4 outcome pairs11/01/10/00).
Positive/partial cases reach frame0 naturally; all-negative cases exit with
no frame/reaction queries. Exact activecount,keptkey/payloads,notification
block/count cleanup,turnplayer scan order,opposite/self query order/context
pointer/arg2=1 and action12 packet counts checked. S0..S7/FP/SP restored.

Original late gate/selector bodies/4A800 entry/early-return/epilogue execute.
Controlled AA7FC,DF3F0,DF584,FC150 and earlier resource/type/permission/
bookkeeping queries,3B24 result acquisition,zero/copy,CD700 submission and
barriers. No response UI builder,positive6001 reaction,transport,constructor
arrival or full frame lifecycle proof. No new Lua bridge or numeric event.

Full suite `bash scripts/codex/run_checks.sh --full`; build `make all`.
Native tests require private original,excluded from source/release ZIP.

## REA evidence

New local JSON under `build/evidence/5g10_121/`:complete/exit0/unchanged
original digest. Local readonly provider,no original upload.120 selector
entry/middle/final records reused for unchanged ranges,as documented there.

| Record | Evidence |
|---|---|
|rea-field-id-query.json|`ev_70a8ddd49a6720ec2100256ed7e56d1ba2dd37a6d927c51ebcdd5e1635fa1dc9`|
|rea-late-reaction-gate.json|`ev_cdb5abd721fcbc052fa7fa881aef17557948be145e0879a4d66f08405bf75d9b`|
|rea-late-response-entry.json|`ev_6b94570c18a4fe03e1e38bc6acdf91d635166ae9dd01727f94da11bf4f38ae8d`|
|rea-response-choice.json|`ev_32765938f01ad54f9d093af7e8b1f6fb9750dd9cf4ba1c4ed4b2194467dfb9b7`|
|rea-response-epilogue.json|`ev_fa65097e7c900d6f301cdb3f6b74b3285d6617c93504f21c51af59b2a02641ec`|
|rea-selector-late.json|`ev_fa398c6c58d80d0727046c926bcd30d87fb613a8bf5b2826c800b59c7b62c4ce`|

Next: actual frame0..4 and intermediate7..100 source obligations;positive
late reactions/other routewords remain independent open paths. Do not upgrade
these bounded native tests to PPSSPP-proven or whole-event coverage.
