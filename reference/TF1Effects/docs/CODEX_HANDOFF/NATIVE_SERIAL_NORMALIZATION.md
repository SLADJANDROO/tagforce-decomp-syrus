# 5G10.117 — serial0/1 normalization and pending-entry promotion

Local REA/readonly PSP objdump plus original-code MIPS32 tests(Unicorn24KF).
No product change, no new event/API. Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Closes116 zero/one-normalization gap for the bounded native6092 queue path.
Game allocation/liveness of serial0/1 remains unknown; synthetic table cases
are not evidence that the game allocates those serials in actual duels.

## Actual DEDA4 algorithm

| Offset | Verified instruction/behavior |
|---|---|
| DEDA4/DEDB0 | base10E4EC, then offset1F6C -> ID/serial table110458 |
| DEDF8 `00883826` | side=preferred_player XOR pass (0,then1) |
| DEDE8 +DEDBC | serial=2*index+side, index0..255 |
| DEDC8/CC | stored halfword(table+4*serial)&1FFF compared to suppliedID |
| DEDD0 | mismatch increments index in branch-likely delay slot |
| DEDDC/DEE00 | match returns calculated serial; no separate success status |
| DEDFC | no match returns0 |

With inputpreferred_player0/1, scans all256 indices of preferred parity
first, then other parity; returns smallest serial within matching preferred
parity, NOT globally smallest serial regardless of side. Table stride4,
512 entries; no Hand/Deck/Field zone or count read. High3 bits of stored
halfword ignored, caller's comparisonID not masked. Inputs tested within
validplayer0/1 domain; invalidplayer/table semantics not generalized.

This is ID-based fallback. It does not prove live location/current controller
or identify a specific physical same-ID copy intended by a caller. No-match0
and hypothetical matching-index0 return the same value. Reserved/allocated
status of0/1 in actual game remains unproven. No native patch to this policy.

## Wrapper and insertion normalize independently

Reused original71 queue evidence (49BB0..49EBC) and116 epilogue record:
49E54/5C tests `(a1&FFFF)>>1`;0/1 invokes DEDA4(raw_requestbit31,cardID),
then65AE0 admission. This player is RAW playerbit31, not effectiveplayer
XOR routebit24 used by Watapon's condition. Both routebits now tested.

After admission,49EA8 calls49BB0 with resulting serial.49BCC/BD4 applies
same low16>>1 test and calls DEDA4 again if result remained0/1. Neither
wrapper interprets0 as missing-identity error. For synthetic emptytable,
capacity/permission-allowed native6092 request can insert serial0 after
TWO searches, with unchanged opaque payload. This is bounded native
behavior, not a safe custom-actor contract or a demonstrated game bug.

Explicitserial>=2 bypasses derivation, even if controlled ID table has no
match. Admission and insertion separately mask stored physical key to9 bits.
High input16 bits do not prevent fallback when low16 is0/1. Conversely
512/513 pass the low16>>1 test, skip fallback, then storekey0/1 after9-bit
mask. FFFF/FFFFFFFF store511. Invalid/custom serial inputs must stay within
the custom contract; do not expose these permissive native masks to Lua.

## Reproducible original-code tests

`python3 tests/test_native_serial_normalization_mips.py`:

*1024 direct searches:every512 index x2 preferredplayers, realDEDA4 executes
 against controlled512-entry ID table; includes lastindices510/511.
*96 queue cases:2rawplayers x2routebits x12 matching-key sets x2 supplied
 serials0/1. Real49E40->DEDA4->admission->original registry/condition->
 49BB0->DEDA4(if needed) executes. Assert derived key, search count, pending
 count and exact opaque payload. Same-ID/side preference and empty table.
*2 explicit511/emptytable cases prove no fallback.
*2 sequences with duplicateID atkeys2/258: fallback selects2, explicit258
 stays258 in next pending entry. This rules out ID-only instance matching.
*2 high comparisonID cases show storedmask does not mask requestedID.
*14 low16/9-bit boundary cases exercise10000/10001/10002,512/513,FFFF/
 FFFFFFFF for bothplayers. Invalid-domain behavior is not a Lua API promise.

Original ID table contents controlled (required for discriminating cases),
resource/type/capacity/permission native queries andF7644 zeroing controlled;
promotion extension also controls F7650 copying.
Actual lookup/search/admission/insertion instructions unpatched. No game
allocator/zone validation, complete resolver scheduling/arrival or
new Group1 custom draw admission proven. No replacement event bus/global
last-summoned or script lookup by cardID introduced.

Full runner `bash scripts/codex/run_checks.sh --full`; build `make all`.
Native tests require private original PRX, never included in release ZIP.

## Actual pending promotion: bounded extension

Original4DE54 bulk promotion now executes with entries constructed by original
49E40/admission/lookup/49BB0, not synthetic queue-entry encodings. Seven
initial pendingcounts0/1/2/15/16/17/32. F7650 models24-byte copying;
all original index/loop/count/flag instructions execute.

Activebase10CCE0, pendingbase10C9E0,24-byte entries. Copies min(n,16)
entries byte-exact including physical key/payload, sets activecount10CE60,
scheduling flag10CF78=(activecount>0), resets10CF7C=0. For n<16 consumes
allpending. At n>=16, branch4DEA8 reaches limit16 BEFORE index
increment4DEB0; delay4DEAC still storesactive16. Local index remains15,
compaction starts with pendingindex15. Resultpending=n-15, retaining the
last copied entry. This matches71 static finding and is now executed, not
just inferred from instruction words. No native behavior changed or labeled
a bug; full scheduler/filtering may depend on this retention.

Seven boundary cases assert full active/pending byte arrays and counts/flags.
No malformed >32 capacity fuzzing, filtered4DF78 promotion or complete
active-queue resolver scheduling proof. Product policy remains untouched.

## Evidence

New local REA record `build/evidence/5g10_117/rea-serial-normalization.json`:
`ev_1f048957dea0f5dc35c4cb3daebb4f715d55312abe24e46bdab5ece05959aa7a`; complete/exit0, original digest unchanged.
Provider readonly/network-none; no originals uploaded. Reuse71 insertion record
`ev_c38a5e63c4bc9c6aa4186b97bddb9410dfd06fa80690b28dcee1862938aeb287`
and116 epilogue record for exact calling sites/delay slot. Promotion reuses71
record `ev_ba55878f05f4b997bdb5b833e5b9b9262054af1c83a221b4d1773e01bde64ac0`. No unchanged provider
query repeated simply to rename prior evidence.

Next: filtered promotion and resolver association for queued entry, preserving full
physical key/payload; continue static verification before custom event exposure.

## 5G10.472 — Preserve the observer owner's explicit serial

The Lua observer scan now passes native queue serial `0x200`
or `0x201` for physical keys 0 and 1. The original
REA EU instructions at `0x49E54–0x49E78` test
the low halfword before deciding whether to call
`0xDEDA4`. Setting bit 9 avoids that lookup.
The admission builder masks to nine bits at
`0x65BC0` before constructing the callback context,
and the insertion path likewise retains nine bits.
The native normalization regression exercises both
encoded values with a competing same-ID table entry.

The transport value is confined to plugin-created
observer requests. The actor payload and the native
requests forwarded by the wrappers use their existing
values. The C/Lua fixture checks the encoded wire
value and verifies two same-ID Flip observer cases at
the result publisher, with owner keys 0 and 1.
Validation covers host callback and local MIPS queue
replay. PPSSPP and alternate transport were not run.

Run `python3 tests/test_native_serial_normalization_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

## 5G10.473 — Encoded owners in the Flip/Special scheduler path

Four integrated mode-2 replays publish result code 7
or 8 on either side. They submit two same-ID observers
on the same side, with explicit keys 0 and 1 and both
candidates present in the native ID lookup table.
At the REA-confirmed call `0x65BDC → 0x654B0`,
the admission contexts already contain keys 0 and 1.
Both requests bypass `0xDEDA4` and preserve the same
marked actor payload. The busy tick leaves both pending
rows intact. `0x4DE54` promotes them in order, with
distinct keys, subjects and owners stored separately.

The fixture models observer submissions after the
publisher and supplies the action's terminal phase.
The queue, admission context builder, scheduler and
promotion execute original instructions. Callback
resolution in a running duel remains untested.

Run `python3 tests/test_native_unresolved_notification_routes_mips.py`.
