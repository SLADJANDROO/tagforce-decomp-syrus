# TF1Effects 5A.1 — TOML autodiscovery & multi-record CardInfo

**Date:** 2026-10-30. **Status:** experimental integration; **not** a game-verified stable multi-card release.
**Safe reference:** 4V thumbnail/GIM renderer confirmed by the user in Deck, Rent, Swap, Recipes.
**Scope:** metadata only. `effect.prx` is deliberately not loaded or called.

## What is actually implemented

1. **PSP startup discovery:** `sceIoDopen/Dread/Dclose` lists numeric folders under `ms0:/PSP/PLUGINS/TF1Effects/cards`. Reads each `card.toml` once with `sceIoOpen/Read/Close`. No call to shell `ls`.
2. **Strict bounded C parser:** no heap, `TF1_DYNAMIC_MAX_CARDS=24`, 8 KiB maximum TOML per file, 128-byte name buffer, 2048-byte description buffer, at most 8 Fusion and 8 Ritual recipes per card. Unknown keys, invalid types/ranges, duplicate scalar keys, folder-ID mismatch, invalid password, unsupported tables and incomplete recipes are rejected.
3. **Registry:** stores stable `Tf1NewCard` descriptors with owned string memory, Card ID, metadata, tags, restriction and optional *static* recipes; `tf1_new_card_find()` uses it first when enabled. Original static source remains available with the feature disabled.
4. **CardInfo multi-record overlay:** allocates a single PSP kernel partition arena; extends all eight cloned tables proportionally; appends names/descriptions and terminal index; sorts cards by external ID before assigning **runtime internal slots 2480+n**; rejects vanilla Card ID/password occupancy and custom duplicates; only publishes after the clone is coherent. Original EBOOT tables are never edited on disk.
5. **Runtime inventory state:** custom ownership/restriction state table is constructed dynamically from discovered IDs before the native ownership guard is installed.
6. **Packaging:** copies `card.toml` together with the GIMs; no `effect.prx` handling.
7. **Safety gate:** standard `DYNAMIC_CARDS=1` **rejects more than one discovered card before installing hooks**, because 4V rental, art and thumbnail paths still contain 4661-only assumptions. The multi-record builder has host verification for multiple cards, but must not be treated as proof of multi-card gameplay stability. `DYNAMIC_MULTI_EXPERIMENTAL=1` bypasses this gate **only for controlled research**, never for regular play.

## First runtime smoke test (4661 ONLY)

Compile from this directory with a clean build:

```bash
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

**Note:** `ACTIVE_NEW_CARD_IDS=` MUST be empty: the dynamic metadata comes from TOML, not `src/new_cards/card_4661.c`.

Back up the 4V PRX **and your own three working GIM files**. Install the newly compiled PRX plus `cards/4661/card.toml` into the existing PSP plugin folder; **do not overwrite your working `cardh.gim`, `cardm.gim`, or `thumbnail.gim` with the archive examples**. Only `cards/4661/` is in this release's live `cards/` directory. The other five examples are under `tests/fixtures/cards/` and are NOT installed by default. Back up the working 4V PRX before testing.

Expected PPSSPP diagnostic lines:

```text
[TF1M] 5A1 card id=4661 toml=0 line=0
[TF1M] 5A1 discovery complete count=1 added=1
[TF1M] 5A1 CardInfo RAM overlay attached count=1
```

Verify first the original 4661 name/stats/password, then H/M images, thumbnail in Deck/Rent/Swap/Recipes, restart/re-enter scene, and ensure original donor 4007 is unmodified. If an asset or card metadata fails, revert to the 4V PRX.

## Host test commands

```bash
./tests/run_dynamic_5a1.sh
make prepare-metadata ACTIVE_NEW_CARD_IDS= DYNAMIC_CARDS=1 CARD_DB_ENABLE=1
```

Verified (host, not PPSSPP): six sample TOML categories parsed; native API directory/file IO simulated; six CardInfo language layouts × six custom cards built; original 4V single-card DB test passes. PSPDEV toolchain/PPSSPP runtime not available in this environment.

## TOML parser contract (5A.1, not full TOML 1.0)

Accepted: single-line UTF-8 basic strings with `\\n`, `\\t`, `\\r`, `\\"`, `\\\\` escapes; decimal integers; simple one-line arrays of strings or integers; comments; `[properties]`; `[[fusion.recipes]]`; `[[ritual.recipes]]`. The five mandatory root keys are `schema_version`, `id`, `name`, `description`, `password`. Optional `restriction` and `tags`. Monster `kind=0..9` requires `attribute`, `type`, `level`, `atk`, `def`; Spell `kind=13` and Trap `kind=14` forbid those five monster fields. Optional `icon`, `rarity`. Fusion recipes allow 2–3 material selectors; Ritual recipes allow `spell` and `required_level` (currently must equal the card level).

Not accepted by this on-device parser yet: multiline strings, TOML date/time, TOML floats, inline tables, quoted dotted keys, unicode escapes, localized `[locales]` tables, arrays spanning lines, arbitrary extension fields. Reject unsupported syntax with diagnostics; **do not** silently parse it incorrectly. The Python host checker validates TOML 1.0 syntax, but successful host validation is NOT enough for this restricted PSP parser.

## Critical open items before calling new-card insertion stable

| ID | Gap | Current status / acceptance criterion |
|---|---|---|
| M1 | Test actual PSP build and 4661 regression | **OPEN**. PSPDEV + PPSSPP runtime required. |
| M2 | Multiple simultaneous cards in Deck/Rent/Swap/Recipes | **BLOCKED**. Generalize 4V rental `libselect_card` bridge and bounds, image request hooks, archive RAM alias, thumbnail bindings and per-card asset caches; game-verify without overwriting other IDs. |
| M3 | Native Fusion recipes | **OPEN**. TOML parses and registry stores them; connect to `libduel_eng` 94-record table without corrupting vanilla, validate material selectors, and check native summoning. |
| M4 | Native Ritual recipes | **OPEN**. TOML parses and registry stores them; locate and extend native lookup; validate ritual spell IDs and level, test actual ritual summons. |
| M5 | Comprehensive types | **OPEN**. Test all `kind` enums, Spell/Trap icon categories, Type/Attribute/Rarity mapping and representative real original cards. No invented defaults. |
| M6 | Cross-language texts | **PARTIAL**. UTF8→UTF16LE and six original tables tested, but per-locale text override and encoding corner cases need game tests. |
| M7 | Save compatibility / deck ownership | **OPEN**. Test installs/uninstalls/reorders of card folders and saves referencing missing IDs. |
| M8 | Parser TOML 1.0 support | **OPEN**. Either adopt a vetted complete C parser or explicitly finalize and version the supported subset; add malformed/fuzz tests. |
| M9 | Resource lifecycle / startup timing | **OPEN**. Check Memory Stick availability on boot, retained arena, scene unload, restarts, other plugins and maximum card counts. |
| M10 | Native group effects / summon procedures | **OUT OF SCOPE** (separate milestone, no `effect.prx` yet). |

The 5A.1 builder is intentionally ahead of the live renderer: metadata coverage **does not imply** full gameplay support for Fusion/Ritual, nor that every Spell/Trap can activate without `effect.prx`.
