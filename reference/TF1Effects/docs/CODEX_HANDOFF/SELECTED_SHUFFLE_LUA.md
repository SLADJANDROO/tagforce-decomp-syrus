# Selected Hand/GY return and shuffle — 5G10.76

Evidence levels: original EU static REA, isolated original MIPS execution and
actual C SDK/real Lua host integration. No PPSSPP/gameplay proof.

## Author contract

```lua
return effect {
    target = {zone="hand", player="self", count=1},
    resolve = function(ctx)
        ctx:shuffle_selected_into_deck()
    end,
}
```

The same method accepts `zone="graveyard"`. No arguments, exactly one own
native CardRef, manual G0/G3 only, no cost/filter. Deck/opponent sources, G1
selection and general off-field reference objects remain unsupported.
Command22 consumes the existing physical selection. It revalidates actual
player/zone/identity; selected Hand uses its current resolved index, GY uses
its physical key. Printed ID is not used to choose a copy. Reindex is allowed.

This method explicitly includes native shuffle of the selected player's main
Deck. Do not append shuffle_deck unless another shuffle is intended. In
contrast, selected_to_hand still requires an explicit shuffle where appropriate.
Native destination/replacement policy remains authoritative, including native
alternate Deck destination in the GY route; this API does not force an extra
Deck card into the main Deck or establish summon history.

Worker errors discard unexecuted commands. A failed native dispatch stops later
operations. A successful movement followed by failed shuffle cannot be undone;
this is not an atomic transaction or a generic activation-cost primitive.

## Native contracts and contrasts

C3068(player,HandIndex,mode) calls D761C(player,0B,index) at C3084/C3088 to get
the current descriptor. C309C..C30C8 reconstruct physical key, including the
original MIPS32r2 EXT instruction. It sends CMD3F through CD700 at C30E4,
source11, with mode-normalized/inverted ordering bit6 in destination. It then
notifies code24 via A9E94 at C30F0 with payload0. It has no explicit success
return contract; the SDK's OK indicates dispatch, not confirmed movement.

C310C(player,physicalKey,mode) calls DEFA0 at C3128. Negative result branches
at C3130 and returns0 with no movement/notification. FC1C8 at C314C selects
destination0D versus0C (C3158/C315C); preserve the native predicate rather than
hardcoding the main Deck. It sends CMD3F source14 at C319C, notifies24 at C31A8,
then returns1 at C31B0. Mode0 sets ordering bit6 while mode1 clears it in both
routes. These raw mode facts are not exposed as invented top/bottom Lua enums.

SDK adapters call these routines with mode1, then existing C05F8 native shuffle.
GY adapter only shuffles if C310C reports success. Native Hand entry returns
void at SDK boundary, so it cannot provide the same refusal receipt. Lua keeps
that limitation instead of inventing a rollback or acknowledgement.

Positive original example: shared callback7B714 calls C310C at7B730, passing
controller extracted from context and mode1; physical key is extracted in delay
7B734. Exact original group2 registration4310 at file10794C:
[4310,7B714,0,67C78,5C790,0]. The same callback is registered for4319/4320/
4327/4485/4873 in the local mapping. This is proof of shared native reuse, not
permission to copy group2 activation, costs or selection to the Lua G0/G3 plan.

## Genuine REA evidence

Local REA6.9.0 + read-only PSPDEV objdump, no network in reader. Original hash:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

- C3068..C31CC, build/evidence/5g10_76/rea-selected-deck-return.json,
  ev_5260577d01b0b9c17244e5974475380c0c475f3afff97618aa7a037478c1b376.
-7B6E0..7B790, rea-return-caller.json,
  ev_4b685707c70c79eec1018197f6bf4bfdc8857f6e5ce55919b1c43ca9e12dea89.

Both complete exit0/no truncation/unchanged original. Bounded direct-JAL
inventory finds10 C310C callers; no claim of complete indirect-call coverage.

## Reproduction

```
python3 tests/test_selected_shuffle_mips.py
python3 tests/test_selected_shuffle_sdk.py
python3 tests/test_lua_offfield_selection.py
bash scripts/codex/run_checks.sh --full
make all
```

MIPS test executes4100 original leaf/resolver calls under local Unicorn2.1.2;
D761C/DEFA0/FC1C8/queue/notification calls explicitly captured or mocked. It
checks register-level command encoding, bitfields, alternate destination,
no emission after negative feasibility, instruction budget and stack restore.
SDK test links actual tf1_deck_tools.c, verifies live index/physical key, both
players, rejection, ordered movement/shuffle and partial dispatch. Lua test
uses actual worker/bridge/registry and controlled mutation mocks. Neither
native queue admission/final destination nor full-game timing is executed.
