# 5G10.120 — original active-selector entry and prepare outcomes

Local REA/readonly PSP objdump and original MIPS32 under Unicorn24KF.
EU SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Product C/Lua unchanged. Selected native selector paths execute, not a complete
scheduler/game run; no new Lua event. This extends119 static4AC60 overview.

## Cursor versus last active frame

4AC60 uses10CE64 cursor to compute currententry10CCE0+24*cursor and
previousentry when cursor>0.10CF7C is selector stage, distinct from frame
stage10CF84 and callback phase10CF88.119 frame4BA48 uses LASTactive entry
instead. Do not infer whole-game FIFO/LIFO from either layer alone.

Actual15-entry jumptable109D50 verified/used by original code:
0:4AD14,1:4AD80,2:4B098,3:4B13C,4:4B234,5:4B2D4,6:4B384,
7:4B554,8:4B620,9/10:4B9D4,11:4B658,12:4B908,13:4B964,14:4B980.
Bounds>=15 dispatch4B9D4. Initial bounded subtest excludes some targets; natural extension below covers
selected0..8 paths.

## Executed selector0..3 for native6092/group2

Two entries originate from real49E40/admission/lookup/49BB0 and4DE54,
keys258/511,payload11112222/33334444.4AC60 prologue/epilogue and selected
state bodies unpatched.

*0:47D40/B9924 blocker endpoints controlled. Normal sets notificationblock
10CFB4=1,cursor10CE64=0,sourcecount10CE68=0; calls controlledAA018(0);
advances1. B9924 nonzero holds0 without resetting an already-set cursor.
Do not generalize the controlledAA018 implementation or hidden side effects.
*1:source gate4A42C controlled0; real group2 check bypasses group0 field scan
4AE24..4B024. Clears byte10C9D1 bits3/5; resets10CF94/98 to0; advances2.
Monster/Spell/Trap reaction scans seen in REA range are NOT executed here.
*2:sets current-context10CE6C=currententry. If contextbyte3bit7 unset,
actual49690 looks up original row and checks PREPARE pointer atrow+10hex,
without invoking it. This is not A8C30 callback(row+14hex). For Watapon
prepare exists5C4D8. Normal local route clears10CF9C,advances3 and falls
through into3 immediately in same invocation. Remote command28 path excluded.
*3:actual49B6C ownership gate. If allowed, actual49644 finds originalrow
and calls row+10hex(5C4D8) with previous-entry pointera1. Original condition
49520/678B8/6779C executes from prepare; rank queryFC1E8 controlled for
nonnullprevious. First prepare0 initializes UI45960(250,physicalkey),phase1;
selector remains3. Ownership mismatch holds3 and does not call prepare again.

Capacity/permission/resource/type/rank queries,65EE4 blocker,UI45960,
AA018/47D40/B9924/4A42C bookkeeping and zero/copy imports controlled.
Actual registry lookup, callback dispatch and prepare branches run unchanged.

## Correction to115: modal result is not simply busy

New evidence is the actual CALLER's interpretation of prepare result:

* With111CB4 nonzero, prepare phase1 returns1 without phase advance.
  Selector4B164 normalizes signed positive ->1,sets contextbyte3bit7,sets
  statusbyte10C9D1bit5; tested source gate0 then advances3->4.
* With111CB4=0, prepare phase1 advances2 and returns0; selector holds3.
  Next prepare phase2 returnsFFFFFFFF. Selector sees nonzero BUT signed
  positive comparison isfalse,clears contextbyte3bit7,sets statusbit5 and
  jumps selector3->6. Thus negative and positive nonzero are NOT equivalent.

115's initial phrase modal-busy was too strong. Its measured1/0/FFFFFFFF
results were correct, but not their UI interpretation. Corrected115 document
and test comment; no product regression or Lua behavior change. This test
sets the result word directly; actual UI producer/choice acquisition remains
controlled. Do not label all nonzero modal words as busy or universal success.

## Cursor and terminal boundaries kept explicit

Stage0 naturally initializes cursor0. To test cursor1/previouspointer, fixture
explicitly arranges cursor1 AFTER0; native advancement through stages4..8 is
not executed. Tests stop at selector4 or6 after outcome, not beyond it.

Four arranged terminal/default stages9/10/15/FFFFFFFF execute4B9D4:
selectoractive10CF78=0,frameactive10CF80=1,framestage10CF84=0,
notificationblock10CFB4=0,notificationcount10CFB0=0,10D064=0 and
sourcecount10CE68=activecount. This verifies native handoff initialization,
not how earlier selector stages naturally reach these terminal states.
These arrangements apply to the initial subtest; natural extension below
needs neither cursor nor terminal arrangement. No product phase writes.

## Automatic checks

`python3 tests/test_native_draw_active_selector_mips.py`:16 combinations
(2controllers x2routebits x2cursors x2outcomes),2 ownership holds each,
key/previouspointer/payload retained;1 stage0 blocker and4 arranged terminal
handoffs. S0..S7/FP/SP restored. Initial allowed-range fixture omitted4B230
(delay after branch4B22C) and terminal write10CFB0; corrected allow regions
to actual original instructions/writes, no instruction or product patch.

`python3 tests/test_native_watapon_admission_mips.py` confirms115 behavior
still passes after semantic comment correction. Full suite:
`bash scripts/codex/run_checks.sh --full`; defaultbuild:`make all`.
Private original required for native tests; excluded from ZIP.

## Natural extension: two requests through0..8

After the initial bounded subtest,16 further cases (2players x2routebits x
4 outcome pairs11/01/10/00) follow original selector from0 without arranging
cursor or terminal state. Stop before executing11,or on all-rejected exit.

Stage4 actual49710 checks row+14hex callback existence; Watapon A8C30
exists. Stage5 actual496C4 dispatches A8C30, which calls controlled
BD268(player,6092), returns1. Native selector sets context+4bit0. Both
callback-presence check and callback dispatch execute, not a mocked result.

At6, contextbyte3bit7 AND byte4bit0 preserve entry and increment cursor.
Otherwise decrements activecount and compacts remaining entries with real
index/address loops (F7650 copy modeled). If none remain, clears selector/
frameactive and notificationblock; no resolver request is invented. With
remainingentries, next native1 resets per-entry prepare state, then2/3 process
next physical key. Assert original kept order, key/payload and flag fields.

After last kept entry,6 falls through7 in SAME invocation. ControlledBCCF4/
47D40 barriers zero; one kept entry routes11 directly. With two kept entries,
8 emits original action12hex packets `(12hex|playerbit15,16,index+1,0)`,
one per kept source and increments sourcecount; advances11. Submission
CD700 is captured here,not executed or consumed. Two requests produce two
packets; one request bypasses8,none produces no packets.

Likewise4 may fall through5 in same invocation; external stage trace need
not show5 or7 even when their code executes. Initial test assumed7 must be
visible between invocations; corrected to actual fallthrough,not a product fix.

Native0..8 selected local/group2 paths now execute continuously in this
extension. Remaining: group0 reaction scan,actual blockers/UI/transport,
other optional branches,11..14 and natural final frame handoff,complete
frame scheduler and actual game arrival. No new Lua trigger.

## REA evidence

Complete exit0 records,original digest unchanged. Local readonly provider;
no originals uploaded.119 prologue record reused instead of identical query.

| Record | Evidence |
|---|---|
|120/rea-selector-admission.json|`ev_e5c8407b13fc78e01fe54d4cb67baf9bd681356cce5fabff2b830b4067248263`|
|120/rea-selector-callbacks.json|`ev_365de22556a85b69d70eeb34da192e1c8fa73641c5f55eeb647f9fa49d6114ed`|
|120/rea-selector-final.json|`ev_a8c4e8a4f8dc861be00d63d82a6a6eecf09ef18d2557baff82883ab319939da8`|
|120/rea-selector-transition.json|`ev_6da741c55e1c89d976990ac15b50e94af1958c4cc5f9712f816cfee9475916f8`|
|119/rea-active-selection.json reused|`ev_6bba547de58667cdccbb7280cd5825ca1ba7d7de16f92ab2819476c18aa35673`|
|120/rea-selector-middle.json|`ev_bcd624859b56d86b3348e81cae6e14efbaa3ddf796f0db40a16eb671430e6f45`|
|120/rea-selector-postprepare.json|`ev_0ede0c4d077a8be2cba9d2feef7a8cd07331ec4352e92f8869ceb623d86ec91e`|

Logs: `build/evidence/5g10_120/`. Next: selector11..14 and natural frame handoff, then missing frame stages.
