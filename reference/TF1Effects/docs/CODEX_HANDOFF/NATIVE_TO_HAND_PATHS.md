# Selected Deck/GY→Hand: identity, notification and G1 gates — 5G10.72

Static original EU binary evidence, host instruction checks only. No new Lua
selector/event enabled in this milestone. Existing71 own Hand/GY selector is
unchanged; Deck selection remains rejected until its complete contract is ready.

## Deck path observed

C4248 tailcalls C4250 with a2=1 in its delay slot. Core derives a physical key
from the descriptor, not its printed ID or current list index:
`(((u16(desc+2)>>6)&255)<<1) + ((u8(desc+1)>>5)&1)`.
The original instruction shifts at C4274..C4288 establish these bits. It scans
current player Deck entries, extracting the same key at C42C0..C42DC; a mismatch
branches at C42E0 and increments the scan index in the branch-likely delay.
No key found returns0 at C43EC. This supports reindex-by-physical-identity,
not matching one of two copies by card ID.

On a match, original movement command3F is submitted at C4370. Optional path
C4378 calls C0504 when a2 was nonzero. This helper's full semantic contract is
not inferred from the boolean or renamed shuffle. The actual shuffle entry is
C05F8, called explicitly by an original caller7ABBC after C4248 success at7ABA8.
Failed movement branches past that shuffle at7ABB0. Therefore adding selected
Deck-to-hand support must not silently assume the transfer itself guarantees a
shuffle, nor blindly shuffle after a failed transfer.

The core also submits notification1A via A9E94 at C43D0/C43D4. Separately,
C4390..C4398 compare printed card ID6092; unmatched cards skip the special G1
construction via C43A0. Only the matched path requests49E40 at C43C4, using
constructed actor bits3450xxxx, physical key and separate movement payload.
Do not rename that G1 route as a universal search trigger. Its notification
code and its packed G1 actor fields are distinct namespaces.

## Graveyard counterexample: same notification, different G1 admission

C3C08 first calls E9484 on the selected entry and rejects a negative result.
It then submits command3F at C3CEC/C3CF0. An imported predicate FC1C8 can select
an alternate destination (values0B/0C constructed at C3CB0/C3CB4), and the same
predicate can bypass the later Hand notification at C3CFC. The predicate's name
is not established here, so no card-type label is assigned from its boolean.

The ordinary Hand path invokes a distinct imported predicate FC348 at C3D5C.
A false result skips the observer loop at C3D64. Otherwise the code enumerates
five field slots, checking original ID6736 through E0A38 at C3D98/C3D9C, and
requests49E40 for matching owners at C3DF0. Owner descriptor and movement
payload are separate; the owner is not necessarily the recovered card.

Finally C3E0C/C3E10 submits the **same notification1A** as the Deck path.
Thus1A alone cannot identify Deck search versus GY recovery. Source zone and
movement record are required before any public event label or filter. This
comparison does not establish every other producer or consumer of1A.

## REA evidence

Local read-only PSPDEV objdump via REA6.9.0; all complete exit0, no truncation,
original SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
Evidence files under build/evidence/5g10_72:

| File | Module range | Evidence ID |
|---|---|---|
|rea-deck-selected-caller.json|7AB40..7AC50|ev_f8b32586d887f0301e9a447ef5f265c2628702a821039fd4279a1f7addd4a738|
|rea-deck-selected-core.json|C4248..C4490|ev_dd29cd8334582d536952e57f19187f034faa902237e97845a11a43eb8e517bdf|
|rea-graveyard-to-hand-contrast.json|C3C08..C3E00|ev_2d3c5f069f29f83c7eb0132bf634c1685ad6c3e2c525d5822e422968b9aaf10a|
|rea-graveyard-to-hand-tail.json|C3E00..C3E50|ev_c82b75314800e3976be2a60d7c0bb4a162471c17967a8c58f002bbbf5363d408|

Reproduce49 exact opcode anchors and wrong-original rejection:

```
python3 scripts/codex/audit_deck_selected_to_hand.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_deck_selected_to_hand.py
```

Remaining: map all20 direct C4248 callers, identify their original registration
and selection topology, trace imported predicates and notification consumer
payload lifetime. No runtime admission/final movement or universal timing claim.

## 5G10.74 implementation follow-up

Static own Deck count1 selection is now supported in Lua, preserving the71
G0/G3 selector topology. Earlier rejection status above is historical.
Additional actual REA B88B4..B8A30:
build/evidence/5g10_74/rea-deck-candidate.json,
ev_2c0325e2d4e6c8a728e90e60215007c1f0be566588a9fff15e8fb7f123605652.
Branch B88D8/B88DC selects zone0D; B8958..B89B4 copies the original4-byte
Deck descriptor to candidate pool10D8EC and writes its parallel zone0D at
10E0EC. It preserves physical identity, not just printed ID. Audit expanded
from49 to58 exact anchors. No native card-specific predicate is borrowed.

`tests/test_deck_to_hand_mips.py` executes original C4248/C4250 on48 cases:
both players, IDs6312/6092, two physical copies with the same ID, list reindex,
missing identity, empty Deck. Native movement/notification/helper/G1 calls are
captured mocks; actual imported effects do not execute. It verifies the core's
success/failure, helper/notification order and6092-specific G1 path. CPU code
hook forbids unanticipated branches, memory hook forbids writes outside stack;
bounded instructions and stack restoration are checked. This establishes the
isolated resolver decision path, not actual queue admission or moved cards.
