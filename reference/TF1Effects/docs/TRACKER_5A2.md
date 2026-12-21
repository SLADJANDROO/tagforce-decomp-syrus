# Milestone 5A.2 tracker — Native multi-card insertion

## Implemented and host checked

- [x] Preserve user-proven 5A.1 TOML autodiscovery and multi-record CardInfo.
- [x] Replace 4661-only H/M GIM staging with bounded per-card art slots.
- [x] Replace 4661-only image request donor logic with registry-based lookup.
- [x] Iterate all installed cards when publishing CIP/CPM RAM records.
- [x] Direct thumbnail per-ID texture pointer lookup and one-shot scene tokens (MIPS assembly syntax test).
- [x] Multi-ID rental lookup with original password gate and original lookup fallback.
- [x] Rental capacity increments checked against the original PRX's three allocation size instructions; native game runtime not yet verified.
- [x] Reject multi-card startup with incomplete artwork hook configuration.
- [x] Build and test standalone 4665 example (normal monster); 4665 thumbnail differs; high/medium images are placeholders.
- [x] Host-test valid 4661+4665 TOMLs, two independent art records, donor immutability and absent-card fallback.
- [x] Keep `PADDING_SIZE=0x400000`, omit `effect.prx` entirely.

## PPSSPP evidence — OPEN

- [ ] `make ... package` succeeds under PSPDEV and produces bootable PRX.
- [ ] Two cards concurrently visible with distinct name, stats, password and thumbnail in Deck Editor.
- [ ] H/M GIM render independently in deck, rental, swap, recipe, and duel contexts.
- [ ] `modselect_card` candidate lists do not overflow or drop vanilla cards when 2 or more new IDs exist.
- [ ] Scene unload/reload, full PPSSPP restart, and repeated opening of all menus.
- [ ] Custom ID 4665 in a saved Deck remains 4665 after changing folder enumeration or removing another card.
- [ ] Original donor 4007 unchanged; other vanilla cards unaffected.
- [ ] Negative: corrupt/missing GIM for one custom card cannot make another custom or vanilla card disappear.
- [ ] 3, 6, 12 and 24 custom cards; memory footprint, runtime count and rental allocations verified.

## Insertion across all original categories — OPEN

- [ ] Validate all original `kind` and icon combinations, including each Spell/Trap subtype, with representative original records.
- [ ] Native Fusion recipe publication, material identity and summon tests. TOML parsing alone is NOT enough.
- [ ] Native Ritual recipe registration and summon tests, respecting spell/monster associations.
- [ ] Proper-summon restrictions/Extra Deck treatment and correct duel behavior for Fusion/Ritual cards.
- [ ] Locale overrides, all six original languages and text edge cases in PPSSPP.
- [ ] Missing ID during save load and external card addition/removal ordering.
- [ ] Finalize parser profile: 5A.1 currently accepts a documented restricted TOML subset, not full TOML 1.0.
- [ ] Inspect scene-specific fixed-size rental/card lists beyond the three known patched allocation parameters.

## Explicitly out of scope

- `effect.prx`, dynamic callback loading, multiple effects, native inherent summon procedures and effect scripting: future milestone.

**Do not label multi-card insertion or all card types stable until the corresponding PSP runtime checks pass.**

## 5A.2.1 collision diagnosis (30 October 2026)

- [x] Native original-ID collision identified: 4662 belongs to vanilla internal slot 655 (all six EU locales).
- [x] Changed deployable sample from 4662 to verified-free 4665; password 22222223 remains non-colliding.
- [x] Added host tool auditing deployable `card.toml` IDs/passwords against original six EHPs.
- [x] Added fail-closed regression for original 4662 occupancy and PSP-side one-time diagnostic.
- [ ] **Runtime verification**: 4661+4665 visible via passwords and independently in deck/rental/recipes/images.
- [ ] **Future stability**: decouple saved-deck identities from incremental CardInfo indexes if cards are removed/added.
