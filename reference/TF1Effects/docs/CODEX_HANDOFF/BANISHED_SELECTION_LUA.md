# Own Banished selection and recovery — 5G10.83–84

Status: original EU REA, isolated original MIPS, actual C API and real Lua host
integration. No PPSSPP/UI/admission/final movement proof.

```lua
return effect {
    target = {zone="banished", player="self", count=1},
    resolve = function(ctx) ctx:selected_to_hand() end,
}
```

Alternatively use ctx:shuffle_selected_into_deck(). That method dispatches native
return-to-Deck followed by native main-Deck shuffle, matching existing Hand/GY
SDK batching. No new Lua operation number:19 recovery and22 return/shuffle reuse
existing commands. Exactly one own CardRef, manual G0/G3, no cost/filter callback.
**Banished kind filters are rejected**, including all5 supported kinds elsewhere.
No card ID/properties exported as ctx.targets. Native covered-card UI visibility
and eligibility were not observed; no face-down flag layout is invented here.

Native pool copies the full4-byte descriptor and zone0F. References resolve by
physical key, not printed ID or retained index. Same-ID other copy, changed
player/zone and missing operands reject; physical reindex is allowed. Own-source
restriction stays separate from effect owner carried in context. Existing
SDK can represent other players but this Lua contract does not expose them.

## Original recovery path

C3E40(ctx,player,descriptor) extracts the physical key and calls DF014. Negative
lookup returns0 atC3E90. FC1C8 selects native destination0B versus0C, not forced
main Hand. Context controller XOR selected player constructs opposing cause.
CMD3F atC3F34 carries source0F and current Hand count in destination. For the
ordinary route, C0504 atC3F74 receives the context controller and physical key;
its full semantics are not renamed shuffle. Return1 is dispatch, not completion.
No direct A9E94 notification exists in this leaf; no artificial1A was inserted.

Only direct C3E40 caller9676C belongs to shared callback96700, original5846
Seme Primordiale (also6694 Layard). It re-resolves key through DF014 and passes
actual Banished entry at offsetA80. Its count2 selection/activation rules are
not copied into the new count1 Lua contract. A45F8 remains the existing generic
one-card selector, not the donor's A6324 two-card topology.

Pool B8A18..B8A74 copies Banished descriptor to10D8EC and parallel zone to10E0EC.
Live resolver DEB38..DEB94 matches physical key and returns zone0F/index (DEB74).
No replacement actor singleton or new native queue exists.

## Native return-to-Deck and timing boundary

C41B0(player,physicalKey) uses DF014 atC41C4 and rejects negative lookup. FC1C8
selects native destination0D or0C; CMD3F/source0F atC4228, zero final flags,
returns1 atC4230. New SDK wrapper validates the selected Banished reference/key,
then calls this exact two-argument leaf and existing C05F8 shuffle. No arbitrary
mode, cost bypass or proper Fusion history is inferred.

Single direct caller F31D4 passes the split physical key from Banished entry;
it returns phase7E. A later block F31E4 calls C05F8 and returns phase7D. This is
a material limit: the SDK follows existing Hand/GY immediate batch-dispatch,
not the full original phased handler. Tests establish dispatch ordering and
failure-stop, not inter-command completion, RNG timing or exact donor parity.
Generic native yield/continuation support remains unfinished. If shuffle fails
after movement was dispatched, no generic undo exists. Native destination
replacement/alternate routing is preserved; success is not a final-state receipt.

## Actual REA evidence

Official REA6.9.0/read-only local PSPDEV objdump, network disabled in reader.
Original SHA2566867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
All completed exit0/no truncation/original unchanged:

| Local evidence | Range | Evidence ID |
|---|---|---|
|83/rea-banished-to-hand.json|C3E40..C40F4|ev_c13b0f0a230a452675b3f3bce4f965ba3fb2b4bc3c96965b647aef01ab73e5fe|
|83/rea-banished-pool.json|B8A18..B8A78|ev_fdfaff8ce21109c8415acb63b2e48b863c4923c0f7055a6abfe62cc67910f2e2|
|83/rea-banished-identity.json|DEB10..DEBD8|ev_1839564a26afead68b691293a3636dead0683a4757da7090447ec108f4255d94|
|83/rea-recovery-caller.json|96720..967A0|ev_0f7d25889d12f3a0c3e802c473fb8b474e02f510e7f224f81bc0fbbf2557ee27|
|84/rea-banished-to-deck.json|C41B0..C4248|ev_97ec4e58e68780d8271c68930037731458cb45a73e82ca821d1e5f92cbaf928b|
|84/rea-return-caller.json|F31B0..F31FC|ev_e42236516ea6d4af43327a943d53189cca37f654eb27527dbcd2b5481c8059e1|

Paths above mean build/evidence/5g10_83 or5g10_84 locally. Direct aligned-JAL
inventories retain their bounded search limits, not a complete indirect graph.

## Reproduction

```
python3 tests/test_lua_offfield_selection.py
python3 tests/test_banished_recovery_sdk.py
python3 tests/test_banished_recovery_mips.py
python3 tests/test_selected_shuffle_sdk.py
python3 tests/test_banished_shuffle_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Recovery CPU test:8194 original calls, all512 keys/both selected players and both
context controllers, alternate destination, missing lookup and uninterpreted
high-bit independence. Return CPU test:2050 calls, all512 keys/both players,
alternate route and missing key. Imported lookup/property/helper/enqueue calls
explicitly mocked. No native queue mutation or game function beyond bounded
leaves executes. Exact instruction anchors and original5846 binding checked.

Recovery SDK test links actual tf1_api.c/getter; only native lookup/resolve/move
are x86 ABI stubs in disposable memory. Tests pointer/reindex/missing identity,
count/operand/engine and native result. First fixture generation/loop-state
failures were retained, fixed and rerun; not game failures. Return SDK test links
actual tf1_deck_tools.c and checks key, bounds, negative native result, shuffle
ordering/partial dispatch. Lua test links real worker/bridge/registry and checks
own-source, no classification, stale-copy/player/zone, forbidden action and
failure isolation. These are separate evidence classes, not gameplay claims.
