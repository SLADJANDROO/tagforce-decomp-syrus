# Selected Graveyard banish — 5G10.75

Status: binary REA, isolated native MIPS and C/Lua integration. No gameplay proof.

```
return effect {
    target = {zone="graveyard", player="self", count=1},
    resolve = function(ctx)
        ctx:banish_selected_graveyard()
    end,
}
```

Command21 consumes exactly one native selected operand; method has no arguments.
Only own GY via existing manual G0/G3 static selector, no cost/filter/G1/opponent
extension. Hand/Deck selectors cannot use it. Snapshot/native CardRef/owner/zone
are revalidated before the existing SDK action; reindex of the same physical
copy is permitted. Worker errors discard pending commands; native dispatch
failure stops later operations. Already dispatched mutations have no generic undo.
This is an effect primitive, not an exact activation-cost protocol.

## Native ABI

Existing effect_banish_selected_graveyard(ctx,0) resolves the actual selected
physical GY entry with bounded zone count, then C40F4(player,descriptor,cause).
Cause is selected.player!=effect_controller; for this own-zone contract it is0
for either controller, not absolute player index.
C40F8 computes bool(a2), C4108 encodes33 with player bit15; C4114..C4134
extract the nine-bit physical key, and C4138 tailcalls CD700 with source0E in
delay C413C. It does not emit an A9E94 notification at this leaf site; consumer
or broader event delivery is not inferred from enqueue.

Counterexample:C4140 passes a2 low16 unchanged (C415C), rather than boolean.
A caller flag2 is therefore preserved there but normalized to1 by C40F4.
This bridge never exposes arbitrary flags or aliases this to destruction.
Original caller5E4C4 obtains a selected descriptor via47820;5E4D4 sets cause0;
5E4D8 invokes C40F4 with current controller in its delay slot5E4DC. No original
selector/cost/activation policy is imported as an implicit Lua rule.

## Actual evidence

Read-only original EU PRX SHA256:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 via local PSPDEV objdump, no reader network:

- C40F4..C4248, build/evidence/5g10_75/rea-selected-gy-banish.json,
  ev_8727ad169f2756cc6c20f60e6684cd8c9a2697febf5be6d9e80fdb0bbcf53875.
-5E490..5E500, rea-gy-banish-caller.json,
  ev_b03c9b152f2a281dbe3078574308d7eb7cba376dc974a05ddd819651f6e3ab4b.

Both complete exit0/no truncation/hash unchanged.21 aligned direct C40F4 calls
inventoried in gy-banish-callers.json; indirect calls remain out of scope.

```
python3 tests/test_selected_gy_banish_mips.py
python3 tests/test_lua_offfield_selection.py
```

Native test hash/ELF-gates original, checks exact instruction anchors and executes
6144 original leaf calls in local Unicorn2.1.2. Covers both players, all512
physical keys, boolean versus raw flag0/1/2. Only enqueue is intercepted; no
native queue mutation/admission or real banishment is executed. Lua test uses
real worker/native bridge/registry with controlled selected-card mutation mocks.
Existing legacy SDK choices_deck host test independently checks actual SDK pointer
and opposing-cause dispatch. These evidence types are recorded separately.
