# Note di versione

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## readme-5a1

# TF1Effects 5A.1 — runtime card.toml discovery

First implementation of the dynamic metadata architecture on top of the user-confirmed 4V sources. **NOT** a stable multi-card PSP release yet.

Read `docs/MILESTONE5A1_IMPLEMENTATION.md` for the exact compile/test instructions, supported TOML syntax, scope and open native blockers. The original 4V documentation and hooks remain available. The live `cards/4661` directory is the only default candidate; six category examples are in `tests/fixtures/cards/`.

No `effect.prx` is loaded. All runtime behavior remains the existing 4V framework.

---

## readme-5a2

# TF1Effects — Milestone 5A.2.1: multi-card registry, art and rental candidate (ID collision correction)

**Correction: use free ID 4665, not 4662. See `README_5A2_1.md` for original EHP evidence and safe migration.**

**Status: PSP runtime verification pending.** This is not a declared stable release.
Base: the user-verified 5A.1 single-card TOML loader, itself based on the 4V graphics path.
**No `effect.prx` loading.** No ISO or EBOOT file changes.

## What changed from 5A.1

- The `count > 1` startup stop is replaced by a **capability gate**: the complete H/M + thumbnail hooks are mandatory when 2+ dynamic TOMLs are installed. No unsafe bypass flag.
- The card discovery/`card.toml` registry, 24-card bound, CardInfo multi-record builder, owned per-card restriction states and deterministic internal slots from 5A.1 are reused untouched.
- `tf1_image_probe_id` uses the dynamic registry, **not an explicit `4661` check**. Missing art for one card falls back to vanilla donor 4007 without affecting others.
- External GIM staging is done once, before CardInfo publication; buffers are stored separately for each card, not in one global `s_art`. The C/MIPS renderer uses ID-specific immutable memory.
- Native CIP/CPM archive records are installed independently for each registered ID; no original record is overwritten.
- Direct thumbnail MIPS hooks now perform a bounded ID→texture-pointer lookup in an immutable table. Per-scene pending slots hold the actual GIM pointer, consumed once, rather than a boolean resolved from a single global pointer.
- Rental `modselect_card` lookup bridge checks every registered ID while preserving the original vanilla search and password gate. The original three allocations receive the adjusted `0x993 + card_count` capacity, validated against the original PRX.
- Packaging clears stale released `cards/` directories before copying currently configured card folders.

## Build (Fedora / Docker PSPDEV)

```bash
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Install `build/TF1Effects.prx` and your `cards/4661`, `cards/4665` folders in `PSP/PLUGINS/TF1Effects/`.
**Back up the previous 5A.1 and 4V PRXs, both existing card.toml files and all original personal GIM files.** The sample `cards/4665` in this ZIP has independent TOML, password and thumbnail, but uses the *same sample high/medium art as 4661* to avoid creating false artwork. Keep your own artwork if you already have it.

## Expected runtime signals

```text
[TF1M] 5A1 discovery complete count=2 added=2
[TF1M] 5A2 discovered 2 cards; native validation still required
[TF1M] 5A2 art ready count=2
[TF1M] 5A1 CardInfo RAM overlay attached count=2
[TF1M] 5A2 CardInfo id=4661 slot=2480 kind=0
[TF1M] 5A2 CardInfo id=4665 slot=2481 kind=0
[TF1M] rental index hook install=0 ... capacity=2453 cards=2
```

The discovery order does not determine the CardInfo slots. The example prints both ID mappings when CardInfo is published; the exact line order may differ.

## PSP manual acceptance test

1. Run PPSSPP with *only* 4661 first and check the original 5A.1 behavior (Deck, Rent, Swap, Recipes, H/M/thumbnail).
2. Install 4665 as well, restart PPSSPP. In Deck Editor verify both names and independent stats (4661: 1800/1200; sample 4665: 2100/1400).
3. Confirm both passwords (4661 `22222222`, sample 4665 `22222223`) and their independent unlock/restriction state. Check rental lists, recipes and deck swap.
4. Check 4661 thumbnail and the *differently tinted* sample 4665 thumbnail. High and medium sample assets are deliberately identical unless replaced with your personal 4665 GIMs.
5. Restart, reenter scenes, save and load a deck containing both IDs. Then temporarily remove 4665 and check that 4661 and all original cards still work. Reintroduce 4665 and confirm its identity hasn't changed.
6. Check rendering in a duel **without requiring any custom effects**. Test all the scenes separately; cards with special summon requirements need their own native integration.
7. If crash, absent IDs, cross-card images or rental corruption occurs, revert to the known-good 5A.1/4V PRX and provide the log.

Collect logs:

```bash
grep -E '\[TF1M\].*(5A1|5A2|art|thumb|rental|CardInfo|graphics)' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -n 180 > tf1m_5a2.txt
```

## Host checks completed

- `./tests/run_dynamic_5a2.sh`: 5A.1 parser + scanner + six-language multi-record CardInfo; 5A.2 two-card external graphics, separate pointers and thumbnail IDs; a missing medium image for card 4665 isolated from 4661; original donor 4007 unchanged.
- Clang `-target mipsel-unknown-elf` assembly: generic thumbnail and rental bridges compile.
- `test_rental_select_index_native.py`: verified original `libselect_card.prx` offsets and the three original allocation sizes.
- `test_psp_build_config.py`, `test_ownership_guard_static.py` and native 4665 thumbnail validation: pass.
- The full legacy host suite is very large and was terminated by the execution budget before completion; **do not report it as passed**.
- **PSPDEV build and actual game test cannot run in this environment.** No runtime stability assertion is made.

## Scope limits

This changes the **card insertion path**, not behavior. Fusion/Ritual TOML recipes are parsed and validated but **not yet connected to native material and summon lookup**. Special summons, effects, scripts, inherent procedures, save migration and every original card type remain pending game verification. Never claim stable full-type support just because the six host fixture files parse.

See `docs/TRACKER_5A2.md` for remaining work and release criteria.

---

## readme-5b0-diagnostics

# 5B.0 – Diagnostic version for Fusion popup "Select 0 monsters"

This package is based on the 5B.0 experimental source, not a proven fix. It does NOT modify the underlying recipe implementation or 5A.2.1 card handling. It ONLY adds bounded PSP logging. Do not overwrite your working PRX: backup it first.

## Reproduce

Keep cards/6830/card.toml with kind = 2 and `[[fusion.recipes]] materials = [6105, 6106]`. Rebuild with the same 5B.0 flags and **NATIVE_RECIPES=1**, and deploy the resulting PRX. Full example:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Boot from cold start, open duel, attempt Polymerization, collect log lines `5Bdiag` and `native Fusion/Ritual recipes install`.

## Interpret

- No `native Fusion/Ritual recipes install` line -> NATIVE_RECIPES=1 was not in the installed build or the duel hook was not attempted.
- `install=-N` with N>0 -> native table preflight failed, no successful recipe installation. Read `5Bdiag preflight FAILED`.
- `install=0` and `preflight OK fusion=0` -> no recipes were registered from TOML, even though the base card may be loaded.
- `install=0` and `preflight OK fusion=1` -> table installation was attempted; check `5Bdiag lookup id=6830 custom=1 count=1 materials=6105,6106,0` when using Polymerization.
- If preflight says `fusion=1` but no lookup for 6830 occurs in the duel, an additional native code path needs hooking; **do not alter 5A.2.1**.
- If lookup succeeds and popup still says 0, the subsequent native selection/eligibility path must be traced; not a TOML material-ID error.

All messages are bounded to avoid spamming the log during a duel. Static/Linux host tests are not an in-game verification.

---

## readme-5b0-diagnostics-v2

# TF1Effects 5B.0 – corrected logging (diagnostic v2)

Based on the 5B0 diagnostic source; **not a Fusion gameplay fix**.

The first diagnostic incorrectly used 4–6 substitutions in `sceKernelPrintf`, triggering PPSSPP `UNIMPL fmt` and truncating the displayed runtime arguments. This patch splits those logs into separate messages with at most three substitutions; it does not change the native Fusion lookup, tables, game state, or original-card behavior.

**Observed in the uploaded log**: `preflight OK fusion=1 ritual=0`, `TOML id=6830 kind=2 fusion_count=1`, `materials=6105,6106,0`, native install status `0`, native lookups `id=6830 custom=1 count=1`. This means the custom lookup is reached. It does **not** confirm the subsequent material-selection checks pass.

Rebuild using your previously working PSPDEV flags plus `NATIVE_RECIPES=1`; keep the working PRX and savedata in a separate backup. Close/restart PPSSPP, reproduce the issue, collect the lines:

```sh
grep -inE '5Bdiag|native Fusion/Ritual recipes install' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" > fusion_debug_v2.txt
```

This is diagnostics only. After extracting reliable material values, further tracing of the game's material eligibility and Polymerization activation paths will be required if the symptom persists. Avoid blind binary patches.

---

## readme-5b0-native-recipes

# TF1Effects 5B.0 — Native Fusion / Ritual recipe bridge (EXPERIMENTAL)

## Status and compatibility

Based **exclusively** on the source of 5A.2.1, the last runtime-proven baseline (user tested ID 6830 and save/load). This is a separate opt-in experiment. `NATIVE_RECIPES=0` (default) keeps the old path; the plugin does not need original files modified and does not inject into ISO/EBOOT.

Verified statically against the **original** EU `gmodule/libduel_eng.prx`, SHA-256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

- Native Fusion table: VA `.data+0x10ACB4`, 94 entries × 8 bytes; each entry is `u16 fusion_id, material_1, material_2, material_3`.
- Native Fusion lookup: `.text+0xA0454` scans 94 entries; the optional hook returns the identical vanilla record for an existing card and the TOML record for a new card. Exactly **one** standard Fusion recipe per custom Fusion is supported by this first bridge. Two or three material specifications; zero is unused.
- Native Ritual table: VA `.data+0x10AFAC`, 26 packed `u32` records + zero terminator. Bits 0–12: ritual monster, bits 13–25: Ritual Spell, bits 26–31: required level.
- Twelve accesses to the Ritual array were identified in the original `.text` and are redirected as a checked, all-or-nothing RAM-only patch. The new table has all 26 originals + custom entries + zero terminator; the original table remains untouched.
- Patch checks module address span, table fingerprints and every original LUI/ADDIU address calculation **before writing**. Failure returns a negative status and leaves the original table/lookup untouched.

## Build

Use **your working local copy of the 6830 card files and GIMs**; example files in this ZIP do not replace them. Do not overwrite your known-good PRX or savedata. Set `NATIVE_RECIPES=1` in the same flags you already successfully used for 5A.2.1. For example:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Run on a **backup PPSSPP instance**. `examples/5B0_native_recipes/6831` and `6832` contain optional TOML templates, intentionally NOT installed in `cards/` by default. Supply your own three verified GIMs and first check their IDs/passwords against the game's original EHPs with the included `tools/check_vanilla_custom_ids.py`. Original-card recipes **must not be replaced**. No game assets or PRX binaries are bundled.

The Fusion example uses original material IDs 4148 and 4299. The Ritual example references original Spell ID 6617 with level 8; the original Ritual Spell logic can impose other conditions that still need an in-game test. Example `password` values require checking against your exact native CardInfo database.

## Tests completed in the development environment

- Read and disassembled the original EU `libduel_eng.prx` and identified 12 Ritual base-reference sites.
- Native original table hashes validated (Fusion FNV-1a 0x9e3e42fd; Ritual 0x0501a681).
- `tests/run_native_recipes.sh /path/to/original/gmodule/libduel_eng.prx`: Linux/host RAM patch dry-run passed: wrong-source refusal, all 12 Ritual redirections, Fusion custom lookup, original Fusion fallback, and a strict allowed-write-set audit.
- `tests/run_dynamic_5a2.sh`: passed existing dynamic-card tests (known legacy unsigned-size warnings only).
- Source compiled under Linux host test with `-Wall -Wextra -Werror`.

**NOT VERIFIED:** PSPDEV/PSP build or runtime game behavior. This should not replace the last known-good build until the following tests pass in PPSSPP. `NATIVE_RECIPES=0` stays the safe fallback.

## PPSSPP game acceptance matrix

1. Backup all saves and the current plugin. Boot with only card 6830 and new `NATIVE_RECIPES=1`; check log `native Fusion/Ritual recipes install=0`, and the unchanged 6830 password, artwork, deck, duel, save and load.
2. Enable the 6831 *standard* Fusion TOML and its GIMs. Check card visibility in the Fusion Deck, standard Polymerization with materials 4148 and 4299, resulting monster and normal Fusion history; check original 4021 still fuses normally.
3. Enable the 6832 *non-effect* Ritual TOML and its GIMs. Check compatibility with vanilla ritual spell 6617, tribute level, hand/field placement, proper summon restrictions; check the two original Ritual monsters using 6617 still function.
4. Test deck edits, save/load and a second duel with all cards installed.
5. Check original Fusion/Ritual cards and original spells, no crashes or screen corruption. If a log reports a negative native-recipe install code, the patch was not applied; stop the test and share the log, rather than patching native constants blindly.

This bridge registers **standard data-driven recipes only**. Contact Fusions, four-or-more material Fusion variants, Fusion exceptions, dynamic Ritual Spell **effect callbacks**, and Effect/Ritual/Fusion monster custom scripts (`effect.prx`) are **not** implemented. The Ritual Spell must already have working native behavior. After in-game confirmation, investigate remaining native recipe UI paths as needed.

---

## readme-5b1-native-table

# TF1Effects 5B.1 — Native Fusion table test (SPERIMENTALE)

## Perché questa prova

La diagnostica 5B.0 V2 ha confermato che il TOML 6830 viene letto come
`kind=2`, ricetta `[6105,6106,0]`, e che il vecchio hook C della funzione di
ricerca in `libduel_eng.prx` restituisce questa ricetta. Tuttavia in PPSSPP
Polimerizzazione non diventa attivabile, quindi la sola registrazione della
ricetta **non prova** che l'intero percorso di evocazione sia integrato.

Questa build è un esperimento A/B: invece del salto MIPS alla funzione C
(5B.0), la versione 5B.1 crea in memoria una copia della tabella nativa
originale (94 record) con le nuove ricette aggiunte. Poi modifica soltanto tre
istruzioni della funzione di ricerca originale `libduel_eng`:

- `+0xA0454` LUI base della tabella (nuovo indirizzo in RAM)
- `+0xA0460` ADDIU base della tabella (nuovo indirizzo in RAM)
- `+0xA047C` SLTIU limite del loop (94 + numero di nuove ricette)

Il codice MIPS della ricerca, tutte le righe vanilla e il controllo degli ID
sono altrimenti invariati. Restano le verifiche sul binario prima della patch;
le ricette rituali usano ancora l'implementazione 5B.0, senza modifiche.

**Attenzione: questa modifica non è una soluzione validata nel gioco.**
Non modifica né ISO né EBOOT né il save. Mantieni il backup funzionante 5A.2.1.

## Preparazione

Usa il tuo `cards/6830/card.toml` funzionante:

```toml
schema_version = 1
id = 6830
name = "Super Fusione Fusionata"
description = "A dragon added dynamically through TF1Effects."
password = "22222222"
restriction = "unlimited"
tags = ["fusion_material"]

[properties]
kind = 2
attribute = 2
type = 1
level = 6
icon = 0
rarity = 0
atk = 3500
def = 1600

[[fusion.recipes]]
materials = [6105, 6106]
```

Copia i tuoi GIM e TOML nella directory cards/; gli esempi del pacchetto
non sostituiscono i file personalizzati funzionanti.

## Build e test in PPSSPP

Usa gli stessi flag della tua build 5A.2.1, più `NATIVE_RECIPES=1`. Il comando
riportato di seguito è un esempio di configurazione già documentata, ma se la
tua configurazione funzionante differiva mantieni i tuoi flag:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

1. Backup della PRX stabile e dei salvataggi; usa una copia di test.
2. Chiudi del tutto PPSSPP, sostituisci la PRX e **avvia il gioco senza caricare
   un save state** (va bene il salvataggio normale dal menu del gioco).
3. Controlla il log che riporti:

```text
[TF1M] 5Bdiag preflight OK fusion=1 ritual=0; no-recipes=0
[TF1M] 5B1 native Fusion table count=95 custom=1 ptr=XXXXXXXX
[TF1M] native Fusion/Ritual recipes install=0 (optional)
```

4. Prova una Fusione originale con Polimerizzazione (controllo negativo di regressione).
5. Metti la 6830 nell'Extra Deck, la 6105 e 6106 in mano/terreno e
   Polimerizzazione in mano: verifica se diventa attivabile e se chiede due materiali.
6. Se fallisce, **non** cambiare materiali o TOML; conserva il log.

## Log minimo

```sh
grep -inE '5B1|5Bdiag|native Fusion/Ritual recipes install|[Ee]rror' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -150 > fusion_5b1_log.txt
```

## Verifiche eseguite

- Test statico sul PRX originale: copia originale 94 + 1 custom, patch dei tre
  opcode controllata, 12 riferimenti rituali validi, rilevazione di alterazione
  dell'originale e controllo *allowed write set*: PASS.
- Test host 5A.2 dynamic-card (parser/overlay regressioni): PASS.
- **PSPDEV build e prova PPSSPP: non eseguite in questo ambiente.**

Non attribuire un'eventuale risoluzione a una causa specifica finché non viene
riprodotta in-game. Se anche questa variante non abilita Polimerizzazione,
l'indagine deve spostarsi sulla feasibility/action registration e sul percorso
di selezione dei candidati, non sulla lettura TOML.

---

## readme-5b2-native-ritual

# TF1Effects 5B.2 — Native Ritual Table (test release)

## Ground truth

**5B.1 Fusion is user-confirmed in PPSSPP:** ID 6830 was successfully Fusion Summoned with Polymerization and material IDs 6105 + 6106. This release retains 5B.1 Fusion's native-table technique and the three native Fusion patch sites **unchanged**.

**Ritual is experimental** until verified in the game. The original EU `libduel_eng.prx` (SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`) has 26 packed 32-bit Ritual recipes + a zero terminator at text-relative offset `0x10AFAC`. Each word stores monster (bits 0–12), spell (bits 13–25), required level (bits 26–31). In the vanilla table the original Ritual Spell **6617** maps to **6612** and **6613**, both level 8.

5B.2 keeps all 26 original entries, appends custom recipe(s), appends a terminating zero, and safely redirects the 12 validated native `LUI/ADDIU` address pairs to the plugin-owned table **in RAM**. We do not modify the native Ritual code or any game files. Added guards reject duplicate recipes, invalid kind/level or original-range collisions. Log includes the exact new table size and decoded recipes.

## Example card

`examples/5B2_ritual_6832/` is a **self-contained test example** containing `card.toml` and three **placeholder** external GIMs copied from the 4661 demonstration. These are not new artwork. Copy the whole folder to `cards/6832/` or to your PPSSPP plugin's external `cards/6832/` location as appropriate for your workflow. Avoid overwriting your working `cards/6830/` and do not install other competing 6832 folders.

`kind=4` is a non-effect Ritual Monster; `kind=5` is a Ritual Effect Monster (effects not implemented here). The TOML block:

```toml
[properties]
kind = 4
attribute = 2
type = 1
level = 8
icon = 0
rarity = 0
atk = 2500
def = 2100

[[ritual.recipes]]
spell = 6617
required_level = 8
```

Spell **6617** must be a *vanilla* working Ritual Spell, in the player's Deck. Ritual Monster 6832 belongs in the **main Deck/hand**, not the Fusion Extra Deck; prepare hand and/or field monsters whose total Levels fulfill the native Ritual Spell requirement. The existing native spell behavior controls activation, selection and summoning. The patch does not create a new Ritual Spell effect.

## Build

Retain your *working* 5B.1 build flags and append `NATIVE_RECIPES=1` (already enabled for 5B.1). Example:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Use a backup copy of PRX and saves. Fully restart PPSSPP; **do not load a save state**. Keep the saved-game baseline and working 5B.1 PRX available.

## Expected diagnostics

```text
[TF1M] 5Bdiag preflight OK fusion=1 ritual=1; no-recipes=0
[TF1M] 5B1 native Fusion table count=95 custom=1 ptr=...
[TF1M] 5B2 native Ritual table count=27 custom=1 ptr=...
[TF1M] 5B2 Ritual recipe monster=6832 spell=6617 level=8
[TF1M] native Fusion/Ritual recipes install=0 (optional)
```

The `fusion=1` and `count=95` lines apply only if you also have the working Fusion 6830 enabled in the test. With only 6832, `fusion=0`, and no `5B1 native Fusion table` line is expected.

## Test matrix

1. Check 6830 Fusion still works normally (same Level 3+Level 5 materials), original Fusion unaffected.
2. Add 6832 and original Ritual Spell 6617 to the *main Deck*. Add monsters that can be tributed to satisfy the Level-8 requirement. Confirm both ritual card and spell become available.
3. Summon 6832 with 6617, verify tribute/consumption, graveyard, normal duel progression and card graphics.
4. Verify that 6617 can still Ritual Summon original compatible monsters 6612 or 6613 in an isolated test.
5. Save, quit and cold-start, load an ordinary in-game save (not PPSSPP save-state), repeat a duel.

For logging on Fedora Flatpak PPSSPP:

```sh
grep -inE '5B2|5B1 native Fusion|5Bdiag preflight|native Fusion/Ritual recipes install|6832' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -120 > ritual_5b2_log.txt
```

If the log says `install=-...`, or shows fewer than 27 Ritual recipes, **do not retry with changed native constants**; send the log and revert to 5B.1.

## Verification vs. unknowns

- Verified statically on the original EU binary: original 26 packed recipes, 12 address references, two original `6617` associations, data format, source SHA.
- The accompanying Linux host-test copies the original table and checks all 12 pointer redirects and a strict write-site allowlist in **two scenarios** (Fusion+Ritual, Ritual-only). It does not execute the PSP duel.
- **Not verified in PPSSPP or compiled with PSPDEV in this environment**. The native 6617 spell may impose additional conditions; only an in-game summon can confirm compatibility for custom 6832.

---

## readme-5c0-rental-persist

# TF1Effects 5C.0 — Persistenza degli sblocchi Affitto (sperimentale)

## Problema riprodotto nel sorgente

La milestone 5B.2 usa `g_tf1_custom_card_states[]` (record da 8 byte per carta) e inizializza il campo `status` in RAM tramite `tf1_custom_states_initialize()`. Il bit 0 viene impostato dalla procedura originale di password, poi letto da `modselect_card` per elencare le carte noleggiabili. Non viene scritto nell'area SAVEDATA originale. A ogni riavvio a freddo il bit torna a zero: le carte continuano a comparire nel Deck e nelle ricette, ma sono filtrate dall'Affitto.

## Modifica (opzionale)

Attivare `RENTAL_PERSIST=1` con la configurazione 5B.2 già funzionante. Una routine nell'unico worker del plugin:

- Ripristina soltanto il **bit 0** per gli ID custom già presenti nei TOML, **prima** di installare l'hook originale di inventario.
- Osserva gli sblocchi effettuati con la normale password del gioco e li salva in `ms0:/PSP/PLUGINS/TF1Effects/custom_unlocks.dat` (112 byte, formato con firma/versione/checksum).
- Scrive prima un file temporaneo, mantiene una copia `.bak` e recupera da essa se il file primario è danneggiato. Ritenta dopo un errore I/O; non fa accessi al filesystem da hook MIPS o callback del duello.
- Preserva la disponibilità dei Rituali e delle Fusioni perché **non modifica** tabelle native, TOML, grafiche, password o salvataggi originali.

**Limite intenzionale della prima versione**: questa è una lista di sblocchi **globale all'installazione del plugin**, non associata a uno specifico slot di salvataggio; se usi più profili di gioco sotto lo stesso PPSSPP, condivideranno gli sblocchi dei custom ID. Lo stato di noleggio effettivo e gli altri bit nativi restano gestiti dal gioco. Non sono migrati gli sblocchi che erano solo in RAM nelle build precedenti: occorre reinserire la password una volta per registrarli nel sidecar. Se non esiste il sidecar, il comportamento è quello della 5B.2.

## Build

Conserva una copia della tua 5B.2 e dei SAVEDATA. Quindi dalla root del progetto, con Docker/PSPDEV come prima:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Non sovrascrivere i tuoi TOML/GIM funzionanti con gli esempi del pacchetto. Copia soltanto la PRX compilata nel percorso esistente. Se la tua 5B.2 aveva ulteriori flag, mantienili.

## Prova PPSSPP

1. Avvia PPSSPP **da zero**, non un savestate, con le carte 6830 e 6832 presenti in `cards/` e il nuovo plugin.
2. Cerca `[TF1M] custom rental unlocks restored=0 (plugin-global)` (sul primo avvio senza archivio).
3. Entra una sola volta la password della carta custom che manca dall'Affitto, completa la conferma. Aspetta che compaia `[TF1M] custom rental unlocks persisted`.
4. Salva dal menu originale, chiudi completamente PPSSPP, riavvia e carica il normale salvataggio. La carta dovrebbe comparire nella lista Affitto senza inserire di nuovo la password.
5. Controlla che la Fusione 6830 con 6105+6106 e il Rituale 6832 con la Magia 6617 continuino a funzionare.

Per estrarre il log:

```sh
grep -inE 'custom rental unlocks|custom card (6830|6832) rental state|rental index hook' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100 > rental_persist_test.txt
```

Se il sidecar è corrotto, il plugin prova il backup. Se vuoi ripartire senza **sblocchi custom memorizzati**, a PPSSPP chiuso rinomina **entrambi** i file `custom_unlocks.dat` e `custom_unlocks.bak` nella cartella del plugin. Non toccare la SAVEDATA.

## Verifiche completate

- Test host della serializzazione, salvataggio, riavvio simulato, caricamento, preservazione dei bit di restrizione, backup e recupero: PASS.
- Test host di tutte le strutture Fusione e Rituale contro `libduel_eng.prx` originale: PASS.
- Verifica statica dell'hook di Affitto contro `libselect_card.prx` originale: PASS.
- `tests/run_host_tests.sh` e suite del DB: PASS.
- `make host-test` top-level **non completa** il preliminary coverage-check: la distribuzione 5B.2 originale non contiene `release/common_api_live_probe/BUILD.json`; la suite sottostante è stata eseguita direttamente ed è passata.
- Non è stata generata una PRX in questo ambiente (toolchain PSPDEV/Docker non disponibile), né verificato un test runtime con PPSSPP della nuova persistenza.

---

## readme-5d0-archetypes

# TF1Effects 5D.0 — Archetypes (prima milestone, PoC HERO)

**Base:** 5C.0 confermata dall'utente (Fusioni 5B.1, Rituali 5B.2 e Affitto persistente).
**Stato:** test HOST e assembly MIPS superati; **nessuna PRX PSP compilata qui; non verificata in PPSSPP**.

## Formato TOML

La chiave radice **`archetypes` è completamente opzionale**:

- Chiave assente: nessun archetipo aggiuntivo.
- `archetypes = []`: nessun archetipo aggiuntivo.
- `archetypes = [9, 1001]`: appartenenza contemporanea a Elemental HERO nativo e a un nuovo archetipo custom `1001`.

Solo **interi**, senza stringhe e senza inferenza dai nomi. Massimo 8 ID distinti per carta. ID `1..25` riservati al catalogo nativo, `26..999` riservati (errore), `1000..65535` per nuovi archetipi. Non è necessario un file di definizione: il primo TOML che dichiara `1001` lo introduce, altri TOML che usano `1001` condividono l'appartenenza. Il registry è già in RAM tramite i record TOML posseduti dalla scan, non viene riletto durante il duello, non viene salvato su disco e non interferisce con il sidecar `custom_unlocks.dat`.

Se l'ID è nativo, il registro lo riconosce; il collegamento agli effetti Konami viene installato **per singolo classificatore, solo dopo verifica tecnica**. In questa 5D.0 **solo Elemental HERO (9) nel percorso di E - Emergency Call 6672** ha un bridge runtime sperimentale. L'appartenenza alle altre 24 categorie può già essere dichiarata e interrogata via C, ma NON influenza ancora i loro effetti vanilla. I nuovi ID 1000+ sono accessibili via API C del plugin; senza nuovi effetti appositi non producono nuove meccaniche vanilla.

### Esempi

```toml
# Carta senza archetipi (nessuna chiave archetypes)
tags = []
```

```toml
# Carta appartenente a due archetipi
archetypes = [9, 1001]
```

La chiave dev'essere nella **radice** del documento, prima di `[properties]`, non dentro una sezione di ricetta.

## ID nativi pubblici (manifest iniziale)

| ID | Classificatore | ID | Classificatore |
|---:|---|---:|---|
| 1 | Toon | 2 | Archfiend |
| 3 | Gravekeeper | 4 | Guardian |
| 5 | Dark Scorpion | 6 | Amazoness |
| 7 | Ninja | 8 | LV monsters (membership, non evoluzioni) |
| 9 | Elemental HERO | 10 | Elemental HERO subset |
| 11 | Destiny HERO | 12 | Ojama |
| 13 | Batteryman | 14 | Dark World |
| 15 | B.E.S. | 16 | Ancient Gear |
| 17 | Sphinx | 18 | Machina |
| 19 | Harpie | 20 | Roid |
| 21 | Vehicroid | 22 | Chrysalis |
| 23 | Neo-Spacian | 24 | White Knight |
| 25 | Phantom Beast | | |

Gli ID interni del manifest sono stabili e diversi dagli ID delle carte. Le classificazioni speciali (LV relationship `0x48FAC`, Fusioni eccezionali, token, segnalini) **non** sono archetipi e non sono hookate.

## Componenti C

- `include/tf1_new_card.h`, `include/tf1_dynamic_cards.h`, `src/tf1_dynamic_cards.c`: parser strict della chiave opzionale e storage immutabile per carta, senza duplicare tutte le whitelist vanilla.
- `include/tf1_archetypes.h`, `src/tf1_archetypes.c`: manifest 25 classificatori, validazione ID e API `tf1_archetypes_has(card, archetype)`, `tf1_archetypes_custom_candidates(archetype, output, capacity)`.
- `src/tf1_archetypes_bridge.S`: bridge assembly per **un solo call-site** di 6672; chiama **prima lo stub originale** `0xFC2D0` e preserva il risultato vanilla; se è falso, consulta la membership custom 9.
- `src/tf1_archetypes.c`: installer con controlli delle parole MIPS previste (`libduel_eng+0xB70CC`, delay slot, prologo). Non modifica direttamente la funzione EBOOT e non altera nessuno dei 25 classificatori nativi. Se il modulo o lo stub non corrispondono, fallisce senza patchare.

**Nota API:** `tf1_archetypes_has` enumera **soltanto le membership dichiarate dalle carte custom**. Quando il gioco usa la propria funzione nativa, il bridge unisce il risultato vanilla con quello custom. Per gli effetti personalizzati futuri che vogliono interrogare anche la membership vanilla occorrerà una API aggregata con fallback nativo validato per ogni classificatore; non usare `tf1_archetypes_has` come sostituto universale delle whitelist vanilla.

## Build Fedora + Docker PSPDEV

Dalla root, preservando gli stessi flag della 5C.0 e abilitando `NATIVE_ARCHETYPES=1`:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Conserva una copia della PRX 5C.0 e dei salvataggi. **Non sovrascrivere le tue cartelle `cards/6830`, `cards/6832` o `custom_unlocks.dat`** con gli asset del pacchetto. I TOML già funzionanti possono rimanere senza `archetypes`.

## Test PPSSPP iniziale

1. Copia **solo** `examples/5D0_hero_6833/` come `PSP/PLUGINS/TF1Effects/cards/6833/`. Il TOML indica `archetypes = [9]`; i GIM inclusi sono provvisori. La carta 6833 è un mostro normale adatto al Main Deck, non una Fusione.
2. Verifica ID e password `28316833` (controllati: liberi nelle sei lingue EU originali). Rendila disponibile tramite la password e aggiungila al Main Deck insieme a un Elemental HERO originale e a una carta non-HERO.
3. Avvia un duello, attiva **E - Emergency Call (6672)**. Atteso: 6833 e gli HERO originali sono candidati; la carta non-HERO no. Seleziona 6833, verifica il trasferimento dal Deck alla mano.
4. Ripeti con `archetypes = []` o con la chiave omessa: E - Emergency Call non deve elencare 6833 (restano soltanto gli HERO originali). Ripeti con `archetypes=[1001]`: custom registry sì, E - Emergency Call no.
5. Verifica che la Fusione 6830, il Rituale 6832, le immagini e l'Affitto con riavvio continuino a funzionare.

Cerca nel log (PPSSPP Flatpak):

```sh
grep -inE '5D0 HERO bridge|5A1 card id=6833|5A1 discovery|native Fusion/Ritual|custom rental unlocks|hook install' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100 > archetypes_5d0_log.txt
```

Interpretazione di `5D0 HERO bridge status`: `0` = installato, `1` = nessuna carta custom con HERO dichiarato, negativo = bridge disattivato perché non ha superato una guardia; ad es. `-3` = import stub ancora non risolto. Nessuno di questi messaggi dimostra automaticamente che il gameplay sia riuscito: serve il test in gioco.

**Attenzione:** il hook a `+0xB70CC` è limitato a E - Emergency Call. Anche se la PoC passa, non si può ancora considerare universale il supporto a HERO o agli altri 24 archetipi: il prossimo passo sarà la copertura del classifier stub su tutti i chiamanti, una volta dimostrata la correttezza dell'ABI.

## Test eseguiti su questa sorgente

- `tests/run_archetypes_5d0.sh`: PASS (chiave assente, array vuoto, vari ID, duplicati, riservati, overflow, stringhe, API registry, guardie hook).
- `tests/run_dynamic_5a1.sh`, `tests/run_dynamic_5a2.sh`: PASS.
- `tests/run_native_recipes.sh ORIGINAL_LIBDUEL`: PASS (Fusioni e Rituali nativi in dry-run).
- `tests/run_rental_persist.sh`: PASS.
- `tests/run_host_tests.sh`: PASS.
- Originale `libduel_eng.prx` EU: bytes a `0xB7088`, `0xB70CC`, `0xB70D0` uguali al pattern atteso: PASS.
- Assembly MIPS con `clang --target=mipsel-unknown-elf`: PASS (assemble-only, non link PSP).
- Occupazione del nuovo ID 6833 e password `28316833` nelle sei lingue EU: liberi.
- **PSP PRX non compilata e hook non testato a runtime: NON VERIFICATI.**

---

## readme-5d1-jal-relocation

# TF1Effects 5D.1 — HERO JAL relocation fix (sulla 5D.0)

**Base:** 5D.0, a sua volta derivata dalla 5C.0 funzionante. **Stato:** verifiche statiche e test host superati; il bridge 5D.1 deve ancora essere convalidato in PPSSPP.

## Diagnosi dal log

L'utente ha riscontrato `5D0 HERO bridge status=-2 custom=2`: le carte sono caricate, ma il controllo sulle istruzioni di `libduel_eng` ha rifiutato il bridge. Il codice 5D.0 confrontava la chiamata MIPS `jal` a `+0xB70CC` con la parola **sul file non ricollocato** `0x0C03F0B4`. In memoria, il loader PSP deve risolvere quella chiamata verso lo stub a `module_text_base + 0xFC2D0`, perciò il valore nel campo di destinazione della `jal` cambia con la base reale. Il codice precedente poteva rifiutare il modulo corretto.

## Modifica circoscritta

`src/tf1_archetypes.c` calcola la `jal` originale attesa in RAM:

```c
original_jal = 0x0c000000u | (((base + HERO_IMPORT_STUB) >> 2) & 0x03ffffffu);
```

Usa `original_jal` sia per la validazione iniziale, sia per la rivalidazione durante il patching, sia per il rollback. Restano invariati i controlli del delay slot, del prologo, dello stub risolto e del segmento di salto. **Non** aggira le guardie: se il pattern continua a non corrispondere, non installa nulla.

La 5D.1 aggiunge questi log nel caso il check fallisca ancora:

```text
[TF1M] 5D1 HERO guard actual=XXXXXXXX expected=XXXXXXXX delay=XXXXXXXX
[TF1M] 5D1 HERO guard prologue=XXXXXXXX base=XXXXXXXX
```

Se tutto passa, aggiunge:

```text
[TF1M] 5D1 HERO installed site=XXXXXXXX vanilla=XXXXXXXX hook=XXXXXXXX
[TF1M] 5D0 HERO bridge status=0 custom=2
```

La seconda riga mantiene il prefisso 5D0 nel codice main per compatibilità dei grep precedenti. `custom=2` indica due carte custom con `archetypes=[9]` e **non** è un errore.

## Build e test

Nella root del progetto, mantenendo tutti i flag della 5C.0, incluso `NATIVE_ARCHETYPES=1`:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Non cambiare il `card.toml` della carta 6831: `archetypes = [9]` è valido. Mantieni le directory custom e `custom_unlocks.dat` dell'installazione attuale. Installa soltanto la nuova PRX e riavvia PPSSPP completamente, non da save state.

Nel duello, con la 6831 nel **Main Deck**, usa **E - Emergency Call (6672)**. Il bridge copre solo questo callsite nella 5D.1, non tutti gli effetti HERO.

Per raccogliere i log:

```sh
grep -inE '5D1 HERO|5D0 HERO bridge|5A1 card id=6831|5A1 discovery' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

L'installazione `status=0` non dimostra automaticamente il funzionamento dell'effetto: prova a selezionare davvero 6831 e ad aggiungerla alla mano.

## Verifiche eseguite

- Controllata nel PRX EU la parola JAL `0x0C03F0B4` all'offset virtuale `0xB70CC` (file offset `0xB712C`), con delay `0x30441FFF` e prologo `0x27BDFFF0` a `0xB7088`.
- Test statico della trasformazione della JAL per tre basi di caricamento simulate: PASS.
- Compilazione host del blocco C con `TF1_NATIVE_ARCHETYPES=1`: PASS.
- Suite `run_archetypes_5d0.sh`: PASS.
- Suite `run_native_recipes.sh` contro il PRX EU originale: PASS.
- Suite `run_rental_persist.sh`: PASS.
- `run_dynamic_5a1.sh` e `run_dynamic_5a2.sh`: PASS.
- `bash tests/run_host_tests.sh`: PASS.
- **Non** è stata compilata una nuova PRX PSP né verificato l'effetto in PPSSPP in questo ambiente.

---

## readme-5d2-shared-archetypes

# TF1Effects 5D.2 — Shared Native Archetype Bridge

**Base:** 5D.1, confermata in PPSSPP dall'utente per E - Emergency Call (ID 6672) con custom HERO ID 6831; eredita 5C.0 Rental Persistence, 5B.2 Rituali e 5B.1 Fusioni. **5D.2 è sperimentale finché non verrà provata in PPSSPP.** Tutte le modifiche sono additive al sorgente; non modificare gli archivi di gioco originali.

## Cambiamento architetturale

**Non esiste più la patch puntuale `0xB70CC` di E - Emergency Call.** Invece `src/tf1_archetypes.c` implementa un *unico installer e dispatcher generico*, con 25 piccoli entrypoint C tipizzati `int fn(uint32_t card_id)`, uno per ciascun classificatore. L'installer intercetta **lo stub importato nel modulo `libduel_eng`** corrispondente a ciascun archetipo dichiarato in una carta custom. Tutti gli effetti e gli enumeratori che passano da **quello stesso stub** beneficiano dell'estensione, non solo E - Emergency Call. Altri PRX e chiamate dirette all'EBOOT restano fuori dallo scope; l'installazione di 25 stub non è equivalente a patchare l'intero EBOOT.

1. Scansiona i `cards/*/card.toml` già supportati; chiave `archetypes` **facoltativa** (`assente` oppure `[]` => nessuna appartenenza aggiuntiva); massimo 8 interi distinti per carta.
2. Interi `1..25` = manifest dei classificatori nativi; `26..999` riservati (errore); `1000..65535` = archetipi creati automaticamente nel registro TF1Effects, **senza hook vanilla**.
3. Nel momento dell'installazione, verifica per tutti i 25 stub la corrispondenza `NID → import stub` sulla build EU esatta. Per ogni archetipo effettivamente richiesto verifica anche che lo stub sia già risolto in un `J` MIPS diretto con delay `NOP`, e conserva il target nativo **prima** di scrivere.
4. Verifica **tutti** gli hook richiesti prima di patchare il primo: se uno è mancante, irrisolto, di versione diversa o non raggiungibile come `J`, nessuno viene installato e il comportamento Konami resta invariato. La scrittura dei soli stub coinvolti avviene con interruzioni sospese e invalidazione della D/I cache, con rollback in caso di incoerenza.
5. Ogni entrypoint chiama direttamente il predicato nativo salvato, senza passare attraverso lo stub appena patchato (niente ricorsione). Se il risultato originale è diverso da zero, lo conserva **senza normalizzarlo a 1**. Se il risultato è zero, aggiunge `true` **soltanto se la carta custom valida** dichiara esplicitamente quel preciso archetipo.
6. All'unload del modulo abbandona gli indirizzi del modulo precedente; non scrive in memoria scaricata. Gli archetipi nativi non dichiarati da nessuna carta custom non vengono patchati.

### API

- `tf1_archetypes_has(card_id, archetype_id)`: **solo** appartenenze delle carte custom, sicura prima del caricamento del motore.
- `tf1_archetypes_matches(card_id, archetype_id)`: query unificata, **predicato Konami originale quando collegato** oppure appartenenza custom. Se il modulo non è collegato, non può determinare la membership delle carte vanilla e restituisce soltanto i dati custom. Gli effetti futuri dovranno gestire questa condizione, non interpretarla come un risultato vanilla completo.
- `tf1_archetypes_custom_candidates(archetype_id, out, capacity)`: elenca **solo carte custom registrate**, non attraversa zone del duello.
- `tf1_archetypes_bridge_installed()`: quanti hook import sono stati installati nella sessione.

Nessun ponte a `0x48FAC`: le relazioni LV/Chrysalis sono una meccanica separata, come indicato nell'handoff. Le 19 altre funzioni id-based non sono archetipi e restano intatte.

## Manifest completo degli archetipi

| ID | Nome | EBOOT entry | NID | PRX stub |
|---:|---|---|---|---|
| 1 | Toon | `0x4824C` | `0x84F43A88` | `0xFC180` |
| 2 | Archfiend | `0x482FC` | `0x58223517` | `0xFC188` |
| 3 | Gravekeeper | `0x48430` | `0xAB8CF7CC` | `0xFC190` |
| 4 | Guardian | `0x484BC` | `0xB86A0894` | `0xFC2D8` |
| 5 | Dark Scorpion | `0x48584` | `0xE65115B6` | `0xFC198` |
| 6 | Amazoness | `0x48604` | `0x4DB996F6` | `0xFC1A0` |
| 7 | Ninja | `0x48690` | `0x6EAF1121` | `0xFC1A8` |
| 8 | LV monsters | `0x486EC` | `0x46F3C6A2` | `0xFC1B0` |
| 9 | Elemental HERO | `0x48808` | `0x93517477` | `0xFC2D0` |
| 10 | Elemental HERO subset | `0x48960` | `0xDCCE7AAA` | `0xFC340` |
| 11 | Destiny HERO | `0x489A4` | `0x914562B0` | `0xFC320` |
| 12 | Ojama | `0x48A30` | `0xC2235BFA` | `0xFC2E0` |
| 13 | Batteryman | `0x48AC8` | `0xA8CD2FB9` | `0xFC2C0` |
| 14 | Dark World | `0x48B00` | `0xE1A3F0EA` | `0xFC2C8` |
| 15 | B.E.S. | `0x48B80` | `0x86A6704D` | `0xFC2B8` |
| 16 | Ancient Gear | `0x48BC4` | `0xFE08B1FC` | `0xFC310` |
| 17 | Sphinx | `0x48C38` | `0xFA8128D9` | `0xFC318` |
| 18 | Machina | `0x48C94` | `0x57E56FD3` | `0xFC330` |
| 19 | Harpie | `0x48CD8` | `0xB1BA3637` | `0xFC328` |
| 20 | Roid | `0x48D64` | `0xE7BEDD6E` | `0xFC348` |
| 21 | Vehicroid | `0x48E50` | `0xCDC79758` | `0xFC350` |
| 22 | Chrysalis | `0x48E7C` | `0x556194E7` | `0xFC360` |
| 23 | Neo-Spacian | `0x48E94` | `0xBB4F3954` | `0xFC368` |
| 24 | White Knight | `0x48F0C` | `0xB06082BC` | `0xFC358` |
| 25 | Phantom Beast | `0x48F50` | `0x51B8DDE5` | `0xFC370` |

Fonte degli indirizzi: `TF1_Archetypes_Handoff_MASTER_2026-10-30.md`. I 25 NID e la posizione degli import stub sono stati ricontrollati sul `libduel_eng.prx` EU originale. Gli offset sono relativi all'immagine caricata, **non indirizzi PSP assoluti**. La numerazione resta stabile come nei README 5D.0/5D.1.

## Build Fedora / Docker PSPDEV

Conserva i flag della 5C.0/5D.1; `NATIVE_ARCHETYPES=1` **è obbligatorio** per installare i bridge:

```sh
make clean && make ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

La patch modifica **la PRX generata**. Non sostituire i TOML, le GIM delle carte custom (`6830`, `6831`, `6832`) né `custom_unlocks.dat`; esegui il backup della PRX 5D.1 confermata.

## Test iniziale PPSSPP

A) Con `cards/6831/card.toml` che contiene `archetypes = [9]`, avvia PPSSPP **da zero**, non da save state, e usa **E - Emergency Call 6672**. La 6831 dovrebbe comparire nell'elenco e andare in mano come nella 5D.1.

B) Prova altri effetti originali che consultano il medesimo classificatore HERO e che hanno le stesse condizioni di gioco. Non ogni effetto HERO garantisce ricerca nel Deck: i chiamanti hanno semantiche diverse.

C) Per la doppia appartenenza puoi usare su una carta custom `archetypes = [9, 11, 1001]`: deve essere riconosciuta dai due classificatori nativi e dal registry custom, senza inclusioni implicite. Verifica prima che le carte effettivamente caricate contengano queste dichiarazioni.

D) Ripeti con chiave assente e con `archetypes = []`: **nessun hook per quell'archetipo** se nessun'altra carta lo dichiara. Controlla che le carte vanilla restino eleggibili, che Fusioni/Rituali funzionino e che Affitto persista dopo riavvio.

Log:

```sh
grep -inE '5D2 native|5D2 NID|5D2 unresolved|native Fusion/Ritual|custom rental unlocks' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

Atteso con una sola famiglia HERO custom: `5D2 native archetype bridge installed=1`, `5D2 native id=9 ...`, `5D2 native archetype status=0 hooks=1`. Se status negativo (`-3` NID, `-4` opcode/delay non sicuri, `-5` target non valido, `-6` segmento/indirizzo hook, `-7/-8` modifica o validazione fallita), **il codice lascia i classificatori originali inalterati**. L'installer non considera un codice di successo prova di evocazione/ricerca: serve il test vero nel gioco.

## Test eseguiti

- `tests/run_archetypes_5d2.sh /path/to/original/libduel_eng.prx`: parser facoltativo, classi native+custom, NID 25/25 nel PRX, preflight negativa atomica, due hook attivi, fallback vanilla e prova di matching custom: PASS su Linux.
- `bash tests/run_host_tests.sh`: PASS.
- `tests/run_native_recipes.sh original/libduel_eng.prx`, `tests/run_rental_persist.sh`, `tests/run_dynamic_5a1.sh`, `tests/run_dynamic_5a2.sh`: PASS.
- Compilazione dell'unità `src/tf1_archetypes.c` per MIPS32/ELF con Clang e intestazioni SDK simulate: PASS. **Non equivale al link della PRX PSP.**
- **PSPDEV/PPSSPP non disponibili in questo ambiente**: la PRX completa e il comportamento in gioco **non** sono verificati; utilizzare prima come release sperimentale e conservare la 5D.1.

---

## readme-5d3-symbolic-toml

# TF1Effects — 5D.3: TOML v2 symbolic metadata (experimental)

Based on **5D.2 Shared Native Archetypes**. This release changes the authoring schema,
**not** the packed Konami CARD_Prop representation, the existing Fusion/Ritual tables,
Rental persistence or the shared native archetype bridge. It has **no v1 TOML
compatibility**. **PPSSPP runtime testing remains required**; host tests have been run.

## Copy/paste example

```toml
schema_version = 2
id = 6831
name = "Bastian Swa"
description = "A \"legendary\" dragon.\nIts power is infinite."
password = "33333333"
restriction = "unlimited"
archetypes = ["elemental_hero", "shadow_dragon"]
tags = ["fusion_material"]

[properties]
kind = "normal"
attribute = "fire"
type = "dragon"
level = 4
icon = "normal"
rarity = 0
atk = 1000
def = 1200
```

The `archetypes` key is optional: omit it or set `archetypes = []` for
**no additional archetype memberships**. Each custom archetype uses a canonical
lowercase snake_case name (ASCII, <=63 characters) and a deterministic,
domain-separated FNV-1a 64-bit key. Native names are resolved by a fixed
25-entry catalog; the runtime hook for a native archetype is installed only if
at least one loaded custom card declares it. Unknown valid names are accepted
as custom archetypes, and hash collisions are rejected when publishing cards.
Key values are internal, not manually assigned in the TOML or saved on disk.

`description` supports TOML basic-string escapes `\"`, `\\`, `\n`, `\t`,
`\r`, `\b`, `\f` and actual multiline content:

```toml
description = """
This monster says "Hello!"
First line of ability.
Second line of ability.
"""
```

Sample for the currently tested custom card 6831: `examples/5D3_symbolic_6831/card.toml` (metadata only; keep your existing GIM assets).

The initial newline directly after `"""` is removed as in TOML. Descriptions
are decoded exactly once during load; their UTF-8 bytes are converted to
UTF-16LE by the existing CardInfo overlay. Maximum decoded description size
is 2047 bytes, name 127 bytes, and each `card.toml` file 8192 bytes. This is a
strict **supported TOML subset**, not a general TOML parser (e.g. TOML Unicode
`\uXXXX` escapes and multiline backslash folding are not currently supported).
An invalid escape rejects the whole card instead of silently corrupting text.

## Symbolic fields: exact canonical values

`[properties].kind`:

| Native value | TOML | Native value | TOML |
|---:|---|---:|---|
| 0 | `normal` | 1 | `effect` |
| 2 | `fusion` | 3 | `fusion_effect` |
| 4 | `ritual` | 5 | `ritual_effect` |
| 6 | `toon` | 7 | `spirit` |
| 8 | `union` | 9 | `token` |
| 13 | `spell` | 14 | `trap` |

`attribute` (monsters): `none`, `light`, `dark`, `water`, `fire`, `earth`,
`wind`, `divine`. Internal `spell`/`trap` sentinels also have names but
attribute should not be set in Spell/Trap TOMLs.

`type` (monsters): `none`, `dragon`, `zombie`, `fiend`, `pyro`,
`sea_serpent`, `rock`, `machine`, `fish`, `dinosaur`, `insect`, `beast`,
`beast_warrior`, `plant`, `aqua`, `warrior`, `winged_beast`, `fairy`,
`spellcaster`, `thunder`, `reptile`, `divine_beast`.
Internal `spell`, `trap`, `ticket` sentinels are mapped, but should not be
used as monster types for ordinary cards.

`icon`: `normal`, `counter`, `field`, `equip`, `continuous`, `quick_play`,
`ritual`. Spell/Trap icons affect native game rules and timing; not just looks.

`restriction`: `unlimited`, `limited`, `semi_limited`, `forbidden` (already
symbolic in 5D.2). `tags`: unchanged string array. Numeric quantities (`id`,
`level`, `atk`, `def`, `rarity`, `required_level`, ritual `spell`) remain numeric.
The original binary values are listed here for diagnostic reference only:
**numeric kind/attribute/type/icon values are not accepted** in TOML v2.

## Native archetype catalog (canonical slugs)

| ID internal | Canonical TOML name | ID internal | Canonical TOML name |
|---:|---|---:|---|
| 1 | `toon` | 2 | `archfiend` |
| 3 | `gravekeeper` | 4 | `guardian` |
| 5 | `dark_scorpion` | 6 | `amazoness` |
| 7 | `ninja` | 8 | `lv` |
| 9 | `elemental_hero` | 10 | `elemental_hero_subset` |
| 11 | `destiny_hero` | 12 | `ojama` |
| 13 | `batteryman` | 14 | `dark_world` |
| 15 | `b_e_s` | 16 | `ancient_gear` |
| 17 | `sphinx` | 18 | `machina` |
| 19 | `harpie` | 20 | `roid` |
| 21 | `vehicroid` | 22 | `chrysalis` |
| 23 | `neo_spacian` | 24 | `white_knight` |
| 25 | `phantom_beast` | — | — |

The numeric IDs above are **private internal classifier indices**, not TOML
input. The 5D.2 shared PRX stub bridge is retained. Effects in other modules
may require independent hooks; do not assume unlimited runtime coverage.

## Fusion material syntax in THIS release

Numeric materials remain **specific card IDs** (>=21), e.g. `[6105,6106]`.
A native monster Type selector can now be written as a string, e.g.:

```toml
[[fusion.recipes]]
materials = [6105, "type:warrior"]
```

`"type:<monster_type>"` currently supports original vanilla selectors 1..20
(`dragon`..`reptile`). It compiles into the same native 16-bit table already
supported by 5B.1, without any change to the Fusion engine.

**Important: `"archetype:elemental_hero"` and custom archetype fusion
materials are NOT implemented by this release.** They are deliberately
rejected until the Fusion eligibility/selection hooks are verified in-game.
An archetype declared on the card itself (`archetypes = [...]`) works as metadata
and uses the existing 5D.2 bridge; it does *not* automatically become a fusion
material selector.

## Installation and tests

- Update ALL `cards/<id>/card.toml` files manually to `schema_version = 2`.
  This package intentionally does not parse or migrate v1 at runtime.
- Keep custom `cardh.gim`, `cardm.gim`, `thumbnail.gim`, and
  `custom_unlocks.dat` in place.
- Recompile with the 5D.2 build flags: `DYNAMIC_CARDS=1`,
  `NATIVE_RECIPES=1`, `RENTAL_PERSIST=1`, `NATIVE_ARCHETYPES=1`, etc.
  See `README_5D2_SHARED_ARCHETYPES.md` for the full prior build recipe.
- Test host parser: `./tests/run_toml_v2.sh`.
- Test shared native bridge: `./tests/run_archetypes_5d2.sh`.
- Test dynamic overlay: `./tests/run_dynamic_5a2.sh`.

This release retains the previous PSP PRX build workflow, but no PPSSPP
runtime test or full PSPDEV PRX build is claimed here. Keep the confirmed
5D.1 (and 5C.0) as fallback until the 5D.2/5D.3 changes are tested on PSP.

---

## readme-5f0-1-psp-heap-fix

# 5F.0.1 — PSP newlib heap cap (runtime startup fix)

## Diagnosis from PPSSPP log

The user log repeatedly reports `failed to allocate 12781056 (00c30600) bytes of contiguous memory` and `0x800200d9` while loading an original disc module. The block map contains `heap_block` at `0936e800..0dc2fc00` (0x048c1400 bytes, around 72.8 MiB), allocated directly after `ELF/TF1Effects` before the game can load the next ELF.

The Lua memory budget was capped at 1 MiB, but `bounded_alloc()` was backed by `realloc/free`. On PSP, the default newlib malloc heap can reserve most available user RAM on first allocation, independently of the Lua budget. The previous card database overlay explicitly avoided this behavior with `sceKernelAllocPartitionMemory`.

## Minimal fix

For `TF1_LUA_ENGINE` only, `src/main.c` now declares `PSP_HEAP_SIZE_KB(2048)` using PSPDEV's official macro (`sce_newlib_heap_kb_size`), leaving room for the original game modules. The old 5D.3 build with `LUA_ENGINE=0` has no change. This is a cap on newlib's entire plugin heap (2 MiB), not a cap on other PSP processes, and is distinct from Lua's 1 MiB tracking.

Worker startup logs free/max-contiguous user RAM before and after Lua initialization. Build with the same flags as 5F.0; replace only TF1Effects.prx and keep existing custom card.toml, GIMs, and Lua script. Do not restore effect.prx.

## Important limitation

Host tests don't exercise PSPDEV's newlib allocator or PPSSPP. This source change is grounded in the log and PSPDEV's documented macro, but PSPDEV compilation and a fresh PPSSPP boot still need verification. If `heap_block` remains huge, verify the installed PRX is the new build and inspect newlib initialization. Do not change `PADDING_SIZE` or game memory configuration as a substitute for this fix.

---

## readme-5f0-lua-engine

# TF1Effects 5F.0 — Resident Lua Engine (experimental, 2026-11-01)

## Scope and baseline

Forked from the user-confirmed working **5D.3 Symbolic TOML v2**, **not** the experimental 5E effect-loader branch. `LUA_ENGINE=0` retains the 5D.3 execution path. `LUA_ENGINE=1` links **one Lua 5.4.9 interpreter into TF1Effects.prx** and loads any `cards/<ID>/effect.lua` belonging to a validated, discovered TOML card.

This milestone **does not hook or activate custom effects**, and **does not implement Fusion Summon triggers**, targeting or returning to hand. The example `on_fusion_summoned` function is parsed/stored but NOT invoked. No `effect.prx` is loaded or supported by the 5F.0 path. Observer functions `on_duel_start(event)` and `on_duel_end(event)` execute only on the plugin worker, never inside the duel engine.

## Reproducible vendoring

On Fedora with internet access, `make lua-setup` downloads the official Lua 5.4.9 source once and verifies SHA-256 `2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6`. Files are placed in `vendor/lua54/` and statically compiled by PSPDEV; no Lua installation is required on the PSP. For an offline build, put the exact `https://www.lua.org/ftp/lua-5.4.9.tar.gz` at `vendor/lua-5.4.9.tar.gz`, then run `make lua-setup`.

Upstream: https://www.lua.org/ftp/ (MIT License, https://www.lua.org/license.html). Source files are **not** embedded in this ZIP; the checksum-verified fetch is required once. The host unit integration test uses the official vendored Lua sources if present; without vendored sources it can fall back to the system liblua5.4.so.0 (not a substitute for a PSP build).

## Build with the original proven 5D.3 flags

One-line commands from the project root:

```
make lua-host-test
make LUA_ENGINE=1 ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

`make ... package` automatically runs `lua-setup` before Docker PSPDEV. If you have any stale `.o` from older builds, `make clean` first; the build configuration stamp already detects flag changes. **This repository has not been compiled with PSPDEV or run in PPSSPP in the author's environment.**

Copy **only** `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx` to the installed plugin and the sample script `examples/5F0_6830/effect.lua` to the pre-existing `cards/6830/effect.lua`. Do **not** copy any bundled `card.toml` or GIM files over the user's own cards. Keep a copy of the known-good 5D.3 PRX. For this version, move aside or disable `cards/6830/effect.prx` to avoid confusion (the 5F.0 plugin itself never loads it).

## Lua script contract (5F.0)

```
-- cards/6830/effect.lua
return { card_id = 6830, on_fusion_summoned = function(event) return false end }
```

Lua source code must return a table containing `card_id` equal to its TOML folder ID. Optional `on_fusion_summoned` must be a function; it is **stored only, not dispatched** until a later milestone. Optional `on_duel_start(event)` and `on_duel_end(event)` run on the plugin worker, with `event.generation` and `event.card_id` (no native pointers). Their failures disable callbacks for that script for the rest of the game session. Files must be nonempty and at most 16 KiB. Only validated TOML IDs are scanned; an `effect.lua` in a folder without valid `card.toml` is ignored.

Per-script environment exposes `tf1.card_id`, `tf1.log(string)`, selected base functions, and math/string/table/utf8. No `os`, `io`, `debug`, `package`, `require`, `loadfile` or `dofile`. `luaL_loadbufferx` uses text-only (`"t"`) mode. The plugin worker runs the interpreter, never native MIPS duel callbacks. Global VM heap is capped at 1 MiB; initial chunk execution and each lifecycle observer have separate budgets of 200,000 Lua VM instructions. Errors disable only the affected script. Script C API pointer addresses are never exposed. VM persists across duels.

This is a constrained authoring API, not a security boundary against adversarial native code. The interpreter runs only on the worker; lifecycle observers are allowed, but native duel effect triggers are not dispatched.

## Expected PSP log

```
[TF1M] 5F0 vm ready lua=Lua 5.4 heap=1048576 bytes
[TF1M] 5F0 lua: Sparking Wingman Lua manifest parsed
[TF1M] 5F0 card=6830 lua loaded size=...
[TF1M] 5F0 duel begin gen=1 text=... scripts=1
[TF1M] 5F0 duel end gen=1 text=...
[TF1M] 5F0 duel begin gen=2 text=... scripts=1
```

`gen` increases across duels within the same game session. Memory addresses may differ. Missing script is not an error. Script error prints one bounded line and leaves the rest of the mod running.

For testing, start PPSSPP **from a cold launch**, open three duels in the same emulator session, exit each normally, and inspect:

```
grep -inE '5F0|duel LOADED|duel unloaded|hook install=|Invalid memory|Exception|Fatal' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -140
```

If duels hang, restore the known-good 5D.3 PRX and retain the complete log. **Do not use this build to test an effect's gameplay**: it deliberately has no effect dispatch yet.

## Validated here

- `python3 tests/test_5f0_lua.py`: builds the actual engine C code against host Lua 5.4 runtime and verifies valid manifest, invalid manifest, sandbox, duplicate IDs, infinite-loop budgets (load and observer), OOM budget, syntax error, VM restart and 3 duel lifecycle generations.
- Focused 5D.3 regressions: `run_dynamic_5a1.sh`, `run_dynamic_5a2.sh`, `run_archetypes_5d2.sh`, `run_rental_persist.sh`, `run_toml_v2.sh` passed.
- Full `tests/run_host_tests.sh` has a lengthy supplemental tail and was stopped by the tool timeout after reporting `all host tests: OK`; **do not claim a full suite pass**.
- No official Lua 5.4.9 upstream source tarball can be fetched from the analysis environment (outbound DNS unavailable). The PSP build's vendoring step and the resulting PSP PRX remain **unverified**.

Next milestone: `5F.1` exposes a limited native C API to Lua, followed by `5F.2` native effect callback bridge after lifecycle stability is proven in PPSSPP.

---

## readme-5f1-safe-lua-bridge

# TF1Effects 5F.1 — Worker-only Lua bridge (experimental, 2026-11-01)

## Baseline and the actual scope

This branch is a minimal additive change **on the PSP-verified 5F.0.1 heap-capped Lua build**, NOT on 5E dynamic-effect-loader experiments. The user successfully launched TF1 and three consecutive duels with 5F.0.1. Keep the working 5F.0.1 TF1Effects.prx backed up. All custom TOML, GIM, native Fusion/Ritual paths and the `PSP_HEAP_SIZE_KB(2048)` setting remain in place.

**NO native effect callbacks are registered by 5F.1.** No new MIPS hook or target-selection logic was added. The `on_fusion_summoned` Lua callback is not called by the PSP game in 5F.1. `tf1_lua_observe_fusion()` is an explicitly worker-only, C-to-Lua entry point that is exercised by host integration tests; wiring it to verified native events is future 5F.2 work. It returns *intent* (boolean), not a gameplay action. Do not use it from MIPS hook callbacks.

## New Lua features

Each loaded card gets `tf1.bridge_version=1`, `tf1.card_id`, `tf1.log(string)`, `tf1.duel_active()` and `tf1.duel_generation()`. These expose scalars only, never native pointers, MIPS addresses, function pointers, engine objects or mutable game state.

`on_duel_start(event)` and `on_duel_end(event)` run on the existing plugin worker, with `event.card_id`, `event.generation`, and `event.kind` set to `on_duel_start`/`on_duel_end`. At start, `tf1.duel_active()` is true; at end it is false (before calling the end observer). Script tables remain resident in the same Lua VM across duels.

The next-stage C `tf1_lua_observe_fusion(card_id, controller)` (called only by host tests so far) validates `controller` as 0 or 1, requires a live duel, and invokes the matching script's `on_fusion_summoned(event)` with `event.kind='fusion_summoned'`, `event.card_id`, `event.generation`, `event.controller`. This callback MUST return a boolean. It is a request/decision only. It does not select a target, return cards to hand, or cause in-game changes.

Budgeted execution, 1 MiB Lua VM allocator, 2 MiB PSP newlib heap, maximum script size (16 KiB) and maximum 24 scripts are retained. Script errors and wrong return types disable only that script. The `io`, `os`, `package`, `debug` and loader functions remain unavailable to card scripts.

## Startup diagnostic improvement

The 5F.0.1 PPSSPP grep showed the VM initialized and loaded duel modules, but the attached filtered log **did not prove** that `cards/6830/effect.lua` loaded. In 5F.1 the worker always prints:

```
[TF1M] 5F1 vm ready lua=Lua 5.4 heap=1048576 bridge=1
[TF1M] 5F1 script scan discovered=... loaded=... missing=... errors=...
```

If no script is loaded it prints a WARNING. Successful sample manifest displays `5F1 card=6830 lua loaded size=...` and `5F1 lua: 6830 script loaded; bridge v1`.

## Compiling and installing

From project root, run:

```
make lua-bridge-host-test
make LUA_ENGINE=1 ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

This process downloads the SHA-256-pinned official Lua 5.4.9 source if not already present. Compile through your local Docker PSPDEV image; PSPDEV compilation was not available in the preparation environment. Do not add `ACTIVE_NEW_CARD_IDS=6830`; the TOML card is discovered dynamically. The main plugin only, not individual card PRXs, is compiled.

Close PPSSPP and back up the working `TF1Effects.prx` before installing the newly generated `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx`. **Do not replace your customized `cards/6830/card.toml` or GIM files**. To install the 5F.1 example, copy `examples/5F1_6830/effect.lua` to `~/.var/app/org.ppsspp.PPSSPP/PSP/PLUGINS/TF1Effects/cards/6830/effect.lua`. Individual `cards/6830/effect.prx` is NOT loaded by this branch and should remain disabled.

Before launching duels, confirm a fresh log shows `script scan ... loaded=1` (or greater) and a `card=6830 lua loaded` line. If the script is missing, the game will still run but you are not testing Lua script callbacks.

Run 3 sequential duels in one PPSSPP session and use:

```
grep -inE '5F1|duel LOADED|duel unloaded|hook install=|MEMBLOCK_ALLOC_FAILED|Invalid memory|Exception|Fatal' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -150
```

Expect `on_duel_start OK gen=1..3` and `on_duel_end OK gen=1..3`, and the sample's `6830 duel start/end #1..3` log entries. This proves lifecycle callback dispatch only, not that the Fusion effect is implemented.

## Tests and verification level

- `python3 tests/test_5f1_bridge.py`: **PASS** (real `src/tf1_lua_engine.c` compiled and run with host Lua 5.4). Covers 3 duels, scalar API, event payloads, positive/negative boolean, wrong type, infinite loop, isolation, invalid state, missing ID.
- `python3 tests/test_5f0_lua.py`: **PASS** (existing engine regression).
- Focused 5D.3 regression scripts: `run_dynamic_5a1.sh`, `run_dynamic_5a2.sh`, `run_archetypes_5d2.sh`, `run_rental_persist.sh`, `run_toml_v2.sh`: **PASS** (some pre-existing host warnings).
- PSPDEV PRX compilation and PPSSPP runtime of **this** new 5F.1 version: **not yet verified**.

## Next technical milestone

5F.2 should capture the game's real Fusion Summon event using a **single resident C callback/trampoline**, translate engine handles to scalar IDs, and queue a bounded event for the Lua worker (NOT invoke Lua inside the native callback). It must validate module UID/generation at every duel, handle unload/reset and queue overflow, and keep game effects disabled until event observation is proven. Native targeting and return-to-hand follow after a stable 3-duel observation. Do not infer native event structure from Lua alone.

---

## readme-5g10-0-custom-bounce

# TF1Effects 5G.10.0 — Custom monster Lua native bounce probe

**Status: host-validated, NOT tested in PPSSPP. Experimental.**

This build extends the 5G.9.1 pre-Lua-CardInfo baseline with one bounded,
validated Lua action: `ctx:return_to_hand(ctx.targets[1])`. It uses the
**existing** `effect_return_to_hand()` audited native primitive, `slot4`
CardRef identity verification and the same Lua worker mailbox as `destroy`.
There is **no** new free-form PSP pointer access or per-card C code. The
operation fails closed on a stale target, a forged Lua target, or any
native rejection. Existing 4348/4349 Lua effects are unchanged.

## Card 6830 test

Keep the user-confirmed Fusion+HERO TOML and all three external GIMs in
`PSP/PLUGINS/TF1Effects/cards/6830/` and copy
`examples/5G10_6830/effect.lua` to that installed directory.

**Not a fully implemented Fusion Summon effect**. The 5G.9 native group
routing maps custom Fusion Effect monsters to group 3, with no confirmed
Fusion-Summon automatic trigger. `on_fusion_summoned` is only a Lua observer
and is NOT wired to the engine event, so do not include it or claim it
works. Further, the available selector enumerates **monsters only**, not
Spells/Traps. This sample returns a selected **monster** to its owner's
hand when the game makes its group-3 effect available. Whether group 3
allows this on a custom Fusion is a PPSSPP-only runtime test.

If the duel hangs with `effect.lua`, rename ONLY
`cards/6830/effect.lua` to `effect.lua.disabled` and restart PPSSPP;
the proven 5G.9.1 CardInfo/graphics/Fusion/HERO path should return.

## Building and deploying

In this source directory: `make all` (Docker/pspdev required).
Install the newly built `build/TF1Effects.prx` to the PPSSPP plugin folder,
then copy the example Lua file into the installed `cards/6830` folder.
Merely putting the script in the original 5G.9.1 build will not provide
`ctx:return_to_hand`: that runtime bridge predates this extension.

For PPSSPP logs, capture `5F1 card=6830 lua loaded`, `5G5 runtime READY
card=6830 group=3`, `registry groups`, `[5H] NEW-PATCH`, and slot1/4
traces. Running `make batch-check` performs host regression tests; PSP
building and game behavior are not verified in this environment.

---

## readme-5g10-10-summon-route-reverse

# TF1Effects 5G10.10 — Summon Route Reverse/Probe (diagnostic, not semantic dispatch)

## Why this version exists

The PPSSPP-confirmed 5G10.9 script:

```lua
return effect {
    card_id = 6830,
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.card == ctx.self
    end,
    resolve = function(ctx) ctx:gain_lp(1000) end
}
```

currently gives +1000 LP for a successful Fusion Summon but **not** for a tested revival. The **intended** authoring contract is different: `on="monster_summoned"` with `event.card==ctx.self` should also react to revivals, while `summon_type(event,"fusion")` should narrow it to Fusion. Thus the current Group-1 adapter is a restricted, incomplete implementation of the desired event. Do **not** claim it is a generic summon event merely because it is named that way.

## What the source-level reverse engineering established

1. In `src/tf1_lua_engine.c`, the `on` parser currently accepts only `fusion_effect` cards in a known Group-1 path. The DSL name is general but the producer is not.
2. In `src/tf1_fusion_trigger_probe.c`, feasibility and resolve are filtered using `((source_event >> 6) & 0x3f) == 8`. This is a native event code, **not** a verified method-of-Summoning value.
3. `event.card` is built by aliasing the same Lua userdata as `ctx.self`; the adapter does not yet supply a separately identified event subject. The `==` test is validated only for the known self path.
4. An existing observer source (`src/tf1_fusion_observer.c`) already catalogs **259 original EU direct JAL sites** to five shared native routines. The catalog was built against the EU original `libduel_eng.prx` hash `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91` and has an optional audit script. **This archive does not include the game module**, so the original binary was not newly re-audited here.
5. Previous source-based analysis picked four particularly informative, byte-signature-checked callsites. They are **checkpoints**, not proven successful summon notifications:

| Stage | Offset | Original callee | Candidate purpose (from prior analysis) |
|---|---|---|---|
| 1 | `0xA1934` | `0x21BE4` | Polymerization-style native request |
| 3 | `0x200A0` | `0x49E40` | Special-summon-related eligibility check |
| 4 | `0x49EA8` | `0x49BB0` | Build effect context |
| 5 | `0x4E108` | `0x4DE54` | Advance context queue |

The callsite observations occur *before* original callees run, so no return status / successful-summon assertion is possible. An absent hit at a particular callsite does not show that no native summon occurred: other callsites exist. This is a targeted comparison experiment.

## Changes in 5G10.10

- With `FUSION_OBSERVER=1 SUMMON_ROUTE_PROBE=1` (defaults for this diagnostic ZIP), only the **four** rows above are validated, hooked and sampled, NOT all 259. Their original JAL and delay slot must match, or installation fails without partial hooking. Their wrappers preserve the original registers/HI/LO and tail-jump to the native callee.
- Logs use `[TF1ROUTE]`, two decimal fields per line for PPSSPP printf compatibility. Each observed record has a `seq`, a `stage`, a `site` (decimal native text offset), a `generation` and a register snapshot. Registers and offsets **are raw values**; not Summon types, players, identities, or success flags. `dropped` in summaries reports bounded queue overflow; samples after the first 64 per stage are one in eight.
- No Lua event delivery, source identity, method detection, Group 1 registration, chain handling, or card metadata is changed. In particular, this version **does not** fix the generic `monster_summoned` semantics yet; its purpose is to gather the evidence required for a correct fix.
- To restore the previous observer-free hook configuration without modifying the game-facing Lua, build with `make all FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0`.

## Build and PPSSPP test (same duel; important four snapshots)

```sh
make test-summon-route
make batch-check
make all
```

Save your installed PRX backup, install the built `build/TF1Effects.prx`, and fully restart PPSSPP. Leave the current 6830 `effect.lua`, TOML, and GIMs unchanged. Start a new duel, confirm `[TF1ROUTE] install=0 active_sites=4` and `[TF1TRIG] gate install=0` in the debug log. If either install fails (nonzero) or PPSSPP freezes, restore your previous known-good 5G10.9 PRX and report the log; do not interpret traces from an unsupported hook signature.

In the same duel do exactly this:

1. BEFORE using Polymerization, run `tools/snapshot_summon_route.sh before`.
2. Fusion Summon 6830 via Polymerization; verify +1000 LP; run `tools/snapshot_summon_route.sh fusion`.
3. Send 6830 to the graveyard WITHOUT reviving it yet; run `tools/snapshot_summon_route.sh graveyard`.
4. Revive the previously Fusion Summoned 6830 with Monster Reborn; verify no +1000 LP under the existing restricted adapter; run `tools/snapshot_summon_route.sh reborn`.
5. Compare: `python3 tools/compare_summon_routes.py before.log fusion.log graveyard.log reborn.log`.

`tools/snapshot_summon_route.sh` reads only the current byte-size prefix of PPSSPP's live debug log and writes a cumulative filtered file in the current directory. Leave PPSSPP running and allow a second or two for worker logging before every snapshot. Do not rotate or truncate PPSSPP's log between snapshots.

**Send all four logs and the comparator output**, and note any other summoning action (e.g. Sparkcreting) between captures. These snapshots will show whether any of the four *selected* native routes appears during revival and whether it coincides with the Group-1 callback. They cannot yet prove event kind or recover the physical identity of the revived card; those require subsequent investigation of the original native event producer and its verified data structures.

## Source verification

- `make test-summon-route`: four-site scope, original JAL / delay-slot signature tests and timeline parser.
- `make batch-check`: previous Lua / native infrastructure regressions.
- Optional original binary audit, if the exact EU original PRX is available **locally**: `python3 tests/test_tf1_fusion_observer_original.py /path/to/libduel_eng.prx`.

This package contains no copyrighted Konami binary. Neither target PSPDEV compilation nor PPSSPP runtime testing was possible in the build container.

---

## readme-5g10-1-compiler-warnings

# 5G.10.1 — Warning hygiene (PSPDEV)

**Base:** 5G.10.0 Custom Bounce, confermata in PPSSPP per la carta TOML 6830 con effetto Lua `return_to_hand`.

Questa revisione corregge **gli 11 warning effettivamente presenti nel log di compilazione fornito dall'utente** senza cambiare il comportamento degli effetti Lua, degli hook grafici, di CardInfo, della ricetta Fusione, dell'archetipo o delle opzioni di compilazione. Non disabilita `-Wall`, `-Wstrict-aliasing` o altri diagnostici.

Correzioni:

- `src/main.c`: conversione esplicita a `unsigned int` degli elementi `g_tf1_custom_group_count[]` per i quattro `%u` di `sceKernelPrintf`. Il tipo `uint32_t` del PSPDEV dell'utente è `unsigned long`, mentre `%u` vuole `unsigned int`. I contatori sono a 32 bit, quindi la conversione non perde valori.
- `vendor/pspmodbase/injector.h`: `LOWORD` e `HIWORD` ora copiano i 32 bit raw con `memcpy`. La precedente lettura come `uint32_t*` di un oggetto `float` violava strict aliasing. Il bit pattern di IEEE 754 rimane identico e le macro accettano ancora anche gli interi (`int32_t`).
- `vendor/pspmodbase/injector.c`: `va_start(ap, at)` al posto di `va_start(ap, instrCount)` perché `at` è l'ultimo parametro nominato in `MakeInline(size_t instrCount, uintptr_t at, ...)`. Correzione di potenziale comportamento indefinito; **vale la pena riprovare gli hook su PPSSPP**, anche se il comportamento dell'effetto 6830 non dipende direttamente da MakeInline.
- `vendor/pspmodbase/injector.c`: rimossa `instr_len` mai usata in `MakeInlineLI`.

Test aggiunto: `python3 tests/test_5g10_1_compiler_warnings.py`, che compila con `-O2 -Wall -Wextra -Werror -Wstrict-aliasing=2`, verifica i bit di float e interi e controlla le correzioni testuali; incluso in `make batch-check`.

**Verifica su Fedora + PSPDEV:** `make all` deve completarsi senza questi 11 warning; il compilatore `psp-gcc` non è disponibile nell'ambiente di generazione del pacchetto, quindi i risultati della build PSP e del runtime restano da verificare dall'utente.

**Installazione:** sostituire il progetto con questo ZIP, eseguire `make all`, quindi installare il nuovo `build/TF1Effects.prx` nel plugin PPSSPP. Conservare in `PSP/PLUGINS/TF1Effects/cards/` i TOML, i GIM e gli `effect.lua` della configurazione funzionante; il `make all` del progetto crea un release tree ma NON installa automaticamente l'archivio dell'utente.

**Prossima milestone (non implementata):** collegare evento reale di Evocazione tramite Fusione al Lua 6830 e limitare l'attivazione coerentemente con il testo della carta; quindi allargare la selezione a Magie e Trappole, oggi non incluse da `ctx:monsters("both")`.

---

## readme-5g10-20-native-predicate-ab

# TF1Effects 5G10.20 — Native Predicate A/B (research experiment)

**Base:** verified 5G10.10 source. **Scope:** ONLY the custom Card ID match in the original `libduel_eng.prx` Electrum comparator. **No changed Lua semantics.** The vanilla Electrum branch and all unrelated cards retain exactly the original native branch. This is not a general `monster_summoned` implementation.

## Hypothesis

At offset `0x1FD74`, the plugin already recognizes eligible custom Fusion Effect cards (e.g. 6830). Previously the custom match always re-entered the original Electrum predicate at `0x1FEFC`, which checks `u16(0x10D0A8)&1`.

- **A (FUSION_AB_VARIANT=0)**: original custom target `0x1FEFC` (Electrum's native bit gate).
- **B (FUSION_AB_VARIANT=1)**: for custom matches *only*, target native `0x1FE9C`: sets `$v1=1` and branches to the **same** later gate at `0x1FF1C`.

The B variant bypasses ONE native local predicate only. It DOES NOT cause the engine to visit this catalog after every Summon, bypass preceding `0xE0B38` or subsequent gates, alter code `0x08`, inject a new event, or classify the summon method.

The code changes only `g_tf1_ftp_match_pc`; trampoline preservation, registration, condition checks, resolve and every native non-match fallthrough remain as in 5G10.10. This is a potentially behavior-changing experiment for a custom card. Preserve your PPSSPP save and original plugin. Perform it on a disposable duel.

## Host verification (no PSPDEV needed)

```
make test-summon-ab
```

When you have the **original EU `libduel_eng.prx`** available, stronger verification:

```
make test-summon-ab ORIGINAL_DUEL_PRX=/path/to/gmodule/libduel_eng.prx
```

The native check verifies SHA256, the original Electrum branch and both native entrypoints. Host tests cover target selection for both A and B. A full PSPDEV build / PPSSPP runtime test has not been run here.

## Build and test A, then B

Keep your existing `cards/6830` and `effect.lua` **unchanged**. Both variants need the same eligible 6830 Lua plan; otherwise the gate isn't installed. `make probe` cleans before building, preventing the B variant from accidentally reusing A object files. The normal 5G10.10 observer is disabled solely to minimize log noise; the A/B comparison uses the existing `[TF1TRIG]`, `[TF1ORIGIN]` and `[TF1EVT]` logs.

**Variant A**:

```
make probe FUSION_AB_VARIANT=0 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0
```

Install `build/TF1Effects_UNIFIED_PROBE.prx` to PPSSPP's `PSP/PLUGINS/TF1Effects/TF1Effects.prx` in the existing plugin install. Restart PPSSPP completely. Confirm:

```
[TF1AB] variant=0 target_offset=130812
```

During one duel: take a snapshot before Fusion; Fusion Summon the same card 6830 and snapshot; send it to GY and revive with Monster Reborn, then snapshot:

```
bash tools/snapshot_5g10_20_ab.sh A_before
bash tools/snapshot_5g10_20_ab.sh A_fusion
bash tools/snapshot_5g10_20_ab.sh A_reborn
```

**Variant B**: close PPSSPP entirely, preserve/save the A log snapshots, install the next build, restart, repeat an equivalent duel (ideally the same save state or same scripted sequence):

```
make probe FUSION_AB_VARIANT=1 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0
```

Confirm:

```
[TF1AB] variant=1 target_offset=130716
```

Then:

```
bash tools/snapshot_5g10_20_ab.sh B_before
bash tools/snapshot_5g10_20_ab.sh B_fusion
bash tools/snapshot_5g10_20_ab.sh B_reborn
```

**Compare:**

```
python3 tools/compare_5g10_20_ab.py A_before.log A_fusion.log A_reborn.log B_before.log B_fusion.log B_reborn.log
```

Use a single game session *per variant*; counters reset on PRX reload. Avoid unrelated Summons between snapshots and explicitly record whether 6830 gained LP on each Summon. The checker reports differences between cumulative counters, not raw totals. The `[TF1ORIGIN]` records are candidate lookup events **not proof of a completed Summon**.

## Interpreting the A/B result

- **B reaches the comparator after Reborn, A reaches comparator but only B reaches Group 1 callback:** the original Electrum bit predicate was decisive for this case.
- **Neither variant reaches the comparator for Reborn:** the native caller never visited this selector; relaxing the predicate cannot help and another producer must be mapped.
- **B reaches comparator but not Group 1 callback:** a subsequent native feasibility/context gate blocks the request; inspect `0x1FF1C → 0x200A0 → 0x49E40`.
- **Both variants reach Group 1 callbacks on Reborn:** the source of earlier no-LP behavior lies later, potentially in effect processing/other conditions; do not automatically infer a native Fusion classification.
- **Unexpected activations or other regressions:** restore the unmodified, proven 5G10.9 PRX. Don't adopt B as a production behavior.

Scope limitation: `0x1FE9C` is a **native always-positive local predicate**, not a promise that `0x08` is emitted for every Special Summon. No new claim is made about the semantic meaning of the global bit.

---

## readme-5g10-27-native-normal-trigger

# TF1Effects — 5G10.27 — Native Normal Summon selector (experimental)

**Base:** 5G10.20 A/B source. **Target:** TF1 EU native `libduel_eng.prx` with SHA-256
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Technical finding

`0x20530` uses a procedure selector to call `0x1D910` in one branch (selector value 1).
`0x1D910`, after checking native state and a field-position predicate via `0xE0B38`,
compares the operation's Card ID to an inlined catalog. Breaker (5655) is compared
at `0x1E684`, Hannibal (4750) at `0x1E720`. Both branch to `0x1E84C`.
`0x1E854` constructs the original base request `0x0C200000`, containing **event 6,
group 1**, and `0x1E890` calls `0x49E40`.

**This is a native candidate path, not an unconditional guarantee that a Normal
Summon always causes an accepted activation.** Earlier state checks, the native
feasibility chain and callback predicates can reject the request. The operation
selector label Normal Summon comes from the native Breaker/Hannibal behavior;
full reachability for every operation remains an empirical question.

## Opt-in custom test

This sample uses a *separate* disposable Card ID **6834**, never the known Fusion
Effect **6830**. Do not try to Normal Summon 6830: it is a Fusion Monster. Confirm
6834 is unused in **your own** card folders/decks. The EU original registry does
not contain Card ID 6834, but that cannot guarantee your local custom namespace.

To run the optional experiment:

1. Back up PPSSPP saves and the known-good TF1Effects PRX.
2. Copy `examples/5G10_27_6834/card.toml` and `effect.lua` to `cards/6834/`.
   Add suitable external GIM images as required by your current custom-card
   installation; the example does not contain artwork. Add 6834 to a test deck.
3. Run the host checks with `make test-normal-trigger`. If you have the original
   `libduel_eng.prx`, use the stronger version:

   `make test-normal-trigger ORIGINAL_DUEL_PRX=/path/to/original/libduel_eng.prx`

4. Compile using PSPDEV/Docker on your machine:

   `make probe NATIVE_NORMAL_TRIGGER_PROBE=1 NORMAL_PROBE_CARD_ID=6834 FUSION_AB_VARIANT=1 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0`

5. Install `build/TF1Effects_UNIFIED_PROBE.prx` as the PPSSPP plugin, using the
   installed name `TF1Effects.prx`, then fully restart PPSSPP.
6. The startup console should show `[TF1NORMAL] prepared=1 card=6834` and
   `[TF1NORMAL] install=0 site=1E684`. If not, do not draw conclusions from the
   duel test. In the log, the native comparator match increments `matched`,
   callback `slot2` increments `checks`, and callback `slot0` increments `resolves`.
7. In a controlled duel, Normal Summon 6834 and note whether +1000 LP occurs.
   Send it to the Graveyard and Special Summon it via Monster Reborn. The same
   effect should **not** resolve for code 8 via this normal-only registration.
   Test native Breaker after Normal vs Special Summon as an additional control.
8. Capture logs with `bash tools/snapshot_5g10_27_normal.sh N_before`,
   `... N_normal`, `... N_reborn` and optionally `... N_breaker`.

**Runtime result NOT claimed:** only static MIPS, host C and cross-assembler checks
have been completed in the current environment. PSPDEV and PPSSPP are not
available here; do not treat this package as runtime-validated.

### What changes, and what does not

- Compile-time **default off**: `NATIVE_NORMAL_TRIGGER_PROBE=0`, `NORMAL_PROBE_CARD_ID=0`.
- Only one explicit custom ordinary Effect Monster (`kind="effect"`, on
  `monster_summoned`, Group 3 runtime plan without cost/target) may be admitted.
- The trampoline recreates the native `$v1` assignment (not `$a0`); the original
  Breaker ID 5655 still follows its exact native branch; all other
  original IDs continue to the original comparison list at `0x1E690`.
- The code does **not** add an event to the engine or globally redefine
  `on = "monster_summoned"`. This is a diagnostic, not the final trigger DSL.
- Original native group 1 is populated with one matching custom `slot0`/`slot2`
  pair. `slot2` requires event6; `slot0` requires event6 and no selected native
  card refs; neither allows costs/target selection.
- The prior 5G10.20 Fusion/Special path remains unchanged; `FUSION_AB_VARIANT=1`
  selects the PPSSPP-tested positive predicate for eligible Fusion cards.

### Limits and next reverse targets

If the Normal Summon candidate is logged but slot2 is never reached, inspect
`0x1E84C -> 0x1E890 -> 0x49E40`, the context formation and original feasibility.
If slot2 is reached but rejected, inspect native context mapping, group and plan.
If resolved only after a Special Summon, inspect other general event producers;
the normal hook does not necessarily explain every producer.

The next evidence should discriminate native `0x06`, `0x07` (Flip), `0x08`
(Special) and manual Group 3 activations, using the same ID/registration-level
controls. This milestone does **not** establish the complete semantics of all
summon methods, timings or chain resolution.

---

## readme-5g10-2-fusion-observer

# TF1Effects 5G.10.2 — Native Fusion Observer (only diagnostics)

Based on 5G.10.1 (warning fixes) / 5G.9.1 (CardInfo-before-Lua). No changes to
existing Lua effects, GIMs, TOML, fusion recipes or archetype support.

**Status:** four call sites verified against *original* EU `libduel_eng.prx`
(SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`),
C diagnostic cross-compiled to MIPS with strict warnings, MIPS assembly checked,
and project `make batch-check` successful. **Not tested in PPSSPP.** This is a
candidate diagnostic build, not proof that the game emits the hypothesized
semantic Lua event.

## Exactly what is hooked

| Stage | Original text offset | Original `JAL` target | Meaning of interception |
|---|---:|---:|---|
| 1 | `0xA1934` | `0x21BE4` | Polymerization-style effect requests native summon operation (before call) |
| 2 | `0x200A0` | `0x49E40` | Special Summon event path requests native eligibility check (before call) |
| 3 | `0x49EA8` | `0x49BB0` | Accepted normal-path effect context is about to be constructed (before call) |
| 4 | `0x4E108` | `0x4DE54` | Pending-context queue is about to move into active processing (before call) |

The original `JAL` delay-slot instruction always executes first. We replace
**only the four calls**, verify all original instructions and delay slots prior
to any patch, then tail-jump to the original call target. Other call sites,
including specialized direct enqueue wrappers, are deliberately unmodified.
If any signature differs, installation is refused with NO call-site patches.

Every original argument register is restored before the original callee runs;
this includes `$a0-$a3`, `$v0-$v1`, `$t0-$t9`, `$gp`, `HI`, `LO`, and return
address. The source card and summon method are **not inferred** from the raw
register data until validated by a controlled PPSSPP trace.

## Build, install and revert (Fedora / PPSSPP Flatpak)

From the extracted project directory:

```bash
make all
```

The project root sets `FUSION_OBSERVER=1` by default. This builds the normal
plugin plus the optional observer (the four native JAL hooks are only installed
if every original instruction matches). Preserve your working plugin PRX as a
backup and replace **only** `TF1Effects.prx`:

```bash
D="$HOME/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects"; cp "$D/TF1Effects.prx" "$D/TF1Effects.prx.before-5G10_2" && cp build/TF1Effects.prx "$D/TF1Effects.prx"
```

Keep your existing `cards/6830/card.toml`, GIMs, and `effect.lua` unchanged.
Close and restart PPSSPP fully (the module is loaded once per duel).

To build **without any observer code**, restoring 5G.10.1 behavior:

```bash
make all FUSION_OBSERVER=0
```

Then reinstall `build/TF1Effects.prx`, or restore the saved PRX backup. The
observer is not toggled at runtime because safe unpatching while native code
is executing would require more complex synchronization.

## Test sequence (one fresh duel per scenario)

1. **Positive custom Fusion**: Polymerization summons 6830 with 6310+6313;
   do not alter its current repeatable Lua effect (this is NOT a trigger test).
2. **Original 2-material Fusion**: same spell, vanilla Fusion monster; compare
   stage 1,2,3,4, including raw registers and their ordering.
3. **Non-Fusion Special Summon**: another ordinary Special Summon. Does stage
   2 appear without stage 1? Which arguments differ?
4. **Negative Fusion**: Polymerization attempted without a valid Fusion or
   with no valid materials. Does stage 1/2 appear? Do NOT assume stage 2 means
   success before correlating with results.
5. Optional: Miracle Fusion (6432), four-material Electrum (6639), Ritual
   Summon, LV3 -> LV5, then duel reload.

First inspect the startup status: `[TF1OBS] JAL observer install=0`. A
nonzero value means **all four observer hooks are disabled**; the base
plugin should continue working. On crash/freeze, install the backed-up PRX;
report which test and the last log entries.

## Log collection

Use the existing PPSSPP Flatpak log (no overlay and no separate file I/O):

```bash
grep -E '\[TF1OBS\]|duel LOADED|duel unloaded' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" > tf1_fusion_observer.log
```

`stage=1..4` correspond to the four call sites above; `seq` is a **plugin
observation sequence**, not a native event ID or a simultaneous-event batch.
`caller` is an absolute runtime return address; subtract the reported duel
module base to map back to a text offset. `a0..a3`, `t0..t1`, `s0..s2` are
opaque MIPS register snapshots. `gen` distinguishes duel module loads.
The logger reads at most 12 records per 10 ms tick and the ring has 256 entries.
If output cannot keep up, `lost=N` reports dropped records rather than
blocking native logic. Stage 3 is bounded to 48 observations after each stage
1/2; stage 4 to 4 observations. High-volume traces may still affect
emulation performance; keep the first test short.

**Important limitations:** this does not yet hook every possible event
producer, does not capture the post-call return value, does not inspect game
memory through unverified pointers, does not identify Fusion vs non-Fusion on
its own, and does not change native activation windows or cards. It is a
minimal correlation probe to decide where the eventual semantic bridge
belongs, not the semantic bridge itself.

## Local static and host checks

```bash
make test-fusion-observer
python3 tests/test_tf1_fusion_observer_original.py /path/to/gmodule/libduel_eng.prx
make batch-check
```

The exact original PRX is required only by the second command; it is not
included in this package. The source archive contains no redistributed game
binaries. Target PSPDEV/PPSSPP runtime verification remains to be done.

---

## readme-5g10-3-native-call-flow

# TF1Effects 5G.10.3 — Native Call Flow Observer (diagnostic only)

## Goal

Extend 5G.10.2: the last real PPSSPP trace contained only one observer entry
from Polymerization (`stage=1`, `a3=12E50001`). Prior tracing installed four
*callsite-specific* hooks. This version inspects all original **direct `jal`
callers** of five relevant native routines, rather than assuming the game
always enters through those four callsites. No Lua API, GIM, Fusion recipe,
CardInfo or native effect activation logic is changed.

**Status:** baseline project `make batch-check` passes; entire 259-entry
callsite/delay-slot table is checked against original EU `libduel_eng.prx`
(SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`).
Observer C compiled with strict warnings targeting MIPS using Clang + PSP API
stubs; MIPS assembly wrappers compiled. **No full PSPDEV `make all` or PPSSPP
runtime test has been completed in this environment.**

## Instrumented callee targets

| stage | original native callee | Number of original direct `jal` callsites | What we can observe |
|--|--|--:|--|
| 1 | `+0x21BE4` | 72 | Engine request entry, including Polymerization at `+0xA1934` |
| 2 | `+0x219D8` | 31 | Direct callers of operation preparation |
| 3 | `+0x49E40` | 146 | Direct callers of native effect filtering / enqueue-request |
| 4 | `+0x49BB0` | 9 | Calls to native effect-context constructor, including special enqueue paths |
| 5 | `+0x4DE54` | 1 | Native pending-to-active queue transfer call |
| **Total** | | **259** | |

**Important:** a stage is an **entry into a callee through a direct `jal` call**,
not a semantic duel event or a completed action. Tail jumps (`j`), indirect
calls (`jalr`), and calls from plugin code do not pass through these patched
call sites. In particular, `+0x21BE4` *tail jumps* into `+0x219D8`, so stage 1
can occur without stage 2 even when the operation preparation ran. A missing
stage is not proof that a game operation never happened.

We intentionally do **not** capture return values or place entry hooks in
native function prologues. To do that correctly would require a dedicated
trampoline/return-preservation design, which is not yet validated. This
version instead correlates callee entries, their original caller addresses,
and progression to later call stages.

## Safety and implementation

- All 259 original `jal` machine words **and all 259 original delay slots** are
  verified before any patch is published. Any deviation makes the observer
  refuse installation; no partial patching is attempted.
- The original `jal` executes its existing delay slot and then reaches a tiny
  wrapper. The wrapper saves registers/HI/LO/RA/GP, records a snapshot in a
  bounded in-memory ring, restores the machine state and **tail-jumps** to the
  unmodified native callee. It does not insert an extra native call stack frame.
- **Every call is counted**, even if a record is sampled away or the ring is
  full. Sample first 20 per stage, then one in 64; Polymerization at
  `+0xA1934` is always included. `drop` counts ring-full losses; `unknown`
  counts sampled/unsampled callers whose original offset did not map to a
  verified stage-specific callsite.
- Per-stage `top stage=... site=... calls=...` lines identify the most active
  original caller (exact count, not estimated from sampling). The totals and
  top sites are printed after changes, roughly every two seconds, and when
  the module unloads. All printing is on the plugin worker, not in native
  callbacks.
- The probe has a larger scope than 5G.10.2 and may affect performance. It is
  **diagnostic, not a release build**. Keep a copy of the previous verified
  `TF1Effects.prx`. If there is a freeze or an unexplained regression, restore
  the previous PRX immediately.
- No native PRX, EBOOT or copyrighted game binary is distributed in this ZIP.

## Build and installation

Extract the project, from its root:

```sh
make all
```

This source snapshot defaults to `FUSION_OBSERVER=1`. To build the exact same
logic with the observer disabled:

```sh
make all FUSION_OBSERVER=0
```

Back up and replace the plugin only; leave `cards/6830/card.toml`, all three
GIM files and `cards/6830/effect.lua` unchanged:

```sh
D="$HOME/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects"; cp "$D/TF1Effects.prx" "$D/TF1Effects.prx.pre-5G10_3" && cp build/TF1Effects.prx "$D/TF1Effects.prx"
```

Fully close and reopen PPSSPP.

## Test sequence

1. Begin a fresh duel and check startup includes
   `[TF1OBS] call-flow observer install=0 (259 callsites, observe-only)`.
   If nonzero, installation was rejected; do **not** interpret absent stage
   logs as absent native events.
2. Use Polymerization to Fusion Summon custom 6830 using Avian and Sparkman.
   Verify normal outcome; you may activate the existing single-target Lua
   bounce once to check it remains functional, but do not change the script.
3. In a separate controlled duel, use Polymerization with an original Fusion.
4. In a separate duel, perform a non-Fusion Special Summon and compare hits.
5. Optional later tests: Miracle Fusion; unsuccessful/aborted Fusion; LV3->LV5.

After each experiment, preserve the PPSSPP log. Extract all entries, not
`tail -n 800` because verbose PPSSPP logs can cover milliseconds:

```sh
grep -aE '\[TF1OBS3\]|\[TF1OBS\]|\[TF1M\] duel (LOADED|unloaded)' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" > tf1_callflow_trace.log
```

Send the trace and indicate whether each Fusion was actually completed.
Avoid mixing multiple historic sessions if possible; generation `gen` and
module LOAD/UNLOAD lines help separate them.

## How to read the logs

```text
[TF1OBS] call-flow observer install=0 (259 callsites, observe-only)
[TF1OBS3] hit gen=1 seq=1 stage=1 site=0A1934 ra=... a0=... a1=... a2=... a3=12E50001
[TF1OBS3] totals req=... prep=... filter=... build=... drain=... drop=... unknown=...
[TF1OBS3] top stage=1 site=0A1934 calls=...
```

This is a *format example*, not an asserted PPSSPP outcome. `site` is the
original `.text` offset of the intercepted call; `seq` is the observation
sequence and `gen` is the module-generation index, neither is an event ID.
Register snapshots are opaque. In the example above only the known
`a3=0x12E50001` request identifies Polymerization (4837); **no other bits
should be assigned summon-method meanings without independent evidence**.

## Reproducible source checks

```sh
make test-fusion-observer
python3 tests/test_tf1_fusion_observer_original.py /path/to/gmodule/libduel_eng.prx
make batch-check
```

The first test verifies all site encodings/ABI offsets in a host process; the
second requires an **original, unmodified EU** `libduel_eng.prx` and proves the
259 site table matches its bytes exactly. The third exercises historical Lua
regressions. The prebuilt PSP PRX is not shipped; compiling with PSPDEV and
running in PPSSPP remain the decisive runtime tests.

---

## readme-5g10-4-fusion-group1-probe

> Historical 5G10.4 notes. For this package use `README_5G10_5_GROUP1_LUA_RESOLVE.md`.

# 5G.10.4 – Native Fusion Group-1 Probe (EXPERIMENTAL)

**Objective:** determine whether a custom Fusion Effect card such as 6830 can be admitted in the same native post-summon path as Elemental HERO Electrum (6639), **without running Lua `target()` or `resolve()`**. This is a controlled probe, not a completed trigger implementation.

## What is changed

- `libduel_eng +0x1FD74` contains the original `addiu $a0,$zero,0x19EF`; `+0x1FD78` contains the original `beq $v0,$a0,+0x1FEFC`, followed by a NOP. Our trampoline replaces **exactly these two instructions**, validating them before patching. Electrum retains the original successful branch; any non-custom ID continues at `+0x1FD80` with `$a0=0x19EF` and all other registers restored.
- A custom card is admitted only if the validated runtime TOML has `properties.kind==fusion_effect` and a loaded Lua native program already exists in group 3. The list is generated from loaded cards: **no special ID such as 6830 is added to the engine's source code**.
- For eligible custom cards the trampoline branches to the **unchanged** `+0x1FEFC`, where original game code checks bit `0x01` in the transient summon flags. This bit has not been proven to mean every kind of Fusion Summon. The probe does not assume that semantics.
- The native registry also receives a **separate group-1 entry** for each such card, with only `slot2` (check for event-code `0x08`) and `slot0` (NO-OP); the existing group-3 Lua entry is left untouched. Group-1 callback never runs Lua.
- Worker logs aggregate `[TF1TRIG]` counters: `checks` for the non-Electrum branch, `custom_pass` for custom cards accepted by the predicate, `slot2` for native group-1 feasibility calls, `slot0_noop` for native group-1 resolution. This does not claim a window was displayed.

## Build

`make all` builds the experiment. Flags: `FUSION_TRIGGER_PROBE=1` (default), `FUSION_OBSERVER=0` (default, avoids 259 unrelated JAL patches). To restore the previous mechanics without the experimental patch: `make FUSION_TRIGGER_PROBE=0 all` after `make clean` if necessary.

**Keep** the working `cards/6830/card.toml`, 3 GIM files and existing `effect.lua` unchanged. The old manually activatable group-3 effect remains functional; **do not activate it** during the diagnostic test.

## Suggested runtime sequence

1. Make a backup of the currently working PRX. Close PPSSPP fully. Deploy the new PRX.
2. Confirm startup includes `[TF1TRIG] group-1 no-op plans=1` (or more if other custom fusion scripts exist) and `[TF1TRIG] gate install=0 ...`. `install=1` means no eligible cards, NOT a successful installation.
3. Use Polimerizzazione to Fusion Summon custom 6830. Observe whether a native effect activation prompt appears **immediately after the summon**. Accept if offered: `slot0_noop` should increment but no cards should move from the effect.
4. Repeat with an original fusion (prefer Electrum), and a non-Fusion special summon as control. Test one more ordinary turn to check original effects.
5. Collect complete filtered logs:

```sh
grep -aE '\[TF1TRIG\]|\[TF1M\] duel (LOADED|unloaded)' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" > tf1_group1_probe.log
```

### Interpret results

- `custom_pass > 0`: custom ID reached the post-summon admission branch and passed the custom predicate. It does **not** prove the prompt exists.
- `slot2 > 0`: native group-1 feasibility callback was requested. If it returns 1 with event-code `0x08`, the path reached a much later stage.
- `slot0_noop > 0`: the native group-1 no-action resolution callback was invoked. Verify the timing and whether a native window was shown in PPSSPP.
- `custom_pass == 0` despite a successful custom Fusion: wrong branch/path, no script loaded, or patch not installed; inspect startup state.
- `install != 0`: **do not infer success**; report status and restore working PRX if malfunction occurs.

**Known limitations:** The hook is behavior-changing even though its registered resolution is a no-op. It is experimental and has *not* been tested on PPSSPP. It does not provide a general event object, does not check all Fusion methods, does not support multiple simultaneous custom triggers, and does not run the bounce. The PSPDEV build remains to be verified on the user's environment.

---

## readme-5g10-50-native-multi-trigger

# TF1Effects 5G10.50 — One native G1 registration, two native summon windows

**Status: HOST-VALIDATED EXPERIMENT; NOT YET TESTED IN PPSSPP.**

This is the smallest controlled extension of the 5G10.27 source that allows the **same ordinary custom Effect Monster (example Card ID 6834)** to use the two vanilla candidate selectors: Normal Summon (`event code 0x06`) and Special Summon (`0x08`). Both are routed through **one** `(card_id, G1)` registry entry with shared `slot2` (condition) and `slot0` (resolution). No independent event bus, no per-card hard-coded assembly bridge, and no new Lua event syntax.

## What was corrected

- In 5G10.27, preparing the same ID in `tf1_ntp` and `tf1_ftp` would allocate two G1 entries, which `tf1_registry_bind()` must reject as a duplicate. 5G10.50 coalesces the shared ID into the FTP-owned G1 entry and assigns `tf1_mtp_check` / `tf1_mtp_resolve`.
- In 5G10.27, the ordinary `kind="effect"` example included `on="monster_summoned"` but the *real Lua compiler* only accepted that key for `kind="fusion_effect"`. A host fixture that directly filled a `Tf1LuaNativeProgram` did not test actual parsing. With this **explicit opt-in experiment only**, the parser accepts the existing key for the one selected ordinary Effect Monster. All other kinds and IDs keep the old validation.
- Two pre-existing native comparison hooks are left at their original offsets (`0x1E684` Normal; `0x1FD74` Special). Native Breaker and Electrum comparisons are preserved. A shared callback checks `source_event` group 1 and code 6 or 8; it never calls Lua at candidate selection. If either hook fails installation, the shared callbacks fail closed.
- All new functionality is **default off**. No code changes to original game PRX, no new file-based `event` system.

## Run reproducible host tests (recommended before building)

From the extracted project root:

```bash
make test-multi-trigger ORIGINAL_DUEL_PRX=/path/to/unmodified/libduel_eng.prx
```

Without the optional PRX, the command runs two host tests: (1) C-level native bridge and actual G1 registry test; (2) **real Lua 5.4 manifest loader, existing callback pipeline, Normal and Special simulated native contexts, costs/target negative controls**. With the PRX, it also confirms its exact SHA-256 and 13 MIPS words at both original hook locations. This does **not** test PPSSPP execution.

You may also run legacy regressions:

```bash
make test-normal-trigger ORIGINAL_DUEL_PRX=/path/to/unmodified/libduel_eng.prx
make test-explicit-on
```

## Experimental PSP build — requires your PSPDEV/Docker installation

**Back up your current working `TF1Effects.prx`, PPSSPP saves, and any `cards/6834/` directory before running.** Do not replace the working build until you are ready to run an isolated test. No PSP compiled binary is supplied in this release.

Build as a **single shell command**, from the project root:

```bash
make probe FUSION_TRIGGER_PROBE=1 NATIVE_NORMAL_TRIGGER_PROBE=1 NATIVE_MULTI_TRIGGER_PROBE=1 NORMAL_PROBE_CARD_ID=6834 MULTI_PROBE_CARD_ID=6834 FUSION_AB_VARIANT=1 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0
```

This compiles `build/TF1Effects_UNIFIED_PROBE.prx` (provided PSPDEV/Docker is installed). Under PSPDEV `Makefile.psp`, both original producers and the shared broker are opt-in. Exactly 6834 must have a valid runtime Lua manifest; arbitrary cards cannot join via this diagnostic flag.

Install only after host checks and backups, by copying the resulting PRX under the installed name `TF1Effects.prx`. Copy the two files from `examples/5G10_50_6834/` into the plugin's `cards/6834/` folder and provide the usual GIM artwork for your custom card. Use 6834 only if it is unused in your local custom cards. Fully restart PPSSPP before testing; do not hot-swap the PRX.

## Proposed PPSSPP A/B checklist (NOT performed by this release)

1. Startup console: `[TF1MULTI] prepared=1 card=6834`, `[TF1TRIG] gate install=0`, `[TF1NORMAL] install=0`, `[TF1MULTI] both_installed=1`; registry G1 count must include exactly one entry for ID 6834.
2. Normal Summon 6834 from hand, verify **one** +1000 LP effect and native event code 6. It must not be manually activatable from the field.
3. Send 6834 to GY and revive it with Monster Reborn, verify **one** +1000 LP and event code 8. **This tests Special Summon in general, NOT proper Fusion Summon**.
4. Normal Summon Breaker (5655) and/or Hannibal (4750); their vanilla triggers must remain unchanged. Trigger Electrum (6639) if practical to confirm the second original branch remains intact.
5. Repeat duels after restarting and with two copies of 6834; look for duplicate executions, missing requests, crashes, and stale registry entries.
6. Collect `ppsspp-debug.log` and compare `[TF1MULTI] check6`, `check8`, `resolve6`, `resolve8`, `[TF1TRIG]`, and `[TF1NORMAL]`. **Counter changes alone do not prove successful LP modification**: observe actual UI/game state.

## Limitations

- `event code 0x08` is Special Summon, not a proof of Fusion/Ritual method. Revivals can reach it. The new broker only filters `0x06` / `0x08`; it intentionally does not expose `fusion_only`, `ritual_only`, or `self/other` as new public authoring concepts.
- The same Lua `resolve(ctx)` runs for either code. The test is about reliable native timing and **a single registry entry**, not yet multiple independent effect bodies per one card. The existing `condition(ctx,event)` may inspect `event.native_code`, but the current `resolve(ctx)` does not receive `event` as a separate argument.
- G1 slot1/slot3/slot4 remain unset. No target/cost mechanics are added. The plugin's native scheduler still governs feasibility, queueing, activation and resolution.
- Host tests can simulate callbacks and execute real Lua, but cannot prove the native producer reaches them in PPSSPP. No PSPDEV or PPSSPP runtime was available for this release.

## Rollback

Restore your backed-up `TF1Effects.prx` and card files. The entire experiment is also disabled by `NATIVE_MULTI_TRIGGER_PROBE=0 NATIVE_NORMAL_TRIGGER_PROBE=0` on a fresh build (the legacy Fusion probe remains independently controlled by `FUSION_TRIGGER_PROBE`). Do not keep stale PRX binaries between changes: use `make probe` for a fresh build.

**Original PRX integrity:** EU `libduel_eng.prx` SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`; the game PRX is never modified or redistributed here.

---

## readme-5g10-51-dynamic-native-subscriptions

# TF1Effects 5G10.51 — Multi-card native trigger subscriptions

**Status: HOST VERIFIED, PPSSPP NOT YET TESTED for this version.**

Baseline: 5G10.50, confirmed in PPSSPP with custom card 6834: +1000 LP on Normal Summon and +1000 LP on Special Summon via **Premature Burial**. This baseline remains available in the prior package and through the separate `NATIVE_MULTI_TRIGGER_PROBE=1` build option.

## What changes

A new opt-in `NATIVE_TRIGGER_SUBSCRIPTIONS=1` build option makes the existing shared G1 broker discover **all** eligible ordinary custom Effect Monster programs loaded at startup, rather than selecting one compile-time Card ID.

Eligible program:

- Dynamic card `kind = "effect"` (normal **Effect Monster**, not Normal Monster or a Ritual/Fusion by default).
- Existing Lua string `on = "monster_summoned"`.
- Existing `resolve(ctx)` function, optional `condition(ctx,event)`; no dynamic target, activation cost or native cost.
- Group 3 plan before routing; published to **one** G1 entry owned by the Special adapter, not to G3 as a manual effect.
- Subscribed native windows: `0x06` Normal Summon and `0x08` Special Summon, *for this same custom card*. The optional condition can use `event.native_code` to distinguish them. There is no claim of support for other-monster observation, Ritual-only, Fusion-only, battle, damage or Standby in this release.

The native producers and their comparison hooks are unchanged from 5G10.50. The normal producer and shared broker now use bounded lists of up to `TF1_DYNAMIC_MAX_CARDS` (24), derived from successfully loaded scripts. Fusion Effect Monster scripts already handled through the original FTP G1 callback remain *special-only* and unchanged. Invalid programs fail closed.

## Host tests (no PSP build required)

From the extracted project root:

```bash
make test-trigger-subscriptions ORIGINAL_DUEL_PRX=/path/to/original/libduel_eng.prx
make test-multi-trigger
make test-normal-trigger test-explicit-on
```

The first command verifies 2 distinct ordinary Effect Monsters, one Fusion Effect Monster, the real one-per-ID G1 registry, negative cases, real Lua 5.4 loads and different LP effects, and the original 13 MIPS instructions when supplied. The historical 5G10.50 host test remains intact and passing.

## PSP experimental build

Back up the working `TF1Effects.prx`, all card files, PPSSPP saves, and prior log. **Full PPSSPP restart after installing**; never hot-swap the PRX. From the unpacked project root, using the same PSPDEV/Docker setup that compiled 5G10.50:

```bash
make probe NATIVE_TRIGGER_SUBSCRIPTIONS=1 NATIVE_MULTI_TRIGGER_PROBE=0 FUSION_TRIGGER_PROBE=1 NATIVE_NORMAL_TRIGGER_PROBE=1 FUSION_AB_VARIANT=1 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0 SUMMON_EVENT_TRACE=0 LUA_COST_V1=1
```

The build should produce `build/TF1Effects_UNIFIED_PROBE.prx`. Install it as `TF1Effects.prx` in your PPSSPP plugin folder.

**Importantly, there is NO `MULTI_PROBE_CARD_ID` nor `NORMAL_PROBE_CARD_ID` requirement with this feature.** When the new option is disabled, the previous single-card behavior remains unchanged.

## In-game examples

- **6834**: keep your *existing, working* `cards/6834/card.toml`, `effect.lua` and three GIMs. Its `on = "monster_summoned"` grants +1000 LP on Normal or Special Summon.
- **6836**: copy `examples/5G10_51_6836/card.toml` and `effect.lua` into `cards/6836/` under the plugin directory. You may duplicate the three GIMs from `cards/6834/` for this diagnostic only: `cardh.gim`, `cardm.gim`, `thumbnail.gim`. Artwork GIM files are not supplied in this archive.
- Ensure 6836 is available in your own custom-card set. If not, change **both** its `card.toml` `id` and Lua `card_id`, and use the corresponding folder ID; the engine does not require 6836 specifically.
- The `card.toml` for 6836 defines an ordinary LIGHT Warrior Effect Monster (Level 4; ATK 1500 / DEF 1200). The script only grants +300 LP on native event 8.

Startup console should show (among other lines):

```
[TF1MULTI] prepared=2 first=6834
[TF1SUB] id=6834 events=6,8 g1=1
[TF1SUB] id=6836 events=6,8 g1=1
[TF1MULTI] both_installed=1
```

**Check these gameplay cases:** Normal Summon 6834 => exactly +1000 LP. Normal Summon 6836 => no LP gain. Revive 6834 using Premature Burial => exactly +1000 LP. Revive 6836 with Premature Burial => exactly +300 LP. Verify neither is manually activatable and both can coexist in a duel with no duplicate effects. If a Special Summon cannot be tested because the GY or board state is unsuitable, do not count it as pass.

Compare original Breaker/Hannibal (Normal) and Electrum (Special) behavior if convenient; log any crashes, wrong trigger count, activation without summon, or regressions. Multiple duels after restart are especially valuable.

## Boundary / rollback

- This is a **two-event, multiple-card** implementation, not yet a general event API for arbitrary timings.
- `on` remains a **single string**. No multi-value `on` array, new Lua key or hand-written keyword dictionary was introduced.
- The `condition` callback runs at the native Group1 feasibility point, never from inside the native producer.
- Default build options do not activate the new broker. No original `libduel_eng.prx` bytes are changed or packaged.
- No PSP binary was compiled in this environment; no in-game success is claimed for 5G10.51 yet.
- For immediate rollback restore the backed-up **5G10.50 working PRX**, and optionally remove `cards/6836/`. Fully restart PPSSPP.

---

## readme-5g10-52-native-flip-subscriptions

# TF1Effects 5G10.52 — Native Flip Summon subscriptions (opt-in)

**Stato: HOST VERIFIED, PPSSPP DA TESTARE.** Baseline conservata: 5G10.51 RUNTIME PROVEN dall'utente per 6834 e 6836 (Normal/Special).

## Obiettivo e modifica

Si aggiunge il **terzo produttore nativo** di richieste G1: Flip Summon self (`event.native_code == 7`). L'architettura resta quella nativa, **un'unica riga G1 per carta custom**, con `tf1_mtp_check`/`tf1_mtp_resolve` condivisi e normale verifica Lua di `condition(ctx,event)`.

Nuovo flag sperimentale `NATIVE_FLIP_TRIGGER_PROBE=1`, **spento per default** e ammissibile solo con `NATIVE_TRIGGER_SUBSCRIPTIONS=1`. Se è spento, 5G10.51 è identico: 6834 reagisce Normal e Special, 6836 solo Special, nessun Flip custom.

Nuovo adapter: `src/tf1_flip_trigger_probe.c`, `src/tf1_flip_trigger_probe_bridge.S`, `include/tf1_flip_trigger_probe.h`.

### Punto nativo verificato

`libduel_eng.prx` EU non modificato SHA-256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

Nel producer Flip self (`0x1E9EC`), **dopo tutti i confronti ID originali**, l'uscita dei candidati non riconosciuti è:

```asm
0x1F1A8  addiu v1,zero,0x1005       # ultimo caso speciale nativo
0x1F1AC  beql  v0,v1,0x1F1BC       # non intercettato
0x1F1B0  lui   v1,0x11             # delay slot del branch-likely
0x1F1B4  b     0x1F218             # unica uscita custom non-match intercettata
0x1F1B8  lw    v0,0(s0)            # delay slot da EMULARE sul fallback
0x1F1C8  lbu   a2,0(s0)            # inizio percorso whitelist nativa
...
0x1F20C  jal   0x49E40            # richiesta evento 0x07 G1
```

Il nuovo bridge sostituisce solo le due istruzioni a `0x1F1B4/1F1B8`, con controllo C sulla whitelist delle carte custom già scoperta all'avvio:

- Se ID **non** sottoscritto: ripristina `lw v0,0(s0)` prima di andare a `0x1F218` (fallback originale).
- Se ID sottoscritto: conserva il Card ID in `v0` e va a `0x1F1C8`, riutilizzando la richiesta G1 nativa esistente.
- Tutti gli ID riconosciuti dai confronti precedenti seguono gli stessi rami del gioco originale, senza passare dal bridge.
- I registri e HI/LO sono salvati/ripristinati attorno alla chiamata C; non esiste codice Lua nel produttore.

A duello avviato il broker sarà abilitato **solo se tutti e tre** gli adattatori Normal, Special e Flip sono installati; un errore fa fallire le condizioni del broker (fail-closed).

**Limiti statici:** il codice originale fornisce una finestra di Flip Summon con codice `0x07`, ma non prova che ogni Flip Summon personalizzata arrivi alla stessa whitelist sotto tutte le regole e non dimostra assenza di regressioni dinamiche. Il comportamento andrà testato in PPSSPP; non dichiariamo runtime proven.

## Compilazione PSPDEV/Docker

Salvare PRX, savegame e cartelle custom della 5G10.51. Eseguire dal progetto estratto:

```bash
make probe NATIVE_TRIGGER_SUBSCRIPTIONS=1 NATIVE_FLIP_TRIGGER_PROBE=1 NATIVE_MULTI_TRIGGER_PROBE=0 FUSION_TRIGGER_PROBE=1 NATIVE_NORMAL_TRIGGER_PROBE=1 FUSION_AB_VARIANT=1 FUSION_OBSERVER=0 SUMMON_ROUTE_PROBE=0 SUMMON_EVENT_TRACE=0 LUA_COST_V1=1
```

Installare `build/TF1Effects_UNIFIED_PROBE.prx` come `TF1Effects.prx` nell'installazione PPSSPP, poi **riavviare completamente PPSSPP**. Nessun PRX PSP già compilato è fornito: non disponiamo di PSPDEV in questa sessione.

## Carta di prova 6839 (INCLUSA senza immagini)

Copiare `examples/5G10_52_6839/card.toml` e `effect.lua` in `PSP/PLUGINS/TF1Effects/cards/6839/`. Copiare in tale cartella i tre GIM diagnostici (ad esempio da 6834): `cardh.gim`, `cardm.gim`, `thumbnail.gim`. Verificare che ID 6839 sia libero nella propria installazione (in caso contrario cambiare cartella, TOML e Lua coerentemente).

Mostro con Effetto LUCE, Guerriero, Liv. 4, ATK 1500 / DEF 1200.

```lua
return effect {
    card_id=6839,
    on="monster_summoned",
    condition=function(ctx,event)
        return event.native_code==7
    end,
    resolve=function(ctx)
        ctx:gain_lp(700)
    end
}
```

Nessuna modifica alla sintassi pubblica `on`; il filtro 7 è in `condition(ctx,event)` come per 6836 che filtra 8.

## Test PPSSPP (da registrare, non presunti)

1. **Flip Summon manuale 6839:** Posizionarla coperta in Difesa, passare al turno successivo e selezionare volontariamente Evocazione per Scoperta. Atteso **+700 LP una sola volta**.
2. **Evocazione Normale 6839:** atteso **0 LP** per questo script.
3. **Evocazione Speciale 6839:** ad esempio Cybergiara o Sepoltura Prematura, atteso **0 LP**.
4. **Controllo 6834:** Normal e Special ancora **+1000 LP** ciascuna (condizione specifica di 6834); Flip non deve causare l'effetto 6834 se Lua rifiuta codice7.
5. **Controllo 6836:** Normal nessun effetto, Special **+300 LP**, Flip nessun effetto.
6. Verificare attivazioni manuali assenti, duplicati, crash, comportamento carte native e log.

Non confondere **Flip Summon** manuale di un mostro Set con un mostro semplicemente scoperto perché attaccato o da effetto. Nel primo caso ci aspettiamo `native_code=7`; gli altri casi sono test separati.

Log PPSSPP: `[TF1FLIP] install=0 site=1F1B4`, `[TF1MULTI] all_three_installed=1`, `[TF1MULTI] check7=... resolve7=...`; contatori non equivalgono automaticamente a esecuzioni Lua confermate.

**Rollback:** ricopiare il PRX 5G10.51 funzionante e riavviare completamente l'emulatore. Oppure ricompilare con `NATIVE_FLIP_TRIGGER_PROBE=0` per tornare alla topologia 5G10.51. Nessun file nativo del gioco viene distribuito o modificato.

## Test host

```bash
make test-flip-trigger-subscriptions ORIGINAL_DUEL_PRX=/path/libduel_eng.prx
make test-trigger-subscriptions ORIGINAL_DUEL_PRX=/path/libduel_eng.prx
make test-multi-trigger ORIGINAL_DUEL_PRX=/path/libduel_eng.prx
make test-normal-trigger test-explicit-on
```

Il primo testa le firme native, le registrazioni reali G1, le callback C su 6/7/8 e **Lua 5.4 reale** per tre carte diverse. Il bridge è stato assemblato per MIPS32r2 con Clang (warning PIC `.cprestore` ereditato dalla topologia degli altri bridge). Non equivale alla build PSP né al test runtime.

---

## readme-5g10-53-vanilla-hero-batch

# TF1Effects 5G10.53 — Batch Eroi Elementali vanilla e ID autorevole nel TOML

**Stato: HOST VERIFIED; PRX PSP e PPSSPP NON testati.** Baseline del progetto: **5G10.51 RUNTIME PROVEN** (6834 Normal/Special, 6836 solo Special). La 5G10.52 Flip ha superato soltanto i test host; la presente 5G10.53 include il percorso Flip ma non lo promuove a runtime verified.

## Obiettivi

1. Usare quattro mostri del gioco originale, senza aggiungere nuove carte al CardInfo né preparare GIM.
2. Dichiarare il Card ID **solo in `card.toml`**; le directory hanno nomi semantici e `effect.lua` non ripete l'ID.
3. Aggiungere soltanto un effetto diagnostico ai mostri vanilla, senza sostituirne nome, statistiche, artwork, ricette o registrazioni native precedenti.
4. Riprodurre tre famiglie native di eventi G1 tramite il broker condiviso: Normal `0x06`, Flip Summon `0x07`, Special `0x08`.

## Matrice dei test (LP guadagnati)

| Carta vanilla | Card ID (solo TOML) | Normal 0x06 | Flip 0x07 | Special 0x08 |
|---|---:|---:|---:|---:|
| Elemental HERO Avian | 6310 | +100 | 0 | 0 |
| Elemental HERO Burstinatrix | 6311 | 0 | 0 | +200 |
| Elemental HERO Clayman | 6312 | 0 | +300 | 0 |
| Elemental HERO Sparkman | 6313 | +400 | +400 | +400 |

I quattro ID sono **già occupati** nel gioco originale, correttamente: i sei archivi linguistici europei forniti li classificano come Mostri Normali. L'audit del registro PRX mostra che nessuno ha una voce G1 originale da sovrascrivere. In questa modalità i quattro file TOML non richiedono `kind`, `atk`, `def`, password o artwork: il gioco continua a fornirli dal proprio database.

## Cartelle e file

Un esempio installato:

```text
PSP/PLUGINS/TF1Effects/cards/
  hero-avian/
    card.toml
    effect.lua
  hero-burstinatrix/
    card.toml
    effect.lua
  hero-clayman/
    card.toml
    effect.lua
  hero-sparkman/
    card.toml
    effect.lua
```

Esempio `hero-avian/card.toml`:

```toml
schema_version = 2
id = 6310
mode = "vanilla_effect"
```

Esempio `hero-avian/effect.lua`:

```lua
return effect {
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.native_code == EVENT.NORMAL_SUMMON
    end,
    resolve = function(ctx)
        ctx:gain_lp(100)
    end
}
```

Il caricatore indicizza i nomi delle cartelle leggendo la chiave `id` **nel solo TOML**, passa l'ID risolto al compilatore Lua e rifiuta un eventuale `card_id` Lua incoerente. Il campo `card_id` rimane *opzionale* negli script legacy per compatibilità; nei quattro esempi non viene usato. Una cartella numerica legacy rimane ammessa soltanto se corrisponde all'ID nel TOML. Non occorre più scrivere l'ID nel nome della directory.

## Installazione e build quando sarà possibile testare

1. Salvare una copia della build 5G10.51 funzionante e dei propri file.
2. Estrarre il progetto completo della 5G10.53; non mescolare sorgenti di milestone diverse. In alternativa applicare la patch completa 5G10.53 alla 5G10.52.
3. Copiare **solo** le quattro cartelle di `examples/5G10_53_vanilla_heroes/cards/` (o lo ZIP carte di test) in `PSP/PLUGINS/TF1Effects/cards/`. **Nessun file GIM richiesto.**
4. Compilare con PSPDEV/Docker mediante il comando sotto; installare il PRX compilato al posto del plugin, poi riavviare completamente PPSSPP.

```bash
make all
```

I default del Makefile principale abilitano `DYNAMIC_CARDS`, `LUA_NATIVE_V2` e le altre dipendenze. **Dal profilo 5G10.54, il batch vanilla e gli adattatori Normal/Special/Flip sono ON per default**: il comando da usare è soltanto `make all`. Le opzioni interne restano disponibili per test e rollback; la versione 5G10.51 già confermata è disponibile nel suo archivio separato. La fonte della 5G10.51 runtime è preservata nel suo archivio precedente, non sovrascritta.

## Procedura di gioco (quando potrai provare)

- **Normal:** evoca dalla mano ogni eroe che desideri verificare (con eventuale tributo se il gioco lo richiede); attendi l'effetto e registra la variazione LP.
- **Special:** usa Cybergiara o Sepoltura Prematura come negli esperimenti confermati, con la carta in una posizione ammessa. L'origine non modifica il valore atteso per un normale evento Special `0x08`.
- **Flip:** posiziona un eroe coperto e nel turno successivo seleziona **manualmente Evocazione per Scoperta**. Un mostro scoperto da attacco o effetto non equivale a una Flip Summon.
- Testare le **12 combinazioni** (4 carte × 3 eventi), incluso il controllo che le attivazioni non previste NON guadagnino LP. Mettere più eroi nello stesso duello è un controllo utile per isolamento delle sottoscrizioni.
- Come regressione, verificare ancora 6834 (Normal/Special) e 6836 (solo Special), se sono installate.

## Vincoli e limiti

- Non è stato creato un nuovo card ID e non è stato modificato l'archivio vanilla EHP, il PRX originale né alcun artwork.
- `mode="vanilla_effect"` è un'opzione sperimentale dedicata alle carte *Mostro Normale* vanilla **senza voce G1 nativa**: non è ancora una licenza generale a sostituire gli effetti delle carte originali.
- Il broker conserva **una sola voce G1 per ID**. Il codice di interpretazione Lua non viene chiamato nei produttori di eventi, ma solo in fase di callback nativa.
- I test con C reale, interprete Lua 5.4 e PRX originale *statico* hanno dato esito PASS; non dimostrano il funzionamento in PPSSPP né la riuscita della compilazione PSP, che richiede PSPDEV.
- Se un passaggio fallisce, tornare al PRX 5G10.51 conservato e allegare log `[TF1HERO]`, `[TF1MULTI]`, `[TF1FLIP]` oltre all'esito della singola matrice.

## Test host eseguibili

```bash
python3 tests/test_5g10_53_manifest.py
python3 tests/test_5g10_53_vanilla_heroes.py --original-archive '/percorso/alla/archivio-originale.zip' --original '/percorso/libduel_eng.prx'
python3 tools/validate_cards.py examples/5G10_53_vanilla_heroes/cards
python3 tools/check_vanilla_custom_ids.py '/percorso/alla/archivio-originale.zip' examples/5G10_53_vanilla_heroes/cards
```

L'archivio originale NON è incluso nel pacchetto (contiene asset di gioco di terze parti).

---

## readme-5g10-54-make-all-and-event-symbols

# TF1Effects 5G10.54 — `make all` + eventi simbolici Lua

Questa versione aggiorna la 5G10.53. Per generare il PRX e la struttura di rilascio, dalla cartella del progetto eseguire **solo**:

```bash
make all
```

Il Makefile principale ha già le impostazioni per il batch vanilla: `VANILLA_HERO_BATCH=1`, `NATIVE_TRIGGER_SUBSCRIPTIONS=1`, `NATIVE_FLIP_TRIGGER_PROBE=1`, `NATIVE_NORMAL_TRIGGER_PROBE=1`, `FUSION_TRIGGER_PROBE=1`, `FUSION_AB_VARIANT=1`, `LUA_COST_V1=1`. I diagnostici che alterano la configurazione del probe precedente sono disattivati (`FUSION_OBSERVER=0`, `SUMMON_ROUTE_PROBE=0`, `SUMMON_EVENT_TRACE=0`); il vecchio broker con ID hardcoded è disattivato (`NATIVE_MULTI_TRIGGER_PROBE=0`). Queste sono **impostazioni interne**: non serve copiarle nel comando. Le opzioni rimangono disponibili per test o rollback, senza incidere sulla semplicità della compilazione quotidiana.

`make all` usa Docker/PSPDEV come già previsto dal progetto. Crea `build/TF1Effects.prx` e `release/PSP/PLUGINS/TF1Effects/` quando la compilazione PSP riesce. Non è stato generato un PRX in questo ambiente, perché Docker/PSPDEV non è disponibile.

## Costanti Lua

Per le condizioni su eventi nativi di Evocazione usa:

```lua
return effect {
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.native_code == EVENT.NORMAL_SUMMON
    end,
    resolve = function(ctx)
        ctx:gain_lp(100)
    end
}
```

Le costanti disponibili sono:

| Nome | Codice nativo | Significato |
| --- | --- | --- |
| `EVENT.NORMAL_SUMMON` | `0x06` | Evocazione Normale |
| `EVENT.FLIP_SUMMON` | `0x07` | Evocazione per Scoperta *manuale* |
| `EVENT.SPECIAL_SUMMON` | `0x08` | Evocazione Speciale |

`EVENT` è creato nell'ambiente **isolato di ogni script Lua**. I codici numerici preesistenti funzionano ancora, ma i nuovi esempi usano i nomi. `EVENT.SPECIAL_SUMMON` **non** permette di distinguere automaticamente Fusione, Rituale o rianimazione: tutti appartengono potenzialmente all'evento Special. Non viene aggiunta alcuna nuova categoria di evento né modificato l'algoritmo nativo di attivazione.

## Batch pronto, senza immagini custom

Quattro cartelle non numeriche in `examples/5G10_53_vanilla_heroes/cards/` sono pronte per la copia in `PSP/PLUGINS/TF1Effects/cards/`. Nel solo `card.toml` è presente il Card ID; `effect.lua` non lo ripete:

| Mostro vanilla | Condizione Lua | Effetto atteso |
| --- | --- | --- |
| Avian, ID 6310 | `EVENT.NORMAL_SUMMON` | +100 LP solo Normal |
| Burstinatrix, ID 6311 | `EVENT.SPECIAL_SUMMON` | +200 LP solo Special |
| Clayman, ID 6312 | `EVENT.FLIP_SUMMON` | +300 LP solo Flip |
| Sparkman, ID 6313 | `return true` | +400 LP su Normal, Flip e Special |

È voluto che Sparkman usi `true`: consente tutti e tre gli eventi forniti dal broker senza una clausola ridondante. Il banco test resta formato da 12 casi (quattro carte × tre eventi), inclusi i controlli negativi.

Questi quattro Mostri Normali vanilla conservano database e immagini originali; non creare GIM. Evitare di mescolare esempi custom precedenti con gli stessi ID. Salvare una copia della 5G10.51, già validata in PPSSPP, prima di installare un PRX sperimentale.

**Flip Summon:** posizionare il mostro coperto e scoprirlo volontariamente in un turno successivo; scoprirlo con attacco/effetto non è il test equivalente.

## Validazione riproducibile sul computer host

```bash
python3 tests/test_5g10_54_default_build.py
python3 tests/test_5g10_53_manifest.py
python3 tests/test_5g10_53_vanilla_heroes.py
python3 tests/test_5g10_51_subscriptions.py
python3 tests/test_5g10_52_flip.py
```

I test host eseguono davvero Lua 5.4 e il codice C, ma **non certificano** la compilazione PSP o il comportamento in PPSSPP. La 5G10.51 è confermata runtime per Normal/Special; il Flip della 5G10.52 e il batch vanilla della 5G10.53/54 restano da provare in gioco.

---

## readme-5g10-55-release-packaging

# TF1Effects 5G10.55 — `make all` con release Eroi completa

Versione correttiva per la 5G10.54. Non richiede nuovi argomenti di compilazione.

```sh
make all
```

Dopo la compilazione PSP riuscita, devono essere presenti:

```text
release/PSP/PLUGINS/TF1Effects/
├── TF1Effects.prx
├── plugin.ini
└── cards/
    ├── 4661/           # esempi custom già nel repository
    ├── 4665/
    ├── hero-avian/
    │   ├── card.toml
    │   └── effect.lua
    ├── hero-burstinatrix/
    │   ├── card.toml
    │   └── effect.lua
    ├── hero-clayman/
    │   ├── card.toml
    │   └── effect.lua
    └── hero-sparkman/
        ├── card.toml
        └── effect.lua
```

I quattro Eroi non richiedono nuove immagini GIM: sono carte originali.
`card.toml` è l'unica fonte di `id`; Lua usa i simboli
`EVENT.NORMAL_SUMMON`, `EVENT.FLIP_SUMMON`, `EVENT.SPECIAL_SUMMON`.

## Test automatici disponibili (senza Docker)

```sh
python3 tests/test_5g10_55_release.py
python3 tests/test_5g10_54_default_build.py
python3 tests/test_5g10_53_manifest.py
python3 tests/test_5g10_53_vanilla_heroes.py
python3 tests/test_5g10_51_subscriptions.py
python3 tests/test_5g10_52_flip.py
```

**Esegui i test in sequenza**: alcune suite rigenerano fixture condivise
dentro `build/` e possono interferire l'una con l'altra se avviate in parallelo.

## Quando puoi verificare in PPSSPP

- Avian: +100 LP solo Normal Summon.
- Burstinatrix: +200 LP solo Special Summon.
- Clayman: +300 LP solo Flip Summon manuale.
- Sparkman: +400 LP su Normal, Flip e Special.

Il batch resta *non verificato su PPSSPP*; salva la precedente PRX 5G10.51.
Questa correzione agisce soltanto sul packaging della release, non
modifica l'architettura dei trigger.

---

## readme-5g10-56-host-card-staging

# TF1Effects 5G10.56 — fix Python packaging (PSPDEV Docker)

The PSPDEV Docker image can compile/link the PRX, but it has no `python3`.
The previous 5G10.55 ran `tools/stage_cards.py` *inside* the image after
`psp-prxgen` completed. This caused `make all` to fail with Error 127 despite
having successfully created `build/TF1Effects.prx`.

## Normal build

From the project root on Fedora:

```sh
make all
```

The outer (host) Makefile performs metadata generation with host Python,
then builds the PSP PRX with Docker, and **after Docker returns** invokes
`make stage-cards` on the host. No new compile flags or additional Python
install inside PSPDEV are needed.

## Recover the *already compiled* 5G10.55 release (without rebuilding)

From the extracted 5G10.55 project root on Fedora, use the existing script:

```sh
python3 tools/stage_cards.py --project . --output release/PSP/PLUGINS/TF1Effects/cards --include-heroes 1 --lua-engine 1
```

In 5G10.56, the equivalent shorter recovery command is `make stage-cards`.
Do not overwrite your runtime-confirmed 5G10.51 PRX without keeping a backup.

## Tests (host only)

```sh
python3 tests/test_5g10_56_host_packaging.py
python3 tests/test_5g10_55_release.py
```

The 4 vanilla HERO folders must appear under
`release/PSP/PLUGINS/TF1Effects/cards/`. A completed PRX build does not
validate the new Flip/vanilla-trigger hooks at runtime: PPSSPP tests remain
outstanding.

---

## readme-5g10-57-native-standby

# TF1Effects 5G10.57 — Standby Phase (sperimentale)

**Stato:** verificato sul computer host e sul PRX europeo originale (audit statico); **NON ancora verificato in PPSSPP**. L'ultima baseline confermata in gioco è **5G10.56** (Normal, Flip e Special, quattro Eroi vanilla).

## Obiettivo

Aggiungere un quarto momento di attivazione agli effetti custom usando il normale registro G1, senza introdurre un event bus parallelo. La nuova sottoscrizione `on = "standby_phase"` riguarda una finestra di Standby del motore originale, **non** tutte le fasi o tutti gli eventi dell'altro giocatore. Questa prima prova è *self*, non *other*.

## Compilazione

Da Fedora, nella cartella principale del progetto:

```sh
make all
```

Il flusso di build utilizza PSPDEV/Docker soltanto per il PRX e **Python 3 sul sistema host** per lo staging dei manifest, secondo la correzione 5G10.56. Non occorre passare flag. Salva il PRX 5G10.56 funzionante prima di installare il nuovo.

Il packaging finale deve contenere, oltre alle precedenti carte:

```text
release/PSP/PLUGINS/TF1Effects/cards/hero-neos/card.toml
release/PSP/PLUGINS/TF1Effects/cards/hero-neos/effect.lua
```

Per Neos non sono necessari GIM né modifiche alle statistiche o al database vanilla. Tutti e cinque gli Eroi sono già nel gioco originale.

## Il quinto esempio: Elemental HERO Neos, ID 6653

`card.toml` (unica dichiarazione dell'ID):

```toml
schema_version = 2
id = 6653
mode = "vanilla_effect"
```

`effect.lua`:

```lua
return effect {
    on = "standby_phase",
    condition = function(ctx, event)
        return event.native_code == EVENT.STANDBY_PHASE
    end,
    resolve = function(ctx)
        ctx:gain_lp(500)
    end
}
```

La cartella si chiama `hero-neos`; nessun `card_id` in Lua. `EVENT.STANDBY_PHASE` vale internamente `2`; Normal=6, Flip=7, Special=8 restano invariati.

## Matrice di test (5 carte x 4 eventi)

| Carta / evento | Standby (2) | Normal (6) | Flip (7) | Special (8) |
|---|---:|---:|---:|---:|
| Avian 6310 | – | +100 LP | – | – |
| Burstinatrix 6311 | – | – | – | +200 LP |
| Clayman 6312 | – | – | +300 LP | – |
| Sparkman 6313 | – | +400 LP | +400 LP | +400 LP |
| **Neos 6653** | **+500 LP (da confermare)** | – | – | – |

I 20 casi sono passati **nei test host (Lua reale, registro G1 e contesti simulati)**; non equivalgono ai 20 casi realmente osservati in PPSSPP.

### Prova PPSSPP quando disponibile

1. Installa la release, conferma l'avvio del duello e controlla nel log `[TF1STANDBY] subscribed=1` e `[TF1STANDBY] install=0 site=3FE3C`. `install=1` significa **nessuna sottoscrizione attiva**; valori negativi indicano un errore di installazione.
2. Evoca **Neos** e lascialo scoperto sul terreno attraverso l'inizio di una tua Standby Phase successiva. Verifica se i LP crescono di 500. Non dedurre dal test host che l'effetto si attiverà: il percorso nativo impone ancora un controllo sul record della carta.
3. Prova Normal, Flip e Special di Neos: non devono causare guadagni diagnostici. Ripeti un test per ciascuno dei quattro Eroi della baseline.
4. In caso di mancata attivazione, salva le righe `[TF1STANDBY]` e `[TF1SUB]` dal log. `matched>0` con `check2=0` può indicare che il filtro **nativo** di `record+0x38` ha respinto la richiesta; non aggirarlo arbitrariamente.
5. In caso di regressione, ripristina PRX e cartelle della 5G10.56; non sovrascrivere il plugin funzionante prima di fare la copia.

## Prova nativa, confini e caveat

PRX UE SHA-256: `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

- Produttore/scan nativo: `0x3FD9C`.
- Ramo originale *nessun ID della whitelist corrispondente*: `0x3FE3C (b 0x3FED4)` e delay slot NOP `0x3FE40`.
- L'adattatore intercetta **solo** quel ramo. Un ID sottoscritto passa al corpo originale a `0x3FE44`; le carte native conservano i confronti originali.
- A `0x3FE54` il motore legge `lhu 0x38($a2)` e a `0x3FE58` scarta la richiesta se zero. Non ne è ancora dimostrato il significato completo né se Neos lo soddisfi. **Questo controllo non è bypassato**.
- A `0x3FEB0` il gioco chiama `0x49E40`, come gli altri produttori già studiati. Il gruppo è G1 e l'evento è `0x02` **per questo percorso nativo**.
- Non è una prova che qualsiasi Mostro sul terreno debba attivarsi a ogni Standby. Se il controllo è specifico di un sottoinsieme di carte native, il prossimo passo sarà chiarirne la semantica prima di cambiare hook.
- Nessuna modifica agli effetti originali o al PRX su disco; il bridge opera solo in RAM in fase di test, con verifica delle due istruzioni originali prima dell'hook.
- Nessuna modifica all'attuale modello Lua per `on="monster_summoned"`. La nuova chiave `on="standby_phase"` è distinta e compilata solo nella modalità sperimentale.

## Verifiche host riproducibili

Da una copia che contenga il PRX originale per il controllo hash:

```sh
python3 tests/test_5g10_57_standby.py --original /percorso/legale/libduel_eng.prx
```

Il test viene eseguito anche senza `--original`, ma allora **non** verifica le 14 firme MIPS; nel report non si deve confondere il solo test Lua con l'audit binario.

Le regressioni legacy condividono file temporanei in `build/`: lanciarle **in sequenza**, mai in parallelo.

---

## readme-5g10-58-level4-hero-batch

# TF1Effects 5G10.58 — Batch multi-evento con soli Elemental HERO livello 4

**Stato:** host-verificato (C, Lua 5.4, registro G1, audit binario, staging). **Da testare in PPSSPP.** Baseline runtime sicura: 5G10.56. Standby `EVENT.STANDBY_PHASE` continua a essere sperimentale.

## Modifiche richieste

- **Solo Eroi Elementali vanilla di livello 4 attivi nel batch:** Clayman 6312 (Normale), Sparkman 6313 (Normale), Wildheart 6478 (Effetto).
- Avian 6310 e Burstinatrix 6311 sono **livello 3**; Neos 6653 è **livello 7**. Non vengono installati da `make all` nella 5G10.58.
- Bubbleman 6393 e Neo Bubbleman 6566 sono di livello 4, ma possiedono già G1 originale e sono **esclusi** per non sostituire callback native.
- Tre manifest `mode="vanilla_effect"`, nessuna modifica ai dati CardInfo, alle immagini, alle ricette o al PRX originale; un ID numerico solo nel TOML di ciascuna carta.
- Nuova sintassi opzionale `on = {"monster_summoned", "standby_phase"}`. Le vecchie stringhe `on="monster_summoned"` e `on="standby_phase"` rimangono valide. Lista arbitraria, duplicati e famiglie sconosciute rifiutati dal compilatore.
- Una sola voce G1 per carta, anche quando sottoscrive entrambe le famiglie.
- `make all` avvia la build PSPDEV come prima e **solo sul Fedora host** prepara la release con i nuovi tre script; nessun flag da digitare.

## Matrice di risultati per singolo evento (in condizioni normali: 5000 LP; avversario ha almeno un mostro)

| Carta | Normal | Flip | Special | Standby |
|---|---:|---:|---:|---:|
| Clayman (6312) | 0 | +300 | 0 | 0 (LP non sotto 4000) |
| Sparkman (6313) | +400 | +400 | +400 | +400 |
| Wildheart (6478) | 0 | 0 | +500 | +500 (avversario con mostro) |

## Casi aggiuntivi (oltre al primo Standby)

1. **Standby condizionale sui LP**: con Clayman scoperto, i propri LP devono essere **inferiori a 4000** e deve esserci almeno un mostro avversario per attivare +300; a 4000 o 5000 LP, non si attiva per questa condizione.
2. **Standby condizionale al terreno**: Wildheart +500 LP se almeno un mostro avversario è presente; nessun bonus quando il terreno avversario è vuoto.
3. **Condizioni combinate**: Clayman ha LP sotto 4000 ma senza mostri avversari: niente +300.
4. **Più carte pronte insieme**: Clayman, Sparkman, Wildheart scoperti sul terreno nella propria Standby, LP sotto 4000 e mostro avversario presente: **attesa diagnostica +1200 LP complessivi**, se il motore ammette ciascuna richiesta e la risolve esattamente una volta.
5. **Standby ripetuta**: lascia un Eroe sul terreno nelle Standby successive per controllare riattivazione, assenza di doppie esecuzioni nella stessa finestra e nessuna attivazione in fasi diverse.
6. **Mantenimento della baseline Evocazione**: Flip manuale Clayman +300; Normal/Flip/Special Sparkman +400; Special Wildheart +500. Questi eventi hanno condizioni separate da Standby ma usano la **stessa registrazione G1 della carta**.
7. **Effetto originale di Wildheart**: prova che le Trappole mantengano il comportamento vanilla atteso. Questa verifica funzionale non è stata effettuata sul computer host: sappiamo solo che non ha una voce G1 originale in collisione.
8. **Controlli negativi**: attivazione manuale in fase principale, eventi di evocazione non sottoscritti dalla condizione, carta assente dal terreno e fase avversaria non devono generare un guadagno attribuibile a questo test (eventuale comportamento avversario da verificare).

L'assenza del bonus Standby **non** prova un guasto nel Lua: la routine originale `0x3FD9C` controlla `+0x38` prima di chiamare `0x49E40`. La 5G10.58 mantiene questo gate e non modifica i valori vanilla. Il test PPSSPP deve confermare che la finestra raggiunga davvero le carte; non è garantito dalla sola prova C/Lua.

## Installazione e test

1. Salva una copia del PRX e delle cartelle della 5G10.56 già funzionante.
2. Dalla radice del progetto esegui `make all` su Fedora con il tuo Docker/PSPDEV configurato.
3. La cartella `release/PSP/PLUGINS/TF1Effects/cards/` deve contenere `hero-clayman/`, `hero-sparkman/`, `hero-wildheart/`. Deve **non** contenere `hero-neos`, `hero-avian`, `hero-burstinatrix` (salvo cartelle esterne aggiunte manualmente e che causano errore di ID duplicato).
4. Installa `release/PSP/PLUGINS/TF1Effects/` nell'istanza PPSSPP di prova. I file vanilla non richiedono GIM.
5. Esegui prima un test Normal/Flip/Special noto; poi i casi Standby in tabella, annotando le condizioni di LP e campo. Se un effetto non scatta, acquisisci righe `[TF1SUB]`, `[TF1STANDBY]`, `[TF1MULTI]` del debug log.

Le vecchie sottocartelle `examples/5G10_53_*` e `examples/5G10_57_*` sono conservate nel **progetto sorgente** per eseguire le regressioni storiche, ma **NON** sono incluse in `release` quando il profilo 5G10.58 è attivo.

## Comandi host di verifica (opzionali)

```
python3 tests/test_5g10_58_multi.py
make stage-cards
```

Se possiedi legalmente il PRX e il ZIP di gioco originali, il test accetta `--original <file.prx> --archive <original.zip>` per ripetere le firme MIPS e le proprietà dei tre Eroi. Questi materiali originali non sono inclusi nei pacchetti.

**Non dichiarare RUNTIME PROVEN per la Standby né per le sottoscrizioni multi-famiglia prima del test PPSSPP.**

---

## readme-5g10-59-symbolic-event-on

# TF1Effects — 5G10.59: exact symbolic `on` subscriptions

This is the default experiment when running **`make all`**. No feature flags required.
It extends the PPSSPP-proven 5G10.56 summon-trigger baseline; Standby is still an **unverified PSP runtime experiment**.

## Authoring: choose the exact native events

```lua
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE},
    resolve = function(ctx) ctx:gain_lp(100) end
}
```

The array means **OR**: either listed native event can propose the effect. The engine checks actual event membership before calling `condition`/`resolve`. Event codes have distinct subscription bits. A card with `EVENT.FLIP_SUMMON` alone is NOT admitted during Normal or Special Summons.

Supported symbols:
- `EVENT.NORMAL_SUMMON` = native `0x06`
- `EVENT.FLIP_SUMMON` = native `0x07`
- `EVENT.SPECIAL_SUMMON` = native `0x08` (not a Fusion-only predicate)
- `EVENT.STANDBY_PHASE` = native `0x02` (the native Standby scanner retains its original eligibility gate)

Lists must contain 1–4 **distinct** supported event codes; extra keys, gaps, duplicates, mixed numeric/string forms and unknown symbols fail closed. `EVENT.UNKNOWN` raises a Lua error. Lua evaluates these constants to integers: literals like `6` are technically equivalent, but use symbolic names in authoring.

**Backward compatibility:** `on = "monster_summoned"` remains a *family* subscription for native Normal, Flip, Special; `on = "standby_phase"` subscribes to Standby; and the old `on = {"monster_summoned", "standby_phase"}` combines the two families. Other Lua plans with no `on` retain their previous handling. **Do not mix** these legacy strings with numeric `EVENT.*` list entries.

`condition(ctx,event)` is OPTIONAL. Use it only for extra rules, e.g. low LP, a monster on the opponent field or event-dependent constraints; `on` performs exact event selection. Every card still has **one native Group-1 registration**, not a record per subscribed event.

## Active vanilla batch: Elemental HERO only (levels 3 and 4)

All five are already in the vanilla EU game. No GIM or new cardinfo records; ID only in each `card.toml`, not the directory or Lua script.

| ID | HERO | LV | Exact events | Effect |
|---|---|---:|---|---|
| 6310 | Avian | 3 | Normal, Standby | +100 LP on either |
| 6311 | Burstinatrix | 3 | Special, Standby | +200 LP (Standby only if own LP < 4000) |
| 6312 | Clayman | 4 | Flip, Standby | +300 LP (Standby only if own LP < 4000 AND opponent controls a monster) |
| 6313 | Sparkman | 4 | Normal, Flip, Special, Standby | +400 LP; demonstrates no redundant condition |
| 6478 | Wildheart | 4 | Special, Standby | +500 LP (Standby requires an opponent monster); **verify original trap immunity in PPSSPP** |

See `examples/5G10_59_symbolic_hero_batch/BATCH_TEST_MATRIX.csv` for 40 host-verifiable cases (20 event/card pairs + 20 Standby state cases). These are diagnostic effects, not balanced card text. This build deliberately omits high-level Neos and avoids vanilla cards with original Group-1 registrations such as Bubbleman. The native G1 exclusion guard is preserved.

## Build and test (Fedora)

```bash
make all
```

The build uses PSPDEV in Docker but runs `tools/stage_cards.py` on the Fedora host, after PSP packaging; no Python 3 is required in PSPDEV. The active batch is staged at `release/PSP/PLUGINS/TF1Effects/cards/hero-*/` with five TOML/Lua pairs. Preserve your working 5G10.56 PRX before installing the 5G10.59 experiment.

Host tests, run **sequentially** (they share generated `build/` files):

```bash
python3 tests/test_5g10_59_symbolic.py
python3 tests/test_5g10_59_reject_on.py
python3 tests/test_5g10_58_multi.py
```

`test_5g10_59_symbolic.py` optionally accepts `--original /path/to/libduel_eng.prx --archive /path/to/original-project.zip` to verify the SHA-256, Standby branch signatures and card level/kind across all EU language archives. `make stage-cards` can complete packaging without recompiling the PRX.

## Experimental limitations

- Host C/Lua 5.4 tests PASS; PSPDEV PRX compilation and PPSSPP runtime have **not** been executed for 5G10.59 here.
- Normal, Flip, Special worked in PPSSPP in 5G10.56; exact symbolic `on` logic is new and needs runtime confirmation.
- Standby (`0x02`) is **not** yet PPSSPP-confirmed. The native `record+0x38` gate remains intact; an LP gain at Standby is not guaranteed until tested in game.
- This is **self-card** trigger coverage only. These event codes are NOT universal "any monster" observer events.
- A Special Summon by a Spell, monster effect or other source is still Special `0x08`; `EVENT.SPECIAL_SUMMON` does not identify Fusion-only/Ritual-only provenance.

Preserve all logs in console; no overlays.

---

## readme-5g10-5-group1-lua-resolve

# TF1Effects 5G10.5 — Group 1 → Lua resolve proof (experimental)

## Scope

The 5G10.4 native Electrum-branch gate and the separate Group 1 entry remain intact.
The Group 1 `slot0` now dispatches the *existing* `tf1_lua_native_resolve` instead of a NO-OP, through the existing immutable-snapshot/worker mailbox.
It does not call the Lua VM from the native callback thread. The original Group 3 registration is deliberately untouched for this experiment.

**Important:** this is NOT a general `on`/`trigger` API, and it does not prove the native gate recognises every Fusion Summon method.

### Eligibility (fail closed)

An entry is admitted only if the custom card is `fusion_effect` and has an already compiled **Group 3 runtime Lua program** with **no `target`, `condition`, or `cost`**, including no static cost. No fixed card ID is used by the engine. Scripts with target selection (including the former 6830 bounce) stay Group 3-only in this experiment; they won't activate automatically.

The Group 1 slot0 also checks an eligible ID, event code 8, and zero native CardRefs before dispatch. The test does not change the native chain or select targets. If the game changes the event-code representation between slot2 and slot0, the resolver fails closed and logs `rejected > 0`.

### Critical source fixes

- `src/main.c`: `tf1_fusion_trigger_probe.h` is now included independently of `TF1_FUSION_OBSERVER` (was incorrectly nested; caused undeclared function build errors with the default flags).
- Split the seven-argument `[TF1TRIG]` line into two-argument calls, since PPSSPP truncates the original format.
- `src/tf1_registry.c`: Group 1 `slot0` routes into `tf1_ftp_lua_resolve`; `slot2` still uses event-code-8 check. Group 3 unchanged.

### How to test in PPSSPP

1. Back up your working PRX and `PSP/PLUGINS/TF1Effects/cards/6830/effect.lua`. This source ZIP does **not** contain your actual TOML/GIM setup. Keep those external assets unchanged.
2. Temporarily replace the deployed card's `effect.lua` with `examples/6830/effect.lua`, containing only `resolve=function(ctx) ctx:gain_lp(1000) end`. This *must* be done before starting a duel / loading the Lua plans.
3. Run `make clean && make all` (Fedora with PSPDEV / Docker available) and install the newly produced PRX. Fully restart PPSSPP.
4. Confirm `[TF1TRIG] group-1 Lua plans=1` (assuming only 6830 is eligible) and `[TF1TRIG] gate install=0` (0 = successful install).
5. Fusion Summon 6830, let its native Group 1 chain resolve, and check whether your LP increase by 1000. Do **not** activate the optional Group 3 manual effect during this observation.
6. Check `slot2`, `slot0`, `lua_dispatch`, `rejected` counters; then test a separate manual activation. The `lua_dispatch` counter only means the C resolver was called, **not** that the Lua request or LP change succeeded.
7. As a negative control, restore the target-based bounce script and restart PPSSPP: Group 1 plan count should be 0, and manual Group 3 should still work.

Log extraction:

```sh
grep -aE '\[TF1TRIG\]|5G5 card=6830|5G5.*runtime|5G5.*request' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

### Host verification

`make test-fusion-trigger-probe` builds with system `cc` and tests admissibility, dispatch, and invalid contexts. It does not verify worker execution on PSP.
This environment has neither PSPDEV nor Docker; no precompiled PRX is supplied. Full `make all` must be run on your Fedora machine.

### Later milestones

5G10.6: native target selection in Group 1, using the already validated R5 bridge.
Then separately design the Lua authoring API (event registration, predicates, optional/mandatory timing, and multi-effect cards) based on the native ABI. Never assume a new trigger is supported until its native event semantics have been audited.

---

## readme-5g10-60-validation

# TF1Effects 5G10.60 — Aggiornamento correttivo della 5G10.59

Questa versione include soltanto due correzioni emerse nell'audit del codice:

1. **Broker G1**: gli hook senza candidati (ritorno `1`) sono considerati saltati correttamente, non falliti; la disponibilità è stabilita dopo i quattro produttori, compresa la Standby. Un fallimento di hook richiesto disattiva il broker.
2. **Lua `EVENT`**: le quattro costanti simboliche sono ora *read-only*; `on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE}` continua a significare OR. Le dichiarazioni `on` legacy restano supportate.

Nessun cambiamento al batch, ai Card ID o agli hook MIPS. Sono ancora inclusi Avian, Burstinatrix, Clayman, Sparkman e Wildheart (solo LV3–4). Il Card ID resta nel TOML. I tre trigger Normal/Flip/Special sono stati confermati nel gioco con la versione 5G10.56; Standby e le nuove sottoscrizioni esatte NON hanno ancora una conferma PPSSPP.

Compilazione su Fedora con Docker PSPDEV:

```bash
make all
```

Verifiche host aggiuntive:

```bash
python3 tests/test_5g10_60_audit.py
python3 tests/test_5g10_59_symbolic.py
python3 tests/test_5g10_59_reject_on.py
```

Le suite di regressione 5G10.50–5G10.59 e lo staging delle cinque cartelle sono state eseguite con successo. Per dettagli e limiti vedere `RAPPORTO_5G10_60.md`.

---

## readme-5g10-61-release-contract

# TF1Effects 5G10.61 — Validazione del contratto di distribuzione

Questo aggiornamento della 5G10.60 corregge esclusivamente il packaging dei manifest e il parsing del `card.toml` in C. Non cambia né il comportamento atteso degli effetti né gli hook nativi.

Da Fedora, con il consueto Docker PSPDEV:

```bash
make all
```

Verifiche host indipendenti:

```bash
python3 tests/test_5g10_61_release_contract.py
python3 tests/test_5g10_55_release.py
python3 tests/test_5g10_59_symbolic.py
make stage-cards
```

Lo staging rifiuta più di 24 script Lua, più di 24 nuove carte custom database, override vanilla senza `effect.lua`, schema non uguale a 2 o `mode` sconosciuto. Descrizioni multilinea TOML con triplette di apici singoli o doppi vengono lette in maniera coerente dal parser Fedora e dal lettore manifest PSP.

**Batch attivo invariato:** Avian, Burstinatrix, Clayman, Sparkman e Wildheart (tutti vanilla LV3–4), Card ID soltanto nel TOML, `on = {EVENT.*}` come OR. Nessun nuovo test PPSSPP eseguito qui; la Standby resta da validare in gioco. Baseline runtime confermata: 5G10.56.

---

## readme-5g10-63-end-phase-batch

# TF1Effects 5G10.63 — End Phase native G1, batch di cinque HERO vanilla

**Base di partenza:** 5G10.61, confermata preliminarmente in PPSSPP anche su Standby. Questa versione NON è ancora stata compilata con PSPDEV o provata in PPSSPP.

## Compilazione

Dalla directory che contiene `Makefile`, su Fedora con PSPDEV/Docker configurato:

```bash
make all
```

Il packaging viene eseguito da Python sul sistema host, **non** nel container PSPDEV. La release finale si trova in `release/PSP/PLUGINS/TF1Effects/`, con `TF1Effects.prx`, `plugin.ini` e `cards/hero-*` già pronti. Backup del PRX funzionante prima dell'installazione. Non servono GIM: le cinque carte sono vanilla.

**Nuovo evento sperimentale:** `EVENT.END_PHASE` (codice nativo `0x05`). Si combina con `EVENT.NORMAL_SUMMON`, `EVENT.FLIP_SUMMON`, `EVENT.SPECIAL_SUMMON`, `EVENT.STANDBY_PHASE` usando una lista OR, sempre una sola registrazione G1 per carta. ID soltanto in `card.toml`, non in `effect.lua` o nella directory.

L'adattatore patcha il solo salto di **non-correspondence** del catalogo End Phase originale a `0x3B6DC`, lasciando intatti il ramo originale, il controllo field `record+0x38` e `0x3B76C → 0x49E40`. Non esegue Lua nel produttore; il motore nativo decide la finestra e ammette la richiesta, il broker G1 verifica poi la condizione Lua e risolve.

## Controlli rapidi (prima di fare tutte le combinazioni)

1. Compilazione e apertura duello: nessun crash, log `[TF1MULTI] native_hooks_ready=1` e `[TF1END] install=0` se ci sono sottoscrittori.
2. Con **solo Sparkman (6313)** scoperto sul tuo terreno, termina il turno: atteso **+400 LP** durante l'End Phase, non due volte per la stessa finestra. Ripeti al turno successivo. Controlla anche il turno avversario e registra l'eventuale attivazione (non presumere a priori la finestra precisa).
3. Con **solo Avian (6310)** scoperto, attendi End Phase: **+100 LP**. La sua Normal e la sua Standby devono ancora dare +100 LP.
4. Con **solo Burstinatrix (6311)** sul terreno, verifica End con LP **5000** (+200) e **3500** (0); la sua Standby fa l'opposto (0 con 5000; +200 con 3500).
5. Con **solo Clayman (6312)**, End con terreno avversario **vuoto** (+300) / **occupato** (0); la sua Flip Summon deve rimanere +300.
6. Con **solo Wildheart (6478)**, End con LP 3500 e mostro avversario (+500), mentre con 5000 LP o terreno avversario vuoto non deve attivarsi. Verifica che la sua immunità vanilla alle Trappole sia conservata.

Le attese End si riferiscono a quando l'evento nativo viene effettivamente emesso per la carta scoperta. Se il gate nativo `record+0x38` lo impedisce, la prova in PPSSPP è un **FAIL informativo**, non un motivo per bypassare subito la regola originale.

## Matrice degli eventi base (LP 5000; avversario con 1 mostro)

| Eroe, ID | Standby `0x02` | End `0x05` | Normal `0x06` | Flip `0x07` | Special `0x08` |
|---|---:|---:|---:|---:|---:|
| Avian 6310 | +100 | +100 | +100 | 0 | 0 |
| Burstinatrix 6311 | 0 | +200 | 0 | 0 | +200 |
| Clayman 6312 | 0 | 0 | 0 | +300 | 0 |
| Sparkman 6313 | +400 | +400 | +400 | +400 | +400 |
| Wildheart 6478 | +500 | 0 | 0 | 0 | +500 |

**25 prove base.** Evocazione per Scoperta = Flip Summon volontaria di un mostro precedentemente Posizionato, non semplice scoperta in battaglia.

## Matrice delle condizioni di End Phase

| LP prima dell'End | Campo avversario | Avian | Burstinatrix | Clayman | Sparkman | Wildheart |
|---|---|---:|---:|---:|---:|---:|
| 5000 | con mostro | +100 | +200 | 0 | +400 | 0 |
| 3500 | con mostro | +100 | 0 | 0 | +400 | +500 |
| 5000 | vuoto | +100 | +200 | +300 | +400 | 0 |
| 3500 | vuoto | +100 | 0 | +300 | +400 | 0 |

**20 prove di contesto End** (alcune ripetono intenzionalmente la matrice base).

## Matrice delle condizioni di Standby (controllo di regressione)

| LP prima della Standby | Campo avversario | Avian | Burstinatrix | Clayman | Sparkman | Wildheart |
|---|---|---:|---:|---:|---:|---:|
| 5000 | con mostro | +100 | 0 | 0 | +400 | +500 |
| 3500 | con mostro | +100 | +200 | +300 | +400 | +500 |
| 5000 | vuoto | +100 | 0 | 0 | +400 | 0 |
| 3500 | vuoto | +100 | +200 | 0 | +400 | 0 |

**20 prove Standby**, per **65 verifiche** complessive contando 25+20+20. Testa un Eroe alla volta per evitare guadagni che fanno cambiare la soglia LP di un altro effetto. Testa anche l'End Phase dell'avversario e gli End successivi, segnando gli esiti anziché supporre in anticipo se le finestre siano per entrambi i partecipanti.

## Diagnostica

Log PPSSPP: `$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log`.

- `[TF1SUB]` — sottoscrizioni per singolo ID (campo `E` = End)
- `[TF1END] subscribed=...` — numero di iscrizioni End
- `[TF1END] install=... site=3B6DC` — hook End installato; 0 = successo, 1 = saltato perché senza iscritti, negativo = errore
- `[TF1END] seen=... matched=...` — carte passate dal ramo non-match e riconosciute dal broker
- `[TF1END] check5=... resolve5=...` — callbacks G1 End ricevute/eseguite
- `[TF1MULTI] native_hooks_ready=1` — broker operativo

Se `[TF1END] matched` cresce ma `check5` no, indagare il gate native `+0x38` e il filtro 0x65AE0. Se `check5` cresce ma `resolve5` no, studiare condition Lua/chain. Se `resolve5` cresce ma LP non cambia, osservare mailbox ed esito del backend LP.

## Perché battaglia e distruzione non sono ancora attivate

Il PRX originale mostra `0x34868 a0=0x12 → 0x34870 jal 0xA9E94` e `0x348C0 a0=0x13 → 0x348C4 jal 0xA9E94`: sono indizi concreti dei produttori di eventi attacco e Battle Step, **ma non dimostrano ancora un produttore G1 per ogni carta custom**. Analogamente, la distruzione richiede corretta distinzione fra combattimento, effetto, uscita dal terreno e invio al Cimitero. Non aggiungere prematuramente `EVENT.ATTACK_DECLARED` o `EVENT.DESTROYED` alla DSL: il loro percorso di ammissione verrà prima reverse-ingegnerizzato e validato.

## Evidenze e limiti

La verifica host usa il vero Lua 5.4 e il registro G1 del plugin (65 casi) e l'originale PRX UE SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`. Il bridge è stato assemblato con Clang/MIPS32r2. **Non** sono stati eseguiti `make all` con PSPDEV né un nuovo duello PPSSPP su questa build.

---

## readme-5g10-64-battle-and-summon-methods

# TF1Effects 5G10.64 — Tre eventi battaglia + analisi delle Evocazioni Speciali

**Base:** 5G10.63 End Phase. **Compilazione:** `make all` dalla directory che contiene `Makefile`; non sono necessari flag. Staging su Fedora, `release/PSP/PLUGINS/TF1Effects/` con i cinque Eroi vanilla e le due carte custom precedenti. **Non includere nello stesso profilo altre cartelle dei cinque Eroi**. Conservare la build 5G10.61 osservata funzionante in PPSSPP.

## Implementato: tre ulteriori eventi nativi sperimentali

Il `libduel_eng.prx` EU originale (SHA256 6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91) contiene producer per i codici `0x12`, `0x14`, `0x16`, tutti con un percorso verso la routine nativa `0x49E40`. Il broker G1 riconosce questi tre codici, li sottoscrive in `event_mask` a 32 bit, e lascia decidere al gioco quando presentare una candidatura.

| Nuovo simbolo | Codice | Significato osservato nel PRX | Stato |
|---|---:|---|---|
| `EVENT.ATTACK_DECLARED` | `0x12` | dichiarazione di attacco | implementato; G1 PPSSPP da provare |
| `EVENT.DAMAGE_STEP_STARTED` | `0x14` | Damage Step | implementato; G1 PPSSPP da provare |
| `EVENT.BATTLE_DESTROYED` | `0x16` | mostro distrutto e inviato in battaglia (non distruzione per effetto) | implementato; G1 PPSSPP da provare |

Le cinque sottoscrizioni precedenti Normal/Flip/Special/Standby/End rimangono attive. Non sono stati inseriti nuovi hook MIPS. Una sola registrazione G1 per carta. Questi tre eventi hanno *origine nel producer originale* ma il fatto che `0x49E40` venga chiamata **non prova ancora che ogni carta del broker venga ammessa**: per questo il log distingue callback vista, candidatura rifiutata, check positivo e resolve.

In Lua, una dichiarazione di esempio è:

```lua
return effect {
    on = { EVENT.NORMAL_SUMMON, EVENT.ATTACK_DECLARED, EVENT.DAMAGE_STEP_STARTED },
    condition = function(ctx, event)
        return event.native_code == EVENT.ATTACK_DECLARED
            or event.native_code == EVENT.DAMAGE_STEP_STARTED
            or summon_type(event, "normal")
    end,
    resolve = function(ctx) ctx:gain_lp(100) end
}
```

`ctx.event_code` è disponibile anche durante `resolve(ctx)` per distinguere quale evento nativo sta risolvendo. I nuovi `event.type` sono rispettivamente `attack_declared`, `damage_step_started`, `battle_destroyed`. Non viene inventato un bersaglio di attacco, un attaccante o la causa della distruzione.

## Evocazioni Speciali — classificazione corretta

La sottoscrizione `EVENT.SPECIAL_SUMMON` (`0x08`) copre le Evocazioni Speciali ammesse dal broker. **Non** codifica automaticamente il metodo. In questa versione `summon_type(event,"normal")`, `"flip"` e `"special"` funzionano come *categorie* sulla base del codice nativo verificato. `summon_type(event,"fusion")` e `"ritual"` restano **false** finché non si ricostruisce una provenienza nativa affidabile; nessuna carta viene falsamente classificata per il suo tipo (es. Mostro Fusione rianimato != Evocazione per Fusione). I simboli `EVENT.FUSION_SUMMON` e `EVENT.RITUAL_SUMMON` non sono attualmente disponibili; la VM li rifiuta esplicitamente anziché attivare un evento sbagliato. NON considerarli implementati.

Per preparare la ricerca dei metodi, il broker registra una coda **limitata di dati grezzi** per gli eventi code8 delle carte con G1 custom: `[TF1SUM] id=... source=... flags=... payload=... op0=...` e `[TF1SUM] lost=...`. Nessuno di questi valori è, da solo, un metodo di Evocazione. `tools/compare_5g10_64_summon.py primo.log secondo.log` confronta solo osservazioni dello **stesso ID** e NON deduce metodologie. La traccia *non registra automaticamente* mostri Fusione/Rituale non iscritti al nostro broker: per confrontare una vera Fusione o un Rituale servirà un successivo probe nativo read-only dedicato ai loro percorsi.

## Test PPSSPP rapidi (un Eroe alla volta)

1. Verifica `make all`, apertura duello, log `[TF1MULTI] native_hooks_ready=1` e `install=0` per End/Standby; backup del PRX confermato 5G10.61.
2. **Avian 6310** scoperto: dichiara un attacco; nuovo evento `0x12` atteso **+100 LP** se il candidato G1 viene ammesso.
3. **Burstinatrix 6311** scoperta: entra in Damage Step; nuovo evento `0x14` atteso **+200 LP** se la finestra viene consegnata.
4. **Clayman 6312**: fai avvenire una distruzione in battaglia e osserva il log prima di inferire a quale carta viene notificato `0x16`; se il gioco rimuove il mostro prima della callback, il broker può non ricevere una candidatura.
5. **Sparkman 6313**: sottoscritto a tutti gli otto eventi; verifica anche le cinque finestre precedenti, e che ogni evento aggiunga +400 senza ripetizioni arbitrarie. **Wildheart 6478** conserva la sua immunità alle Trappole.
6. Per confrontare due fonti di Evocazione Speciale sullo **stesso Sparkman**, prova Evocazione tramite effetto dal Deck (Cyber Jar) e rianimazione dal Cimitero (Premature Burial). Salva due ritagli del log con `[TF1SUM]`, confronta con lo script. Questo è *solo* uno studio dei dati nativi, non una prova Fusione/Rituale.
7. Per Fusione/Rituale: annota come controllo futuro una Fusione genuina con Polymerization, un Rituale originale con carta Rituale 6617 e la rianimazione degli stessi mostri. **La 5G10.64 non classifica ancora questi metodi**: la prossima fase richiederà un osservatore nativo specifico su questi percorsi.

### Diagnostica

```bash
L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1(BATTLE|SUM|END|STANDBY|MULTI|SUB)\]' "$L" | tail -100
```

`[TF1BATTLE] seen=a,b,c rejected=d,e,f` distingue un ingresso G1 da un rifiuto di contesto. `[TF1BATTLE] checks=a,b,c resolves=d,e,f` indica candidati superati ed effetti effettivamente invocati; ordine dei tre campi: **18/20/22**. Se `seen=0` dopo il test, NON supporre automaticamente che manchi il producer: può mancare l'ammissione della carta in G1 o la finestra scelta.

## Verifiche host e limite runtime

- `python3 tests/test_5g10_64_battle.py --original /percorso/libduel_eng.prx` (opzionale PRX originale) controlla le tre famiglie, le firme G1 e 80 esecuzioni di callback C/Lua5.4; non riproduce il vero duello PPSSPP.
- `python3 tests/test_5g10_64_summon_compare.py` verifica la comparazione senza attribuzioni metodologiche inventate.
- `make stage-cards` prepara sette directory, `make -n all` verifica il percorso di compilazione; la PRX finale PSPDEV NON è stata compilata nell'ambiente dell'assistente.
- `MATRICE_TEST_5G10_64_80.csv` registra 40 prove evento base, 20 di contesto Standby e 20 End. Le prove battaglia sono **aspettative condizionate alla conferma della consegna nativa**, non successi PPSSPP già documentati.

---

## readme-5g10-65-self-other

# TF1Effects 5G10.65 — Normal Summon self / other / any

Data: 14 novembre 2026. Sorgente completo derivato da 5G10.64.

## Compilazione

Da questa directory (contiene `Makefile`):

    make all

Usare `release/PSP/PLUGINS/TF1Effects/` per l'installazione su PPSSPP dopo **compilazione PSPDEV riuscita**. Conservare il vecchio PRX come fallback.

Gli esempi attivi si trovano in `examples/5G10_65_identity_hero_batch/cards/` e sono copiati automaticamente da `make all` in `release/PSP/PLUGINS/TF1Effects/cards/` insieme alle due carte storiche 4661/4665. Le vanilla HERO non richiedono immagini GIM.

## Nuova sintassi (solo NORMAL_SUMMON)

L'ambito `observe` è opzionale e si applica **soltanto a EVENT.NORMAL_SUMMON**, senza cambiare gli altri eventi della stessa sottoscrizione.

    return effect {
        on = { EVENT.NORMAL_SUMMON },
        observe = "other", -- oppure "self" o "any"
        condition = function(ctx, event)
            return event.card ~= nil and event.card ~= ctx.self
        end,
        resolve = function(ctx)
            ctx:gain_lp(200)
        end
    }

- `observe` omesso oppure `"self"`: solo l'Evocazione Normale del titolare dell'effetto; è il default storico.
- `"other"`: solo un **altro mostro fisico**, incluso un altro esemplare della stessa carta.
- `"any"`: entrambi, con una sola registrazione Group-1 per la carta.
- `event.card` e `ctx.self` sono riferimenti opachi; `==` confronta identità fisica (generazione duello, controller, ID, serial di 9 bit). L'ID stampato **non basta**.
- Il selettore NON estende `other` agli eventi Flip, Special, Standby, End e Battle; queste finestre restano come nella 5G10.64.

## Producer originale e nuovo bridge

Nel PRX EU originale, la Normal Summon arriva al collector nativo per i mostri osservatori attraverso `0x1E45C -> 0xB97F4`, mentre la Flip usa il distinto sito `0x1ED68` verso lo stesso collector. La 5G10.65 sostituisce **solo** la chiamata Normal `0x1E45C` con un adattatore che esegue prima il collector originale (gli effetti nativi non vengono bypassati), poi scandisce gli osservatori vanilla iscritti `other`/`any` sul terreno, scoperti, escludendo la carta evocata. Per ognuno invia una richiesta codice6 alla queue G1 originale `0x49E40`, con l'identità della carta evocata codificata nel terzo argomento `event_payload`. Nessuna variabile globale “ultima carta evocata”.

Il tag del payload è privato del bridge e viene controllato nei callback C; gli script non accedono a seriali o puntatori PSP. In caso di errore degli hook, la readiness G1 viene negata (fail closed).

**Stato:** verifica statica delle istruzioni MIPS originali, regressioni host Lua5.4, test C con identity reali simulate e modulo MIPS32r2 compilato; l'ammissione dei nuovi osservatori `other` dalla queue **non è ancora stata validata in PPSSPP**. Non interpretare test host come prove di gameplay.

## Batch vanilla (LV3/LV4)

| Carta | ID | Normal propria | Normal di un altro mostro | Testo del filtro |
|---|---:|---:|---:|---|
| Elemental HERO Avian | 6310 | +100 LP | 0 | default self |
| Elemental HERO Burstinatrix | 6311 | 0 | +200 LP | observe other |
| Elemental HERO Clayman | 6312 | 0 | +300 LP | observe other |
| Elemental HERO Sparkman | 6313 | +400 LP | +400 LP | observe any |
| Elemental HERO Wildheart | 6478 | 0 | +500 LP | observe other |

La matrice `MATRICE_TEST_5G10_65_PPSSPP.csv` include prove sequenziali e regressioni, non solo LP dei singoli script. Per testare più osservatori contemporaneamente attenzione agli effetti preesistenti di Standby e End Phase.

## Diagnostica

- `[TF1MULTI] native_hooks_ready=1`: bootstrap del broker; cercare anche `other=1`.
- `[TF1OTHER] install=0 site=1E45C observers=4`: hook normale attivo e quattro profili con osservazione di altre carte.
- `[TF1OTHER] normal=... request=... queued=... skipped=...`: attività del producer e risultati della queue. `queued` significa che la funzione di accodamento nativa ha restituito successo; non prova da solo che Lua sia stato eseguito.
- `[TF1MULTI]` counters `checks/resolves` per evento6: verificare l'avvenuta esecuzione.

Se `normal` cresce ma `queued` resta zero, l'ammissione nativa della queue potrebbe rifiutare la richiesta e sarà necessaria un'analisi del contesto. Se `normal` non cresce, verificare il producer/hook o la condizione originale che raggiunge `0x1E45C`. Se Lua non si attiva a fronte di `queued`, acquisire log e test della specifica carta; non alterare arbitrariamente il codice originale.

---

## readme-5g10-66-relocated-other-hook

# TF1Effects 5G10.66 — Runtime JAL relocation fix

## Real runtime evidence (PPSSPP 5G10.65)

- `original effect-only loaded=5`: all five vanilla HERO scripts were discovered.
- `[TF1NORMAL] install=0 ... seen=1 matched=1`: old self Normal-Summon interception worked.
- `[TF1OTHER] install=-3 site=1E45C observers=4`: new other-observer hook rejected its site.
- `[TF1MULTI] native_hooks_ready=0`: global G1 broker was disabled, so Avian's valid +100 LP effect was never checked (`checks=0`).

## Verified code defect and repair

The original EU `libduel_eng.prx` contains on-disk `JAL 0x0C02E5FD` at `+0x1E45C`, pointing to the native collector at `+0xB97F4`. The PSP module loader relocates JAL addresses (R_MIPS_26); the 5G10.65 hook incorrectly required the **unrelocated on-disk word** in live RAM, returning `-3` on an otherwise valid installation.

The 5G10.66 installer now calculates the expected live word from `duel->text_addr + 0xB97F4`, preserves the original delay slot and, if a post-install verification fails, restores the **relocated** word rather than the disk word. Unknown instructions continue to fail closed without overwriting them; the hook is not installed blindly.

The new producer is now optional for *global readiness*. If it fails, existing self/Flip/Special/Standby/End effects remain enabled. OTHER-specific subscriptions cannot activate until the new hook installs. PPSSPP debug logging now prints two substitutions per line (the emulator rejected 4+ parameters with `UNIMPL fmt`).

**The Normal self/other Lua scripts, card.toml, G1 queue ABI, source identities, and five HERO test cards were not modified.** No other patch point was changed.

## Build and deploy

From the directory containing `Makefile`:

    make all

Copy all of `release/PSP/PLUGINS/TF1Effects/` (including freshly built `.prx` and `cards/`) to PPSSPP, replacing the previous plugin after backing it up. Fully restart PPSSPP. A real PSPDEV build has **not** been performed in the assistant's environment.

## Focused runtime validation

1. Start a duel with Avian 6310; Normal Summon Avian. Expected **+100 LP**.
2. Check log: `[TF1NORMAL] install=0`; `[TF1OTHER] install=0`; `[TF1MULTI] native_hooks_ready=1 other=1`.
3. With Burstinatrix 6311 face-up, Normal Summon another monster. Expected **+200 LP** from Burstinatrix.
4. Normal Summon Burstinatrix alone. Expected **0 LP** from its own Normal Summon.
5. Two physical copies of Sparkman 6313 (one already face-up): Normal Summon the second; expected **+800 LP** total.
6. Flip Summon another monster in front of Burstinatrix: expected **no +200 LP** from her `observe="other"` subscription.

Log extraction command:

    L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1(OTHER|MULTI|NORMAL|HERO|SUB)\]' "$L" | tail -100

If `install=-3` persists, the updated installer reports `want_jal`, `found_jal`, `want_delay`, `found_delay`: submit those lines before any more changes.

## Host checks actually run

- Real Lua 5.4 / G1 C identity suite with same-card IDs, distinct serials and four simultaneous observers: PASS.
- Invalid Lua `observe` specifications: PASS.
- 5G10.60, 5G10.61, 5G10.63, 5G10.64 targeted regressions: PASS.
- Normal-hook source compiled by Clang for MIPS32r2: PASS.
- `make stage-cards`: 5 HERO + 2 old custom card dirs: PASS.
- `make -n all`: Docker/PSPDev build command inspected: PASS.
- **PSPDEV real build and PPSSPP 5G10.66 execution: NOT RUN.**

---

## readme-5g10-6-explicit-on

# TF1Effects 5G10.6 — Explicit `on` / Group 1-only event script

## What changed

Starting from the PPSSPP-confirmed **5G10.5 Group1LuaResolve**, this milestone
adds an *explicit* Lua `on` key to the existing, generic per-card runtime engine.
The known Group 1 callback and the original native gate are retained.

For a validated TOML `fusion_effect` card with a **single** runtime Lua effect,
`on = "monster_summoned"` now registers **only in native Group 1**. Its Group 3
manual callback is **not** inserted into the custom registry. The previous
`on`-less script continues to behave as in 5G10.5 (both manual and automatic)
for backward-compatible regression testing.

Example: `examples/6830/effect.lua`:

```lua
return effect {
    card_id = 6830,
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.type == "monster_summoned"
            and event.native_code == 8
            and event.card_id == ctx.card.id
    end,
    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
```

A missing `condition` is valid too. The native Group 1 `slot2` checks event code
8 before invoking Lua. If present, `condition(ctx, event)` is a read-only Lua
worker callback performed via the existing bounded mailbox, and must return a
boolean. `resolve(ctx)` continues to use the proven 5G10.5 worker bridge.

### The event object, in this milestone

- `event.type`: `"monster_summoned"` (name of the currently observed native
  Group 1 path, not an independent universal event bus).
- `event.card_id`: card ID of the current native Group 1 effect lookup.
- `event.native_code`: the checked six-bit native code, `8` for this path.
- `event.method`: **not available**. DO NOT write `event.method == "fusion"`.
  The unchanged native branch checks bit `0x01` of transient summon flags,
  but its precise mapping to each summon method has **not** been established.
  This implementation does *not* claim to distinguish Fusion Summons from
  other summoning methods that might reach that gate.

To avoid misrepresenting native semantics, `event:contains(...)` and
`event:was_summoned_by(...)` are **not** implemented yet. The `on` value
`"fusion_summoned"` is intentionally rejected until supported by native
reverse-engineering evidence. No `card_id == 6830` special case was added to
any plugin source.

### Guardrails / limitations

Only `on = "monster_summoned"` on validated **custom Fusion Effect** cards is
accepted for this milestone; unknown `on` values or other card kinds fail
closed at load. The Group 1 path accepts optional `condition` and a `resolve`
function but **rejects `target` and `cost`** (including static/dynamic costs),
because the Group 1 selector/cost callback topology is not yet validated.
Multiple effects per card and mandatory/non-chain semantics are future work.

The separate `on_fusion_summoned` observer from 5F.1 is unrelated and remains
observer-only; it must not be substituted for the native Group 1 effect.

### Build / deployment on Fedora

This ZIP includes **source and example files**, not a compiled PRX and not your
actual `cards/6830/card.toml` or GIM images. Preserve those installed assets.

1. From the extracted source directory: `make test-explicit-on` (host preflight).
2. Build with the project toolchain: `make all` (Docker + PSPDEV).
3. Back up the currently installed `TF1Effects.prx` and
   `PSP/PLUGINS/TF1Effects/cards/6830/effect.lua`.
4. Deploy the new `build/TF1Effects.prx` and copy
   `examples/6830/effect.lua` to the installed `cards/6830/effect.lua`.
5. **Fully restart PPSSPP**, then Fusion Summon 6830 using Polymerization.
   Expect +1000 LP after the native Group 1 effect resolves and **no manually
   activated Group 3 effect** from this Lua script.
6. Attempt to summon the card through other allowed methods to determine
   whether those also reach the observed Group 1 gate. Do not assume the path
   is Fusion-only without this control test.

PPSSPP log diagnostic (single-line command):

```sh
grep -aE '\[TF1TRIG\]|5G5.*6830|5F1 card=6830|registry bind' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

### Host validation in this package

`tests/test_5g10_6_explicit_on.py` builds a host C/Lua test. It checks:
- successful parsing of `on` with event-aware `condition(ctx,event)`;
- worker delivery of the native code and effect card ID;
- native Group 1 registration, **no Group 3 registration**;
- Group 1 callback execution (+1000 LP);
- rejection of malformed events, unsupported card kinds and `on` values,
  and cost/target declarations;
- an ordinary Lua target/bounce path still working beside the new trigger.

Earlier host regressions on condition/cost/target/combined pipeline were run
successfully in this environment. **No PSP binary was built or runtime-tested
here** because Docker/PSPDEV is not available; PPSSPP validation is pending.

---

## readme-5g10-7-native-summon-trace

# TF1Effects 5G10.7 — Native Summon Trace (read-only diagnostic)

**Starting point:** the PPSSPP-validated 5G10.6 `on = "monster_summoned"` Group 1-only effect. This package does NOT implement `event:was_summoned_by("fusion")`: no tested correspondence between TF1 native fields and Fusion/other Special Summons is available yet. Mislabeling the native code `8` as "fusion" would be an unjustified guess.

## What this changes

- The two already-proven Group 1 callbacks (`slot2` feasibility and `slot0` Lua resolution) now **optionally capture an immutable raw snapshot** of the input native context; the snapshots are printed on the existing worker thread.
- No new native JAL or branch hooks. The original admission and event-code `8` checks, Lua runtime scheduling, `on`, and Group 3 suppression remain unchanged. The wide `FUSION_OBSERVER` (259-site probe) remains OFF by default.
- A 64-entry bounded queue is used; repeated consecutive identical snapshots are collapsed. A full queue drops only diagnostic records, **never callback execution**. The log reports cumulative `lost` and `collapsed` counts. The worker drains at most 8 records per diagnostic cycle; it never logs inside a native effect callback.
- Each observation prints `[TF1EVT]` fields (`seq`, `stage`, `card`, `code`, `source`, `flags`, `payload`, `parameter`, `operands`, `refs`, `operand0`, `result`). `source` is the raw 16-bit `Tf1EffectContext.source_event`, `flags` is its **separate** `runtime_flags` member. `payload` is uninterpreted 32-bit native data. The plugin does NOT dereference it or assign any guessed meanings.
- `stage=1` = Group 1 feasibility check; `result=1` means accepted by the existing gate and condition, `0` means rejected. `stage=2` = Lua resolve dispatched; `result` is the native resolver return status, **not** proof that LP changed. `stage=3` = native slot0 rejected before dispatch.
- `code` equals `(source >> 6) & 0x3F` and currently must be `8` for activation. **8 is a native packed event code, not an established Fusion Summon method identifier.**
- Trace is enabled for `make all` in this diagnostic ZIP (`SUMMON_EVENT_TRACE=1`). To disable it for normal use, build with `make all SUMMON_EVENT_TRACE=0`. To disable the entire experimental native Group1 extender, also set `FUSION_TRIGGER_PROBE=0`; do not disable the extender while keeping trace enabled.

## What Lua should be installed?

**Keep your current working `cards/6830/effect.lua` unchanged** and keep the working GIM/TOML files. The raw trace is in native C and does not require any Lua API changes.

If you want a **simpler example without an explicit magic 8**, `examples/6830/effect_no_magic.lua` uses `on = "monster_summoned"` and just `resolve`, with no `condition`. The C `slot2` callback already enforces `native_code == 8` for that event, so you do not need to repeat the check in author scripts. This simplifies the script; it still **does not** guarantee "Fusion only".

## Build and install on Fedora

```sh
make test-native-summon-trace
make batch-check
make all
```

Back up the working PRX and deploy **only** the newly built `build/TF1Effects.prx`. Close and restart PPSSPP completely. Keep your external assets under `cards/6830` intact. PSPDEV/Docker target compilation and game execution have not been run in the authoring environment; host C and Lua regressions pass.

## Controlled PPSSPP test

1. **Fusion**: Fusion Summon custom 6830 using Polymerization. Confirm the expected +1000 LP and no manual activation. Let the duel continue briefly so worker logs flush. Capture all `[TF1EVT]` lines after the summon in `fusion.log` (command below).
2. **Non-Fusion Special Summon of the SAME CARD**: in the same duel after the proper Fusion Summon, put 6830 into the Graveyard and bring it back with Monster Reborn (if legally available). If this cannot be arranged, report the limitation rather than treating another summon as equivalent. Confirm whether +1000 LP triggers again. Capture only **new** `[TF1EVT]` lines in `reborn.log` using the second command below. Observe `stage=1` / `stage=2` and raw fields.
3. Optionally try other ways to Special Summon **6830**. A Ritual or Normal Summon **of a different card** will not produce `[TF1EVT]` in this version: we instrumented only the custom Fusion-effect Group 1 callbacks, not a universal summon event bus. Do not interpret an absent record for other cards as evidence about method flags.
4. If a comparison shows a stable distinguishing field, review actual vanilla callback use and perform negative controls before mapping it to a semantic API. Otherwise the next research step must inspect another native event producer, not fake `event.method`.

After step 1:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -a '\[TF1EVT\]' "$LOG" > fusion.log
```

After step 2 (same PPSSPP session; capture only new lines):

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -a '\[TF1EVT\]' "$LOG" | tail -n +$(( $(wc -l < fusion.log) + 1 )) > reborn.log
```

Quick side-by-side (from the project root):

```sh
python3 tools/compare_summon_traces.py fusion.log reborn.log
```

**Important:** A repeated Group 1 callback can occur during feasibility checks; one snapshot is not necessarily one successful Summon. Distinguish observations from on-screen outcomes. `lost > 0` indicates incomplete recording; repeat the test under lighter logging. If the game hangs or crashes, restore your backed-up 5G10.6 PRX immediately.

---

## readme-5g10-8-native-summon-origin

# TF1Effects 5G10.8 — Native Summon Origin Analysis (upstream checkpoint)

**Starting point:** 5G10.7, confirmed by the user in PPSSPP: custom Fusion card 6830 gains 1000 LP when Fusion Summoned, does *not* gain LP when revived from the Graveyard, and does *not* offer manual field activation. Do not change the working `cards/6830/effect.lua`.

## What was learned from the previous log

The earlier `[TF1TRIG]` aggregate rose from `checks=5 custom_pass=3 slot2=3 slot0=3 lua_dispatch=3` to `checks=9 custom_pass=4 slot2=3 slot0=3 lua_dispatch=3`. That is consistent with an additional custom-ID match that did not reach the Group 1 feasibility/resolution callbacks, but the earlier 5G10.7 `[TF1EVT]` only observed those callbacks, not the preceding decision point. Aggregate counters alone cannot timestamp or classify a Summon.

## What this diagnostic changes

- Adds **stage 0**, logged as `[TF1ORIGIN] seq=N candidate=6830`, to the **existing** native custom-card comparison at `libduel_eng +0x1FD74`. This is the function `tf1_ftp_match` already invoked by the working Group 1 trampoline. It records an eligible custom-card ID that matched the plugin predicate **before the vanilla downstream summon flag / callback gate**.
- Stage 0 is recorded in the **same bounded 64-record ring** as the 5G10.7 `stage=1` feasibility check and `stage=2` Lua dispatch, so `seq` values preserve observation order within the callback producer. The queue still coalesces consecutive identical records and reports `lost`, `collapsed`; logs are drained only on the worker.
- Fixes PPSSPP's `sceKernelPrintf` formatting issue: `[TF1EVT] source`, `flags`, `payload`, `operand0` now print as **unsigned decimal** with `%u`. Those are the exact raw integers (not a semantic conversion); convert to hex offline if useful. Existing comparator accepts both the old hexadecimal and new decimal formats.
- Adds a **cumulative-snapshot comparison utility** `tools/compare_summon_origin.py` to separate Fusion and Reborn intervals, and host fixture tests.
- **No extra JAL hooks**, no changes to the original `+1FEFC` branch, Group 1 behavior, Lua parser, Group 3 suppression, `on`, or card data. The much wider `FUSION_OBSERVER=1` probe remains disabled by default.

## Limits of inference

- `TF1ORIGIN` is a *candidate-card lookup*, **not a Summon**, not an admission verdict, and has no `Tf1EffectContext`. It cannot contain `event.method`, `source_event` or summon flags; those fields are not fabricated.
- `native_code == 8` remains a packed Group 1 event code, **not** a proven Fusion method identifier.
- Even if stage 0 appears after revival but stage 1/2 do not, we will know only that the paths diverge **after the custom ID match and before the Group 1 callback**. We cannot yet attribute this to the native flag at +0x1FEFC without inspecting or instrumenting that individual decision, or comparing more vanilla effects.
- If no stage 0 appears on Reborn, the upstream path is different or was not reached; absence of an observation is not a proof about the game's general Summon implementation.
- No support for `event:was_summoned_by("fusion")` yet. Implementing that based on an unverified bit would be misleading.

## Build/test on Fedora

From the extracted project directory:

```bash
make test-native-summon-origin
make batch-check
make all
```

The diagnostic build defaults to `SUMMON_EVENT_TRACE=1` and `FUSION_TRIGGER_PROBE=1`. `FUSION_OBSERVER=0` (259 JAL call sites) stays off. For a normal lower-noise build, `make all SUMMON_EVENT_TRACE=0` after this study.

Back up your functioning plugin and replace **only** the PRX, keeping the installed TOML/GIM/Lua files unchanged:

```bash
D="$HOME/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects"; cp "$D/TF1Effects.prx" "$D/TF1Effects.prx.before-5G10_8" && cp build/TF1Effects.prx "$D/TF1Effects.prx"
```

Restart PPSSPP fully. Check `[TF1TRIG] gate install=0 ...` in the log; if not, *do not* interpret absent trace as a negative result. Revert to the backed-up PRX if any unexpected hang or regression occurs.

## Controlled experiment with cumulative snapshots

**Use the same PPSSPP session and duel**, and let the plugin worker flush log records between each action. Use a card 6830 already properly Fusion Summoned before trying Monster Reborn. Capture three cumulative filtered snapshots to keep event order and separate intervals:

1. Before summoning 6830, run:

   ```bash
   L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1ORIGIN\]|\[TF1EVT\]|\[TF1TRIG\]' "$L" | grep -av 'sceKernelPrintf' > before.log
   ```

2. Fusion Summon 6830 with Polymerization, observe the +1000 LP, then run:

   ```bash
   L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1ORIGIN\]|\[TF1EVT\]|\[TF1TRIG\]' "$L" | grep -av 'sceKernelPrintf' > fusion.log
   ```

3. Send that 6830 to the Graveyard, revive it with Monster Reborn, note whether LP change, then run:

   ```bash
   L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1ORIGIN\]|\[TF1EVT\]|\[TF1TRIG\]' "$L" | grep -av 'sceKernelPrintf' > reborn.log
   ```

4. Compare only lines added in each window:

   ```bash
   python3 tools/compare_summon_origin.py before.log fusion.log reborn.log
   ```

Do not restart PPSSPP or rotate/truncate its log between snapshots. If the comparison reports a changed prefix, recapture a controlled run. Send the **three log files** and tell me whether each action succeeded. When `lost>0`, repeat under lighter logging: a full queue drops diagnostic records, never callback execution.

## Host verification

`make test-native-summon-origin` checks the extended 5G10.7 native callback fixture, trace/no-trace compilation, ordering of `stage=0` and `stage=1`, absence of fabricated event context at stage 0, and the synthetic snapshot comparison utility. `make batch-check` covers the broader project. Neither proves PSP runtime behavior. No PSPDEV/Docker compiler or PPSSPP runtime is available here; you will build the PRX on Fedora and validate in PPSSPP.

---

## readme-5g10-9-event-contract

# 5G10.9 — Safe Event Contract (scoped Group 1)

## Goal and baseline

Based on PPSSPP-confirmed 5G10.8. Keep `on` as the event **string**; keep all filters in `condition(ctx, event)`. Preserve Group 1/Group 3 registration, no new JAL hooks, no guessing that native code 8 means Fusion. This milestone adds the smallest safe identity-aware event contract for the **existing self-only Group 1 callback**. This is not general event dispatch for other monsters.

## Contract available now

- `ctx.card`: preexisting metadata table (`id`), unchanged.
- `ctx.self`: opaque, read-only, **per-callback** effect-source reference with `.id` and numeric `.controller`. It is a Lua userdata, **not** a PSP pointer and not a mutable card-state table. The physical source serial remains private in the immutable game-thread-to-worker snapshot.
- `event.type = "monster_summoned"`, `event.card_id`, `event.native_code` keep the 5G10.8 semantics for existing Lua scripts.
- `event.card`: the **same opaque reference** as `ctx.self`, **only** in the previously verified own-card Group 1 candidate callback when a nonzero native source serial is available. `event.card == ctx.self` then uses object identity, **not** Card ID. If source identity cannot be captured, `event.card` is absent and the check fails closed.
- `summon_type(event, "normal"|"special"|"fusion"|"ritual")`: API scaffolding; returns false on missing/unclassified `event.summon`. Currently **the game-thread adapter never publishes event.summon**, so ALL those queries return false for real Group 1 events. This is intentional and does not decode `native_code=8` as a method.

## Examples and important limitations

`examples/6830/effect.lua` is intentionally untouched; continue using it as the known-good PPSSPP baseline. Optional probe `examples/6830/effect_event_contract_probe.lua` checks `event.card == ctx.self` and gives +1000 LP. It does NOT filter by Fusion method and should only be tested against the currently restricted Group 1 path. Do **not** add `summon_type(event, "fusion")` to the installed script yet: the helper fails closed until a method is verified and supplied by a future native adapter.

Other-monster events (`event.card ~= ctx.self`) are **not implemented**. The current callback is invoked in the owner's own Group 1 path; another instance's summon is not broadcast to the owner. Per-call opaque identity does not guarantee comparisons across multiple callbacks or games, and it must not be persisted in script state. Do not expose raw source serials, MIPS pointers, or guess the event subject from `card_id` in unrelated callbacks. Controller values are currently the native 0/1 relative to the duel; schema conversion into a richer player ref is deferred.

## Tests

Run from the project directory:

```sh
make test-explicit-on
make test-native-summon-origin
make batch-check
make all
```

The updated 5G10.6 host regression fixture additionally checks read-only `ctx.self`, object identity `event.card == ctx.self`, rejection if the native serial is missing, and safe fallback for unclassified `summon_type`. The new code does not install hooks or alter the previous Group 1 registration or resolver.

PSPDEV/Docker and PPSSPP are not available in the build environment here; `make all` and in-game validation must be performed on Fedora. Back up the known-good PRX before installing 5G10.9; keep original Lua for an initial regression test. Then, optionally, copy the probe Lua to `cards/6830/effect.lua` and confirm +1000 LP only on Fusion and no manual activation/revival.

## Next native analysis before generalized event API

1. Audit vanilla summon-trigger callback registration and distinguish owner versus summoned subject independently.
2. Capture **verified** summon type/method and source/destination controller across normal, fusion, ritual, graveyard revival and another monster's summons.
3. Once subject identity is recoverable, introduce a separate event card reference; only then support `event.card ~= ctx.self` and verified `summon_type(event,"fusion")` in gameplay.

---

## readme-5g2-1-native-lookup-trace

# 5G.2.1 — Dian Keto native lookup trace (diagnostic build, not a fix)

This branch starts from **5G.2**, retaining its Lua script, card 4348 override and game integration unchanged. It only adds instrumentation to isolate why the game displays vanilla +1000 despite a READY Lua +1500 plan. The prior hang was avoided by removing the custom Fusion card folder; **do not restore that folder during this test**. Keep 5F.1 backed up.

## What is measured

The existing main MIPS lookup hook increments counters (no new hooks):

- `lookup total`: number of calls entering the installed main-effect lookup.
- `card4348 groups`: attempts to look up 4348 in effective groups 0,1,2,3.
- `matched`: an override entry was returned by the custom search. Only one registered custom effect (4348) is enabled in this build.
- `resolve`: the custom Dian Keto resolve callback was entered.
- `badctx`: the callback was entered with a null or non-4348 context.
- `lprc`: return code from native `effect_gain_lifepoints`, default -999 means never called.

Counter writes are volatile with no allocation, printfs or Lua calls in any duel callback. The worker prints a snapshot about once per second. No field/LP polling or changes to game-state data. Instrumentation changes the lookup hook instruction count and PRX layout: use for diagnosis only. Host tests do **not** validate actual PSP runtime behavior.

## Build

From this folder, use the exact same flags as the previous 5G.2 build:

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 CARD_DIR=src/cards_lua ACTIVE_CARD_IDS=4348 ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Keep only `cards/4348/effect.lua` for this test. Restart PPSSPP, initiate **one duel**, activate original Dian Keto. Its effect may still be vanilla; the purpose is to report WHY. Collect:

```sh
grep -inE '5G2|registry groups|hook install|duel LOADED' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

## Interpreting the counters

- `lookup total=0`: hook may not be reached in current game state.
- `total>0`, `card4348 groups=0,0,0,0`: no main-effect lookup for 4348 observed; inspect other native effect paths or card identity.
- `card4348 groups` increments in **group != 0**, `matched=0`: group/context routing mismatch (our registration is in group 0).
- `card4348 groups[0]` increments, `matched=0`: registry compare or table pointer issue.
- `matched>0`, `resolve=0`: the scheduler does not call the custom slot0 (inspect the original slot4=0xA4934 and callback lifecycle, and whether other records are used).
- `resolve>0`, `badctx>0`: incorrect context at callback, guard causes no action.
- `resolve>0`, `lprc != 0`: native gain LP API reported a failure.

Only promote a fix after a confirmed result; do not change Lua syntax or invent a new native selector path.

---

## readme-5g2-2-lua-only-boot

# 5G.2.2 — Lua-only original card startup fix (Dian Keto 4348)

## Diagnosed regression

5G.2.1's `module_start` called `tf1_dynamic_scan_once()` while `DYNAMIC_CARDS=1`.
If `cards/4348/` contained `effect.lua` but no `card.toml`, the directory scan
correctly returned zero *new* cards; the old startup code incorrectly treated
that as a fatal condition and exited before the Lua worker was even created:

```
[TF1M] 5A1 skip id=4348 missing card.toml
[TF1M] 5A1 discovery complete count=0 added=0
[TF1M] 5A1 no valid TOML cards; vanilla untouched
```

## Fix, intentionally narrow

If discovery returns **exactly zero**, and Lua support is compiled in, start
`MainInit()` immediately after configuring the plugin's own injector base.
This creates the **existing worker** and lets the previously implemented 5G2
loader, native effect registry and 5G2.1 lookup trace run. Critically the
original-card-only route skips the EBOOT inventory, graphics and custom-card
hooks, because there are no custom cards to publish. If discovery fails with
an actual negative error, startup still stops. For builds without Lua, old
zero-card behavior is retained. Nonempty custom-card rosters still use the
same existing startup sequence.

The existing `tf1_try_install_card_db()` checks the ownership guard and is a
no-op without it. Rental index installation also checks the dynamic count.

This is **not** a fix for any unresolved native lookup-group or Dian Keto
`slot4` issue. It fixes the fatal zero-card startup and unlocks the existing
5G2.1 diagnostic evidence. The PSP build and PPSSPP gameplay are NOT verified.

## Test only original Dian Keto

Keep exactly `PSP/PLUGINS/TF1Effects/cards/4348/effect.lua` (no `card.toml`).
Do not restore the custom Fusion card during this isolation test.

Host checks:

```sh
python3 tests/test_5g2_2_boot_path.py
python3 tests/test_5g2_minimal.py
```

PSPDEV build (same flags as 5G2.1):

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 CARD_DIR=src/cards_lua ACTIVE_CARD_IDS=4348 ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Back up the last functional PRX, install the newly built PRX and restart
PPSSPP. Check that the log includes `5G2.2 Lua-only mode`, `MainInit worker`,
`5G2 plan READY`, `duel LOADED`, `hook install`, `5G2.1 lookup trace enabled`.
Then activate Dian Keto once and check 5G2.1 counters for **which stage** fails.
No claim is made that the LP change will already work.

Command, after closing PPSSPP:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aF '[TF1M]' "$LOG" | tail -n 80
```

---

## readme-5g2-minimal-lua

# TF1Effects 5G.2 — first Lua-described effect (experimental)

## Goal / baseline

Start from **5F.1 SafeLuaBridge** (the last version confirmed in PPSSPP for consecutive duels). No field polling, new MIPS hook, additional effect PRX or native summon trigger is introduced. This is a **single, existing vanilla Spell card** test: Dian Keto, EU original external **Card ID 4348**. It intentionally does **not** involve custom 6830 or the Fusion system.

The **human-facing Lua syntax** is:

```lua
return effect {
    card_id = 4348,
    resolve = { gain_lp(1500) }
}
```

The ordinary Dian Keto resolves for +1000 LP. The deliberately non-vanilla **+1500 LP** distinguishes a working Lua-driven override from silent vanilla fallback. You can change the amount in the Lua file (1..16000) and restart PPSSPP to reload, without recompiling the PRX; this first version intentionally supports **only one gain_lp operation** for this one existing card. Unsupported steps/fields must fail closed, NOT be ignored.

## What is actually connected

1. The original worker starts the existing resident 5F.1 Lua VM.
2. At startup it reads `ms0:/PSP/PLUGINS/TF1Effects/cards/4348/effect.lua` when `LUA_MINIMAL_TEST=1` was used at build time.
3. Lua runs **only during startup in the worker** and returns an author-friendly table. The compiled scalar plan is validated and published to the native code.
4. `tf1_registry_bind()` uses the existing main-effect registry (exact original card group). With no valid plan, **the 4348 override is omitted**, so the lookup falls through to vanilla. There is no Lua execution in a duel callback.
5. The native `resolve` function reads the scalar plan and calls the previously reverse-engineered **`effect_gain_lifepoints(ctx, amount)`**, with normal native scheduler completion. The original `src/cards/card_4348.c` is unchanged: the opt-in probe uses `src/cards_lua/card_4348.c`.

## Required host validation

```bash
make lua-minimal-host-test
```

This compiles and exercises the **actual 5F.1 Lua engine with the new typed plan**, tests invalid programs, 3 simulated duel lifecycles and script-driven +1500/+2000 amounts, then builds the actual registry with the C callback and checks fail-closed vanilla fallback. Host uses a system Lua 5.4 shared library where the pinned vendor sources have not been fetched. Neither host success nor a C syntax check implies PSP runtime success.

## Build

From this project root, using Fedora + Docker PSPDEV, run the following exact command. `lua-setup` fetches verified vanilla Lua 5.4.9 before compilation, exactly as in 5F.1. Stop PPSSPP before swapping plugins.

```bash
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 CARD_DIR=src/cards_lua ACTIVE_CARD_IDS=4348 ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

The opt-in build validates `ACTIVE_CARD_IDS=4348`, `CARD_DIR=src/cards_lua` and `LUA_ENGINE=1`; otherwise the build fails. **Do not combine with any other active compiled Spell card in this probe.** The dynamic TOML/graphics settings remain unchanged from your verified 5F.1 configuration.

Back up the installed, proven **5F.1** `TF1Effects.prx` before replacing it with the newly generated PRX from `release/` (see the build output for the exact path). Put `examples/5G2_4348/effect.lua` at `ms0:/PSP/PLUGINS/TF1Effects/cards/4348/effect.lua` in the PPSSPP PSP user directory. The `cards/6830` TOML, GIM files and Lua script may remain in place.

## Controlled PPSSPP validation

1. Start PPSSPP **cold**, load TF1 and check the menu comes up.
2. Check in the debug log for `5G2 plan READY card=4348 op=gain_lp amount=1500` and `5G2 original card=4348 lua status=1 ready=1`.
3. Start **one duel** (not three yet). Activate the **existing original Dian Keto** (4348). It should grant **1500 LP, not 1000**, and not require a target.
4. If this succeeds, end the duel and start a **second** duel. Confirm the same effect works after the module UID changes.
5. If the game hangs before the first duel or the effect does not change, **revert to saved 5F.1**, retain the failed 5G.2 log, and do not add other changes. The code is not yet runtime proven.

Useful focused log extraction (for a log containing older test sessions, inspect only the last current session):

```bash
grep -inE '5G2|5F1 vm|duel LOADED|duel unloaded|hook install|registry bind|MEMBLOCK_ALLOC_FAILED|Invalid memory|Exception|Fatal' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -100
```

Expected when Lua is **missing or invalid**: `5G2 original card=4348 lua status=0/-7 ready=0`. The published effect group must not contain the 4348 override. This is intentionally NOT reported as an in-duel Lua error.

## Evidence/limitations

- Host Lua parser and registry/callback tests: local verification; see `tests/test_5g2_minimal.c` and `tests/test_5g2_registry.c`.
- PSPDEV native compilation: **not available/verified in this environment**.
- PPSSPP runtime, including plugin relocation and module layout: **not yet verified**.
- `effect.lua` for other cards continues to use the 5F.1 worker lifecycle API; general dynamic effect registration is **not** part of this test.
- Native group/registry path is reused unchanged, but this opt-in build still changes the main PRX binary layout. A successful host test does not rule out the relocation-sensitive startup problems seen in 5F.2.
- This milestone does not include costs, target selectors, multi-step effects, dynamic triggers, arbitrary Lua callback execution or multi-card generic registry. Those come after the first minimal runtime proof, using the existing native probe results as backend adapters.

---

## readme-5g3-1-metadata-fix

# 5G.3.1 — Lua native empty-card metadata build fix

Fixes a build-only regression in 5G.3: when `LUA_NATIVE_V2=1` and `ACTIVE_CARD_IDS=` is empty, host-side `prepare-metadata` deliberately creates a **zero-byte** `build/tf1_cards.inc`. Previously Makefile.psp demanded the file be nonempty (`test -s`), aborting with `Run host prepare-metadata first`.

The Makefile now requires only that the file **exist** in Lua Native V2 mode (`test -f`), retaining the original nonempty test for other modes. There is no runtime engine, registry or Lua behavior change; PSPDEV and PPSSPP validation remain pending.

Build as for 5G.3:

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Keep the working 5G.2.2 PRX as rollback. Validate only Dian Keto `cards/4348/effect.lua` with `gain_lp(1900)` in the first runtime test. This package is source-only, PSPDEV build not performed here.

---

## readme-5g3-2-player-target

# TF1Effects 5G.3.2 – Relative player recipients for Lua draw/gain_lp

**Based on 5G.3.1** (which the user confirmed working for successive draw + LP gain in PPSSPP, after correcting Makefile metadata with sed). The 5G.3.1 PRX remains the fallback until 5G.3.2 passes in-game testing.

## API

```lua
return effect {
    card_id = 4348,
    resolve = {
        draw(1),                     -- current effect controller (default)
        gain_lp(1900, "self"),       -- explicit current effect controller
        draw(1, "opponent"),         -- opponent of current effect controller
        gain_lp(300, "opponent")    -- opponent of current effect controller
    }
}
```

- Both arguments are positional. `draw(count [, player])`, `gain_lp(amount [, player])`.
- Valid player values: exactly `"self"` and `"opponent"`, case-sensitive. Omission defaults to `"self"`. Explicit nil, numeric players, extra arguments, unknown fields and unsupported operations fail closed; vanilla remains active if a script fails authoring/compilation.
- `"self"` means the controller of the **resolving effect**, not permanently player 0 and not necessarily the active turn player. `"opponent"` means `get_effect_opponent(ctx)`, which resolves the other side (0↔1) using the native effect context. No player/controller pointers are exposed to Lua.
- Only synchronous native operations are supported, with existing 5G.3 limits: `draw` 1–5, `gain_lp` 1–16000, up to eight operations. Costs, select, target cards, optional branches and asynchronous selections are not implemented.
- This is **player recipient**, not a card-targeting operation. It does not select a card on the field/hand/graveyard.
- The resolved native callbacks remain Lua-free, using the same proven 5G.3 `effect_draw(ctx,n)` and `effect_gain_lifepoints(ctx,n)` calls for default/self and the existing `effect_draw_for_player(player,n)`, `effect_gain_lifepoints_for_player(player,n)` for opponent.
- `gain_lp(N, "opponent")` is rejected (not ignored) in legacy 5G.2 mode when `LUA_NATIVE_V2=0`.

## Compile

From this extracted source folder with the existing Docker/PSPDEV toolchain:

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

`ACTIVE_CARD_IDS=` must stay empty. The **5G.3.1 Makefile correction is included** so an empty `build/tf1_cards.inc` is accepted in native Lua mode.

## Focused in-game test (Dian Keto only)

1. Back up 5G.3.1 PRX. Exit PPSSPP completely before copying the rebuilt `TF1Effects.prx` to the installed plugin directory.
2. Keep **only** `cards/4348/effect.lua`, with the content of `examples/5G3_2_4348/effect_opponent.lua`. Other card scripts, including the experimental custom Fusion ID 6830, should remain absent for this smoke test.
3. Launch a duel with Dian Keto in your deck. Make sure the opponent has enough cards in their Deck to draw.
4. Resolve Dian Keto. **Expected:** opponent draws **one** card, opponent gains **300 LP**; your own LP and hand do not change due to Dian Keto. This is deliberately different from the vanilla 1000 LP effect.
5. Optional separate test: use `effect_mixed.lua` to verify both sides in one resolution, with own draw 1 / own +1900 LP / opposing draw 1 / opposing +300 LP. Restart PPSSPP between script changes.
6. Collect concise plugin log lines if the result differs:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aF '[TF1M]' "$LOG" | tail -n 70
```

Unique new log marker: `5G3.2 player recipient enabled (self/opponent)`.

## Host verification

- `python3 tests/test_5g3_native.py`: validates defaults, explicit self/opponent, two opposite source controllers, multi-step execution, malformed arguments and fallback for invalid scripts.
- `python3 tests/test_5f1_bridge.py`: worker-only Lua lifecycle regressions.
- `python3 tests/test_5g2_minimal.py`: legacy Dian Keto behavior and rejection of unsupported player argument.

**This environment cannot compile PSPDEV PRX or execute PPSSPP.** Host tests are not proof of runtime opponent behavior. Keep 5G.3.1 as recovery and confirm the test in the real game before adopting 5G.3.2 as the new baseline.

## After user confirms the opponent test

Integrate existing reverse-engineered `cost` and `select` native procedures into the shared resolver/scheduler in small milestones. Avoid reimplementing the game engine, event timings or inventing a synchronous workaround for native callbacks that suspend and resume.

---

## readme-5g3-generic-native-lua

# 5G.3 — Generic native Lua plan registry (experimental)

**Baseline:** forked exclusively from **5G.2.2 Lua-only Boot Fix**, which the user confirmed at +1500 LP and +1900 LP in PPSSPP. The **5G.2.2 ZIP remains the recovery baseline**. This is an opt-in source upgrade; it is *not PSP runtime-proven* until the user tests it.

## What this milestone does

- Eliminates the card-specific C registration for ID 4348 **in `LUA_NATIVE_V2=1` mode**: `ACTIVE_CARD_IDS` must be empty; no card source is compiled.
- At plugin worker startup, reads directory names under `ms0:/PSP/PLUGINS/TF1Effects/cards`. An existing original card with **exactly one verified mapping to one original main group** and a valid `<ID>/effect.lua` produces one immutable native program (maximum 24 scripts, maximum 8 operations each).
- The existing PSPModBase lookup hook and 5G.2.2 Lua-only startup path remain. The registry publishes a normal sorted native group entry and shares **one** resolver callback across all selected original IDs. Lua runs only in the worker, never from native callbacks.
- Supported authoring operations in this milestone: `gain_lp(N)` where 1 <= N <= 16000 and `draw(N)` where 1 <= N <= 5. They may be composed in a sequence. These are *synchronous* native operations, **not** a general asynchronous selection protocol.
- Unsupported `cost`, `select`, `check`, `optional`, filters, secondary registries, multi-group effects and all other DSL features are explicitly rejected, with no override. Invalid or missing scripts leave vanilla effects intact.
- Existing cards need only `effect.lua`, no `card.toml`. The script's `card_id` must match the numbered folder. Original effect *timing, activation, limits and secondary policies* are **not guaranteed** for every ID merely because a main group is mapped. Mapping is not proof of full compatibility; initially test **only 4348**.

### First in-game smoke test — **one card, one operation**

Leave *only* `cards/4348/effect.lua` installed, with:

```lua
return effect {
    card_id = 4348,
    resolve = {
        gain_lp(1900)
    }
}
```

For in-game validation, do NOT install `examples/5G3_4348/effect_multi_host.lua`. Multi-step native sequencing has passed host tests but not the PSP gameplay test. Also leave the Fusion 6830 folder out while isolating the test.

Build from the new extracted folder (PSPDEV via Docker):

```bash
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

**Do not use `ACTIVE_CARD_IDS=4348` or `CARD_DIR=src/cards_lua` in this mode**: that is the older per-card C pipeline. `ACTIVE_CARD_IDS=` must be empty.

Before installing, back up the working 5G.2.2 PRX. Exit PPSSPP before replacing the PRX; rerun PPSSPP to reload the Lua script. Record whether the duel starts and whether Dian Keto awards +1900 LP. New log markers:

- `5G2.2 Lua-only mode (no custom card.toml); starting effect worker`
- `5G3 plan READY card=4348 group=0 ops=1`
- `5G3 original script scan plans=1`
- `registry groups=1,0,0,0`
- `5G3 native registry active programs=1`

Read only filtered log lines, since PPSSPP can produce gigantic logs:

```bash
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aF '[TF1M]' "$LOG" | tail -n 70
```

## Host validation (completed; PSPDEV and PPSSPP not available in author's environment)

```bash
make lua-native-v2-host-test
python3 tests/test_5f1_bridge.py
python3 tests/test_5g2_minimal.py
```

Checks cover original group map, two distinct original IDs, sequential actions, fallback, invalid operations, `card_id` validation, directory scanning, registry publication, loading across three consecutive simulated duels and no plan left after VM shutdown.

## Subsequent expansion

Add `cost`, `select`, `optional`, target persistence and other previously reverse-engineered primitive adapters to the **same** shared native program and native scheduler contract. Do not expose implementation offsets, slot numbers or thread scheduling to card authors. Complex effects must not be approximated with immediate C actions inside `resolve`.

---

## readme-5g4-0-native-lp-cost

# TF1Effects 5G.4.0 – Native fixed LP cost in Lua

**Status:** source + native host tests PASS; PSPDEV PRX and PPSSPP tests NOT run here. Developed from the user-provided 5G.3.2. No source or PRX of 5G.3.1 was modified in-place. Version 5G.3.1 is the last runtime-confirmed recovery baseline; 5G.3.2 opponent-targeting runtime confirmation remains pending.

## Precise scope

Lua workers can compile **one** fixed LP cost to the immutable native plan before duel hooks are registered:

```lua
return effect {
    card_id = 4348,
    cost = { pay_lp(300) },
    resolve = { draw(1), gain_lp(1200) }
}
```

- `pay_lp(N)` requires one **integer** in 1..16000; the engine's existing LP feasibility rule requires strictly more than `N` LP (`condition_lifepoint_cost_is_feasible`). No `player` argument: only the effect controller pays. This reproduces native SDK semantics, not an invented Lua LP writer.
- The worker compiles `Tf1SpellCost{LIFEPOINTS,N}` into the same per-card native registry. `slot2=tf1_lua_native_check_cost` validates feasibility; `slot3=tf1_lua_native_prepare_cost` performs the already-existing `tf1_spell_prepare_cost` → `cost_pay_lifepoints` → EU `libduel_eng+0xBD2E8` call. Native engine determines callback invocation timing. Neither Lua nor the LP cost is executed in `slot0` resolution.
- No cost: `slot2=slot3=0` exactly as in 5G.3.2. `slot1=slot4=0` in all 5G.4.0 programs. The compiler still supports only synchronous draw/gain LP in `resolve` (up to 8).
- The cost feature is **off by default** (`LUA_COST_V1=0`), so compiling the previous 5G.3.2 without the flag preserves its original behavior and rejects any `cost` field.
- Fail-closed validation: unknown cost kinds, field targets, multiple costs, non-array cost declarations, invalid LP range, associative/sparse lists and extra fields **reject the whole script**. Invalid scripts do not publish a replacement entry, leaving original card behavior intact.
- This is **not** an async cost composer: discard/release/select and resumable operations are postponed until we have a confirmed game test of the slot2/slot3 chain. Native registration group must still be unambiguous and timing compatibility remains card-specific.

## Build: clean PSPDEV Docker source build

Build from this extracted folder. Stop PPSSPP before replacing the plugin. Use the exact flags from 5G.3.2 plus `LUA_COST_V1=1`:

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_COST_V1=1 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 clean
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_COST_V1=1 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

**Caution:** `make clean` and `make package` each require Docker/PSPDEV. Do not combine this with `ACTIVE_CARD_IDS=4348` (older C-authoring mode); use empty `ACTIVE_CARD_IDS=`. `LUA_COST_V1=1` requires `LUA_NATIVE_V2=1` and `LUA_MINIMAL_TEST=1`. This environment has no Docker/psp-gcc and did **not** build a PSP PRX. A source archive is provided, not a fabricated binary.

## Focused PPSSPP test on Dian Keto ID 4348

1. Keep a backup of the last functioning 5G.3.1 PRX. The 5G.3.2 PRX (self/opponent) is still an intermediate experiment until confirmed in-game.
2. Install the newly built `build/TF1Effects.prx` to your established TF1Effects plugin directory. In `cards/4348/effect.lua` copy **only** `examples/5G4_0_4348/effect.lua`. Temporarily remove other effect.lua overrides, especially custom ID 6830.
3. Start a fresh PPSSPP session and a duel with Dian Keto. With player LP >300 and at least one available Deck card, activate Dian Keto.
4. Expected for the **controller**: -300 LP at native cost time, then draw **one** and gain **1200 LP** at resolution, i.e. **net +900 LP** from the starting LP. Opponent unchanged. Observe whether activation is blocked if the player has 300 LP or fewer (cost gate). Native draw restrictions can modify outcomes.
5. Verify the log includes `[TF1M] 5G4 plan READY card=4348 group=0 ops=2 lp_cost=300` and usual registry markers. Retrieve concise logs:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aF '[TF1M]' "$LOG" | tail -n 90
```

If the duel stalls, crashes, fails to pay, double pays, or cannot activate unexpectedly, restore 5G.3.1 and provide the filtered log. Do not label this milestone runtime-proven without actual PPSSPP confirmation. Avoid savestates during swapping.

## Verification performed in this environment

```
python3 tests/test_5g4_lp_cost.py   PASS  (host actual Lua parser, native plan and mocked cost ABI)
python3 tests/test_5g3_native.py    PASS  (opt-out regression)
python3 tests/test_5f1_bridge.py    PASS
python3 tests/test_5g2_minimal.py   PASS
```

The existing `tests/test_spell_authoring.c` independently covers the shared SDK's real `tf1_spell_*` cost adapter API. The 5G.4.0 host test uses mocks for native engine state and verifies the new slot wiring and ownership rather than pretending to execute PPSSPP. PSPDEV compile / PPSSPP runtime: **not executed**.

## Next cost and select increments, using previous RE

After this test, reuse (not duplicate) already-probed `cost_discard` (0x2DD64), `cost_release` (0x2DF0C), selector contracts (`select_target`/`select_off_field_cards`, original field/list UI), and CardRef revalidation. For async costs and selection, retain the native slot3/slot4 wait/re-entry contract and context operand persistence: `0=WAIT/re-enter`, positive=SUCCESS, negative=ABORT depending on the proven adapter; do not squeeze async prompts into the synchronous slot0 loop or run Lua on duel callbacks. Pair each feature with host/regression checks and a one-card runtime probe.

---

## readme-5g5-0-runtime-context

# TF1Effects 5G.5.0 — Experimental Runtime Context Bridge

**Status: complete source milestone; host tests PASS. PSPDEV PRX build NOT performed here; PPSSPP runtime NOT yet validated.**

Based on user-provided 5G.4.0. Neither the earlier 5G.3.1 working PRX nor the 5G.4.0 archive is modified. The feature is opt-in: `LUA_RUNTIME_CTX=0` by default, which preserves the 5G.3.2/5G.4 static-plan loader and native resolver. 5G.4 LP costs and 5G.3.2 opponent targeting also still require independent PPSSPP confirmation.

## Why this architecture

- The Lua 5.4 VM **remains worker-owned**. We do not call the Lua interpreter from the MIPS duel callback, or pass `Tf1EffectContext *` / arbitrary native pointers to Lua.
- At actual native `slot0` resolution, C reads `get_effect_controller`, `get_effect_opponent` and `get_lifepoints`, methods already available in our reverse-engineered SDK. The callback publishes an immutable scalar `Tf1LuaRuntimeSnapshot` via a single-slot mailbox.
- The worker consumes it, calls a card-owned `resolve(ctx)` closure from the persistent per-card Lua registry, and records up to 8 bounded operations from `ctx:draw` and `ctx:gain_lp`.
- C receives the validated operation list and executes it in the original game callback thread with the existing `effect_draw_for_player`/`effect_gain_lifepoints_for_player` native wrappers. No duplicate LP, draw, selection, or cost engine is added.
- A bounded **250 × 1 ms** wait applies in the native callback. Timeouts, invalid controller indices, unavailable LP getters, Lua exceptions and excessive actions produce *no new effect actions*. Unclaimed requests are cancelled under the PSP kernel semaphore (host: mutex) and late worker replies are discarded.

> Important semantic limitation: ctx is a **per-invocation snapshot** of the state as it was at the beginning of this callback. `ctx:gain_lp(500)` queues a native action; it does **not** immediately alter `ctx.player.lp` inside the same Lua function. All queued actions execute on the game thread after the function returns successfully. This is a deliberate first stage, not yet a synchronous live-C RPC for every Lua statement.

## New Lua shape

Use `examples/5G5_0_4348/effect.lua` as `cards/4348/effect.lua`:

```lua
return effect {
    card_id = 4348,
    resolve = function(ctx)
        if ctx.player.lp <= 4000 then
            ctx:gain_lp(1200, "self")
        else
            ctx:draw(1, "self")
        end
    end
}
```

`resolve` may use ordinary Lua `if/elseif/else`, `for`, `while`, local helpers and variables. Lua calls are bounded by the existing instruction hook and maximum of 8 recorded actions. The available context is deliberately small and explicit: `ctx.player.index`, `ctx.player.lp`, `ctx.opponent.index`, `ctx.opponent.lp`, `ctx.card.id`, `ctx.generation`. Methods available: `ctx:draw(count [, "self"|"opponent"])` where count is 1..5; `ctx:gain_lp(amount [, "self"|"opponent"])` where amount is 1..16000. `self` is relative to the card-effect controller, **not** fixed player 0.

The existing declaration style remains supported:

```lua
return effect { card_id=4348, resolve={draw(1),gain_lp(500)} }
```

An optional fixed `cost={pay_lp(300)}` is recognized only if `LUA_COST_V1=1` (still separate experimental milestone). There are no dynamic `condition`, `cost=function`, `select`, field enumerators, CardRef or asynchronous actions in 5G.5.0.

## Clean PSPDEV build for an isolated probe

From this extracted folder; use your PSPDEV Docker environment and the existing image/config. **For the FIRST 5G.5 test use `LUA_COST_V1=0`**, to avoid simultaneously testing 5G.4's still-unverified native LP cost. The established flags remain otherwise unchanged:

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_RUNTIME_CTX=1 LUA_COST_V1=0 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 clean
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_RUNTIME_CTX=1 LUA_COST_V1=0 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

When built, install the resulting `build/TF1Effects.prx` at:

`~/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects/TF1Effects.prx`

Copy only the demonstration script to the TF1Effects PSP plugin's `cards/4348/effect.lua`. Remove/temporarily disable other `effect.lua` overrides for this isolation test. Back up your last *runtime-confirmed* 5G.3.1 PRX before changing anything. Quit PPSSPP completely when replacing the plugin and use a fresh duel, not a savestate.

## Targeted runtime verification

1. Start a duel with Dian Keto, player at **>4000 LP**. Activate: expected **one card drawn, no LP gained** from the custom resolution. (Original Dian Keto is overridden by the custom resolver.)
2. In a fresh test, player at **<=4000 LP**. Activate: expected **+1200 LP, no draw** from this resolution.
3. Confirm the log contains `[TF1M] 5G5 runtime READY card=4348 group=0 lp_cost=0` and `[TF1M] 5F1 duel begin` (there may be other 5F1/5G3 logging). Record whether the duel starts, action occurs once, and any lag at activation.
4. Extract diagnostic lines with a single shell command:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aF '[TF1M]' "$LOG" | tail -n 100
```

If the duel fails to start, pauses, actions do not occur, or LP readings are wrong, restore 5G.3.1 and share this log. **No runtime confirmation is claimed** by these host tests. PSP worker scheduling, native call ABI and timing require PPSSPP testing. The maximum wait can cause a visible activation pause when the worker cannot respond promptly; the implementation intentionally fails closed rather than waiting indefinitely.

## Host tests actually run

```
python3 tests/test_5g5_runtime_context.py    PASS (runtime on + cost off; runtime on + cost on; feature off; pthread worker & mailbox; LP branch; loop; controller swap; error rollback; timeout & mailbox recovery)
python3 tests/test_5g4_lp_cost.py          PASS
python3 tests/test_5g3_native.py          PASS
python3 tests/test_5f1_bridge.py          PASS
python3 tests/test_5g2_minimal.py         PASS
```

Host tests use system Lua 5.4 or the vendored source, **not a real PSP duel**. They exercise mocked native effects. We did not run the PSPDEV compiler and did not generate a `TF1Effects.prx` for this milestone.

## After 5G.5.0

Once callback scheduling and native routing are confirmed, expand snapshots with CardRef-safe queries, add explicit feasibility/condition and cost-phase contexts, and implement the existing native `slot4` selection/resumption contract. Do not turn `select()` into a synchronous Lua call that freezes the native selector UI. Every phase must be checked against the existing reverse-engineering offsets and adapter contracts.

---

## readme-5g5-1-routing-diagnostics

# 5G.5.1 — Override Routing Diagnostics (Dian Keto 4348)

**Observed by user:** original Dian Keto effect triggered after testing 5G.5.0. The root cause is **not yet confirmed**. Do not claim a fixed runtime bug on the basis of host tests.

This revision keeps the 5G.5.0 runtime and native logic unchanged but fixes missing dynamic resolve counters and makes fallback/worker failures observable. It does **not** automatically prevent the vanilla effect if the script failed to load or the lookup is missed. The update intentionally avoids inventing an unsupported fix without the actual PPSSPP log.

## Before rebuilding

Get the log from your CURRENT 5G.5.0 run first (no recompilation needed):

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G5|5G3|5F1|registry|hook install|lookup)' "$LOG" | tail -n 100
```

- `5G5 runtime READY card=4348 group=0` must appear to establish that `resolve=function(ctx)` was accepted.
- `5G3 original script scan plans=0` or `unsupported program; vanilla retained` means no compatible override registered.
- `hook install=<negative>` or registry bind FAIL means hook not installed.
- `5G3 lookup ... matched=0` after activation means native registry not selected (provided lookup counts increased).
- **The 5G.5.0 `resolve=0` counter is misleading**: dynamic `resolve()` was never included in that counter. This revision fixes it.

## 5G.5.1 install and test

Build as in `README_5G5_0_RUNTIME_CONTEXT.md`, keeping `LUA_RUNTIME_CTX=1` and `LUA_COST_V1=0`, replace PRX and copy `examples/5G5_0_4348/effect.lua` to `cards/4348/effect.lua`. Exit PPSSPP completely and restart, then test on a NEW duel (not a savestate).

After activation, extract:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G5\.1|5G5 runtime|5G3 original script scan|5G3 lookup|hook install|registry)' "$LOG" | tail -n 85
```

Diagnosis:

- `boot ... plan=0`: script not loaded or invalid, so vanilla may be used. Check actual script path and `5F1 card` errors.
- `boot ... plan=1 runtime=0`: static script loaded instead of runtime example or runtime flag was not enabled.
- `boot ... plan=1 runtime=1 group=0` and `bind` agrees: routing registry contains the dynamic override.
- `matched=0` while `lookup total` increases for 4348: custom lookup falls back to vanilla; next inspect effective group histogram and probe build.
- `matched>0`, `enter=0`: registered slot reached by lookup but native slot0 never invoked; investigate scheduler phases.
- `enter>0`, `badctx>0`: context/LP acquisition fails; this is not a registration issue.
- `enter>0`, `fail>0`, `last_rc=-3`: worker response timeout; `-2`: rejected because duel inactive, generation mismatch, or busy mailbox.
- `ok>0`, `actions=0`: no valid action returned (Lua error, disabled callback or zero operations).
- `actions>0`: C native actions were executed; verify what precisely appears on the game screen.

The diagnostic counters are sampled from the worker every ~1 second. `enter` means the native runtime callback was entered, **not** necessarily that a Lua action succeeded. Avoid sending the whole log: only the final ~85 lines with these markers.

**Host tests:** `python3 tests/test_5g5_runtime_context.py`; as before, neither PSPDEV nor PPSSPP has been exercised in this environment.

---

## readme-5g5-2-lua-manifest-diagnostics

# TF1Effects 5G.5.2 — Runtime Manifest Diagnostics

## What we know from PPSSPP `rex.txt`

The user observed the original Dian Keto effect. The log includes:

```
[TF1M] 5F1 vm ready lua=Lua 5.4 heap=1048576 bridge=1
[TF1M] 5G3 card=4348 unsupported program; vanilla retained
[TF1M] 5G3 card=4348 load failed=-7 (vanilla)
[TF1M] 5G3 original script scan plans=0
[TF1M] registry groups=0,0,0,0
[TF1M] 5F1 duel begin gen=1 ... scripts=0
```

The file is being parsed but `compile_native()` rejects the program **before registration**. The Lua VM exists, but the resolve callback is not installed, and there is no basis to blame scheduling/LP APIs yet.

The precise rejection reason cannot be determined from this filtered log alone. Two paths cause `-7`: an effective compile with `LUA_RUNTIME_CTX=0` encountering `resolve=function(ctx)`, or a different/incompatible on-disk `effect.lua` (e.g. static `cost` with `LUA_COST_V1=0`). The exact 5G5 example **passes host validation with the runtime macro on and fails with -7 when off**.

## 5G.5.2 changes

This is a **diagnostic and reproducibility update**, not a claim that PSP runtime dispatch is fixed.

- Boot prints `5G5.2 compile flags: runtime=1` or `runtime=0` and `lp_cost=0|1`.
- Before compilation, logs `5G5.2 input 4348 resolve=function|table|nil|other cost=...`.
- The parser reports whether unknown root fields were rejected or a callback function requires the runtime compile flag.
- A single controlled build script **forces the intended flags** and copies the published Dian Keto test script into the packaged plugin. It validates the PSP build stamp and that the packaged Lua matches the example.
- Host tests now test the **actual published script**, rather than only an equivalent generated snippet. Existing fallback behavior remains intentionally unchanged if an invalid script is encountered.

## Build

From the extracted source directory, run:

```bash
bash tools/build_5g5_2.sh
```

Docker with PSPDEV must be working. The script uses `make clean`, `make package`, `LUA_RUNTIME_CTX=1`, `LUA_COST_V1=0`, `LUA_NATIVE_V2=1` and the established graphics/DB/archetype flags. It deliberately overwrites `cards/4348/effect.lua` **inside the extracted test source tree only** with the known example; it does not touch the installed PPSSPP copy.

Install both files from the resulting release tree into the matching PPSSPP plugin paths:

```
release/PSP/PLUGINS/TF1Effects/TF1Effects.prx
release/PSP/PLUGINS/TF1Effects/cards/4348/effect.lua
```

Exit PPSSPP completely and start a **fresh duel**, not an old savestate. Back up the runtime-confirmed 5G.3.1 PRX. Do not switch to an unverified LP-cost test at the same time.

## Expected startup markers and next diagnosis

When the exact test input is installed, boot should show:

```
[TF1M] 5G5.2 compile flags: runtime=1
[TF1M] 5G5.2 compile flags: lp_cost=0
[TF1M] 5G5.2 input 4348 resolve=function cost=nil
[TF1M] 5G5 runtime READY card=4348 group=0 lp_cost=0
[TF1M] 5G3 original script scan plans=1
```

Only after those markers should we investigate the registry, native slot0 routing, snapshot RPC, and actual actions. If `runtime=0`, the wrong PRX/compile flags were installed. If `resolve=table` or `cost=table`, the installed `effect.lua` is different from the test. If `runtime=1` and `resolve=function cost=nil` but `-7`, investigate parser behavior on PSP specifically and share the full relevant startup lines.

Extract startup lines in one command:

```bash
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '5G5\.2|5G5 runtime READY|5G3 card=4348|5G3 original script scan|registry groups|5F1 duel begin' "$LOG" | tail -n 45
```

The repetitive `5G3 lookup` log with nine format parameters may be unrenderable in PPSSPP and is not needed for this initial registration check.

## Testing status

Host tests passed on this source: `test_5g5_runtime_context.py` with runtime on/off and LP cost on/off, `test_5g4_lp_cost.py`, `test_5g3_native.py`, `test_5f1_bridge.py`, `test_5g2_minimal.py`. PSPDEV build and PPSSPP runtime **not performed** in this environment.

---

## readme-5g6-0-collection-helpers

# TF1Effects 5G.6.0 — Lua collection helpers

**Base:** 5G.5.2 diagnostic sources, retaining the user's runtime-confirmed
5G.5.0 `resolve(ctx)` path. This milestone only adds pure-Lua helpers and
preserves C/native draw/LP/registry/selection code unchanged. New helper
implementation is tested on the host; **not yet compiled as a PSP PRX or
verified inside PPSSPP**.

## Ready-to-use API

Functions can be called directly (`any(...)`) or through `tf1` (`tf1.any(...)`).
All accept *dense array-style tables* with 1-based numeric indices unless noted.
Predicates receive `(value, index)`, so you can ignore the index when not needed.

| Function | Example | Result |
|---|---|---|
| `any(items [, fn])` | `any({1, 3}, function(n) return n > 2 end)` | `true` |
| `all(items [, fn])` | `all({2, 4}, function(n) return n % 2 == 0 end)` | `true` |
| `none(items [, fn])` | `none({1, 3}, function(n) return n % 2 == 0 end)` | `true` |
| `contains(items, value)` | `contains({"hero", "dragon"}, "hero")` | `true` |
| `contains(string, substring)` | `contains("elemental_hero", "hero")` | `true` (literal substring) |
| `index_of(items, value)` | `index_of({4, 8}, 8)` | `2`; `nil` if missing |
| `find(items, fn)` | `find({4, 8}, function(n) return n > 5 end)` | `8, 2` (value, index) |
| `count(items [, fn])` | `count({4, 8}, function(n) return n > 5 end)` | `1` |
| `filter(items, fn)` | `filter({1, 2, 3}, function(n) return n > 1 end)` | `{2, 3}` |
| `map(items, fn)` | `map({1, 2}, function(n) return n * 2 end)` | `{2, 4}` |
| `sum(items [, fn])` | `sum({{atk=5}, {atk=7}}, function(c) return c.atk end)` | `12` |

`any({})` and `none({})` return `false` and `true`, respectively; `all({})`
returns `true`. `contains` on arrays uses Lua `==` (card/table references are
compared by identity, not by deep content). Optional predicates use Lua
truthiness, in which `0` is **true**. `find` returns `(nil, nil)` on a miss;
`map` rejects a `nil` result rather than silently creating a sparse array.
The functions do not traverse dictionaries or sparse array holes.

## Example that works with the existing runtime API

Place `examples/5G6_0_4348/effect.lua` at
`PSP/PLUGINS/TF1Effects/cards/4348/effect.lua`:

```lua
return effect {
    card_id = 4348,
    resolve = function(ctx)
        local life_points = {ctx.player.lp, ctx.opponent.lp}
        if any(life_points, function(lp) return lp <= 4000 end) then
            ctx:gain_lp(1200)
        else
            ctx:draw(1)
        end
    end
}
```

When at least one player has 4000 LP or fewer, the **effect controller** gains
1200 LP; otherwise the controller draws one card. `ctx.player.lp` and
`ctx.opponent.lp` are real values sampled at effect resolution (the confirmed
5G.5 snapshot semantics). The helpers operate on local Lua arrays; they do
**not** add `ctx:monsters`, `ctx:cards`, `CardRef`, `select`, or native costs.
Those will be separate milestones.

## Implementation notes

- The source of truth is `src/lua/tf1_collections.lua`.
- `tools/embed_lua_collections.py` embeds it in
  `src/tf1_lua_collections.h`, avoiding external `require` or file reads on PSP.
  `make prepare-metadata` regenerates the header automatically before packaging.
- The helper function set is compiled **once per VM** into a registry reference
  and made available to each card's isolated environment via aliases. This
  avoids multiplying Lua bytecode per loaded card while retaining script
  isolation. No C native op gets added or changed.
- The same Lua instruction hook / 1 MiB VM allocation budget remains active
  for card scripts and for `resolve(ctx)`. The native action limit remains 8.
- The helpers can be called at script load or at `resolve(ctx)` time.

## Build and test

### Host-only

```sh
python3 tests/test_5g6_collections.py
python3 tests/test_5g5_runtime_context.py
python3 tests/test_5g4_lp_cost.py
python3 tests/test_5g3_native.py
python3 tests/test_5f1_bridge.py
python3 tests/test_5g2_minimal.py
```

### PSPDEV Docker

Run the two commands from the extracted package. **Keep
`LUA_RUNTIME_CTX=1`** (the flag that was missing during the previous vanilla
fallback). The 5G.4 cost experiment stays off for the isolated test.

```sh
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_RUNTIME_CTX=1 LUA_COST_V1=0 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 clean
make LUA_ENGINE=1 LUA_MINIMAL_TEST=1 LUA_NATIVE_V2=1 LUA_RUNTIME_CTX=1 LUA_COST_V1=0 ACTIVE_CARD_IDS= ACTIVE_NEW_CARD_IDS= CARD_DB_ENABLE=1 DYNAMIC_CARDS=1 NATIVE_RECIPES=1 RENTAL_PERSIST=1 NATIVE_ARCHETYPES=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

Back up the working 5G.5.0 PRX, install the new `build/TF1Effects.prx` in
`~/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects/`,
copy the example `effect.lua` to its card directory, restart PPSSPP entirely
and open a **new duel** (not a savestate).

Smoke test with controller and opponent both above 4000 LP: **draw 1**.
With either at 4000 LP or below: **controller gains 1200 LP**. No vanilla
Dian Keto +1000 LP should run. An error at card load or during `resolve(ctx)`
should be investigated before any new native functionality is added.

## Verification

Host suites passed: 5G.6 collections (including sandbox isolation and
runtime branching), 5G.5 runtime with feature on/off, 5G.4 LP cost, 5G.3
native Lua, 5F.1 bridge, 5G.2 minimal. The actual PSPDEV build and PPSSPP
runtime of **5G.6.0** remain unverified.

---

## readme-5g6-1-monster-snapshots

# TF1Effects 5G.6.1 — Read-only Native Monster Snapshots

**Based on 5G.6.0 collections + the user-confirmed 5G.5.0 dynamic `resolve(ctx)` bridge.** The new milestone is opt-in with `LUA_FIELD_QUERY=1` and requires `LUA_RUNTIME_CTX=1`. It uses no new reverse-engineered offsets: the code reuses the already implemented TF1 SDK APIs `tf1_collect_monsters`, `tf1_revalidate_field_identity`, `get_field_face_state`, `get_card_base_atk`, `get_card_base_def`, and `tf1_read_effective_monster_state`. **Host tests passed; neither a PSPDEV PRX nor actual PPSSPP behavior is verified in this package.**

## New Lua API

During `resolve = function(ctx)`, call:

```lua
local own = ctx:monsters()            -- default: "self"
local foe = ctx:monsters("opponent")
local all_monsters = ctx:monsters("both")
```

Return value: ordinary Lua dense array, compatible with 5G.6 helpers (`any`, `all`, `contains`, `filter`, `find`, `count`, `map`, `sum`). Each occupied Monster Zone yields exactly one table, in native field ordering, maximum 10.

**Visible, face-up monster** keys:

- `id` — numeric card ID
- `player` — absolute native controller (0 or 1); `side` is `"self"` or `"opponent"` **relative to the effect controller**
- `position` — native Monster Zone index **0..4**, not 1..5
- `face_up` — boolean
- `atk`, `def`, `level`, `type`, `attribute` — **effective/current values** provided by TF1's native calculation routine, not database/base values. If the native calculation fails, these keys are absent (`nil`), not silently replaced by base values.
- `base_atk`, `base_def` — static database values; absent (`nil`) if the native getter reports its unknown-value sentinel.

**Facedown monster:** only `player`, `position`, `side`, and `face_up=false` are exposed. No `id`, effective or base statistics are leaked. Facedown monsters still count toward `#ctx:monsters(...)`, which matters for `count` and `all` checks. We hide properties of **all** facedown cards in this first version to keep a simple predictable contract. `type` and `attribute` remain native numeric values for now; string names will be a separate explicitly verified mapping.

```lua
return effect {
    card_id = 4348,
    resolve = function(ctx)
        if any(ctx:monsters("opponent"), function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end) then
            ctx:draw(1)
        else
            ctx:gain_lp(1200)
        end
    end
}
```

The exact tested example is `examples/5G6_1_4348/effect.lua`. This is a **read-only state query**, not an implementation of targeting, `select`, cost payment or CardRef. Tables are copies: mutating a Lua table does not affect the game. Like `ctx.player.lp`, values represent **the start of the resolving callback**; they do not change inside the same callback after queuing a draw or LP action. When a card moves or stats change later, reacquire the list in a later invocation. Do not cache these tables and treat them as persistent identities.

## Thread and safety design

1. In the existing native resolution callback, `tf1_lua_collect_monster_snapshot` calls the established field-collection SDK with `sides=3`, `face=-1`, `battle=-1`.
2. It validates each field identity, checks public face state, masks the identity of facedown occupants, calls the native effective-stat getter **only for face-up monsters**, and validates identity/face state again.
3. It commits the entire bounded snapshot only on success; invalid/stale data is rejected and **no Lua effect actions** are executed.
4. A scalar-only snapshot is posted to the existing semaphore-protected mailbox. The **worker thread** converts it into Lua tables when `resolve(ctx)` calls `ctx:monsters()`. Neither Lua nor the worker reads native duel pointers.
5. Existing `ctx:draw` and `ctx:gain_lp` remain the 5G.5 validated command recording, then C executes the commands on the game thread. Native action limit remains 8, and Lua's instruction/memory budgets remain unchanged.

**Limitations:** per-activation collection reads up to 10 monsters and can do full native effective-stat calculations for face-up cards. The extra work needs profiling on real PPSSPP. The field snapshot is currently collected on every dynamic resolve with `LUA_FIELD_QUERY=1`, even if that particular Lua callback does not call `ctx:monsters()`. Disable the feature flag to retain the 5G.5 behavior unchanged. If the field-collection SDK is unavailable during resolution, the custom callback exits with no new effect actions (it does not intentionally fall back to vanilla). Neither field snapshot tables nor `position` are valid inputs for targeting/selection.

## Build (5G.6.2 unified command)

Back up the **PPSSPP-confirmed 5G.5.0 PRX** first. The current top-level
Makefile now enables the required flags, including `LUA_RUNTIME_CTX=1` and
`LUA_FIELD_QUERY=1`, by default. From the extracted directory:

```sh
make all
```

This builds `build/TF1Effects.prx` **and** stages the deployable tree in
`release/PSP/PLUGINS/TF1Effects/`. No long parameter list or separate
`make package` is necessary. To force a full rebuild, run
`make clean && make all`. `LUA_COST_V1=0` remains disabled pending its
in-game validation. See `README_5G6_2_MAKE_ALL.md` for the consolidated
configuration.

After the build, replace the PRX at
`~/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/PLUGINS/TF1Effects/TF1Effects.prx`.
Copy `examples/5G6_1_4348/effect.lua` to `PSP/PLUGINS/TF1Effects/cards/4348/effect.lua`. Disable other test overrides, fully quit and restart PPSSPP, and start a new duel (not a savestate).

**Test matrix for Dian Keto:**

| Opponent's Monster Zones | Custom effect expected |
|---|---|
| Empty | Controller gains 1200 LP |
| Only facedown monsters | Controller gains 1200 LP |
| Face-up monster with effective ATK less than 2000 | Controller gains 1200 LP |
| Face-up monster with effective ATK at least 2000 | Controller draws exactly one card |
| Opponent ATK >=2000 only via equipment or continuous effects | Controller draws one card **if native effective-stat reading works** |

No vanilla Dian Keto +1000 LP should run. The opposite branch is tested using actual PPSSPP field state; the host suite simulates the native SDK.

Check log:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G6\.1|5G5 runtime READY|runtime failure|duel begin|load failed)' "$LOG" | tail -n 75
```

If anything behaves unexpectedly or stalls, restore 5G.5.0 and preserve the log. **Do not proceed to effect-targeting or native card mutation until this field snapshot is confirmed.**

## Host verification

```sh
python3 tests/test_5g6_1_monsters.py
python3 tests/test_5g6_collections.py
python3 tests/test_5g5_runtime_context.py
python3 tests/test_5g4_lp_cost.py
python3 tests/test_5g3_native.py
python3 tests/test_5f1_bridge.py
python3 tests/test_5g2_minimal.py
```

Passed on host with mocked TF1 functions, including: helper predicates using native snapshots, controller swap, masked facedown properties, *effective vs base* stats, failed native stat reads yielding `nil`, unknown face state/invalid identity/failed enumeration all failing closed, plus 5G.6.0 through 5G.2 regressions. PSPDEV build and PPSSPP in-game test remain pending.

### Intended next milestone

After validation: safe CardRef/target identity + `ctx:select(...)` layered on TF1's **existing `slot4` selection/resumption** contract, not by blocking the Lua worker or trusting a stale table. Only then extend mutation operations and native costs.

---

## readme-5g6-2-make-all

# 5G.6.2 — `make all` unificato

## Comandi

```sh
make all                 # build completo + staging release
make clean && make all   # build pulita (solo se necessario)
make package             # alias esatto di `make all`
make host-test           # test host esistenti
```

Dal repository estratto, con Docker e immagine `pspdev/pspdev:latest`
disponibili, basta `make all`. Nessun flag CLI richiesto.

### Output

- `build/TF1Effects.prx` — PRX compilato.
- `release/PSP/PLUGINS/TF1Effects/` — PRX, `plugin.ini` e asset presenti
  in `cards/<id>/` (GIM, TOML ed eventuale `effect.lua`).

L'operazione non installa automaticamente i file nella directory di PPSSPP.
Se vuoi provare `ctx:monsters`, copia anche
`examples/5G6_1_4348/effect.lua` in `cards/4348/effect.lua` **prima** di
`make all` o nella directory di installazione del plugin dopo la build.
Conserva il PRX della 5G.5.0 gia' funzionante come rollback.

## Profilo predefinito

Include la stessa combinazione raccomandata in
`README_5G6_1_MONSTER_SNAPSHOTS.md`: `LUA_ENGINE=1`, `LUA_MINIMAL_TEST=1`,
`LUA_NATIVE_V2=1`, `LUA_RUNTIME_CTX=1`, `LUA_FIELD_QUERY=1`,
`ACTIVE_CARD_IDS=` e `ACTIVE_NEW_CARD_IDS=`; abilita anche l'overlay TOML,
le tabelle native, gli archetipi, il rendering GIM esterno e il rental
persistence. `PADDING_SIZE=0x400000` viene preservato.

**Restano spenti:** `LUA_COST_V1` (non validato in PPSSPP nella 5G.6.1),
`GRAPHICS_DECODE_TRACE`, test password e image swap, debug hide ID.
"All" significa tutte le funzionalita' della configurazione corrente,
non tutte le modalita' diagnostiche incompatibili tra loro.

Per esigenze di sviluppo e diagnostica si possono ancora sovrascrivere
singoli parametri da riga di comando; le dipendenze fra flag sono
controllate dal Makefile PSP e il cambio configurazione forza la
ricompilazione degli oggetti interessati.

## Dettagli di implementazione

- Il `Makefile` host contiene un solo blocco `PSP_FLAGS`, usato sia da
  `all`, sia da `clean` e `probe`. Non esistono piu' tre copie della lista
  di flag che rischiano di divergere.
- `make all` usa il target `package` del Makefile PSP, che compila il PRX
  e aggiorna l'albero `release` con le risorse presenti.
- `make package` e' un alias; non riesegue la build due volte.
- La fase `lua-setup` continua a verificare il codice Lua 5.4.9 vendorizzato
  prima di invocare il toolchain PSPDEV.

## Verifica

I test strutturali sul Makefile si eseguono con:

```sh
python3 tests/test_5g6_2_make_all.py
```

Il pacchetto e' stato preparato senza Docker/PSPDEV nell'ambiente di
creazione: questa verifica non sostituisce una compilazione reale o un
test PPSSPP. Per validare le nuove letture del terreno, usare i casi di
`README_5G6_1_MONSTER_SNAPSHOTS.md`.

---

## readme-5g6-3-batch-apis

# 5G.6.3 archive note

The 5G.6.3 experiment introduced monster-specific aliases. They were **removed** in the 5G.6.4 API cleanup, rather than preserved as deprecated synonyms. Do not use `ctx:has_monster`, `ctx:monster_count`, `ctx:strongest_monster` or `ctx:weakest_monster` with 5G.6.4+. Use generic collection functions on `ctx:monsters(side)` instead. See `README_5G6_4_MINIMAL_API.md`.

---

## readme-5g6-4-minimal-api

# TF1Effects 5G.6.4 — Minimal Lua API

Base: **5G.6.3**. Refactoring only: no new engine offsets, no new native actions, no effect scheduling or selection changes. Keep a backup of the user-confirmed **5G.5.0** PRX until the 5G.6.x read-only monster snapshots are verified in PPSSPP.

## Design

Keep one query primitive for obtaining native game state, `ctx:monsters(side)`, and compose generic Lua collection helpers around its result. Supported sides: `"self"` (default), `"opponent"`, and `"both"`. `ctx:monsters()` returns read-only *per-resolution snapshots*, not live CardRef objects. Hidden cards do not disclose `id` or effective stats; `atk` may be `nil` on native calculation failures.

The 5G.6.3 monster-specific helpers have been **removed completely**, including from the Lua module and the C code that exported them: `ctx:has_monster`, `ctx:monster_count`, `ctx:strongest_monster`, `ctx:weakest_monster`. No fallback aliases or deprecated synonyms remain.

Generic helpers from 5G.6.0 remain: `any`, `all`, `none`, `contains`, `find`, `index_of`, `count`, `filter`, `map`, `sum`; `max_by` and `min_by` from 5G.6.3 remain. The `tf1.` prefix is an existing alternative namespace; both refer to the same functions in an individual card sandbox. Do not add synonyms such as `exists`/`some`/`has_any`.

### Examples

```lua
local monsters = ctx:monsters("opponent")
local occupied = count(monsters)
local faceup = filter(monsters, function(m) return m.face_up end)
local dangerous = any(monsters, function(m) return m.atk ~= nil and m.atk >= 2000 end)
local strongest, index, attack = max_by(monsters, function(m) return m.atk end)
local weakest = min_by(monsters, function(m) return m.atk end)
```

`max_by`/`min_by` require a **scoring function**, not a field-name string. `nil` scores are skipped; if no valid scores exist they return `nil`. On a tie, the first matching element wins. All helpers consume dense Lua arrays; no game mutation or selection happens.

## Batch test

From the project root, using **one build command** without extra flags:

```sh
mkdir -p cards/4348 && cp examples/5G6_4_4348/effect.lua cards/4348/effect.lua && make all
```

This compiles the PRX and assembles `release/PSP/PLUGINS/TF1Effects/`. Fully restart PPSSPP, start a fresh duel, and check the effect for original Dian Keto (ID 4348).

| Opponent monster state | Expected result |
| --- | --- |
| Face-up effective ATK >= 2500 | Draw 2 |
| Face-up effective ATK 2000–2499 | Draw 1 |
| No qualifying monster (including covered cards / nil ATK) | Gain 1200 LP |

No vanilla +1000 LP should run. Test the controller swap if practical. Save the PPSSPP log if the result differs.

## Host validation

```sh
make batch-check
```

`batch-check` runs the generic collection tests, integration against mocked native field APIs, and the 5G.5 runtime regressions. A real PSPDEV `make all` compile and PPSSPP duel still require user validation.

---

## readme-5g7-0-native-costs

# TF1Effects 5G.7.0 – Native Costs (LP / Discard / Release)

**Base:** user-confirmed **5G.6.4 Minimal Lua API**. This is a separate source bundle. **Host tests passed; PSPDEV/PPSSPP execution has not been validated.** Keep the known-good 5G.6.4 PRX and script as an immediate recovery option.

## Principle

A cost is not an effect-resolution action. Lua declares it at card-load time; the engine controls when it is checked and executed:

- `slot2` checks feasibility via the existing `tf1_spell_cost_is_feasible` SDK function.
- `slot3` rechecks feasibility and invokes `tf1_spell_prepare_cost` *once per native slot3 invocation*.
- `slot0` continues to execute either the 5G.6.4 `resolve=function(ctx)` or an older static action plan. It cannot directly pay LP/discard/release from Lua.
- `slot4` is **not** used or claimed implemented: interactive target selection requires separate native wait/re-entry and safe CardRef handling.

This milestone reuses the reverse-engineered native SDK adapters: `cost_pay_lifepoints` -> engine `+0xBD2E8`, `cost_discard` -> `+0x2DD64`, and `cost_release` -> `+0x2DF0C`. The actual PSP-side callback lifecycle is still unverified for these Lua overrides; `discard`/`release` may invoke native prompting and therefore should only be tested after the LP cost passes.

## Authoring API

All three constructs are **cost primitives**, not aliases or helpers specific to any card:

```lua
return effect {
    card_id = 4348,
    cost = { pay_lp(300) },  -- OR discard(1) OR release(1)
    resolve = function(ctx)
        if ctx.player.lp <= 4000 then
            ctx:gain_lp(1200)
        else
            ctx:draw(1)
        end
    end
}
```

One cost declaration maximum. `pay_lp`: whole 1..16000 LP; controller must have strictly more LP than the cost. `discard`: whole 1..5 cards; `release`: whole 1..5 monsters. No opponent costs, no mixed costs, no multiple simultaneous costs, no `cost=function(ctx)` yet. Invalid declarations reject the whole card script and retain vanilla behavior, rather than silently skipping costs. `resolve(ctx)` sees a fresh snapshot captured at resolution time; thus in a successful paid-LP activation its LP may reflect the payment already made.

The old 5G.6.4 cards without a cost are unchanged. A user-authored script can remove the `cost` key without recompiling the PRX.

## Compile once, test in batch

1. **Back up** your known-good 5G.6.4 plugin and the current `cards/4348/effect.lua`.
2. In this project folder, copy the primary test and compile with **one command**, no flags:

```sh
mkdir -p cards/4348 && cp examples/5G7_0_4348/effect.lua cards/4348/effect.lua && make all
```

3. Restart PPSSPP fully and start a fresh duel. At LP <=300, activating Dian Keto should be impossible. At LP >300 with no high-ATK enemy monster, expect **-300 then +1200 LP (net +900)**, *not vanilla +1000*. If opponent controls a visible monster with effective ATK >=2000, expect **-300 LP and draw 1**. If either result differs, immediately stop and collect log.
4. **After LP passes only:** test discard by copying `examples/5G7_0_4348/effect_discard.lua` to `cards/4348/effect.lua`. Restart PPSSPP, use a hand with a legal card to discard. Expect one native discard prompt/payment, then one draw; no cost should be requested twice. Confirm gating when no discardable cards exist.
5. **After discard passes only:** try `effect_release.lua`, restart PPSSPP and activate with one eligible monster on your field. Expect release of exactly one monster then +1200 LP. Confirm inability to activate with no eligible monster.

Only the initial script needs `make all`; swapping `effect.lua` should not require recompiling the PRX because the worker reads external scripts. If assets are copied from `release` for every test, ensure they include the new script. Avoid savestates while switching PRX/scripts.

Quick log filter:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G5 runtime READY|5G4 plan READY|compile flags|card=4348|registry groups|hook install)' "$LOG" | tail -n 80
```

## Host validations

```sh
make batch-check
```

The 5G.7 host harness validates all three constructors, parser rejection, slot2+slot3 binding, feasibility checks vs payment, controller 0/1, legacy static resolve, and a native LP cost combined with a live Lua `resolve(ctx)` callback. Legacy 5G.4 and 5G.5 tests remain part of the regression set. The PSP engine itself is mocked in host tests; successful host validation **does not establish** game-side activation timing, native selection UI, or re-entry safety.

## Next milestone: `select` / `CardRef`

Do **not** implement `ctx:select(list,1)` by blocking in the Lua worker or by writing snapshot addresses back into game memory. The game must own a selection request in `slot4`; a native CardRef needs a revalidatable identity, duel generation, controller/zone/coordinate and visibility rules. The native selector's WAIT / SUCCESS / CANCEL / re-entry semantics must be tested before a Lua callback can consume results. Only then expose the minimal `ctx:select` primitive and target actions such as `ctx:destroy`.

---

## readme-5g7-1-dynamic-costs

# TF1Effects 5G.7.1 — Lua `cost(ctx)` with native slot2/slot3

**Base:** 5G.7.0, built on 5G.6.4 (the last user-confirmed PPSSPP baseline). **Status:** new implementation and host tests passed; PSPDEV compilation and runtime cost callbacks are **NOT yet verified**. Keep your 5G.6.4 PRX as fallback.

## Minimal authoring API

```lua
return effect {
    card_id = 4348,
    cost = function(ctx)
        if ctx.player.lp > 4000 then
            ctx:pay_lp(300)
        else
            ctx:pay_lp(100)
        end
    end,
    resolve = function(ctx)
        if ctx.player.lp <= 4000 then
            ctx:gain_lp(1200)
        else
            ctx:draw(1)
        end
    end
}
```

The dynamically evaluated cost can call **one** of `ctx:pay_lp(N)`, `ctx:discard(N)` or `ctx:release(N)` (valid whole numbers: LP 1–16000, discard/release 1–5). Every successful activation must select exactly one cost. Multiple commands are rejected, and a branch emitting no cost rejects that feasibility query without permanently disabling the card. A true Lua exception fails closed and disables that callback for the duel. There are no separate aliases or card-specific commands. Older static `cost={pay_lp(N)}` scripts remain accepted for regression compatibility, but new cards should use `cost=function(ctx)`.

`cost(ctx)` does **not** pay anything in Lua. Its calls describe a single cost for the *current native feasibility request*, using a snapshot of the real duel state. The worker is the only thread that executes Lua.

## Native lifecycle

1. `slot2`: C builds a snapshot, asks the existing worker/mailbox to execute `cost(ctx)`, receives an immutable scalar cost, and calls `tf1_spell_cost_is_feasible()`. An invalid cost or failed/timeout worker request rejects activation. On success the chosen cost is frozen for this candidate activation.
2. `slot3`: C confirms the candidate's card ID, source event, controller, and duel generation, consumes the frozen cost **before** any payment, rechecks native affordability, and calls `tf1_spell_prepare_cost()`. A second `slot3` cannot reuse it. A mismatched `slot3` also clears the pending plan.
3. `slot0`: normal `resolve(ctx)` is executed on the worker via the proven runtime bridge; it reads a *new* snapshot after the cost. Cost methods are intentionally absent from `resolve(ctx)`; resolution commands are absent from `cost(ctx)`.

The implementation retains the original LP/discard/release SDK adapters. No new game addresses or native target IDs were introduced. At most **one pending dynamic cost** is supported by this experimental bridge; the request cache is cleared on a new `slot2`, duel beginning/end and plugin stop. It is **not** a proven general-purpose activation transaction/identity system; source serial and native callback re-entry must be checked on actual PSP. In particular, native discard/release may prompt the player, so LP must be tested first.

`slot4` and `ctx:select()` remain intentionally **unimplemented**. This is not a replacement for the native selection/re-entry mechanism.

## Single-command build

Back up your working 5G.6.4 installation, copy the new Lua script, then compile:

```sh
mkdir -p cards/4348 && cp examples/5G7_1_4348/effect.lua cards/4348/effect.lua && make all
```

`make all` already enables `LUA_RUNTIME_CTX=1`, `LUA_COST_V1=1`, and `LUA_FIELD_QUERY=1`. Do **not** add more flags. Install the new `TF1Effects.prx` and updated `cards/4348/effect.lua`, and cold-restart PPSSPP (avoid old savestates).

## Batch testing (real PSP)

First test Dian Keto with **at least 5000 LP**. Expected: native payment of **300 LP**, then **draw 1**, with no vanilla +1000 LP. (For 4001–4300 LP, paying 300 makes the later `resolve(ctx)` read <=4000 LP, so the gain-LP branch runs instead.) Next test with **101–4000 LP**. Expected: payment of **100 LP**, followed by **+1200 LP**, for **net +1100**. With 100 LP or less, activating the card should not be permitted. Observe a single payment; do not continue if any prompt/action appears twice, if vanilla runs, or if a duel stalls.

If LP is stable, swap `examples/5G7_1_4348/effect_discard.lua` into `cards/4348/effect.lua` and restart PPSSPP; expect one native discard then one draw. After that, test `effect_release.lua`; expect one native tribute then +1200 LP. Script swaps do not require recompiling the PRX unless you also changed C.

For logs:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G7\.1|5G5 runtime READY|runtime failure|load failed|registry groups|hook install)' "$LOG" | tail -n 100
```

## Host tests (no PPSSPP)

```sh
make batch-check
```

`tests/test_5g7_1_dynamic_costs.py` tests payment gating, frozen conditional costs, no double payment, both controllers, LP/discard/release, failed revalidation, mismatched contexts, no-cost conditional re-evaluation, Lua errors, and duel teardown. The previous 5G.7.0 host harness plus 5G.5/5G.6 regressions are retained.

**Limitations:** tests mock native PSP cost callbacks. Real game callback ordering, activation cancellation, native prompt re-entry, and PSP scheduling are unverified. Do not promote 5G.7.1 to a working baseline until you confirm LP cost behavior in PPSSPP.

---

## readme-5g8-0-dynamic-conditions

# TF1Effects 5G.8.0 — Dynamic activation conditions

**Starting point:** 5G.7.1 Dynamic Costs, user-confirmed working in PPSSPP on 2026-11-02. This 5G.8.0 release has passed host tests; **PSPDEV build and PPSSPP runtime are NOT verified**. Keep the 5G.7.1 PRX for rollback.

## Minimal Lua API

```lua
return effect {
    card_id = 4348,
    condition = function(ctx)
        return ctx.player.lp > 4000
    end,
    cost = function(ctx)
        ctx:pay_lp(200)
    end,
    resolve = function(ctx)
        ctx:draw(1)
    end
}
```

`condition(ctx)` is optional. It must return exactly `true` or `false`, and it is evaluated when TF1 invokes the native feasibility callback (`slot2`), with the same immutable game-state snapshot used to evaluate a dynamic cost. **No native effect actions or payments** are available in the condition phase. `ctx.player.lp`, `ctx.opponent.lp`, `ctx:monsters(side)`, and generic Lua helpers such as `any`, `count`, `filter`, `max_by` are available; these are read-only observations. A false condition simply prevents activation for that query, without disabling the card. A Lua error or a non-boolean result causes a fail-closed callback error.

If both callbacks are supplied, native `slot2` calls Lua `condition(ctx)` first. If it returns true, Lua `cost(ctx)` runs using the **same snapshot** and returns a scalar cost to be frozen and checked for native affordability. Native `slot3` pays the previously frozen cost exactly once. Native `slot0` subsequently calls `resolve(ctx)` using a fresh snapshot. This reuses the 5G.7.1 mailbox and cost guards; it does **not** add another VM or a second payment mechanism.

When no cost exists, `slot2` is installed but `slot3` is **not** installed. Existing scripts without `condition` keep their old behavior, including static costs and dynamic costs.

**Current semantic limit:** a condition returning true establishes eligibility for the *slot2 query*, but it does not introduce a new global transaction system that can guarantee that all facts remain unchanged through later native UI interactions. The game still owns callback ordering and any fresh feasibility queries. `select` and `ctx:select()` are not part of 5G.8.0.

## One-command build

```
mkdir -p cards/4348 && cp examples/5G8_0_4348/effect.lua cards/4348/effect.lua && make all
```

All existing Makefile defaults remain intact. Install the new PRX and the script; cold-restart PPSSPP. No additional flags required.

Host-only tests:

```
make batch-check
```

(`make condition-check` is a shorter targeted host test.) The new suite checks the three callback slots, changing activation eligibility, both controllers, same-snapshot frozen dynamic costs, rejection of a false condition without evaluating the cost, read-only monster queries, static cost, illegal actions in `condition`, and nonboolean results.

## PPSSPP validation matrix

Use the exact included script, with **no new card effects enabled**:

| LP before activation | Expected |
|---|---|
| 5000 | Activation allowed; pay 200 LP once, then draw one card; 4800 LP afterwards |
| 4000 | Activation unavailable; no LP paid; no card drawn |
| 4200 | Activation allowed; pay 200 LP once, then draw one card; 4000 LP afterwards |
| 200 | Activation unavailable even though the native 200-LP cost is not affordable |

Then optionally test a monster-dependent condition:

```lua
condition = function(ctx)
    return any(ctx:monsters("opponent"), function(m)
        return m.face_up and m.atk ~= nil and m.atk >= 2000
    end)
end
```

It should only permit activation when the opponent has a face-up monster with known effective ATK >= 2000. Facedown monsters expose no identity or stats.

A failed host test or duel startup issue should be treated as a regression; reinstall the already confirmed 5G.7.1. For debug output, use:

```
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G5|5G7|runtime failure|load failed|registry groups)' "$LOG" | tail -n 90
```

## Selection design — next isolated milestone, not implemented here

The already reversed and existing native APIs are:
- `slot1` (`accept_candidate`) validates field-target candidates on the game thread, without calling Lua from an input/UI callback.
- `slot4` (`select_target`) invokes `TF1_DUEL_FIELD_TARGET_SELECT_OFFSET` to show the native target picker and persist selection operands.
- `slot0` uses `get_revalidated_target` to recover and revalidate the selected field target, and then can dispatch a native operation.

An API that promises `local target = ctx:select(targets,1)` *synchronously inside `resolve(ctx)`* would be misleading: `resolve` occurs after `slot4`, and the native picker may suspend/re-enter. Do not fabricate CardRefs out of the read-only `ctx:monsters()` snapshots. The next milestone should evaluate a **top-level `select=function(ctx)` candidate declaration** in the worker before native selection, freeze a validated filter/identity plan, use the native `slot1`/`slot4`, then expose only revalidated choices to `resolve(ctx)` (such as a `ctx:selected()` read-only accessor). Native candidate revalidation, cancellation, re-entry, field identity, per-activation scoping, and targeting permissions need separate PSP tests before any `destroy`/`banish` primitive is exposed. This design is a proposal and is **not** a 5G.8.0 feature.

---

## readme-5g8-1-native-target-selection

# TF1Effects 5G.8.1 — Native Field Target Selection (first native-backed slice)

## Status

Derived from the PPSSPP-confirmed 5G.8.0 Dynamic Conditions baseline. **Host-validated source release; PSPDEV/PPSSPP not yet tested.** Retain a backup copy of the known-good 5G.8.0 PRX and card scripts before replacing anything.

This is a deliberate **first slice** of the agreed three-kind selection architecture. We implemented real native field targeting through `target(ctx)` and `ctx:select_target(cards, 1)` with a native `slot1` candidate gate and `slot4` selection. `ctx.targets` in `resolve(ctx)` is assembled from native selected CardRef operands for the *current effect context* (not from a cross-card global table). `ctx:destroy(ctx.targets[1])` is now backed by the existing native `effect_destroy` adapter, validated again before execution.

`ctx:select_cost` and `ctx:select_card` have distinct reserved function names and explicit intent types in the bridge. **They are intentionally rejected with a Lua error if invoked.** This release does NOT claim selection-based payment, selection during `resolve`, or Lua coroutine suspension/resumption. Those require their own native phase handling and tests. No silent conversion into targeting occurs.

## Compile

The established one-command build stays unchanged:

```sh
make all
```

This now enables `LUA_NATIVE_SELECTION=1` by default in the unified Makefile, which requires `LUA_FIELD_QUERY=1`, `LUA_RUNTIME_CTX=1`, `LUA_COST_V1=1`. Do not pass these flags manually. `make batch-check` runs the host tests including the 5G8.1 selection suite. The host tests cannot validate PSP input UI or real chain timing.

## First PPSSPP smoke test (Dian Keto 4348)

```sh
mkdir -p cards/4348 && cp examples/5G8_1_4348/effect.lua cards/4348/effect.lua && make all
```

The test script is deliberately simple: it allows activation only if an opponent's face-up monster with >=2000 effective ATK exists; `target(ctx)` records that filtered collection using `ctx:select_target(eligible, 1)`; the native UI should prompt for **one** legal monster. On resolution, `ctx.targets[1]` is obtained from the original CardRef and `ctx:destroy(target)` calls the native destroy operation.

Expected scenarios:

| Scenario | Expected |
|---|---|
| No qualifying opponent monster | Activation unavailable |
| Opponent controls one qualifying monster | Native selection UI, that monster destroyed at resolve |
| Multiple qualifying monsters | Native UI restricted to qualifying ones |
| Candidate changes/replaced between scan and selection | Reject stale reference; no arbitrary replacement |
| Selected target leaves field before resolution | No destruction of replacement occupant |
| Activation with `cost(ctx)` too | `slot2` feasibility, `slot3` cost, then `slot4` selection; host contract tested but PSP behavior unconfirmed |

Useful PPSSPP log command:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G8.1|5G5 runtime READY|runtime failure|registry groups|hook install)' "$LOG" | tail -n 70
```

## Architecture and limits

- `target(ctx)` runs on the Lua worker after the native feasibility gate; returns an *explicit tagged selection request*, not an immediate selected card.
- The request contains exactly one `TF1_LUA_SELECT_TARGET` kind, cardinality 1 and a list of up to 10 validated field candidates.
- Lua sees simple snapshots. Private native serial/physical identity is never exported into editable Lua objects.
- `slot1` admits candidates only if their player/zone and physical serial still match the frozen request, and the existing native targeting eligibility check succeeds.
- `slot4` delegates actual selection to the original game (`select_target`), which owns CardRef storage.
- `resolve(ctx)` rebuilds `ctx.targets` from this effect's native CardRef operands. No global `targets` is shared between chain links.
- `ctx:destroy(target)` accepts only an object from `ctx.targets`, then the C callback rechecks that native operand before calling `effect_destroy`. It does not trust user-supplied Lua coordinates.
- Only **one** field target is supported in this release. Deck, hand, graveyard, multiple targets, selection-as-cost and selection during resolution remain unavailable.
- Error handling fails closed; this is a **native selection experiment**, not a new confirmed baseline until the PPSSPP test above succeeds.

## Host verification

```sh
make batch-check
```

The dedicated `tests/test_5g8_1_selection.py` tests candidate filtering, correct native slot1/slot4 hookup, a stale serial, invalid native target, resolved native destruction, refusal of unsupported select kinds, the exact on-disk example, and coexistence with dynamic LP cost. All previously shipped host regressions remain in the batch. No real PSPDEV compilation or PPSSPP UI validation was possible here.

## Next work

1. Verify `slot4` can display the native UI and preserve CardRefs in PPSSPP, including chain interruption.
2. Extend to `select_cost(cards,n)` with cost-phase native choice and payment semantics, not a targeted effect.
3. Extend to `select_card(cards,n)` using an actual resolution-time suspension and restart protocol.
4. Support multiple operands and card zones when the first native selection is confirmed.

---

## readme-5g8-2-selection-trace

# TF1Effects 5G.8.2 — Native Selection Trace (isolated diagnostic build)

## Why this build exists

In live PPSSPP testing, the 5G.8.1 Dian Keto target-selection example correctly allows activation when a qualifying monster exists, but the native selector does not open. The Spell remains face-up on the field and the duel carries on. **5G.8.1 is not a confirmed functional selection baseline.** The last PPSSPP-confirmed implementation is 5G.8.0 Dynamic Conditions.

The existing host selection test calls slot2, slot1, slot4, slot0 in that order on the SAME zeroed context; it does not simulate PSP's actual input/UI state machine. Source inspection identifies two plausible failure points, not yet proven root causes:

* slot2 clears/rebuilds the shared pending target request every time it is called. If the engine invokes slot2 again between beginning selection and completing it, request state may disappear or be replaced.
* slot4 refuses to call the native selector if the pending request is invalid, `cardref_count > 1`, or `operand_count != cardref_count`. In the actual runtime these counters/context bits may differ from host fixtures; similarly the source-event equality check in slot1 may reject candidates after a location/phase transition.

This release deliberately **does not relax those guards**, change native return codes, force card cleanup, or fabricate a selected target. It logs *where* the observed failure occurs before selecting a fix. All behavioral code paths are unchanged.

## Install and run

Back up the working 5G.8.0 PRX. Compile the diagnostic source with the standard command (no extra flags):

```sh
mkdir -p cards/4348 && cp examples/5G8_1_4348/effect.lua cards/4348/effect.lua && make all
```

Install the resulting `TF1Effects.prx` and external script, restart PPSSPP, summon an opponent face-up monster with >= 2000 ATK, attempt to activate Dian Keto once, and stop that duel. The diagnostic logs apply ONLY to card ID 4348. Each callback is capped to a small number of records so PPSSPP logging remains usable.

Then extract:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G8\.2|5G8\.1 native target READY|5G5 card=4348 runtime failure|registry groups|hook install)' "$LOG" | tail -n 130 > selection_trace.txt
```

Share `selection_trace.txt` and indicate if the target-selection UI ever appeared. The file distinguishes the following paths:

- `slot2 target_rc=...` + `TARGET_READY`: Lua produced a typed request and the native snapshot and candidates passed verification.
- `slot1 accepted=0`: candidate check is rejecting the target; the source/context fields will help identify why.
- `slot2 prior_valid=1` followed by a new `slot2`: the engine reentered feasibility and discarded the earlier request.
- `slot4` never logged: native scheduler is not calling the selector at all; further slot wiring/state analysis is needed.
- `slot4 reject PRECHECK`: failed before invoking the original selector (check `refs`, `operands`, request validity).
- `slot4 native_rc=0` with no subsequent `slot4 FINISHED`: the original selector yielded or did not complete; investigate phase/resume semantics.
- `slot4 native_rc=1` followed by `POSTCHECK`: CardRef persistence/count validation rejected the result.
- `slot4 FINISHED`, but no `slot0 RESOLVE`: the engine did not advance to resolution.
- `slot0 RESOLVE refs=0`: native selection operands were not carried forward.

The printf strings each have at most 2 format placeholders to avoid PPSSPP's previous `UNIMPL fmt` problem.

## Validation

- `python3 tests/test_5g8_1_selection.py`: PASS on this source tree (unchanged native behavior; only PSP logging added).
- The PSP-side logging branch was syntax-checked with C compiler and a minimal SDK header stub. This is **not** a true PSPDEV compilation or PPSSPP confirmation.
- `make batch-check` did **not** complete in the available host environment; it stalled during the previous 5G.8.0 conditions test. Its success cannot be claimed for this diagnostic build.

**Do not promote 5G.8.2 to the stable baseline.** After capturing the log, restore the working 5G.8.0 PRX if you want to continue playing normally.

---

## readme-5g8-3-legacy-selector-probe

# 5G.8.3 — Legacy Native Selector Isolation (Dian Keto 4348)

## Purpose

5G.8.1/5G.8.2 failed in PPSSPP: even with eligible monster(s), no prompt appeared, the effect did not resolve, and Dian Keto remained face-up as if Continuous. No log was provided for the second test; **the failure location is not yet established**. This build restores the previously runtime-proven R5 field selector topology for ONE card, as an isolation experiment, not as a permanent Lua selection fix.

## Exact callback topology for registered card 4348 (group 0)

- `slot0`: C no-op, immediately returns 0 (not the Lua resolver); the Normal Spell should finish cleanup through the engine.
- `slot1`: C callback accepts **occupied opponent Monster Zones** (positions 0..4) without Lua, and rejects all others. This is the old *minimal probe*, **not** complete targeting legality.
- `slot2`: NULL; the engine performs its own candidate-existence gate. No Lua `condition(ctx)` or cost check is run for 4348 in this build.
- `slot3`: NULL. No cost.
- `slot4`: C forwarding adapter invoking the original engine field target selector at `0xA4330`, without pre/post checks. The engine owns persistence, coroutine and cleanup.

No other card's callback registration is changed. For 4348, external `effect.lua` is loaded only so the Lua registry exposes the card; its `target` and `resolve` functions are **deliberately not invoked** during this specific test. This is not the final public selection API and does NOT test Lua filtering or destruction.

## Single build and test

Save the PPSSPP-confirmed **5G.8.0** PRX. From the unpacked 5G.8.3 project:

```sh
mkdir -p cards/4348 && cp examples/5G8_3_4348/effect.lua cards/4348/effect.lua && make all
```

Install `release/PSP/PLUGINS/TF1Effects/` (including the copied script), fully restart PPSSPP (do not resume a savestate created inside a duel), and test with a normal opponent monster already face-up on the field.

Expected: normal activation available only with an occupied opponent Monster Zone; native field selection appears; after a selection, Dian Keto does **not** gain LP, draw, or destroy; the game completes activation and sends the Normal Spell to GY. Then try with opponent field empty: no activation should be allowed by the native existence gate.

If this succeeds, we have strong evidence that the defect lives in the new `slot2`/Lua request/field checks, not the original selector. If it fails identically, investigate present-day registry registration, effect-group/context, and scheduling BEFORE rewriting the worker. In both cases send the debug log and observable results.

Host checks (no PSP toolchain):

```sh
python3 tests/test_5g8_3_legacy_probe.py
```

These verify pointer wiring and simple native call forwarding, not the engine's real prompt.

**5G.8.0 remains the latest working PPSSPP baseline.** On reverting to 5G.8.0, reinstall its PRX and script together.

Minimal bounded logs (only when callbacks are reached):

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G8\.3 legacy|5G8\.1 native target READY|registry groups)' "$LOG" | tail -n 80 > legacy_selector_result.txt
```

---

## readme-5g8-4-r5-lua-target-bridge

# 5G.8.4 — R5 Lua Target Bridge (Dian Keto 4348 only)

PPSSPP confirmed 5G.8.3: native `slot4` returns 0 then 1; `slot0` runs. This is the first follow-up proving Lua filtering **inside slot1** while keeping native selection unchanged.

## Scope and risks

- Dian Keto group 0 with only `target(ctx)` and `resolve(ctx)`, **no `condition()` or `cost()` for this test**, receives `slot2=NULL`, `slot3=NULL`, dynamic `slot1` and native `slot4` wrapper. `slot0` is normal Lua resolve. All other cards remain in 5G.8.1 codepath.
- On **each** candidate query, slot1 captures native duel snapshot, sends a bounded request to the Lua worker, checks typed target candidates with physical serial, and returns only that candidate's eligibility. An empty Lua-filtered candidate set is a nonfatal rejection (silent for the repeated native candidate scan), not a permanent callback failure. This intentionally has no global selection request to be cleared by slot2; it is a correctness probe, **not yet an optimized final backend**. Evaluate PSP latency and watch logs; do not use in long duels if laggy.
- Native slot4 fully controls prompt, wait and CardRef storage; no pre-check of operand counters. `slot0` calls Lua resolve, which can use `ctx.targets[1]`/`ctx:destroy`.
- Only face-up enemy monsters with ATK >= 2000 are eligible in the example. It is *intentional* that face-down cards are ineligible here. For facedown targeting later, remove face_up/atk predicates.
- This bridge is NOT yet proven on PPSSPP. The 5G.8.0 release remains recovery baseline.

## Run

```sh
mkdir -p cards/4348 && cp examples/5G8_4_4348/effect.lua cards/4348/effect.lua && make all
```

After installing the whole release folder and restarting PPSSPP, summon enemy face-up monsters with ATK <2000 and >=2000. Dian Keto should activate only with a >=2000 face-up enemy monster, present only those as candidates, destroy selected monster, then go to GY.

To save a bounded diagnostic:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -a '5G8.4' "$LOG" | tail -n 90 > r5_lua_bridge.txt
```

For host verification, run `python3 tests/test_5g8_4_r5_lua_bridge.py`.

---

## readme-5g8-5-combined-pipeline

# TF1Effects 5G.8.5 — Combined Conditions, Costs and Native Lua Targets

**Starting points (confirmed by the user in PPSSPP):** 5G.8.0 dynamic conditions and costs; 5G.8.4 Lua `target(ctx)` + R5 native selector + `resolve(ctx)`/`ctx:destroy()`. **The combined 5G.8.5 positive path was confirmed in PPSSPP by the user on 2026-11-03.** Negative scenarios and other cards are still not confirmed in PPSSPP. Preserve both confirmed releases as rollbacks.

## Purpose

Merge the two independently working mechanisms for the **Dian Keto (card 4348, main group 0) integration probe** without reintroducing the broken 5G.8.1 selection-request lifecycle.

- `slot2` performs **only** dynamic `condition(ctx)` and native cost feasibility, using the existing 5G.8.0/5G.7.1 worker + cost bridge. A return of `1` allows the native engine's normal candidate scan. **No target request is constructed or cached in `slot2`.**
- `slot3` pays the frozen native cost **once**, if a cost exists. When there is only a condition, `slot3` remains NULL. When neither condition nor cost exists, `slot2` and `slot3` remain NULL, exactly as in successful 5G.8.4.
- `slot1` computes a Lua candidate set from the current duel snapshot with `target(ctx)`, verifies that the queried candidate belongs to it and rechecks native eligibility each time.
- `slot4` delegates directly to the **original TF1 selection coroutine** (`A4330` via `select_target()`); return 0 means wait/re-enter and return 1 means selection complete. It never rejects on external operand counts or a `s_field_request` state flag.
- `slot0` reads the selected native CardRef through the same validated path as 5G.8.4, exposes it as `ctx.targets[1]` to Lua and performs `ctx:destroy()` through the existing native wrapper.

## 5G.8.5 conservative candidate cache

The 5G.8.4 proof called the Lua worker on **every** `slot1` candidate query. This release adds a small native cache keyed by the exact immutable monster/LP snapshot, `EffectContext` address and source event. Repeated native candidate checks with identical data reuse the Lua candidate list, but *every* candidate still rechecks current field serial and native target eligibility. The cache is invalidated on new `slot2` feasibility queries, on `slot4` completion, on `slot0`, and on duel start/end. Any change visible in the snapshot causes a fresh worker request. This intentionally supports deterministic, read-only `target(ctx)` callbacks; side-effectful callbacks are not supported.

No new global CardRef representation is introduced. Native EffectContext still owns actual selected operands.

## Example / test

`examples/5G8_5_4348/effect.lua`:

```lua
return effect {
    card_id = 4348,
    condition = function(ctx)
        return ctx.player.lp > 4000
    end,
    cost = function(ctx)
        if ctx.player.lp >= 4700 then ctx:pay_lp(200)
        else ctx:pay_lp(100) end
    end,
    target = function(ctx)
        local eligible = filter(ctx:monsters("opponent"), function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end)
        ctx:select_target(eligible, 1)
    end,
    resolve = function(ctx)
        if ctx.targets[1] then ctx:destroy(ctx.targets[1]) end
    end
}
```

Test with an opponent **face-up monster of at least 2000 effective ATK**.

| Starting LP | Expected |
| --- | --- |
| 5000 | Activate, pay 200 LP, choose eligible monster, destroy it, Dian Keto goes to GY. |
| 4300 | Activate, pay 100 LP, choose/destroy eligible monster. |
| 4000 | Cannot activate (false condition). |
| No eligible monster | Cannot activate through native candidate scan, no cost paid. |

Check that normal monsters with ATK less than 2000, and face-down monsters, do not appear as selectable candidates. If the card can activate but the picker does not open, note whether LP were already deducted and preserve the log. The positive slot2/slot3/slot4 combination was **confirmed in PPSSPP on 2026-11-03**; individual negative scenarios were not yet tested live.

```sh
mkdir -p cards/4348 && cp examples/5G8_5_4348/effect.lua cards/4348/effect.lua && make all
```

Install the compiled PRX and copied card script from the generated `release/PSP/PLUGINS/TF1Effects/` tree; fully restart PPSSPP. **No command-line feature switches.**

If a problem happens, extract a *small* log:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G8\.5|5G8\.4|5G8\.2|5G7\.1|runtime failure|load failed)' "$LOG" | tail -n 120 > tf1_5g85_result.txt
```

Note: per-candidate trace lines are bounded at boot as in 5G.8.4; this build does not enable huge graphics traces.

## Verification performed

- `tests/test_5g8_5_combined_pipeline.py` (host C + Lua 5.4): combined condition+dynamic LP cost+target+destroy, a false condition, both branches of LP cost, once-only native payment, pure-target backwards compatibility, condition-only targeting, and static LP-cost targeting.
- Cache tests: two identical slot1 queries produce one Lua request, a changed monster ATK forces a new request, and native target ineligibility is still respected on cached results.
- `make batch-check`: all existing Lua tests plus this new test passed. Host-only; the PSP binary is **not** built here because PSPDEV Docker is unavailable in this runtime.

## Deliberate limitations

- The combined registration is enabled **only for original Dian Keto 4348 / group 0**, as a targeted first PSP probe. Other cards retain their previous registration path.
- Single field target only, exact cardinality 1. `select_cost()` and `select_card()` remain typed but unsupported native backends.
- LP costs are the recommended first PPSSPP proof; discard/release combined with field selection remain separate future tests.
- No claims about target legality across all chains, hidden zones, multi-targets, or artificial target selection from `resolve()`.
- Previous confirmed packages are unaffected: use 5G.8.4 for targets alone or 5G.8.0 for dynamic condition+cost alone if this combined experiment regresses.

---

## readme-5g8-6-negative-validation

# TF1Effects 5G.8.6 — Negative-path consolidation

**Status:** host tests PASS; positive 5G.8.5 condition + dynamic LP cost + native Lua target selection + destroy was confirmed live in PPSSPP by the user on 2026-11-03. **The negative-path cases in this release are not yet live-tested in PPSSPP.**

This release starts with the full **5H.0 Startup Console** sources (which already include 5G.8.5 gameplay), and retains its console-only diagnostics. No popup, UI hooks, new dependencies or new build switches. Use the same `make all`.

## What changed

1. **Valid empty target sets are now successful Lua query replies.** `ctx:select_target({}, 1)` does not disable the card and does not create a target. Native `slot1` rejects every field candidate. This is no longer reported as a synthetic Lua failure.
2. **Cache empty target results.** The existing 5G.8.5 native snapshot cache can memoize a validated empty selection reply. Repeated slot1 checks against an unchanged duel snapshot do not repeat the Lua worker request. A changed monster, LP snapshot, event, context or duel generation forces a fresh query; every candidate still goes through native CardRef/target-legality validation.
3. **Extended the existing C/Lua host regression suite** with a genuinely empty field, non-eligible ATK, face-down monster, native eligibility rejection despite cached Lua success, new target after absence, stale selected CardRef after physical replacement, non-payable cost after feasibility, false condition clearing an old cost, source-event change, duel boundaries, and no double payment.
4. No changes to `A4330`, `slot4`, selected CardRef persistence, the known-good `slot0` resolver, the cost payer, or source-card registration. No changes to the Lua API.

## What a missing target means

The *native engine* performs activation admission. `slot2` checks `condition(ctx)` and feasibility of `cost(ctx)`; `slot1` checks whether any target described by `target(ctx)` is actually selectable. `slot3` must only be reached after the engine admits the activation. The host tests validate the callbacks and emulate that ordering; they **cannot independently prove PPSSPP's actual callback scheduling in the negative case**. This is the principal live test still needed.

An empty candidate list does not constitute a Lua error. An invalid or missing `select_target` request still does. No duplicate `any(monsters, ...)` is required in `condition(ctx)`.

## Reproduction in PPSSPP

Use the **unchanged** sample `examples/5G8_5_4348/effect.lua` and compile:

```sh
mkdir -p cards/4348 && cp examples/5G8_5_4348/effect.lua cards/4348/effect.lua && make all
```

Install the built PRX and the card script from `release/PSP/PLUGINS/TF1Effects/` and fully restart PPSSPP. Test with Dian Keto (4348). The script's condition is `player.lp > 4000`, cost is 200 LP when starting at >=4700 LP and 100 LP otherwise; target is a face-up opponent monster with at least 2000 effective ATK.

| Scene before activation | Expected PPSSPP behavior |
| --- | --- |
| 5000 LP, opponent face-up 2500 ATK | Can activate; pay 200 LP once; select and destroy monster; Dian Keto goes to GY (already confirmed for the combined positive path) |
| 4300 LP, opponent face-up 2500 ATK | Can activate; pay 100 LP once; select and destroy |
| 4000 LP, opponent face-up 2500 ATK | Cannot activate; LP unchanged |
| 5000 LP, opponent has **no monsters** | Cannot activate; no cost charged |
| 5000 LP, only opponent face-up 1500 ATK | Cannot activate; no cost charged |
| 5000 LP, only opponent face-down monster | Cannot activate; no cost charged |
| 5000 LP, initially no valid target, later opponent places an eligible target | The card should become activatable without reloading Lua or restarting the duel |
| Selected target leaves the field before resolution | No accidental destruction of any replacement card in the same zone; original native CardRef revalidation applies |

The remaining two corner cases (LP changing after the feasibility check, and stale refs while a chain resolves) are covered by *host-only* callback tests rather than a provided deterministic in-game demonstration. In PPSSPP, their correct behavior depends on the game's native scheduling and chain rules; do not infer new gameplay semantics from the host simulation.

For a short log excerpt:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(5G8\.4|5G8\.5|5H\]|runtime failure|load failed)' "$LOG" | tail -n 150 > negative_validation.txt
```

## Host validation

- `TF1_BATCH_METADATA_READY=1 python3 tests/test_5g8_5_combined_pipeline.py` — positive 5G8.5 and negative 5G8.6 integration tests in a shared C/Lua harness.
- `make batch-check` — cumulative host tests including this suite and 5H.0.

`make all` still requires PSPDEV/Docker on the user's development machine; no PSP compilation or PPSSPP runtime validation was performed by the assistant for the negative scenarios.

## Scope boundaries

The combined path remains limited to **Dian Keto 4348, group 0**. `select_cost` and `select_card` are still not implemented as playable native selection backends, and `select_target` is still exact-one/field-only. No automatic generalization to other Card IDs has been asserted. The next separate milestone is 5G.9, replacing the hard-coded Dian Keto dispatch with a card-agnostic registry while retaining this known-good native selector ABI.

---

## readme-5g9-1-prelua-cardinfo

# TF1Effects 5G.9.1 — Pre-Lua CardInfo startup ordering regression probe

## Historical root-cause hypothesis

The working pre-Lua **5D.3** `duel_worker` began its CardInfo polling
immediately. In **5G.9**, `tf1_lua_start()` (with a 2 MiB newlib cap) and
loading original Lua scripts run first, while CardInfo is installed later.
The `src/tf1_card_db_overlay.c` implementation itself is **byte-identical**
in the historical 5D.3 and 5G.9 archives. Thus order/PSP partition memory
layout is a plausible regression, but not yet demonstrated as root cause.

## Targeted change

In `src/main.c`, for **nonempty custom TOML cards only** and when the
ownership guard was installed, `duel_worker` now waits up to 5 seconds for
the EBOOT CardInfo root and tries to publish the custom CardInfo overlay
**before** starting the Lua VM. It reports attachment state and PSP free/max
memory. The normal original-only two-Lua-card path is unmodified. If the
CardInfo root remains unavailable, the prior Lua startup path is retained
and a warning is logged, rather than hanging indefinitely. The CardInfo
builder, R5 selector, effect registry, asset readers and `PADDING_SIZE` are
unchanged. No extra make flags.

This is a **controlled runtime bisect**, not a verified fix. Memory layout,
loader timing and game behavior can only be assessed on the actual PSP
emulator. It deliberately changes one initialization order without
silently disabling either Lua or custom cards.

## Live test

1. Close PPSSPP. Keep backed-up known-good 5G.9 PRX.
2. Put the previously tested minimal variant-B card in the installed
   `cards/6830/card.toml` (`id=6830`, `kind="effect"`, no fusion or archetype),
   **without** `effect.lua` or GIM, so Lua/graphics/fusion cannot confound.
   If the folder was disabled, rename `cards/6830.disabled` to `cards/6830`.
3. In this source directory, `make all`.
4. Install **only the new** `build/TF1Effects.prx` into your real PPSSPP
   `.../PSP/PLUGINS/TF1Effects/TF1Effects.prx` (do not replace card folders
   using a `release/cards` path unless it exists). Completely restart PPSSPP.
5. Start a duel **without 6830 in the deck**, retaining 4348 and 4349 Lua.
6. If this starts successfully, restore the GIMs, then restore the full
   Fusion TOML, finally add a correctly matching 6830 Lua script; test at
   each boundary. Note that Fusion triggers and return-to-hand operations
   are not yet supported in 5G.9.

The log should include (count/address values will vary):

```
[TF1M] 5G9.1 pre-Lua CardInfo first count=1
[TF1M] 5G9.1 pre-Lua CardInfo state=1 attempts=...
[TF1M] 5G9.1 pre-Lua memory free=... max=...
[TF1M] 5F1 mem before Lua free=... max=...
[TF1M] 5F1 vm ready lua=Lua 5.4 ...
```

If `state` is not `1` or the duel still hangs, capture **the full PPSSPP
log including native memory allocation errors** (not only `[TF1M]`), or
paste the following targeted context:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aEi '5G9\.1|TF1M|failed to allocate|out of memory|800200d9|ELF/|heap_block|sceKernelAlloc|modduel_eng' "$LOG" | tail -n 250 > tf1_5g9_1_log.txt
```

## Validation

- `python3 tests/test_5g9_1_prelua_cardinfo.py` validates structure/order.
- `make batch-check` validates existing host regressions.
- PSPDEV build and PPSSPP live gameplay were not run in this environment.

Keep 5G.8.6 and the working original-card-only 5G.9 as rollback options.

---

## readme-5g9-generic-lua-engine

# TF1Effects 5G.9 — Generic Lua Effect Registry (2026-11-03)

## Stato

- **Baseline confermata nel gioco:** 5G.8.6 per Dian Keto 4348
  (`condition`, `cost`, `select_target`, `resolve` e casi negativi).
- **5G.9:** test host passati; il multi-card e le nuove carte richiedono
  ancora conferma in PPSSPP. PSPDEV non disponibile in questo ambiente.
- Restano disponibili gli audit console 5H.0. Nessun popup e nessun nuovo flag.

## Cosa è cambiato

1. Rimossi i gate gameplay `card_id==4348` dal bridge R5: ogni
   `Tf1LuaNativeProgram` con `runtime_mode` e `dynamic_target` usa
   `slot1=Lua`, `slot4=selettore nativo A4330` e `slot0=Lua`.
   Se una carta ha `condition/cost`, `slot2/slot3` sono collegati ai callback
   nativi già collaudati; senza, restano nulli (percorso 5G.8.4).
2. Due o più script di carte originali con **gruppo native univoco** vengono
   caricati e registrati indipendentemente. La mappa attuale ha 1.322 ID,
   ma non tutti i gruppi/eventi sono stati provati con targeting R5.
3. Anche le carte *nuove* con `card.toml` accettato possono compilare il
   proprio `effect.lua` in un programma nativo. Per i nuovi Spell/Trap
   scegliamo il gruppo primario 0; per Effect/Fusion Effect/Ritual Effect
   il gruppo manuale 3, soltanto come primo profilo di attivazione.
   Non assumiamo la compatibilità con trigger, ignition da altre zone,
   effetti continui e multi-effect. Altri `kind` sono rifiutati per i
   callback gameplay finché non esiste un percorso nativo validato.
4. Il piano del costo dinamico non è più una variabile globale unica:
   fino a `TF1_LUA_MAX_CARDS` piani sono associati al contesto sorgente
   (`card_id`, evento, controller, seriale nativo, generazione del duello).
   `slot3` consuma prima di pagare e un `slot2` di un'altra carta non
   cancella i pagamenti in sospeso. Se l'identità non coincide, fallisce
   senza trasferire costi ad altre carte.
5. La cache `slot1` include `card_id` nello snapshot e verifica anche
   seriale della sorgente e payload dell'evento. Ogni target resta
   in `EffectContext` nativo; non esiste una lista globale di bersagli.
6. Originali e nuove carte **non** richiedono C specifico per ID.
   L'API Lua non è cambiata.

## Come collaudare due originali

Da questa cartella:

```sh
mkdir -p cards/4348 cards/4349 && cp examples/5G8_5_4348/effect.lua cards/4348/effect.lua && cp examples/5G9_4349/effect.lua cards/4349/effect.lua && make all
```

*Prova A:* Dian Keto 4348, come in 5G.8.6; con più di 4000 LP
scegli un mostro avversario scoperto con ATK almeno 2000,
paga il costo dinamico e lo distrugge.

*Prova B:* Scintille 4349 è un override **intenzionale**: con più di
1000 LP e un mostro avversario scoperto ATK almeno 2000 deve far scegliere
un bersaglio, pagare **100 LP** e distruggerlo.

*Prova C:* Mantieni entrambe le cartelle nello stesso avvio. Attiva
le carte in due occasioni diverse (assicurati di avere bersagli validi)
per controllare che l'una non usi il costo o lo script dell'altra.
La console `5H` deve mostrare due override originali realmente registrati.

## Nuove carte TOML

Il bootstrap scansiona `cards/<ID>/card.toml` e il worker carica
`cards/<ID>/effect.lua`; entrambi devono esistere e l'ID deve coincidere.
Il codice del gruppo non va scritto nel Lua. Per un esempio copia e
adatta `examples/5G9_4349/effect.lua` con `card_id` della tua nuova carta
Spell/Trap già validata.

**Nota:** il nuovo profilo per monster-effect è ancora un'ipotesi
compatibile con il modello native group3 e richiede conferma nel gioco;
non equivale a supportare tutti i trigger e tutte le finestre di Yu-Gi-Oh!.

## Verifiche eseguite

- `make batch-check`: PASS (test precedenti, 5H.0 e 5G.9).
- `tests/test_5g9_generic_engine.py`: 4 ID isolati (4348, 4349, 6830
  Spell TOML, 6831 Effect Monster TOML); `slot1`, `slot4`, `slot0`,
  CardRef, quattro costi intercalati e consumati una sola volta.
- Un Normal Monster 6832 con un callback `resolve` è rifiutato.
- Il pacchetto NON contiene un PRX compilato, perché non c'è PSPDEV/Docker.

## Limiti espliciti

- Al momento: un solo target sul terreno per attivazione.
- `select_cost()` e `select_card()` restano non implementati.
- Nessun trigger nuovo, nessun effetto continuo o multi-gruppo automatico.
- Il caricatore originale seleziona soltanto ID con gruppo nativo univoco.
- Un massimo di 24 manifest Lua per sessione in questa release.
- I test host provano il protocollo e le registrazioni, non l'ordine dei
  callback né i dialoghi reali di PPSSPP. Conserva un backup della 5G.8.6.

---

## readme-5h0-startup-console

# TF1Effects 5H.0 — Startup Console & Native Registration Audit

**Console only. No PPSSPP popup, screen overlay, game UI hooks, or external dependencies.**

Starting source: 5G.8.5 Combined Pipeline. The 5G.8.5 combined positive condition/cost/target path was **subsequently confirmed in PPSSPP by the user on 2026-11-03**. Negative scenarios remain to be verified. The 5H.0 changes add diagnostics only and do not modify Lua effects, native callback implementation, duel actions, or graphics decoding.

## Output and timing

The plugin reports three *different* states rather than claiming every discovered item is already patched:

1. **Startup report**, once after the worker starts Lua and scans `cards/` for original-card `effect.lua` and new-card TOML/`effect.lua`. Lists newly parsed TOML entries, Lua scripts successfully loaded, missing scripts (not necessarily errors), original-card effect scripts staged for native registration, and error counts/details.
2. **CardInfo publication**, once after the EBOOT resource root is available and the RAM database overlay is actually attached. `TOML accepted` is not the same as `CardInfo published`.
3. **Duel report**, once per loaded `libduel_eng` after `tf1_registry_bind` and the custom effect lookup hook install have both succeeded. This is the first point when original effect overrides can truthfully be called **patched**. Counts unique original Card IDs rather than registry rows; lists each ID and its main group. It also reports the number of new cards with effect registrations, which differs from the number with TOML metadata.

Illustrative output, NOT actual discovered counts:

```text
[TF1M] ========== 5H.0 STARTUP REPORT ==========
[TF1M] [5H] status=READY (native overrides checked at duel load)
[TF1M] [5H] new cards TOML accepted=3 rejected=0
[TF1M] [5H] NEW id=6830 name=Custom HERO (metadata validated; DB pending)
[TF1M] [5H] ART id=6830 high=direct medium=direct thumb=direct
[TF1M] [5H] Lua VM=ready total_loaded=4 new_loaded=3 new_missing=0 original_effects_prepared=1
[TF1M] [5H] errors TOML=0 original_Lua=0 new_Lua=0
[TF1M] [5H] ORIGINAL id=4348 group=0 Lua ready; native override pending
[TF1M] ========================================
...
[TF1M] [5H] CardInfo DB PUBLISHED new_cards=3
...
[TF1M] =========== 5H.0 DUEL REPORT ===========
[TF1M] [5H] ORIGINAL-PATCH id=4348 group=0 native effect registered
[TF1M] [5H] native effect rows=1 original cards patched=1 new cards with effects=0
[TF1M] [5H] new card DB=published (published=3)
[TF1M] [5H] native hook=installed; status=READY
[TF1M] ========================================
```

Actual numbers and cards are read from runtime. For errors the report includes the Card ID, file path, status, and TOML line number when available. The existing detailed Lua error line (`5F1`) retains the interpreter's diagnostic string. A numeric folder with only `effect.lua` is normal for patched original cards and is **not** a missing-TOML error. Missing `effect.lua` for a TOML-defined card is reported as missing, not as a failed script, since a card can exist without Lua effects.

The artwork counters represent successfully staged **direct** GIM assets, not all possible donor/fallback artwork. `fallback/unavailable` means direct art was not staged; consult the existing `5A2 art id=...` log to distinguish missing and invalid art. Startup reports do not make claims about runtime Lua effect execution.

Error records are bounded to the first 24 per source family to conserve PSP memory, with an aggregate count retained for additional failures. Existing line-by-line discovery and Lua logs remain available. A failed native hook generates an explicit `[5H] ERROR` and does not claim native registration success.

## Build and inspect

The regular build works without any extra flags:

```sh
make all
```

If using the package's test Dian Keto script, keep it as provided by 5G.8.5. Nothing needs to change in Lua for 5H.0.

For the relevant messages only:

```sh
LOG="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; LC_ALL=C grep -aE '\[TF1M\].*(\[5H\]|5H\.0)' "$LOG" | tail -n 150 > startup_report.txt
```

## Validation

- `make batch-check` — PASS (including old 5G.8.x Lua/cost/selection regressions and the 5H.0 console source/discovery test).
- `tests/run_dynamic_5a1.sh` — PASS (dynamic TOML discovery and database overlay host tests).
- `tests/test_5h0_startup_console.py` — PASS, with a deliberately invalid `card.toml` and an otherwise valid Lua-only directory.
- **PSPDEV build and live PPSSPP output were not executed here.** Tests cannot guarantee the game's startup timing or console formatting on the emulator.

The user subsequently confirmed 5G.8.5's positive combined gameplay path in PPSSPP (2026-11-03). The new 5H.0 startup report itself and the combined-path negative cases still require separate live validation.

---

## readme-5a2-1

# TF1Effects 5A.2.1 — Original-ID collision fix

This is a correction to the 5A.2 **example data** and runtime diagnostics. It is **not** a PSP runtime-confirmed release. It keeps the multi-card graphics and CardInfo implementation unchanged, and does not implement effect PRXs.

## Root cause demonstrated from the supplied original TF1 EU resources

The actual `duelsys/cardinfo_eng.ehp` `CARD_IntID.bin` maps `4662 → 655` (an original game card). 4661 maps to zero. Checking `cardinfo_ita/fra/ger/spa/jpn.ehp` yields the **same** mappings. The 5A.2 sample incorrectly reused 4662 as if it were free. The RAM CardInfo overlay fails atomically with `TF1_DB_INVALID` (-1); **neither card** is published, so both password lookups fail. TOML discovery and art preflight already succeeded; they were not the cause. This exact failure appears in the provided runtime log as `card DB waiting reason=801`, `card DB overlay install failed=-1`.

In all six EU resource archives, both 4661 and **4665** have unused (`0`) native mappings. Neither `22222222` nor `22222223` occurs in original `CARD_Pass.bin`. The new sample therefore uses **`cards/4665/card.toml`** with `id = 4665`, `password = "22222223"`. Its other metadata and artwork are otherwise unchanged from the previous 4662 sample.

## Quickest PPSSPP test WITHOUT recompiling

On your existing 5A.2 installation, **fully close PPSSPP**, rename `PSP/PLUGINS/TF1Effects/cards/4662/` to `.../4665/`, and update `id = 4662` to `id = 4665` in its `card.toml`. Keep password `22222223`. The previous 5A.2 core does not depend on a hardcoded 4662 ID; it discovers directory names and uses the dynamic registry. The corrected source also prints an explicit warning for future vanilla ID collisions; **only that new diagnostic requires recompilation**.

Expected CardInfo publication log after restarting the game:

```
[TF1M] 5A1 CardInfo RAM overlay attached count=2
[TF1M] 5A2 CardInfo id=4661 slot=2480 kind=0
[TF1M] 5A2 CardInfo id=4665 slot=2481 kind=0
```

Then verify password machine codes `22222222` and `22222223`, and check the Deck Editor, Rental, Deck Swap, Recipes, images, thumbnails and savestate/deck persistence. Those latter areas are not confirmed by the new host tests. Back up your save and do not overwrite a primary deck save before testing.

## Preventing future mistakes

`tools/check_vanilla_custom_ids.py` audits **every installed sample ID and password** against all six original EU CardInfo archives. Provide your original game resources ZIP (which has `duelsys/cardinfo_*.ehp`); the original resources are not included with the project:

```sh
make check-card-ids ORIGINAL_GAME_ZIP=/path/to/original_game_files.zip
# or
python3 tools/check_vanilla_custom_ids.py /path/to/original_game_files.zip cards
```

The script fails on occupied IDs, passwords matching original cards, folder/TOML mismatches or duplicate custom IDs/passwords. The core also refuses occupied IDs at runtime; the corrected source adds a one-time diagnostic such as:

```
[TF1M] CardInfo REFUSED id=4662: vanilla CARD_IntID already maps to slot=655; choose a free ID
```

The schema-only test fixtures under `tests/fixtures/cards/` deliberately contain *hypothetical* IDs for parser coverage and are **not deployable cards**. They do not validate original-ID availability; only the optional native resource audit can establish that.

## Verification performed

- Original EU archives English, Italian, French, German, Spanish and Japanese: 4661 and 4665 unused; 4662 occupied (655); chosen passwords unused.
- `./tests/run_dynamic_5a2.sh`: 5A.1 scanner, parser, synthetic multi-record tables, old-id collision regression, and independent 4661/4665 assets all pass.
- `tools/check_vanilla_custom_ids.py` on the supplied original-game ZIP passes for 4661+4665.
- Full PSPDEV build, emulator runtime and all scene/save tests **remain to be performed**.

**Note:** Avoid assuming arbitrary consecutive external IDs are free. Also, indices 2480/2481 currently depend on the set of installed cards; stable saved-deck mappings under removal/reordering are still an open architecture issue.

---
