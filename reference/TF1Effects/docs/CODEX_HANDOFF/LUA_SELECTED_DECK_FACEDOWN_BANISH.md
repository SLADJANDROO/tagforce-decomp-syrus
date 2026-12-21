# Lua selected Deck face-down banish — 5G10.102

Implemented usable DSL extension, opcode25 appended after101's release opcode24.
Host Lua, actual API/getter and original MIPS producer tested; game not executed.

## Contract

```
target = {zone="deck", player="self", count=1},
resolve = function(ctx)
    ctx:banish_selected_deck_facedown()
    ctx:shuffle_deck() -- explicit, when the card effect requires it
end
```

G0/G3 static own-Deck/count1 selection, optional existing native kind filter.
No arguments are accepted by the method. Selection identity stays in the native
context; ctx.targets remains empty for off-field choices. Lua cannot supply an
index, ID, player, flags or coordinates. No opponent Deck, G1 targeting, cost
extension, Fusion/Ritual provenance or raw author mask introduced.

The operation is one face-down banish request. It does NOT install Different
Dimension Capsule's delayed return/lifecycle. Shuffle is separate; native
commands are dispatched in script order, not a newly proven coroutine/yield
or exact frame/RNG timing guarantee.

## Implementation

Worker reuses runtime_selected_offfield_action: RESOLVE only, exact arity,
static plan zoneDeck, one selected operand, no field-target bits and shared
operation budget. Command fields are zero-initialized; no private Deck details
cross into the Lua target table.

Callback validates zone/cardref counts/owner/filter again through the existing
off_field_selected guard, then calls existing
`effect_banish_selected_deck_facedown(ctx,0)` in tf1_api.c. The real API resolves
the physical selected key to its current index, checks Deck count and entry key,
and requests **BF72C(player,key,80hex)**. Moving a different card ahead of the
selection does not change which physical copy is addressed. A same-ID replacement,
wrong zone/owner, missing/corrupt ref or API rejection dispatches nothing and
stops subsequent callback operations. No global last-selected state added.

Worker errors discard the unexecuted reply, including earlier queued LP commands.
Native failures stop following commands; already dispatched effects are not
rolled back. API OK means requested, not final banishment/visibility receipt.

## REA/native evidence

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0, local read-only PSPDEV objdump, network disabled.
All records under build/evidence/5g10_102, complete/exit0/untruncated/unchanged:

| File | Range | Evidence ID |
|---|---|---|
|rea-deck-banish-producer.json|BF72C..BF850|ev_f37269421332c49398fec0354aeea527e33002712ad3e2775b974ed4dc09f7ab|
|rea-action33-dispatch.json|D3710..D3870|ev_d4cbc8a33e5781dd71b2f887a7ca89eea2eca2abf1bde4194c09e03ef0b31257|
|rea-covered-banish-flag.json|D3B40..D3BC8|ev_faf683a16dca7b99f1fdacd9cb9013267ee0c8b84601d340d75ef8be8afa0c60|

BF72C tailcalls CD700(command33hex|side-bit15,source13decimal,flags,key).
It does not itself publish1E or install a timed return. This says nothing about
later consumer notifications. D3710 uses the physical key resolver for sources
>=11; the inspected continuation tests flags80 atD3B7C and forwards80 in a2.
Full consumer/covered renderer is not executed in this milestone; face-down
ABI naming reuses existing SDK/Hand-banish provenance, not new gameplay proof.

## Tests

- `test_lua_deck_facedown_banish.py`: real Lua/registry/scoped native selector
  fixture; G0/G3, both players, reindex, changed physical key, wrong owner/zone,
  reference/count/arity rejection, kindTrap, no fake targets, explicit shuffle
  after acceptance, LP blocked after native failure. Callback endpoint counted.
- `test_selected_deck_banish_sdk.py`: actual tf1_api.c and real physical getter,
  disposable x86-64 endpoint stubs; both players, reindex, same-ID key mismatch,
  bounds, missing reference and unavailable module. No MIPS execution claimed.
- `test_selected_deck_banish_mips.py`: original BF72C,4096 calls across512 keys,
  both sides and raw flags0/1/80/81; exact source13/command33 arguments. Native
  queue controlled, no consumer/gameplay or delayed-return proof.
- Schema/staging of examples/5G10_102_deck_banish checked separately; exact
  custom manifest's runtime metadata/UI is not claimed from the Lua fixture.

The existing off-field fixture gained an opt-in library-main guard to reuse its
selector backend without duplicating it; its normal main/tests remain enabled.
Legacy host fixtures get a fail-closed mock for the new, unused action.

## Reproduce / scope

```
python3 tests/test_lua_deck_facedown_banish.py
python3 tests/test_selected_deck_banish_sdk.py
python3 tests/test_selected_deck_banish_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all
```

Product changes: engine method, callback delegation and opcode25 only. Existing
SDK/getter/selector and previous operation numbers unchanged. Default five HERO
remain staged. Sample stays opt-in on the reserved demo ID with ID only in TOML.
No PPSSPP/profile/ISO accessed; release includes code, not game binaries.
