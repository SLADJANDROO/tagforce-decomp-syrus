# Selected Hand face-down banish — 5G10.77

Status: static REA + isolated original MIPS + real API/worker host integration.
No PPSSPP or game runtime proof.

```lua
return effect {
    target = {zone="hand", player="self", count=1},
    resolve = function(ctx) ctx:banish_selected_hand_facedown() end,
}
```

Command23, no arguments, exactly one selected own Hand copy. Manual G0/G3
selector only. GY/Deck/opponent sources, arbitrary flags, filters/costs and G1
selection are not added. Movement only: no timed return or Lightforce Sword
continuous relation is installed. A face-down banish is not a destruction cost.

Before dispatch the native bridge checks actual player, zone, reference counts
and physical key. Actual API checked_selected_entry additionally resolves the
current collection entry and checks its split key against the selected key.
Same printed ID with different physical identity is rejected; reindex of the
same copy is allowed. Existing SDK calls C39D4(player,descriptor,0x80), preserving
original command and subsequent notification. It does not patch the Hand array.

C3AC8 forwards raw flags16; C3AE8 calls CD700 with command33/player bit15,
source Hand11 in delay C3AEC and physical key in a3. C3AF4 then notifies1E,
not a GY-only event. Zeroed payload is:
key | player<<9 | ((player XOR (flags&1))<<11) | 0xF000.
This schema is local to C39D4, not an all-event decoder or a public new event.
Original face-down/face-up callers and the corrected1E interpretation are
recorded in NATIVE_EVENT_1E_COUNTEREXAMPLE.md. No online card text substituted
for original bytes. Native return value is not a final banishment receipt.

Actual REA6.9.0, read-only local PSPDEV reader/network disabled:
build/evidence/5g10_77/rea-selected-hand-banish.json, C39D4..C3B10,
ev_794d936d9061c0feca7d620a5c061cb9f72e15e96e797171c0cf98e33a329df2.
Complete exit0/no truncation/original EU SHA256 unchanged:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

```
python3 tests/test_selected_hand_banish_mips.py
python3 tests/test_selected_hand_banish_sdk.py
python3 tests/test_lua_offfield_selection.py
```

CPU test executes4096 original C39D4 calls on both players/all512 keys and flags
0/1/80/81; captures command and1E payload. CD700/A9E94 are explicitly mocked;
no native queue/game mutation executes. Instruction budget and stack restored.
SDK test links actual tf1_api.c and actual bounded off-field getter, using
x86-64 ABI stubs in disposable memory for only identity lookup/resolve and the
native mutation. It verifies physical descriptor, exact0x80, pointer after
reindex, same-ID mismatch, absent operand/count and engine. Architecture
requirement is explicit; a missing capability is not a passing test.
Lua test uses actual worker/native broker/registry and controlled mutations;
wrong zone/extra arguments roll back queued LP and native failure stops later LP.
Already dispatched effects cannot be generically undone. No hidden metadata
is exposed via field ctx.targets.
