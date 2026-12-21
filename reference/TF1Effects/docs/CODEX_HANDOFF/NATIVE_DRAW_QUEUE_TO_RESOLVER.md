# 5G10.118 — promoted draw request to physical Hand resolver

Scope: local REA/readonly PSP objdump and original MIPS32 code under
Unicorn24KF. No product C/Lua change or new event. EU original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This joins116/117 actual queue entries to114 resolver logic, replacing the
synthetic callback context boundary for the tested path. It does NOT run the
complete outer native scheduler or an emulator.

## Original integrated chain

`49E40 ->65AE0 ->654B0 ->49520 ->48D74 ->678B8/6779C
 ->49BB0 ->4DE54 ->49744 ->48D74 ->9A8BC ->DF088 ->21BE4`

21BE4 constructor endpoint controlled; no Special Summon completion claim.
Original data tables/lookup, queue field construction, pending/active copy
loops, dispatcher/indirect call, Watapon callback and physical-key Hand scan
execute unchanged. Resource/type/capacity/permission gates and F7644/F7650
zero/copy imports controlled. Script reordering/missing-card cases change only
the local emulated Hand fixture, not original game files.

## Native dispatch and payload boundary

Original49744 normally calls48D74 at497C4, reads row+4 resolver at497D4,
JALR497E4 passes original contexta0 with callera1 in delay497E8. Its second
argument is NOT automatically entry+20 payload. Test deliberately passes
DEADCAFE as callerargument, distinct from payload11112222/33334444. Native
6092 callback does not read that argument; opaque entry+20 remains unchanged.
Do not infer other native callbacks have this same payload contract.

Special6517/flagbit5 path49768..B4 is NOT executed here (covered separately
by earlier native-frame tests); it must not be replaced by generic dispatch.
Missing card0 row returns0/no constructor in a dedicated negative case.
Watapon resolver always returns0 even on its constructor-request path, so
return0 is not an arrival receipt or native rejection diagnosis.

## Physical identity and player routing

Two original queued6092 requests carry keys258/511 and distinct payloads.
4DE54 copies both complete24-byte entries into activebase10CCE0. Dispatcher
is then invoked directly for each activeentry; it is NOT chosen by a simulated
full outer scheduling loop. Original9A8BC callsDF088 to find key in requested
player's current Hand, re-evaluates capacity and permission, passes pointer
to that current descriptor to21BE4(player,pointer,1,6092<<16).

18 scenarios(2players x9 states):normal order,reversed order,first missing,
first replaced by SAMEprintedID/differentkey,both missing,samekey/different
printedID,capacity denied,permission denied,reorder between FIRST and SECOND
dispatch. Payload/context unchanged by callbacks; key lookup reindexes fresh.
Other player's fixture Hand contains matching keys: absence in requested
player's Hand does not fall back to the other player. These controlled table
contents do not imply simultaneous duplicate-key allocation in the real game.

Important counterexample:DF088 matches only physical key; synthetic samekey
with printedID6312 still reaches constructor endpoint through6092 callback.
This proves no printed-ID revalidation at that lookup/callback layer; original
constructor/gates may impose further constraints. It is not evidence of actual
key reuse or wrong-card summoning in a duel. Custom checked identities must
keep cardID/generation/physical key guards; do not weaken them to native key
lookup alone. No per-request actor/owner identity was replaced with a singleton.

## Filtered promotion is one-at-a-time

Original4DF78 callsDBB0C(cardID) at4DFAC with delay cardIDload4DFB0.
False advances pending index. First true copies one24-byte entry to active
at4DFF0, compacts following pending at4E028, decrements count4E054, then
branches common epilogue4E06C. It does not continue to collect all matches.
Next call resets activecount; caller must consume existing active work first.

Four tested pending-ID sequences:6092/6312/6092;6312/6092/6312;
6312/6312;6092/6092. DBB0C controlled true only6092, not classified from
printed type/name. Entries are built by actual49E40/lookup/insertion, including
permissive missing-row behavior for6312. Exact selected active bytes, remaining
pending order/count, activecount0/1 and schedule flags checked. No whole
native classifier or outer scheduling/admission policy claim.

This differs from117 bulk4DE54 (up to16 with last-entry retention). Preserve
both native paths; no queue replacement or multi-observer shortcut introduced.

## Reproduce and evidence

`python3 tests/test_native_draw_queue_resolver_mips.py`:18 two-request
scenarios + missing-row negative +4 filtered-promotion cases PASS.
`bash scripts/codex/run_checks.sh --full`; default build `make all`.
Tests require private originals excluded from release ZIP.

New REA local record `build/evidence/5g10_118/rea-resolver-dispatch.json`:
`ev_df2a5bed881a18c01ff68ba81529cd5d660cd7ba5b8e648cef017a9d9ae13ce2` (complete/exit0/unchanged original).
Filtered promotion reused71 record `ev_3b7c158ef425622327eb2f0453c447b6393e429b0ab9a070253cffc7bd1021fa`.
Reuse114 resolver/Hand lookup,116 registry and71 queue/bulk-promotion
evidence linked in respective handoff documents. No unchanged provider query
repeated for those paths. Local readonly provider, no original upload.

Remaining: full frame scheduling and gate/state transitions that decide when
active entries reach49744; native constructor/actual arrival; generic Group1
custom draw observer admission. No new Lua trigger or runtime proof supplied.
