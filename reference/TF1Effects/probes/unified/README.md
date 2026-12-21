# Unified Spell coverage probe B — off-field + Special Summon

This is the second seven-card matrix. Matrix A (costs, field targeting,
destroy/banish/bounce/send-to-GY/draw/LP) has already passed live completely.
The same weak, unrestricted Normal Spell carrier IDs 4344..4350 are reused so
all seven can be put in a Deck at three copies each.

Every card is authored in its own `src/cards/card_ID.c`. No card reuses the
complete vanilla resolve/filter/feasibility/cost/selector package. The new
off-field cards own C candidate enumerators registered by the plugin itself.

Build:

```sh
make probe PADDING_SIZE=0x400000
```

Install `build/TF1Effects_UNIFIED_PROBE.prx` as `TF1Effects.prx`. The PPSSPP
log for the correct revision must contain at least:

```text
[TF1M] module_start PSPModBase path profile=spell_coverage_b_relocfix
[TF1M] registry groups=7,0,0,0
[TF1M] candidate backend ready custom=5
```

The printed card text is not authoritative while the diagnostic PRX is active.

## Test matrix and expected result

| Carrier | ID | Diagnostic behavior | Expected live result |
|---|---:|---|---|
| Curry di Mooyan | 4344 | own Deck: choose 1 Monster -> Hand | Activation is available when the Deck contains a Monster; only own-Deck Monsters are listed; the chosen physical card reaches Hand. |
| Pozione Rossa | 4345 | own GY: choose 1 Monster -> Hand | With a Monster in your GY, only own-GY Monsters are listed and the selected card returns to Hand. |
| Cura Segreta Goblin | 4346 | own Banished: choose 1 Monster -> Hand | With a banished Monster, only own banished Monsters are listed and the selected card returns to Hand. |
| Anima del Puro | 4347 | own Deck: Level <=4 and ATK <=1700 Monster -> Special Summon, STANDARD_EFFECT | Only Monsters satisfying both numeric predicates and native ordinary Special-Summon authorization are offered; the chosen card is Special Summoned using TF1's native position policy. |
| Dian Keto | 4348 | choose any legal field Monster -> Deck top/default path | The selected Monster leaves the field and returns through the native top/default Deck movement path; no destruction semantics. |
| Scintille | 4349 | choose any legal field Monster -> Deck bottom | The selected Monster leaves the field and is placed on the bottom of its owner's Deck. |
| Hinotama | 4350 | own Deck: Ancient Gear Golem -> Special Summon, IGNORE_SUMMONING_CONDITIONS | Only Ancient Gear Golem (ID 6315) is offered; it is Special Summoned even though ordinary effect-driven Special Summon authorization rejects its hard `Cannot be Special Summoned` condition. Global zone-capacity/permission gates still apply. |

For 4345 and 4346, prepare the relevant zone before activating the probe card.
For 4350, place Ancient Gear Golem in the Deck. For 4347, keep at least one
ordinary Level <=4 / ATK <=1700 Monster in the Deck.

## Runtime status

All seven diagnostic card behaviors have been confirmed live. The current retest is narrower: validate that the relocation-aware zero-persistent-hook candidate infrastructure preserves those effects **and** restores ordinary free Graveyard browsing.

The successful matrix already proves the following card-level C integration:

- plugin-owned card enumerators independent of the vanilla registry;
- C enumerators independent of a carrier's vanilla Card ID;
- Deck/GY/Banished selection through one A45F8 persistence path;
- physical identity re-resolution after selection;
- Deck/GY/Banished -> Hand adapters;
- CARD_Prop predicate composition in ordinary C;
- STANDARD_EFFECT Deck Special Summon;
- IGNORE_SUMMONING_CONDITIONS as a semantic authorization path;
- Deck-top and Deck-bottom field movement wrappers.

If a case fails, record the exact stage: activation unavailable, wrong list,
selection UI, stale-target resolution, movement/summon, position handling, or
crash/freeze. The other six cases remain independently useful evidence.

## A46CC isolation regression test

After building this revision, in the same duel:

1. put cards in your GY and freely open it; the vanilla list must display;
2. freely open the opponent GY;
3. activate 4345 and verify the custom GY selector still lists only own-GY Monsters;
4. activate one Deck-backed custom enumerator (4344, 4347 or 4350);
5. continue the duel and reopen the GY to confirm the temporary scope was restored.

The static invariant is stronger in this revision: bind installs **zero** candidate/list hooks. `2FE40 -> 470F0(0xFFFE, zone)` can only execute when every candidate/list call site is vanilla; temporary redirection exists solely inside the synchronous execution of a custom C selector callback.


## Relocation-aware zero-hook retest

The immediately previous zero-hook build produced **vanilla effects + working free GY** because its candidate backend compared runtime `R_MIPS_26` JALs to unrelocated file constants and aborted hook installation. This revision fixes that exact failure.

Expected identifying log:

```text
[TF1M] registry groups=7,0,0,0
[TF1M] candidate backend ready custom=5
[TF1M] hook install=00000000
```

Retest in one duel:

1. freely open own GY and opponent GY before activating a custom card;
2. activate 4348 or 4349 first — these field-only carriers prove the main effect lookup is custom even independently of off-field enumeration;
3. activate 4344 (Deck Monster -> Hand);
4. activate 4345 (GY Monster -> Hand), then freely reopen the GY;
5. activate 4350 with Ancient Gear Golem (`0x18AB`) in Deck.

If step 2 is custom but steps 3–5 are unavailable, inspect the candidate-backend log; the central lookup should no longer silently fall back to all-vanilla behavior.
