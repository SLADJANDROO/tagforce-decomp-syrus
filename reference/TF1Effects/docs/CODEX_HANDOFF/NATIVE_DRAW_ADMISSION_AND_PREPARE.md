# 5G10.115 — draw notification eligibility and Watapon admission stages

Scope: local REA/readonly PSP objdump and original-instruction execution under
Unicorn MIPS32 24KF. Product C/Lua unchanged; no new Lua event/hook. EU SHA:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This extends114 into native admission/condition/common prepare, not game proof.

## Two distinct native paths

114 demonstrated producerBE2B8 calls A9E94(25,payload) for ordinary eligible
draw requests before movement; native6092 has an additional direct49E40 path
with packed3250xxxx request. These are different routes. Do not interpret
collector25, requestevent25, command55hex and transportheader9 as one API.
No generic custom admission is implied by any single numeric coincidence.

### Collector and notification eligibility

A9E94 buffering/last-slot overwrite/blocking/remote-defer paths and command9
replay were already covered by `test_notification_buffer_mips.py` and prior
notification audits. Reused those tests; new REA collector range confirms
unchanged byte-level path, not a new discovery of buffer behavior.

Original AA0C0 eligibility reads code array10CFB8/count10CFB0. Code25decimal
branches toAA4A4 and admits printed IDs5404 or4947 only, independent of
player/payload. Existing exact table10A0F8 anchors cover the dispatch.115
extends original-instruction test over ALL8192 IDs for both players: the
allowset is exactly{4947,5404}. Watapon6092 and arbitrary custom IDs are
negative here. Opaque payload is not read by this eligibility function.
This is NOT universal trigger admission or a reason to patch a global allowlist.
Native Watapon instead has its direct queued request/main group2 path.

### Packed admission of the direct native request

Actual65AE0 reconstructs a zeroed24-byte context, puts payload at+20 and
serial/key(a1&511) into context+4 bits6..14, then654B0 at65BDC
(`0C01952C`, delay a1=0). For114 descriptor325017CC with independent
playerbit31 and routebit24, actual copied fields are:

* card6092 at+0; controller bit at+2; location16 in bits1..5.
* event25 in combined+2 halfword bits6..11; group2 in bits12..13.
* routebit at combined bit14/context byte3bit6; key+4 and payload+20 distinct.

654B0 first calls64C28; nonzero denies.5B564 cost/resource query is compared
to effective player's word10E4EC+FAC*p (tested value8000). Controlled
cost8001 denies before registry lookup. Six extra threshold cases confirm
strict comparison:7999 passes,8000/8001 deny against8000 resource. The tests do not generalize this
query to all cost types or the location11 alternative logic.

For tested Monster property/packedgroup2 path,654B0 reaches49520. Lookup
48D74 is controlled to return exact ORIGINAL row virtual1082F4
(file108354):[6092,9A8BC,0,678B8,5C4D8,A8C30].49520 calls row+0C via
JALR at49570, saves/restores current-context pointer10CE6C. Slot+08 is0
so there is no additional22-coordinate target loop for this row.

Condition678B8 computes effective player=context+2bit0 XOR context+3bit6.
It calls6779C, whose exact tail jump `08038AEC` and delay movea0,a1 call
E2BB0(effectiveplayer); false rejects. True then D8574(effectiveplayer),
normalized boolean. No draw code/key/Hand lookup occurs in this condition.
114 resolver9A8BC/DF088 performs later physical Hand revalidation instead.
A successful condition must not be equated with current Hand arrival.

Native49520 accepts a missing lookup row (4954C branch, delay sets v0=1).
Controlled missing-row cases verify this permissive native convention; it is
NOT the custom broker's missing-owner policy and must not weaken its guards.
Normal absent-target/permission handling remains separate.

Tests execute65AE0->654B0->49520->678B8->6779C unchanged.48D74 lookup,
64C28/5B564 resource predicates,FC150 type and E2BB0/D8574 gates controlled.
They do not execute full49E40 serial normalization, insertion49BB0, registry
search internals or actual game scheduling.

## Common prepare and later callback

Original5C4D8 is shared by many native cards; it is not a draw-specific prepare.
Uses global10CF94 phase and effectiveplayer XOR. In tested row6092: phase0
65EE4 blocker; otherwise49520 condition check. Blocking or failed condition
returnsFFFFFFFF with phase0/no modalUI. Normal route0 calls45960(250,key)
with physical9-bit key, increments phase1 and returns0.

At phase1, nonzero111CB4 branches without advancing: actual return1, not0.
Once cleared,6092 is among named exceptions skipping2DFA4; phase becomes2,
returns0. Phase2 returnsFFFFFFFF. Preserve exact returns: do not invent a
generic Lua continuation from guessed meanings of0/1/-1. Original mode1
route uses3B24 and111CB4 assignment, but not exercised in these tests.

A8C30 (row+14hex) reads controller/card and callsBD268(controller,card),
then returns1. It does not inspect draw notification, target or key. Initial
exploratory record name `rea-watapon-selector.json` is historical here; code
shows a later card/player callback, NOT a selector or eligibility predicate.
BD268 internal consequences remain unexecuted.

## Automated evidence and corrections

`python3 tests/test_native_watapon_admission_mips.py`:72 admission chains
(2controllers x2 routebits x3 keys1/258/511 x6 states:allowed,capacityfail,
permissionfail,earlyblock,costfail,missingrow). Assert exact context fields,
payload, effectiveplayer and restored10CE6C/S0..S4/SP.
Six resource-threshold cases are also checked. Eight common-prepare phase chains(2players x2routebits x2keys),2 blocker/
condition cancellation cases and2 stage4 card/player callbacks. Initial test
expected0 for nonzero modal-result word; original branch returns1, so fixture corrected to
the actual opcode result. No product regression or instruction patch.

`python3 tests/test_notification_eligibility_mips.py`: exhaustive code25
allowset and preexisting1A skip domain (8192 IDs x2players each), OR/order/
bounds and unchanged payload checks. Existing buffer test reused separately.
Full runner: `bash scripts/codex/run_checks.sh --full`; build: `make all`.
Tests require private originals excluded from source/release archive.

## REA evidence

JSON records retained locally in `build/evidence/5g10_115/`; complete/exit0,
original digest unchanged. No remote analysis/upload.

| Record | Evidence |
|---|---|
|rea-admission-dispatch.json|`ev_74b360936ae843d9c1bb280bc0535e173c6d8f8c406629caa8b1bd44c9a02fa9`|
|rea-admission-tail.json|`ev_03164c033fe3dceb05729667f4c4be99e35cd77b6d90b4231577c9f5606f5703`|
|rea-condition-router.json|`ev_cba732347371c52587910891dbbb2f5cf63c1145164bd7b29926d627f0a407d8`|
|rea-native-collector.json|`ev_17ad4b20a281d5becc2f4870e1f0bc578b36a7c9590cd4e6dbb80d56f40edb7c`|
|rea-prepare-tail.json|`ev_ffba3c0b7daeab4d64b00c3bd243335fa0d98d55e21534c1bc3bb12c9d7797b6`|
|rea-trigger-admission.json|`ev_bca2e58bce4e19a00de4179bba54b0d8d56a4a53998fa5b39f3178e187a400ed`|
|rea-watapon-common-gate.json|`ev_168f4521a2ba3d8e67c5ecae303bc25e5cd9aea3174a1fe23fb36a26a4d354cd`|
|rea-watapon-condition.json|`ev_85706a08008c6c257aff7cb5a69e95caece3b8273f3adf07ba2324bec1f81237`|
|rea-watapon-prepare.json|`ev_8894b16c1f2de6f175e7ca11c006408eef70ab5fca31b358cf22fbf96a915e09`|
|rea-watapon-selector.json|`ev_894e734bbb5ae8dc1eab914d54fe65f46a196b6fc3ff94aaf516f67ac97b11da`|

Remaining: actual lookup/insertion/full scheduler and game confirmation; generic
custom Group1 draw admission still unsupported. Do not publish original bytes
or add event names based on these bounded tests alone.


120 caller correction:111CB4 must not be labeled simply a busy flag. Actual
4AC60/49644 caller treats prepare return1 as a positive outcome, setting
contextbyte3bit7 and advancing selector3->4. ReturnFFFFFFFF clears that
flag and routesselector3->6. The nonzero result word returns1 while
prepare phase remains1; this is not a generic pending/wait interpretation.
See [NATIVE_DRAW_ACTIVE_SELECTOR.md](NATIVE_DRAW_ACTIVE_SELECTOR.md).
