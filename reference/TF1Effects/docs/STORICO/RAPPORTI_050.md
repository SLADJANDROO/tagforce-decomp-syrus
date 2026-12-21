# Rapporti 050

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## rapporto-5g10-50

# TF1Effects 5G10.50 — Native multi-event G1 broker: proof on host

**Date:** 10 November 2026. Target original: EU `libduel_eng.prx` (SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`). Baseline source: 5G10.27; new experiment is compile-time opt-in. **No PPSSPP runtime test and no PSP executable build in this environment.**

## Objective and findings

The previous 5G10.49 static analysis established two direct producer pathways for G1: Normal Summon event 6 (`0x1D910 → 0x1E890 → 0x49E40`) and Special Summon event 8 (`0x1F324 → 0x200A0 → 0x49E40`). The user wants a **generic way to attach custom effects to native timing windows** rather than ad hoc per-card triggers.

The 5G10.27 prototype could not independently solve multi-trigger-on-one-ID: `tf1_ntp` and `tf1_ftp` each inserted a G1 record, causing an exact ID/group duplicate and rejection in `tf1_registry_bind()`. More significantly, its ordinary Effect Monster Lua example was not actually accepted by the production Lua compiler, despite the old mocked host test constructing an eligible native plan.

**5G10.50 corrects both issues for ONE diagnostic card** without changing original MIPS comparator sites or the authoring syntax. Both producers can submit the same ID, while a single G1 entry binds `slot2=tf1_mtp_check` and `slot0=tf1_mtp_resolve`. Both callbacks inspect the **actual native `source_event`** for group1/code6 or8 and use the existing Lua worker pipeline. No separate dispatcher of synthetic events is introduced.

## Static checks and negative controls

- Verified original SHA-256 and **13 exact MIPS words** including two comparison sites and both calls to `0x49E40`.
- The existing assembly bridges compiled for the `mipsel-linux-gnu` target via Clang (PIC-related assembler warnings; this is **not** a PSPDEV-compiled PRX).
- Compile-time constraints prevent enabling the shared broker without both upstream selectors, require `FUSION_AB_VARIANT=1`, require `LUA_COST_V1=1`, and require the exact test IDs to agree.
- The native registry's actual `tf1_registry_bind()` returns `TF1_REGISTRY_OK` with **one G1 entry** for 6834 and no Group3 manual entry. Both callback addresses point to the shared broker.
- The callback rejects unknown Card ID, Group3 or other groups, event7, selected CardRef, or missing both-hook readiness. It performs no Lua action during candidate selection or when slot2 rejects a condition.
- The real Lua 5.4 manifest compiler successfully loads the ordinary `kind=effect` 6834 program with **existing** `on="monster_summoned"` under the explicit build option only. The dynamic `condition(ctx,event)` in the extended host fixture can validate both native code6 and code8, and the same Lua `resolve(ctx)` grants 1000 LP in each simulated case.
- Legacy `make test-normal-trigger` and `tests/test_5g10_6_explicit_on.py` passed with the new feature **off**, preserving baseline behavior in host fixtures.

## What is and is not proven

**Proven on host:** single group1 entry, callback selection by native code, correct Lua compile/runtime for an ordinary custom Effect Monster, no duplicate register error in that fixture, negative-condition behavior, and original MIPS signature compatibility. **Not proven in-game:** exact native invocation timing of both candidate selectors for 6834, correct visible LP changes, no duplicate trigger from queue/retry, native regressions, multi-duel stability, or proper Fusion/Ritual distinction. Host-fixture success cannot replace these PPSSPP experiments.

## Implementation layout

- `src/tf1_multi_trigger_probe.c`, `include/tf1_multi_trigger_probe.h`: shared G1 callback pair and opt-in eligibility.
- `src/tf1_registry.c`: deduplicate shared ID between FTP/Normal loops and select shared callbacks.
- `src/tf1_fusion_trigger_probe.c`: add exact ordinary custom ID only when multi probe enabled; the existing special native hook remains unchanged.
- `src/tf1_lua_engine.c`: accept existing `on` for the *single* opt-in ordinary monster in this diagnostic build; no new DSL syntax.
- `src/main.c`: order of broker/FTP/Normal preparation, both-hooks-ready gate, worker-console diagnostics and unload reset.
- `Makefile`, `Makefile.psp`: explicit options and host test command; default off.
- `tests/test_tf1_multi_trigger_probe.c`, `tests/test_5g10_50_multi_lua.c`, `tests/test_5g10_50_multi.py`: isolated C, real Lua, actual registry and native PRX checks.
- `examples/5G10_50_6834/*`: temporary card/manifest without artwork assets.

## Next pass/fail experiment

Use the explicit PSPDEV build shown in `README_5G10_50_NATIVE_MULTI_TRIGGER.md`, test **normal summon 6834 and revival 6834** in PPSSPP, collect startup and callback log counters, and verify one +1000 LP for each only after the correct native activation. A single negative run with no Normal trigger must be treated as failed runtime validation rather than generalized to a global event API. Once successful, replace the one-ID diagnostic with a per-event subscription table, *without* changing native queue/chain dispatch.

---

## rapporto-5g10-51

# TF1Effects 5G10.51 — Dynamic multi-card native G1 subscriptions

**Date:** 10 November 2026. **Baseline:** 5G10.50 experimentally confirmed by user in PPSSPP: custom 6834 triggered on both Normal and Special (the Special Summon was via Premature Burial). **Status 5G10.51:** new implementation, host verified only; PSPDEV build and PPSSPP testing outstanding.

## Summary

5G10.50 proved one ordinary custom Effect Monster can be admitted by **two native event producers** through one Group1 registry entry. Its broker and Normal producer were still hard-coded to one Card ID. 5G10.51 adds a new build option, `NATIVE_TRIGGER_SUBSCRIPTIONS=1`, that discovers multiple independently loaded `on="monster_summoned"` scripts, publishes **one G1 row per eligible ID**, and shares the existing production-native check+resolve callbacks. The old build option remains available unchanged.

An ordinary custom Effect Monster with a valid `on="monster_summoned"` can now reach both code 6 (Normal Summon) and code 8 (Special Summon) after successful native producer admission. `condition(ctx,event)` can filter by `event.native_code` in Lua; `resolve(ctx)` uses the unchanged runtime. Fusion Effect monsters use the FTP original special-only path.

## Native architecture maintained

- Normal producer `0x1D910`, existing original comparator patch at `0x1E684`.
- Special producer `0x1F324`, existing original comparator patch at `0x1FD74` (native-positive A/B variant).
- Both continue through game routine `0x49E40` (native admission) and original queues/handlers.
- One unique native `(card_id, G1)` registry entry; no additional group3 manual entry for `on` scripts.
- The broker `tf1_mtp_check/tf1_mtp_resolve` verifies real `source_event`, Group1, code6/8, CardRef zero and both hook-install outcomes, then dispatches the existing Lua condition and resolve pipeline.
- No event bus, execution in candidate producer, extra hook, new method inference, or changes to original effects.

## Implementation changes

- `src/tf1_multi_trigger_probe.c`: bounded list (max 24) for eligible card programs, single shared G1 callback pair; legacy one-card mode if new flag absent.
- `src/tf1_normal_trigger_probe.c`: candidate matcher uses bounded list; populated from broker subscriptions in new mode; old Card ID selection retained otherwise.
- `src/tf1_registry.c`: verifies **all** shared entries exist in both producer lists before subtracting their count and emitting only one row per card.
- `src/tf1_lua_engine.c`: under new flag only, accepts the existing `on` key for ordinary Effect Monster; still rejects unsupported kinds, costs and targets.
- `src/main.c`: startup log `TF1SUB` for each subscribed ID.
- `Makefile`, `Makefile.psp`: optional feature flag, independent of old fixed-ID experiment, mutually exclusive with it.
- `tests/test_5g10_51_subscriptions.c`: actual native registry and two ordinary cards plus a Fusion counterexample; fail-closed and reinitialization.
- `tests/test_5g10_51_subscriptions_lua.c`: actual Lua 5.4 loader, distinct 6834 and 6836 scripts, code6/8 filter, +1000/+300 LP host effects, preserved legacy mixed-card tests.
- `tests/test_5g10_51_subscriptions.py`: host compiler orchestration, optional immutable original PRX SHA-256 and MIPS instruction checks.

## Tests executed

- **PASS** new native C test: cards 6834 and 6836, G1 unique per ID, independent native code6/8 events, rejection of event7/other group/unknown card/cardref, callback readiness, empty subscription reset, Fusion 6838 special-only.
- **PASS** new real-Lua C test: both programs loaded, Lua conditions independent, one G1 entry for each, +1000 LP on 6834 and +300 LP on 6836 only at code8.
- **PASS** SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91` from the supplied original `gmodule/libduel_eng.prx`, 13 original MIPS signatures, and negative hash-change control.
- **PASS** existing `make test-multi-trigger`, `make test-normal-trigger` and `make test-explicit-on` host regressions.
- **NOT EXECUTED:** PSPDEV-generated `.prx` build, in-game PPSSPP 5G10.51, multiple duels/instances, vanilla-card runtime regressions.

## Next runtime acceptance criteria

In PPSSPP with two separate card folders: 6834 Normal +1000, 6836 Normal +0, 6834 Special via Premature Burial +1000, 6836 Special via Premature Burial +300, no Group3 manual field activation, no duplicate execution; Breaker/Hannibal and Electrum unchanged. Validate over multiple duels/restarts and capture `[TF1SUB]`, `[TF1MULTI]`, `[TF1NORMAL]`, `[TF1TRIG]` log lines.

The next step after runtime confirmation is additional producer families (Flip Summon etc.), not expanding the Lua event syntax prematurely.

---

## rapporto-5g10-52

# TF1Effects 5G10.52 — Report tecnico

## Sintesi

Sulla baseline 5G10.51 **già confermata dall'utente in PPSSPP** è stato aggiunto un terzo adattatore nativo G1 **Flip Summon self / code 0x07**, senza duplicare il record G1 e senza introdurre una nuova DSL Lua. La carta diagnostica 6839 ha condizione che ammette solo codice 7 e risoluzione +700 LP. Nuova funzione opt-in, 5G10.51 disattivando `NATIVE_FLIP_TRIGGER_PROBE`.

## Traccia nativa

Su `libduel_eng.prx` originale con SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`: `0x1F1A8` confronto ultimo Card ID `0x1005`, `0x1F1AC` ramo `beql`, `0x1F1B4` fallback branch (`0x10000018`), delay `0x1F1B8` (`0x8E020000`), arrivo nativo G1 `0x1F1C8`, callsite `0x1F20C jal 0x49E40`. Un trampoline con salvataggio registri indirizza SOLO i candidati custom alla destinazione whitelist 0x1F1C8; tutti gli altri proseguono nel ramo nativo ripristinando il delay slot. Le 14 firme MIPS sono fissate nel test `test_5g10_52_flip.py` e il PRX originale è controllato via hash prima dell'uso.

## Proprietà del broker

Una sola entry G1 per card ID. Le tre sottoscrizioni di test (6834,6836,6839) usano `tf1_mtp_check / tf1_mtp_resolve`. Valido soltanto gruppo 1, codice evento 6 o 7 o 8, `cardref_count == 0`, programma Lua validato al caricamento. `condition(ctx,event)` filtra il codice: 6834 ammette 6/8, 6836 ammette 8, 6839 ammette 7. Condizione e resolve invocati dal ciclo Group1 originale, mai dai produttori. Lista bounded a `TF1_DYNAMIC_MAX_CARDS`.

## Prove host eseguite

- `make test-flip-trigger-subscriptions ORIGINAL_DUEL_PRX=...` — PASS: codice C/registro vero, 3 Effect Monster e 1 Fusion Monster, univocità G1, gruppi errati e cardref respinti, bridge candidate matching e Lua 5.4 reale con LP indipendenti, originale SHA/signature/branch e controllo alterazione.
- Clang `-target mipsel-unknown-linux-gnu -march=mips32r2 -mabi=32 -c src/tf1_flip_trigger_probe_bridge.S` — oggetto ELF32 MIPS creato. Warning PIC `.cprestore`, come nel precedente bridge, NON una validazione del linking PSP.
- `make test-trigger-subscriptions ORIGINAL_DUEL_PRX=...` — PASS 5G10.51.
- `make test-multi-trigger ORIGINAL_DUEL_PRX=...` — PASS 5G10.50.
- `make test-normal-trigger test-explicit-on` — PASS baseline storica.

## Caveat

**Nessun test PPSSPP in questa milestone** e **nessun PRX finale compilato** nell'ambiente attuale. In particolare non abbiamo ancora evidenza che `0x07` arrivi con `cardref_count==0` su 6839 o che la finestra sia disponibile in tutte le situazioni di Flip Summon: è il punto che l'utente deve validare in PPSSPP. Nessuna asserzione di regressioni runtime assenti. Nessuna modifica della Lua DSL, dei registri nativi fuori dai due opcode in RAM, dei file originali del gioco.

---

## rapporto-5g10-53

# Rapporto tecnico TF1Effects 5G10.53 — Event subscriptions per carte vanilla

**11 novembre 2026 — HOST VERIFIED, PPSSPP NON ANCORA ESEGUITO**

## Richiesta e criterio di successo

Quattro Elemental HERO vanilla, nessuna nuova registrazione CardInfo/immagine, quattro diversi contratti di trigger, **identificativo dell'autore contenuto solo in `card.toml`**. Una sola registrazione native G1 per ciascuno dei quattro ID, senza toccare eventuali registrazioni native già esistenti.

## Architettura della modifica

- `src/tf1_card_manifest.c`, `include/tf1_card_manifest.h`: catalogo deterministico dei `cards/<alias>/card.toml`, ID ricavato dalla chiave `id`, ordinamento per ID, rifiuto di duplicati/incongruenze, nomi di path controllati, limite di capacità.
- `src/tf1_dynamic_cards.c`: con `TF1_VANILLA_HERO_BATCH`, usa questo catalogo per i nuovi custom reali, ma **non** inserisce i manifest con `mode="vanilla_effect"` nell'elenco delle nuove carte. Gli eroi rimangono completamente vanilla nel database.
- `src/tf1_lua_engine.c` e `src/tf1_lua_native.c`: caricamento Lua associato all'ID già risolto; accettazione di script `on="monster_summoned"` senza `card_id` per i manifest; nuova scansione dei soli manifest vanilla.
- `src/tf1_multi_trigger_probe.c`: il broker G1 permette i quattro Mostri Normali vanilla ammessi soltanto se `get_card_kind(id)==0` e il card ID **non** compare nelle 455 righe native originali G1; genera una voce G1 per ciascuna carta, condividendo le callback tra i codici 6, 7 e 8.
- `src/tf1_fusion_trigger_probe.c`: percorso Special che ammette l'ID sottoscritto anche per i normali vanilla; non altera i predicati delle carte native.
- `src/main.c` e `src/tf1_graphics.c`: caricamento e risoluzione dei file tramite alias semantici; nessuna aggiunta di grafica per i vanilla.
- `Makefile`, `Makefile.psp`, `tools/generate_original_g1_ids.py`, validatori Python: opt-in e guardia contro collisioni originali.

Ogni nuovo comportamento è protetto dal flag **`VANILLA_HERO_BATCH=1`**; in assenza del flag rimane il comportamento precedente. Il fallback per directory numeriche legacy è conservato e le loro chiavi `id` vengono controllate quando la modalità è attiva. Non è stata ampliata la DSL Lua: stessi `on`, `condition(ctx,event)` e `resolve(ctx)`.

## Matrice attesa

| ID (solo TOML) | Mostro | Evento 6 | Evento 7 | Evento 8 |
|---:|---|---:|---:|---:|
| 6310 | Elemental HERO Avian | +100 | 0 | 0 |
| 6311 | Elemental HERO Burstinatrix | 0 | 0 | +200 |
| 6312 | Elemental HERO Clayman | 0 | +300 | 0 |
| 6313 | Elemental HERO Sparkman | +400 | +400 | +400 |

Si tratta di un **test degli hook nativi**, non di una modifica permanente alle regole delle quattro carte. È intenzionale che ai mostri originali venga applicato un effetto diagnostico esterno al loro testo.

## Evidenze verificate

- Database EHP vanilla italiano: ID 6310, 6311, 6312, 6313 presenti e tutti `kind=0`; verifica incrociata allineata in **sei lingue europee**.
- Nessuno dei quattro ID è presente nelle 455 registrazioni G1 vanilla censite; la nuova guardia `s_original_g1` rifiuta ogni ID nativo esistente.
- PRX EU originale SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`: 13 parole MIPS ai siti Normal/Special e 14 al sito Flip corrispondono; prova negativa su hash alterato riuscita.
- Compilatore C e **vero Lua 5.4** del progetto: quattro manifest senza `card_id` nei Lua, quattro programmi distinti, **una voce G1 per ciascuno**, nessun duplicato, 12 combinazioni evento/carta coerenti e test di rifiuto per contesti errati.
- Controlli negativi del parser TOML: duplicazione di ID in cartelle diverse, ID non coincidente con directory numerica, mancanza del campo ID, schema non valido, path traversal, mode invalido — tutti respinti.
- Regressioni host del broker 5G10.51 e dell'adattatore Flip 5G10.52: PASS (vedi test Python nel progetto).

## Non ancora dimostrato

- **Compilazione PRX finale con PSPDEV** (toolchain non installata in questo ambiente).
- **PPSSPP runtime per 5G10.53**, inclusa l'ammissione di Mostri Normali vanilla attraverso tutti i tre produttori.
- **Flip Summon runtime** in generale, già HOST VERIFIED in 5G10.52 ma non ancora testata dal giocatore.
- Assenza di regressioni universali tra tutte le carte originali; le guardie si basano sul registro G1 originale e sulla verifica runtime del tipo carta.

## Distribuzione

1. ZIP progetto completo basato direttamente sulla 5G10.52.
2. ZIP patch incrementale rispetto alla 5G10.52.
3. ZIP *solo carte di test* installabili senza GIM.

Il file `README_5G10_53_VANILLA_HERO_BATCH.md` contiene esattamente procedura, comando build e matrice dei test differiti.

---

## rapporto-5g10-54

# TF1Effects 5G10.54 — Make all + eventi Lua simbolici

**Data:** 11 novembre 2026  
**Baseline:** 5G10.53 Vanilla Hero Batch (host verified), 5G10.51 Normal+Special (runtime proven in PPSSPP).  
**Stato 5G10.54:** **HOST VERIFIED**, PSPDEV/Docker e PPSSPP non eseguiti in questa sessione.

## Cambiamenti richiesti

1. Il target `make all`, già presente nel progetto, ora usa automaticamente il profilo attualmente desiderato. Non è più necessario passare flag nella CLI. Il Makefile mantiene gli interruttori interni per rollback e test, ma i default sono coerenti con 5G10.53: `VANILLA_HERO_BATCH=1`, `NATIVE_TRIGGER_SUBSCRIPTIONS=1`, `NATIVE_FLIP_TRIGGER_PROBE=1`, `NATIVE_NORMAL_TRIGGER_PROBE=1`, `FUSION_TRIGGER_PROBE=1`, `FUSION_AB_VARIANT=1`. Diagnostici observer/route/trace a zero, broker diagnostico single-card disattivato.
2. In ogni sandbox Lua viene creato `EVENT` con `NORMAL_SUMMON=6`, `FLIP_SUMMON=7`, `SPECIAL_SUMMON=8`. I numeri sono centralizzati nel codice C (`include/tf1_lua_native.h`) e usati anche dal broker per la verifica del codice evento.
3. Modificati gli esempi 5G10.53 e i vecchi script d'esempio che confrontavano valori numerici. Sparkman usa `return true` volutamente perché deve rispondere a tutti e tre gli eventi.
4. **Nessuna modifica alla sintassi `on="monster_summoned"`**, a `card.toml` come unica fonte di `id`, al registry G1 o all'algoritmo di selezione del motore originale oltre alle opzioni già presenti nella 5G10.53.

## Verifica concreta

- PASS `python3 tests/test_5g10_54_default_build.py`: verifica il comando `make -n all`, la configurazione PSP effettiva e le costanti Lua/manifest.
- PASS `python3 tests/test_5g10_53_manifest.py`: parser TOML con controlli negativi (ID duplicati, directory non coerenti, traversal).
- PASS `python3 tests/test_5g10_53_vanilla_heroes.py --original ... --original-archive ...`: interprete Lua 5.4 REALE, codice C, **12** casi (4 carte × 3 eventi), un registro G1 per carta, presenza delle carte vanilla originali in CardInfo, 13+14 firme MIPS e caso negativo SHA.
- PASS regressioni host 5G10.50, 5G10.51 e 5G10.52.
- **NON ESEGUITO** `make all` effettivo: l'ambiente di analisi non dispone di Docker/PSPDEV. Non è stato prodotto un `.prx`, né sono stati eseguiti duelli PPSSPP.

## Matrice di test

| Vanilla Hero | Normal | Flip | Special |
|---|---:|---:|---:|
| Avian (6310) | +100 | 0 | 0 |
| Burstinatrix (6311) | 0 | 0 | +200 |
| Clayman (6312) | 0 | +300 | 0 |
| Sparkman (6313) | +400 | +400 | +400 |

Numeri in LP derivanti dai soli effetti diagnostici. Ogni carta continua a usare il proprio `card.toml`, con `id` dichiarato una sola volta. Nessun GIM richiesto.

## Limiti

Il fatto che `EVENT.SPECIAL_SUMMON` sia disponibile non dimostra una separazione del metodo Fusion/Ritual: indica solamente il codice evento nativo `0x08`. Per Flip Summon servono test veri in PPSSPP, non soltanto host. Non utilizzare il nuovo pacchetto come prova runtime prima di tali test.

**Comando destinato all'utente:**

```bash
make all
```

---

## rapporto-5g10-55

# TF1Effects 5G10.55 — Release Packaging Correctness Audit

Data: 2026-11-11  
Baseline: TF1Effects 5G10.54 (non modifica gli hook o la semantica Lua).

## Problema concreto identificato

Nel `Makefile.psp` originale della 5G10.54 il target `package` copiava
esclusivamente cartelle corrispondenti a `cards/[0-9]*`, filtrandole ulteriormente
per un nome interamente numerico. Il nuovo manifest loader, invece, permette
cartelle semantiche, per esempio `cards/hero-avian/`.

Inoltre i quattro test Eroi erano salvati soltanto in
`examples/5G10_53_vanilla_heroes/cards/`; `make all` non li copiava
automaticamente nella cartella `release/`.

**Impatto:** il test host di caricamento Lua poteva passare senza che i quattro
script di prova fossero installati nella release generata dal comando quotidiano.

## Correzione

`Makefile.psp`, target `package`, ora richiama:

```sh
python3 tools/stage_cards.py --project . \
  --output release/PSP/PLUGINS/TF1Effects/cards \
  --include-heroes $(VANILLA_HERO_BATCH) --lua-engine $(LUA_ENGINE)
```

Il Makefile principale 5G10.54 imposta già `VANILLA_HERO_BATCH=1` e chiama
`make -f Makefile.psp ... package`; **il comando utente resta `make all`**.
Non sono state aggiunte nuove opzioni obbligatorie.

Il nuovo tool standalone:
- legge `id` esclusivamente dal root di ogni `card.toml` per i manifest;
- conserva la compatibilità con directory numeriche `effect.lua` senza TOML;
- accetta cartelle semantiche sicure `[A-Za-z0-9_-]+`;
- include i quattro esempi Eroi se il profilo è attivo;
- copia soltanto `card.toml`, `effect.lua` (con Lua abilitato),
  `cardh.gim`, `cardm.gim`, `thumbnail.gim`;
- rifiuta ID duplicati tra cartelle sorgenti, conflitti di nome,
  mismatch tra directory numerica e `id`, manifest mancanti o script
  mancanti nel batch Eroi;
- ignora righe somiglianti a `id = ...` dentro descrizioni TOML multilinea;
- valida i file prima di sostituire la directory di release, evitando di
  cancellare una copia precedente in caso di configurazione errata.

**Non** modifica il PRX, il motore nativo, il database delle carte o i GIM
originali. Per la carta vanilla, la release include solo il manifest e Lua.

## Test automatici reali (host)

Comando principale:

```sh
/usr/bin/python3 tests/test_5g10_55_release.py
```

Esito:
- PASS: release costruita con quattro cartelle `hero-*` e due cartelle
  numeriche custom preesistenti.
- PASS: le cartelle vanilla contengono solo `card.toml` ed `effect.lua`,
  senza GIM custom o duplicazioni di Card ID in Lua.
- PASS: gli asset GIM dei due esempi custom vengono preservati;
  README e metadati non distribuibili esclusi.
- PASS: profilo disattivato esclude il batch Eroi.
- PASS: doppio ID, cartella numerica incoerente e Lua mancante respinti.
- PASS: in caso di errore, la precedente release resta disponibile.
- PASS: multilinea con riga `id = ...` è trattata come descrizione.
- PASS: CLI reale `tools/stage_cards.py` senza Docker.
- PASS: `tests/test_5g10_54_default_build.py` (profilo `make all`, EVENT).
- PASS: `tests/test_5g10_53_manifest.py` (scansione manifest).
- PASS: `tests/test_5g10_53_vanilla_heroes.py` (quattro HERO, C/Lua 5.4,
  12 casi Normal/Flip/Special).
- PASS: `tests/test_5g10_51_subscriptions.py` (2 carte, runtime Lua host).
- PASS: `tests/test_5g10_52_flip.py` in esecuzione **sequenziale**.

Nota: un tentativo di eseguire alcune suite in parallelo ha prodotto
un falso negativo nel test Flip perché le suite condividono file di
fixture sotto `build/`. Ripetendo il test isolatamente è risultato PASS.
I test sono quindi documentati come *non parallelizzabili* nella
stessa directory di lavoro.

## Limitazioni

- Nessun PSPDEV o Docker utilizzabile in questo ambiente:
  **non è stato compilato un PRX PSP**.
- Nessuna prova di Flip Summon o batch vanilla in PPSSPP:
  stato **HOST VERIFIED**, non **RUNTIME PROVEN**.
- Il controllo sulla presenza dei file di release non sostituisce
  la verifica del funzionamento del gioco.
- I test legacy Normal/Special della baseline 5G10.51 restano
  l'ultimo riferimento confermato dall'utente in PPSSPP.

## Azione futura

Usare il sorgente integrale 5G10.55; dalla directory estratta eseguire
`make all`. Controllare
`release/PSP/PLUGINS/TF1Effects/cards/hero-avian/` (e gli altri tre),
installare la release, e completare il batch dei 12 casi quando possibile.

---

## rapporto-5g10-56

# TF1Effects 5G10.56 — packaging Python dal sistema host

## Diagnosi

Il build 5G10.55 ha completato `psp-fixup-imports` e `psp-prxgen` creando `build/TF1Effects.prx`, poi `make -f Makefile.psp package` ha fallito con `make: python3: No such file or directory` (Errore 127). Il Python di Fedora è disponibile, perché `make all` ha già eseguito `prepare-metadata` sul sistema host. Il container PSPDEV è sprovvisto di `python3`. Non si tratta di un errore di compilazione C, dei trigger o di Lua.

## Correzione

- `Makefile.psp` produce PRX e copia `plugin.ini`, non invoca più `python3` nella image PSPDEV.
- `Makefile` host chiama `make stage-cards` **dopo** il sub-make PSPDEV sia per `all` sia per `probe`.
- `stage-cards` usa lo stesso `tools/stage_cards.py` della 5G10.55, mantiene validazione del `card.toml`, duplicati, profilo vanilla e copia delle immagini.
- `make all` resta l'unico comando per build completo, senza flag.
- `make stage-cards` permette di completare una build PRX già riuscita senza ricompilare.

## Validazione host eseguita

- `python3 tests/test_5g10_56_host_packaging.py` — PASS, esegue **il vero** target `make stage-cards` in una directory temporanea e verifica i quattro Eroi.
- `python3 tests/test_5g10_55_release.py` — PASS, verifica manifest validi e fail-closed con duplicati, mismatch, script mancanti e TOML multilinea.
- `python3 tests/test_5g10_54_default_build.py` — PASS, preset `make all` e nomi simbolici EVENT.
- `python3 tests/test_5g10_53_manifest.py` — PASS, directory semantiche e single source TOML.
- `python3 tests/test_5g10_53_vanilla_heroes.py` — PASS, 4 carte vanilla, 12 casi C/Lua su host.

Nessun Docker PSPDEV disponibile in questo ambiente di verifica; nessun nuovo PRX PSP compilato e nessun test PPSSPP. La baseline runtime-provata resta 5G10.51; Flip e i quattro Eroi sono da verificare nel gioco.

## Recupero immediato senza patch

Sulla vecchia 5G10.55 già compilata, dalla radice del progetto su Fedora:

```sh
python3 tools/stage_cards.py --project . --output release/PSP/PLUGINS/TF1Effects/cards --include-heroes 1 --lua-engine 1
```

Nella 5G10.56 è sufficiente:

```sh
make stage-cards
```

Se invece vuoi ricompilare dall'inizio, sempre e soltanto:

```sh
make all
```

---

## rapporto-5g10-57

# Rapporto tecnico — 5G10.57 Standby Native Subscriptions

**Data:** 11 novembre 2026 · **Stato:** HOST VERIFIED, PSPDEV/PPSSPP da eseguire da parte dell'utente · **Baseline PPSSPP:** 5G10.56.

## Risultato e delimitazione

È stata implementata una *sottoscrizione native G1* per `standby_phase` su una carta vanilla Effect-only, **Elemental HERO Neos (6653)**. Il PRX originale ha uno scanner di candidati Standby con un percorso originale di richiesta dell'evento `0x02`. Abbiamo riutilizzato la sua pipeline; **non** abbiamo dimostrato che la sottoscrizione custom soddisfi già la condizione sul record `+0x38` in PPSSPP. Nessuna affermazione `RUNTIME PROVEN` per Standby.

### Prova MIPS (EU originale)

- `libduel_eng.prx` SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
- Produttore `0x3FD9C`, selettore finale native `0x3FE30..0x3FE3C`; ramo nonmatch `0x3FE3C = 0x10000025`, slot `0x3FE40 = NOP` verso `0x3FED4`.
- Match originale `0x3FE44`: calcolo slot nativo, `0x3FE54 lhu $v1,0x38($a2)`, `0x3FE58 beqz $v1,0x3FED4`.
- Preparazione del pacchetto evento G1 `0x02` e `0x3FEB0 jal 0x49E40`. Il gate `+0x38` viene preservato.
- Il verificatore autonomo confronta **14 istruzioni MIPS** con gli opcode originali e verifica la destinazione del branch/JAL, incluso un test negativo di alterazione dell'hash.

### Implementazione

1. `src/tf1_standby_trigger_probe.c/.S` fa controllo di appartenenza dell'ID tramite tabella delle sottoscrizioni in C, non esegue Lua nel producer; il trampoline riproduce il ramo originale se l'ID non è abilitato. Hook RAM protetto da check firme e IRQ.
2. `tf1_mtp_has_event()` separa sottoscrizioni all'evento2 da quelle di summon6/7/8. Un solo record G1 per carta; slot0=resolve condiviso, slot2=check condiviso. Neos non accede ai producer Normal, Flip e Special.
3. Il compilatore di effetti (`tf1_lua_engine.c`, `tf1_lua_native.c`) espone `on="standby_phase"`, `EVENT.STANDBY_PHASE`, e limita gli eventi possibili, senza cambiare le semantiche già funzionanti.
4. `main.c` installa un hook addizionale per il solo Standby; i tre hook della baseline sono invariati. Log `[TF1SUB]` mostra `events=2` per Neos e `6,7,8` per le carte dell'altro gruppo.
5. `tools/stage_cards.py` include il quinto esempio; `make all` compila il PRX nel container e copia gli asset sul Fedora host, senza Python nel container PSPDEV.

### Matrice e verifiche effettive

- Host: **5 Eroi x 4 eventi = 20 casi** su vero interprete Lua 5.4, registri G1 del plugin, risoluzioni LP positive/negative, `on_kind` esatti.
- Identità: Neos ID 6653 è Normal vanilla in **tutti e sei** i `cardinfo_*.ehp` UE. Nessun GIM, password o nuova carta; Card ID una sola volta nel TOML.
- Regressioni host eseguite in sequenza e PASS: 5G10.51, 5G10.52, 5G10.53, 5G10.54, 5G10.55, 5G10.56. Il bridge .S è stato assemblato per target MIPS32r2 da Clang.
- **NON** è stata effettuata la compilazione PSP con PSPDEV né un test PPSSPP su questa versione. Le verifiche host dei contesti `0x02` simulano l'input callback, **non** provano che lo scanner nativo conceda un evento a Neos durante un duello.

### Punto aperto determinante

Il campo `+0x38` nello scanner nativo, letto come `u16`, è un requisito di ammissione a monte di `0x49E40`. Per carte native selezionate può essere uno stato/flag specifico: prima di trasformare la Standby in un evento generale occorre verificarne il significato e le transizioni nel gioco reale. Nell'attuale versione l'invariante nativa è conservata (fail-closed). Un test di Neos che non guadagna LP non basta da solo per dichiarare rotto il broker G1; sono necessarie le righe log `seen/matched`, `check2/resolve2`.

### Comando di prova futura

`make all`; installare la release dopo aver salvato la 5G10.56. Controllare Neos scoperto sul terreno durante la successiva Standby del controllore. Gli altri quattro Eroi devono continuare a mantenere i comportamenti **già confermati in PPSSPP**.

---

## rapporto-5g10-58

# Rapporto tecnico — TF1Effects 5G10.58 / Level-4 HERO Multi-Event Batch

Data: 11 novembre 2026. Fonte: codice 5G10.57 (ultima Standby sperimentale) + PRX originale UE SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`. Analisi statica, compilazione C/Lua 5.4 host e prove packaging. **Non è stato prodotto un PRX PSPDEV né eseguito PPSSPP qui.** La 5G10.56 rimane la baseline con Normal/Flip/Special confermati runtime.

## 1. Esigenza e correzione dei dati

L'utente richiede solo Elemental HERO vanilla piccoli di **livello 4**, con più nuovi test in batch. Rileggendo `duelsys/cardinfo_*.ehp` in tutte e 6 le lingue:

- Avian ID6310: **livello 3**, escluso.
- Burstinatrix ID6311: **livello 3**, esclusa.
- Neos ID6653: **livello 7**, escluso.
- Clayman ID6312: **livello 4**, Mostro Normale, nessuna G1 originale.
- Sparkman ID6313: **livello 4**, Mostro Normale, nessuna G1 originale.
- Wildheart ID6478: **livello 4**, Mostro con Effetto, nessuna G1 originale (sottoscrizione aggiunta senza sostituire G1 esistente).
- Bubbleman ID6393 e Neo Bubbleman ID6566: livello 4, Mostri con Effetto ma **possiedono G1 originale**, esclusi dal batch. Il validator rifiuta Bubbleman come `vanilla_effect`.

Tre directory attive: `hero-clayman`, `hero-sparkman`, `hero-wildheart`; nessun nuovo GIM o metadata della carta. `card.toml` è l'unica fonte di Card ID, `effect.lua` non ripete l'ID. Le altre directory esempi storici rimangono nel sorgente ma `make all` non le installa in questo profilo.

## 2. Implementazione

La nuova espressione Lua

```lua
on = {"monster_summoned", "standby_phase"}
```

indica **due famiglie native nello stesso programma**, mantenendo una sola riga `(card_id,G1)` nel registro. Codifica interna `TF1_LUA_ON_MONSTER_SUMMONED=1`, `TF1_LUA_ON_STANDBY_PHASE=2`, maschera combinata `3`.

I comparatori `event.native_code` usano nomi simbolici `EVENT.NORMAL_SUMMON`, `EVENT.FLIP_SUMMON`, `EVENT.SPECIAL_SUMMON` ed `EVENT.STANDBY_PHASE`. Il compilatore continua ad accettare le stringhe precedenti `on="monster_summoned"` e `on="standby_phase"`. Liste con elementi duplicati, eventi sconosciuti, elementi non-stringa, tabelle con proprietà estranee o arità non supportata vengono rifiutate.

Il broker C discrimina evento effettivo (2/6/7/8) e famiglia iscritta. Il payload runtime Lua espone `event.type="standby_phase"` se il codice è 2, altrimenti `event.type="monster_summoned"`. Condizioni e resolve girano tramite il bridge worker già esistente; il produttore PSP nativo non esegue Lua.

Il filtro vanilla autorizza Mostri Normali ed Effetto originali **soltanto in assenza di G1 nativa** e non genera record CardInfo custom per loro. La tabella originale di 455 ID G1 viene generata dal registro original. Si preservano tutte le altre registrazioni e i dati vanilla; la preservazione *funzionale* dell'effetto trap-immunity di Wildheart resta da confermare in gioco.

`tools/stage_cards.py` seleziona un unico profilo attivo (5G10.58); non tenta di copiare contemporaneamente gli esempi 5G10.53 e Neos 5G10.57 con ID ripetuti. `make all` continua a eseguire lo staging Python **sul Fedora host** dopo PSPDEV Docker. La precedente sintassi della CLI e il test 5G10.56 rimangono compatibili con `HERO_MULTI_EVENT_BATCH=0` per il fixture storico.

## 3. Nuovi test diagnostici

| Carta | Normal | Flip | Special | Standby a 5000 LP, mostro avversario presente |
|---|---:|---:|---:|---:|
| Clayman 6312 | 0 | +300 | 0 | 0 |
| Sparkman 6313 | +400 | +400 | +400 | +400 (se ammesso) |
| Wildheart 6478 | 0 | 0 | +500 | +500 (se ammesso) |

Altri scenari: LP 3500 con mostro avversario presente (Standby Clayman +300, Sparkman +400, Wildheart +500), campo avversario vuoto (Wildheart e Clayman Standby disabilitati), LP alti (Clayman Standby disabilitato), convivenza di più Eroi con aspettativa diagnostica +1200 LP se ogni effetto è ammesso e risolto una volta, ripetizione su più Standby e test di non-attivazione in fasi diverse. La matrice completa di **24 scenari** è nel CSV `examples/5G10_58_level4_multi_event/BATCH_TEST_MATRIX.csv`.

**Importante:** i 24 casi del test integrato host consistono in 12 combinazioni carta/evento e altri 12 casi Standby con LP/terreno diversi. Il CSV runtime comprende anche scenari complessi (simultaneità, turni multipli, invarianti Wildheart) **non dimostrati dal test host**.

## 4. Risultati verificati

- PASS: integrazione reale C + Lua 5.4, tre manifest, una voce G1 ciascuno, 12 combinazioni base + 12 condizioni Standby, con verifiche LP e contesto.
- PASS: 8 manifest `on={...}` malformati rifiutati in una VM Lua 5.4 autentica (un processo indipendente per caso).
- PASS: source `libduel_eng.prx` originale, hash SHA-256, 14 istruzioni MIPS del ramo Standby e convalida dell'arco `0x3FEB0 → 0x49E40`. Alterazione artificiale rifiutata tramite hash.
- PASS: tutti e tre gli Eroi di livello 4 verificati nelle sei versioni CardInfo del gioco; il catalogo G1 originale contiene 455 ID e nessuna delle tre carte test lo occupa.
- PASS: tool di compatibilità originale `check_vanilla_custom_ids.py` su `release` completa (ID originali, proprietà originali, collisioni native), test negativo Bubbleman G1 rifiutato.
- PASS: packaging reale `make stage-cards` crea 5 cartelle (3 HERO test + 2 custom del progetto) e nessuna cartella `hero-neos`, `hero-avian` o `hero-burstinatrix` nella release.
- PASS: regressioni host 5G10.51, 5G10.52, 5G10.53, 5G10.54, 5G10.55, 5G10.56, 5G10.57 in sequenza; `make -n all` mostra PSPDEV e staging corretto.

## 5. Rischi aperti

1. Il producer Standby originale `0x3FD9C` impone il gate `0x3FE54 lhu 0x38($a2)`/`0x3FE58 beqz`: è preservato, ma **non sappiamo se gli Eroi vanilla lo supereranno**. In tal caso il batch può concludersi con condizioni Lua valide ma nessun evento consegnato. Il primo PPSSPP test deve acquisire `[TF1STANDBY]` e `[TF1MULTI]`.
2. La semantica reale «una volta per finestra», l'ordine degli effetti simultanei e la fase/turno dell'altro giocatore non sono validati dal test host.
3. Wildheart, pur non avendo G1 originale, è un Mostro con Effetto. È necessario il test della sua immunità alle Trappole e delle normali interazioni vanilla in PPSSPP.
4. Non sono ancora implementati trigger generali di battle, destruction o end phase; non sono sostituiti da etichette inventate.
5. Non è stato compilato né testato un PRX PSP nativo in questo ambiente. L'utente compilerà con `make all` e manterrà il backup 5G10.56.

## 6. File

- `README_5G10_58_LEVEL4_HERO_BATCH.md` — istruzioni, matrice, interpretazione log.
- `examples/5G10_58_level4_multi_event/cards/*/{card.toml,effect.lua}` — tre carte vanilla di test senza GIM.
- `examples/5G10_58_level4_multi_event/BATCH_TEST_MATRIX.csv` — 24 scenari per PPSSPP.
- `tests/test_5g10_58_multi.py/.c`, `tests/test_5g10_58_reject_on.py/.c` — verificatori ripetibili.

**Esito della milestone:** 5G10.58 HOST VERIFIED; NON RUNTIME PROVEN per le nuove funzioni Standby e multi-evento. La 5G10.56 rimane la baseline PPSSPP confermata.

---

## rapporto-5g10-59

# Rapporto 5G10.59 — Sottoscrizioni simboliche per singolo evento nativo

## Obiettivo

Implementata la sintassi `on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE}` richiesta dall'utente, con semantica **OR tra singoli codici nativi**. Non sono state aggiunte nuove famiglie di eventi e non si è introdotto un event bus parallelo.

## Implementazione

- `include/tf1_lua_native.h`: maschera `event_mask` (bit corrispondente al codice nativo 2,6,7,8) aggiunta a `Tf1LuaNativeProgram`. `on_kind` rimane un riassunto delle famiglie usato per la registrazione. Una funzione inline condivisa centralizza il predicato esatto, con fallback per vecchi test C che creano programmi senza maschera.
- `src/tf1_lua_engine.c`: `on` accetta un array da 1 a 4 codici simbolici `EVENT.*` distinti. Gli elenchi legacy di stringhe e le singole stringhe continuano a funzionare. Rifiuta tabelle sparse, chiavi aggiuntive, eventi ignoti, duplicati, liste miste e liste vuote. Un simbolo `EVENT` inesistente genera un errore Lua esplicito. Non è necessario definire `condition` quando l'appartenenza all'evento è l'unico criterio.
- `src/tf1_multi_trigger_probe.c` e `src/tf1_lua_native.c`: la stessa funzione verifica l'appartenenza esatta nel selettore e in `slot2`; Normal-only non è Special, Flip-only non è Normal.
- `src/tf1_fusion_trigger_probe.c`, `src/tf1_flip_trigger_probe.c`: la discovery Special e il conteggio delle candidate Flip riflettono soltanto le carte realmente iscritte a quelle finestre.
- **Correzione architetturale necessaria** in `src/tf1_registry.c`: una carta G1 non deve dipendere dall'essere presente nel catalogo Special per ottenere la sua registrazione. Ora il broker crea una sola riga G1 per ciascuna carta iscritta, indipendentemente dalle famiglie scelte; i cataloghi dei produttori aggiungono soltanto le righe non già possedute dal broker. Le precedenti modalità senza sottoscrizioni dinamiche restano separate.
- `Makefile`, `tools/stage_cards.py`: il profilo predefinito `make all` distribuisce cinque Eroi vanilla con cartelle semantiche. L'archivio degli esempi 5G10.58 rimane disponibile per test di regressione. Nessun Python nel container PSPDEV.

## Batch nuovo (5 carte di LV3–4)

| Eroe | Card ID | on | LP ed eventuale condizione |
|---|---:|---|---|
| Avian | 6310 | Normal, Standby | +100, nessuna condizione |
| Burstinatrix | 6311 | Special, Standby | +200, Standby solo sotto 4000 LP |
| Clayman | 6312 | Flip, Standby | +300, Standby solo sotto 4000 LP e mostro avversario |
| Sparkman | 6313 | Normal, Flip, Special, Standby | +400, senza `condition` |
| Wildheart | 6478 | Special, Standby | +500, Standby solo se esiste un mostro avversario |

Non si modifica il database di carte, non si creano GIM e non si perdono intenzionalmente gli effetti originali. Wildheart mantiene le altre registrazioni originali; immunità alle Trappole da controllare nel gioco.

## Verifiche effettuate

- **PASS** — interprete Lua 5.4 reale + compilatore C del plugin + broker e G1: 5 carte, 20 confronti evento/carta e 20 casi Standby con LP/terreno diversi = **40 casi**.
- **PASS** — una sola registrazione G1 per carta anche quando una carta non è iscritta a Special; validazione dei conteggi dei cataloghi Normal, Flip, Special, Standby.
- **PASS** — 20 casi negativi `on`: liste duplicate, miste, malformate, codici non previsti e simboli inesistenti.
- **PASS** — PRX EU originale SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`: 14 firme MIPS Standby e controllo del branch originale.
- **PASS** — livelli 3/4 e tipo delle cinque carte in tutti e sei gli archivi CardInfo EU.
- **PASS** — `make stage-cards` produce nella release le cinque cartelle `hero-*` con `card.toml` ed `effect.lua`, oltre agli asset custom storici; Neos non è incluso.
- **PASS** — `make -n all` preserva build PSPDEV e staging host con nuovo batch attivo.
- **PASS** — regressioni host 5G10.51, .52, .53, .54, .55, .56, .57 e .58, eseguite in sequenza e con le aspettative di discovery aggiornate dove necessario.

**NON VERIFICATO QUI**: compilazione effettiva del PRX con PSPDEV e test PPSSPP. La baseline runtime confermata resta **5G10.56** (Normal, Flip e Special). Standby e la maschera per singolo evento richiedono un futuro batch nel gioco. Il gate originale `record+0x38` è stato preservato, non aggirato.

## Riproduzione

```bash
make all
python3 tests/test_5g10_59_symbolic.py
python3 tests/test_5g10_59_reject_on.py
```

Per audit binario originale aggiungere `--original` e `--archive` a `test_5g10_59_symbolic.py` come documentato nella README.

---

## rapporto-5g10-60

# TF1Effects 5G10.60 — Audit e validazione di 5G10.59

## Esito e perimetro

**Audit HOST: PASS, con 2 difetti riproducibili corretti.** Prima di iniziare è stata verificata l'integrità del binario originale europeo `libduel_eng.prx` (SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`), estratto dal progetto originale. Il verificatore 5G10.59 ha riscontrato le 14 firme native del produttore Standby e validato i cinque Eroi nelle sei lingue di gioco. Non sono stati cambiati indirizzi di hook, opcode originali, trampoline assembly, G1 callback, TOML, né la logica `on` ad OR.

**Non eseguiti:** compilazione del PRX finale con PSPDEV, avvio PPSSPP, validazione del gate nativo Standby `record+0x38`. Il test host chiama le callback con contesti simulati, NON rappresenta il passaggio reale del produttore Standby durante il duello. La baseline runtime resta 5G10.56, con Normal/Flip/Special confermati dall'utente.

## Difetto 1 — Disponibilità del broker legata a hook senza sottoscrizioni

In 5G10.59, `src/main.c` richiedeva `ftp_install==0 && ntp_install==0 && flp_install==0` per chiamare `tf1_mtp_set_ready(1)`. Ciascun hook ritorna **1 quando non esistono candidati e la sua installazione viene legittimamente omessa**. Perciò un profilo Standby-only oppure Normal-only poteva disabilitare *tutte* le callback del broker, anche se il proprio produttore era stato installato correttamente. Era inoltre possibile pubblicare la disponibilità del broker *prima* di conoscere l'esito dell'hook Standby.

Correzione in `include/tf1_trigger_readiness.h` e `src/main.c`: un produttore è pronto solo se `(count > 0 && install_status == 0)` oppure `(count == 0 && install_status == 1)`. Qualsiasi errore negativo fa fallire chiuso il broker. La disponibilità viene pubblicata **una volta sola, dopo** la verifica di Special, Normal, Flip e Standby. I log mostrano l'esito di ciascuna famiglia. `tests/test_5g10_60_audit.py` controlla entrambe le regole, inclusi il profilo Standby-only, i fail e l'ordine nel sorgente. La funzione inline è stata compilata da Clang per MIPS32r2.

**Limite:** il test di installazione è una verifica contrattuale host e del sorgente, non un hook eseguito in PPSSPP. Gli hook nativi non sono stati cambiati.

## Difetto 2 — EVENT era modificabile nonostante il metatable protetto

In 5G10.59 `EVENT.NORMAL_SUMMON` era una chiave presente nella tabella; impostare `__metatable` non rende una tabella immutabile e Lua non invoca `__newindex` quando una chiave esiste già. Uno script poteva riscrivere un simbolo, rischiando una sottoscrizione diversa da quella intesa. `EVENT.UNKNOWN = 6` poteva anche creare una chiave falsa, aggirando la diagnostica sui nomi sconosciuti.

Correzione in `src/tf1_lua_engine.c`: `EVENT` è un proxy vuoto locale allo script; `__index` risolve esclusivamente `STANDBY_PHASE`, `NORMAL_SUMMON`, `FLIP_SUMMON` e `SPECIAL_SUMMON`; `__newindex` rifiuta qualsiasi assegnazione con errore esplicito; `__metatable` resta protetto. La semantica e i valori delle costanti non cambiano. Tre casi di mutazione vengono rifiutati dal vero Lua 5.4 nel nuovo test, e il batch di cinque Eroi continua a caricarsi.

## Validazioni eseguite

| Ambito | Risultato |
|---|---|
| 5G10.59: cinque Eroi, 40 scenari condizione/evento, una G1 per carta | PASS host C + vero Lua 5.4 |
| Regole esatte di sottoscrizione, `on` vecchio e simbolico | PASS host |
| Simboli `EVENT` protetti e nomi ignoti rifiutati | PASS host |
| Installazione richiesta / installazione saltata / fallimento, quattro famiglie | PASS host (helper e controllo sorgente) |
| Compilazione helper per target MIPS32r2 | PASS Clang, oggetto ELF MIPS |
| PRX EU originale, hash, 14 firme Standby | PASS statico |
| CardInfo EU di tutte le sei lingue, livelli 3-4 | PASS statico |
| `make stage-cards`, cinque hero con solo TOML/Lua e due custom storiche | PASS host |
| `make -n all`, Docker per PRX e Python su Fedora per staging | PASS sintattico/dry-run |
| 12 suite di regressione 5G10.50–5G10.59 | PASS, eseguite in sequenza |
| Build PSPDEV reale + PRX runtime | **NON ESEGUITA** |
| Attivazione effettiva evento Standby durante il duello | **NON VERIFICATA** |

Suite di regressione eseguite in sequenza: test_5g10_50_multi, test_5g10_51_subscriptions, test_5g10_52_flip, test_5g10_53_manifest, test_5g10_53_vanilla_heroes, test_5g10_54_default_build, test_5g10_55_release, test_5g10_56_host_packaging, test_5g10_57_standby, test_5g10_58_multi, test_5g10_58_reject_on, test_5g10_59_reject_on. Un invio monolitico è stato interrotto dal limite di esecuzione del terminale dopo l'output del test 5G10.57; il suo log conteneva PASS. I tre test rimanenti (.58 multi, .58 reject, .59 reject) sono stati eseguiti separatamente e sono passati. Nessuna suite è stata dichiarata superata senza un risultato registrato.

## Riproduzione

In Fedora, nella radice del progetto estratto:

```bash
python3 tests/test_5g10_60_audit.py
python3 tests/test_5g10_59_symbolic.py
python3 tests/test_5g10_59_reject_on.py
make stage-cards
make all
```

`make all` richiede ancora l'ambiente PSPDEV Docker dell'utente e NON è stato eseguito qui. Conservare un backup della build 5G10.56 prima di provare la 5G10.60 in PPSSPP. Per i test futuri osservare `[TF1MULTI] native_hooks_ready=...` e `[TF1STANDBY] ...`: un `0` in `standby` indica installazione omessa/negata secondo il conteggio, mentre `native_hooks_ready=0` significa che il broker rimane inattivo per sicurezza.

---

## rapporto-5g10-61

# TF1Effects — Rapporto di audit 5G10.61

**Data:** 12 novembre 2026  
**Baseline:** 5G10.60  
**Metodo:** reverse engineering statico, controlli host, veri test di staging, verifica di `libduel_eng.prx` originale EU.  
**Nessuna compilazione PSPDEV finale o nuova prova PPSSPP.**

## Problemi riprodotti nella 5G10.60 e corretti

1. **Superamento della capacità di caricamento:** il packaging distribuiva 25 `effect.lua` pur avendo `TF1_LUA_MAX_CARDS=24`. Inoltre poteva distribuire oltre 24 nuovi record custom, limite `TF1_DYNAMIC_MAX_CARDS`. Ora i limiti sono verificati durante il packaging, con contatori separati per script Lua e nuovi record database; le vanilla effect-only non consumano uno slot di nuova carta.
2. **Override vanilla incompleto:** un manifest `mode="vanilla_effect"` in `cards/` poteva essere distribuito senza `effect.lua`. Ora il packaging lo rifiuta anche al di fuori degli esempi, e lo rifiuta se il motore Lua è disattivato.
3. **Disaccordo di parsing TOML:** un campo `description` multilinea con tre apici singoli era accettato dallo stager Fedora, ma respinto dal lettore del manifest C PSP qualora contenesse una riga testuale `id = ...`. Il lettore C gestisce ora anche tale delimitatore, oltre alle triplette di virgolette doppie; il Card ID continua a derivare solo dal campo root reale.
4. **Preflight permissivo:** il packaging accettava `schema_version` mancante, duplicato o diverso da 2 e `mode` sconosciuti, rimandando il fallimento al runtime PSP. Ora li rifiuta prima del confezionamento. Anche i commenti con delimitatori di stringhe multilinea non cambiano il parser Fedora.

La preparazione valida gli input **prima** di rimuovere il contenuto della release esistente. I test di fallimento verificano esplicitamente che il contenuto precedente sia conservato. Non si afferma che la fase finale di sostituzione sia transazionale rispetto a un arresto imprevisto del filesystem.

## Superfici modificate

- `tools/stage_cards.py` — preflight capacità e sintassi manifest.
- `src/tf1_card_manifest.c` — supporto alla descrizione multilinea con apici tripli singoli nel lettore usato dal PSP.
- `tests/test_5g10_61_release_contract.py` — nuovi test host e negativi.

**Non modificati:** i cinque `effect.lua`, il registro G1, il broker, la DSL `on = {EVENT.*}`, gli hook MIPS, il produttore Standby e il suo controllo originale `record+0x38`.

## Esiti verificati

- **15 suite host: PASS**, dalla 5G10.50 alla 5G10.61, eseguite in sequenza. Il batch 5G10.59 è passato su **40 scenari** evento/contesto con Lua 5.4 e registro C reale.
- **Nuovi test 5G10.61: PASS**. Il limite di 24 Lua è accettato e 25 vengono respinti; analogamente 25 carte custom sono respinte. Manifest vanilla senza Lua rifiutato. Schema/mode errati rifiutati. Descrizioni multilinea con entrambe le forme di triple virgolette provate sia nello stager Python che nel lettore C compilato.
- **Originale nativo: PASS**. `libduel_eng.prx` EU SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`, 14 firme MIPS Standby già verificate nella suite 5G10.59. Originali cinque Eroi LV3–4 verificati in tutte e sei le versioni linguistiche EU.
- **Packaging: PASS**. `make stage-cards` crea 7 cartelle: custom 4661 e 4665, vanilla Avian, Burstinatrix, Clayman, Sparkman, Wildheart. `make -n all` mostra il corretto ordine container PSPDEV → staging Fedora. Quest'ultima è una simulazione delle ricette, **non** una compilazione PRX.
- **Lettore manifest C:** test compilato con `-std=c11 -Wall -Wextra -Werror` sul computer host.

## Limiti ancora aperti

La **5G10.56** resta l'ultima baseline confermata in PPSSPP per Normal, Flip e Special. Le sottoscrizioni simboliche esatte e gli effetti Standby delle versioni successive devono ancora essere testati in gioco. In particolare non abbiamo bypassato né reinterpretato arbitrariamente la condizione nativa `record+0x38`.

**Comando di build invariato:** `make all` senza flag aggiuntivi.

---

## rapporto-5g10-63

# TF1Effects — 5G10.63 Native End Phase G1

**Data:** 12 novembre 2026. **Base:** 5G10.61, provata preliminarmente in PPSSPP anche per Standby. **Stato:** End Phase HOST VERIFIED, **non** PPSSPP-confirmed.

## Prova nativa diretta

`libduel_eng.prx` (EU; SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`) ha un produttore di evento `0x05` (codice G1 in `a0` come `0x0A200000`) all'interno della routine iniziata a `0x3B664`:

- `0x3B698 jal 0xDF3F0` risolve il Card ID originale;
- `0x3B6A0..0x3B6D4` confronta cinque ID nativi (whitelist);
- `0x3B6DC b 0x3B790` è il ramo senza corrispondenze, con delay slot NOP a `0x3B6E0`;
- `0x3B6E4` avvia il percorso corrispondente originale;
- `0x3B710 lhu +0x38($a2)`, `0x3B714 beqz` preservano il gate dell'istanza;
- `0x3B728 lui ...,0x0A20` prepara la richiesta del codice evento `0x05` con G1;
- `0x3B76C jal 0x49E40` raggiunge filtro e creazione della richiesta nativa.

**Nuovo adattatore opt-in** `tf1_end_phase_trigger_probe.c` / `_bridge.S`: modifica soltanto `0x3B6DC/0x3B6E0`, con verifica delle due istruzioni originali, pubblicazione IRQ-safe e flush cache, preserva contesto del processore e la delay slot. Le carte originali della whitelist non attraversano il branch modificato. I custom ID che non sottoscrivono End proseguono verso `0x3B790`; quelli iscritti proseguono da `0x3B6E4` attraverso i controlli nativi. Il trampolino non esegue Lua, né inventa la risoluzione.

## DSL e registrazione

- Aggiunta costante di sola lettura `EVENT.END_PHASE = 5`, in `on={EVENT.END_PHASE,...}` con OR di eventi esatti.
- `TF1_LUA_EVENT_MASK_END` separata; `TF1_LUA_EVENT_MASK_ALL` **mantiene** i precedenti quattro codici per la compatibilità; la nuova maschera combinata è `TF1_LUA_EVENT_MASK_ALL_WITH_END`.
- Unica voce G1 per carta, anche con più eventi; callback condivise invarianti. Stato `on_kind` ora accetta il flag End `4` fino al massimo combinato `7`. I vecchi script con `on="monster_summoned"`/`on="standby_phase"` non cambiano semantica.
- `event.type` per codice 5 è `"end_phase"`; `event.native_code` è 5. Nessuna inferenza sul metodo Fusion/Ritual o su altre carte coinvolte.
- Nuovo status `[TF1END]` (iscritti, hook, match, callback/resolve) e disponibilità del broker anche per End.

## Batch Eroi (livelli 3–4)

Avian 6310 (Normal+Standby+End), Burstinatrix 6311 (Special+Standby+End), Clayman 6312 (Flip+Standby+End), Sparkman 6313 (tutti e cinque gli eventi), Wildheart 6478 (Special+Standby+End), con condizioni End non ridondanti sui LP e sul terreno avversario. `card.toml` unica fonte dell'ID, directory semantiche, nessun GIM, `make all` senza flag. Test G1+Lua: 65 scenari, inclusi 20 End condizionati.

## Risultati

- Nuovo test C + Lua 5.4 `tests/test_5g10_63_end_phase.py`: PASS 65 casi, un G1 per carta, 5 End subscribers, fallback match conservato.
- Verifica statica su PRX originale: 11 opcode esatti, branch/target/callsite, tamper hash: PASS.
- Isolamento `on={EVENT.END_PHASE}` senza sottoscrivere summon o Standby: PASS (test C standalone).
- Assemblaggio bridge con Clang `-target mipsel-unknown-linux-gnu -march=mips32r2`: PASS (warning PIC `.cprestore` già noto dai bridge precedenti).
- Regressioni host 5G10.50–61: PASS dopo aver preservato la vecchia macro MASK_ALL e aggiornato la fixture di packaging 5G10.56 per disabilitare il nuovo batch in quel suo progetto minimale. I test si eseguono in sequenza: la suite Standby ha superato il test ma l'esecuzione cumulativa è scaduta prima di terminare l'intera serie; le restanti sono state rilanciate individualmente e sono passate.
- `make stage-cards`: PASS 5 directory HERO + 2 custom storiche; `make -n all`: PASS; **non equivalgono** a build PRX PSPDEV.

## Prossima famiglia: battle/destroy

Un altro percorso nativo espone a `0x34868..0x34874` `a0=0x12` e `jal 0xA9E94`; e a `0x348C0..0x348C8`, `a0=0x13` e stesso produttore di eventi. Questo prova emissione in un buffer generale, non il routing alle callback G1 di qualsiasi carta. `0x49ECC` ha soltanto tre `jal` diretti (`0x2FB60`, `0x2FC5C`, `0x2FDB8`); quindi non usare la presenza del buffer come prova sufficiente per generare direttamente un trigger battle/destroy custom. Serve individuare l'ammissione nativa appropriata e la corretta semantica self/other.

## Limiti

La End Phase non è stata testata nel duello PSP/PPSSPP. La selezione native comprende il gate `record+0x38` che deve essere rispettato, non bypassato arbitrariamente. Le chiamate event0x12/event0x13 non sono ancora supportate come subscription Lua.

---

## rapporto-5g10-64

# Rapporto tecnico — 5G10.64

## Modifiche

- Mask sottoscrizioni esatte: da 16 a 32 bit; tre codici nativi aggiuntivi `0x12`, `0x14`, `0x16` e famiglia bitmask `TF1_LUA_ON_BATTLE` senza rompere le stringhe e le maschere precedenti.
- Le `EVENT.*` sono immutabili; 8 eventi esatti in un'unica `on = {...}`; `ctx.event_code` ora disponibile in `resolve`, `event.type` specifico in `condition`.
- Registro G1 mantiene una riga per carta e i filtri native per codice; telemetria `[TF1BATTLE]` registra ingressi, rifiuti, check e resolve. Nessun nuovo hook MIPS sui producer battaglia, né sovrascrittura degli originali.
- `summon_type` riconosce categorie dimostrate `normal`, `flip`, `special`; evita falsi positivi `fusion` e `ritual`. Telemetria code8 `[TF1SUM]` limitata a 31 record pendenti, con contatore perdite.
- Nuovo batch dei cinque Eroi originali LV3–4, con un solo `id` in `card.toml`, 8 eventi (3 nuovi) e cinque script di prova; un solo `make all`, staging su host.

## Convalide

La prova host C + vero Lua5.4 esegue 80 casi: 40 (5 carte x 8 codici) + 20 Standby + 20 End. Il PRX EU originale SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91` contiene le tre famiglie e chiamate a `0x49E40`, verificate da test di firma. Nessun test PPSSPP o build PSPDEV completa è stato eseguito: gli eventi battaglia sono `HOST VERIFIED / RUNTIME UNCONFIRMED`. Standby è stato osservato in PPSSPP sulla 5G10.61; End Phase della 5G10.63 non ancora confermata.

**Non dichiarare che Fusion e Rituale siano rilevati.** Il codice8 indica Evocazione Speciale generica; per la classificazione di origine servono prove indipendenti sul percorso nativo e sulla identità della summon. Lo script di confronto fornisce solo dati grezzi per un medesimo ID iscritto a G1. Non confondere il tipo del mostro con la causa dell'ultima Evocazione.

---

## rapporto-5g10-65

# TF1Effects 5G10.65 — Audit self / other Normal Summon

**Data:** 14/11/2026. **Baseline:** TF1Effects 5G10.64. **Tipo:** implementazione sperimentale con bridge nativo aggiuntivo, non ancora collaudata su console/emulatore.

## Evidenze RE

- Verificato hash del `libduel_eng.prx` EU originale: `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
- `0x1E45C`: `jal 0xB97F4`, delay slot `srl a1,v0,28`. È il sito Normal modificato.
- `0x1ED68`: `jal 0xB97F4` nello stesso collector, **non modificato**: la Flip non viene introdotta come Normal-other.
- `0xB97F4`: scandisce i mostri sul terreno e salta l'evento sorgente per giocatore + posizione; usa ID nativo 4172 (Burattinaio Misterioso) e `jal 0x49E40` a `0xB98D4`.
- `0x49E40`: verifica request e argomenti (`0x65AE0`), ritorna `1` quando passa al percorso di accodamento e `0` quando rifiuta; terzo argomento prosegue alla struttura contesto con campo a offset `+0x14`.
- Il bridge nativo invia request codice6 `0x0C200000` e tag privato di identità fisica, conservando la convenzione della singola registrazione G1. **L'ammissibilità effettiva di tale nuova combinazione è un'ipotesi da verificare in PPSSPP**.

## File principali modificati/aggiunti

- `src/tf1_normal_observe.c`, `include/tf1_normal_observe.h`: producer e tag dell'attore.
- `src/tf1_lua_engine.c`: `observe`, oggetti card con uguaglianza fisica, `event.card` dalla richiesta G1 tagged.
- `src/tf1_multi_trigger_probe.c`, `src/tf1_lua_native.c`, `include/tf1_lua_native.h`: controllo ambito e snapshot immutabile.
- `src/main.c`, `Makefile`, `Makefile.psp`, `tools/stage_cards.py`: installazione/packaging senza flag extra.
- `tests/test_5g10_65_identity.py`, `tests/test_5g10_65_identity_lua.c`: mock nativo, due copie stesso ID, caso self/other/any, 80 scenari preesistenti.
- `tests/test_5g10_65_reject_observe.py` e relativo C: 10 forme errate/contrattualmente illecite rifiutate dal vero compilatore Lua 5.4.

## Test completati in questo ambiente

- 5G10.65 host native/real Lua 5.4: **PASS** — 80 scenari preesistenti, callback other attraverso queue simulata, stesso ID serial diverso e filtro di autocorrispondenza, staging cinque HERO vanilla + due storiche.
- Test negativi `observe`: **10/10 PASS**.
- Regressioni standalone 5G10.59 simboli e rejection, 5G10.60, 5G10.61, 5G10.63, 5G10.64 e diagnostica summon: **tutte le 8 suite chiamate PASS**.
- `make stage-cards`: **PASS**, sette directory.
- `make -n all`: **PASS**, flag `NATIVE_NORMAL_OTHER=1` nel comando PSPDEV e staging sul host Fedora.
- Il nuovo file C `src/tf1_normal_observe.c` compila con clang target **mipsel-unknown-elf -march=mips32r2**, usando stub solo per le dichiarazioni API SDK PSP. **Non equivale a una compilazione integrale PSPDEV**.

## Limiti non verificati

- **Non eseguito** `make all` con container PSPDEV (Docker/SDK non presenti qui), PRX 5G10.65 **non generato**.
- **Non eseguiti** avvio/duello PPSSPP su 5G10.65. Il corretto accesso al producer Normal e l'ammissione del broker G1 per gli osservatori sono ancora **runtime-unproven**.
- `EVENT.END_PHASE` e i tre eventi Battle restano sperimentali dalla 5G10.63/64; questa milestone non li promuove a runtime-proven.
- `observe` riguarda il solo evento Normal Summon, **non** distingue Fusione/Rituale, che sono una problematica indipendente.

## Criteri di test PPSSPP

1. Il duello parte, le carte originali non sono alterate, il log riporta `native_hooks_ready=1`, `other=1`, `observers=4`.
2. Avian +100 solo sulla Normal propria; Burstinatrix +200, Clayman +300, Wildheart +500 solo per un'altra Normal; Sparkman +400 sia propria sia altra.
3. Un'altra copia della **stessa carta** conta come `other` per la copia scoperta preesistente. Flip di altro mostro **non** deve attivare `observe="other"` di Normal.
4. Testare monster dell'avversario; due o quattro osservatori contemporanei; preservare originale Burattinaio Misterioso e immunità Wildheart.
5. In caso di fallimento, acquisire `ppsspp-debug.log` con `[TF1OTHER]`, `[TF1MULTI]`, `[TF1NORMAL]` e gli esiti attesi/effettivi; distinguere richiesta negata dalla queue da condizione Lua negata.

---

## rapporto-5g10-68

# TF1Effects 5G10.68 — hardening, PSPDEV e verifica locale

Questa revisione consolida la base 5G10.67. Non introduce nuovi eventi o metodi
Fusion/Ritual. Evidenze dettagliate e limiti: `docs/CODEX_HANDOFF/CODEX_PROGRESS.md`.

## Risultati concreti

- Parser C e staging: limiti coerenti su manifest (8192 byte), righe (1023),
  nomi directory (63), NUL, coda di `mode`, errori memorizzati nello scan.
- `make all` senza flag: Docker preferito; fallback a Podman già presente e
  verificato rootless, stessa immagine ufficiale PSPDEV, staging Python sull'host.
- Build PSPDEV reale riuscita. Tre warning di formato C risolti; due formati
  `%02X` effettivamente rifiutati da PPSSPP sostituiti con maschere decimali.
- Inventario ELF riproducibile e hash-gated: 146 parole JAL dirette verso
  `+0x49E40`. Il gate `+0x1FF1C` può saltare il sito Special `+0x200A0`:
  copertura Special-other condizionata dal soggetto, non universale.
- Packager deterministico con manifest SHA256: Makefile alla radice, sorgenti,
  cinque HERO e PRX proprio; nessuna ISO, originale, save o GIM non verificata.

## Strumenti e provenienza

REA ufficiale `rea-agents@6.9.0`, Node locale 22.23.4, skill e registrazione MCP
verificati con doctor. Fonte: https://github.com/morluto/rea. Nessun Hopper o
provider a pagamento installato. Ghidra 12.1.3 esistente passa doctor, ma il
provider REA rifiuta questo PRX Allegrex: supporta soltanto ET_EXEC statico.
Analisi effettiva tramite byte originali e Capstone locale; nessuna decompilazione
REA del PRX dichiarata. Riavviare Codex per caricare MCP; fino ad allora CLI.
Installazione permanente in `~/.local/share/tf1-rea-tools-6.9.0`, con backup
della configurazione e doctor rieseguito sul launcher definitivo.

ISO trovata localmente, PARAM.SFO `ULES00600`, versione 1.01. Il modulo duel
contenuto nella ISO corrisponde esattamente al riferimento EU:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Verifiche

| Comando/prova | Risultato | Livello |
|---|---|---|
| `python3 scripts/codex/verify_handoff.py` | PASS | host |
| `make stage-cards`, `make -n all` | PASS | host |
| `bash scripts/codex/run_checks.sh --full` | PASS, sequenziale | host/statico |
| `make all` | PASS con PSPDEV amd64 reale | build PSP |
| PPSSPP Flatpak 1.20.4, nuova build e cinque HERO | Boot/titolo/caricamento Lua osservati | runtime, solo boot |
| Nuovi formati diagnostici | Nessun `UNIMPL fmt` nel boot finale | runtime |
| Avian/Clayman/Burstinatrix LP | NON ESEGUITI | input non funzionanti |
| PPSSPPSDL nativo, altro profilo isolato | SIGSEGV prima del duello | causa non stabilita |

SHA256 PRX prodotto:
`3a450bf6dc74179127ea7952ae32361375ba3cb9f26748d74e73aded1600c7b7`.

Il titolo viene renderizzato, ma Start/Cross/Pausa via X11, anche mantenuti e
indirizzati alla finestra, non lo fanno avanzare. Il debugger locale accetta TCP
ma HTTP/WebSocket non completa l'handshake. Non chiamare ciò una prova G1/LP.
Emulatori di test chiusi; DATA0 originale e copia hanno stesso SHA256. Il primo
avvio di ricognizione ha usato per errore il profilo personale prima della
correzione dell'isolamento Flatpak: possibili contatori/stato finestra aggiornati,
nessuna azione di duello/save. I successivi test sono isolati.

## Tre prove residue quando l'input funziona

1. Avian Normal self: LP prima/dopo, atteso +100 e check/resolve G1.
2. Clayman scoperto, Flip manuale di altro mostro: +300; Normal non deve contare
   come Flip. Distinguere istanze fisiche, anche con stesso ID.
3. Burstinatrix scoperta, altra Special via percorso nativo noto: +200 solo se
   il producer raggiunge il sito. Assenza di enqueue identifica il limite di
   copertura prima di accusare Lua; rianimazione non prova Fusion/Ritual.

Log/build completi locali in `build/evidence/`; report statico in
`docs/CODEX_HANDOFF/NATIVE_SPECIAL_QUEUE_AUDIT.md`. Il pacchetto esclude artwork
storico 4661/4665 a provenienza non verificata; i cinque HERO vanilla non lo
richiedono. Nessun push; `.git` è un placeholder vuoto non utilizzabile.

---

## rapporto-5g10-69

# TF1Effects 5G10.69 — reverse nativo, effetti separati, primitive Lua

**Solo analisi statica, host Lua/C e build PSPDEV. Nessun PPSSPP in questo passaggio.**
Non è una release con tutti gli eventi/primitive completi o validazione runtime.
Stato dettagliato: `docs/CODEX_HANDOFF/EFFECT_SYSTEM_COVERAGE.md`.

## Implementato

1. `effects/*.lua`: fino a otto effetti separati, ambienti privati, trigger nativi
   disgiunti, una sola registrazione G1 per carta. Caricamento atomico, rollback
   dei comandi worker su errore, isolamento del trigger e reset al nuovo duello.
   Compatibilità con `effect.lua`; ID solo in `card.toml`. Esempio completo in
   `examples/multi_effects/cards/hero-avian`. G1 cost/target, trigger sovrapposti e
   mix manuale/G1 non introdotti senza i relativi contratti nativi.
2. Primitive Lua `banish`, `send_to_graveyard`, `return_to_deck_top`,
   `return_to_deck_bottom`, `deal_damage`: adattatori SDK originali, CardRef
   selezionati e autenticati; danno tramite contesto nativo reale e router.
   Nessun nuovo hook o flag globale sostitutivo.
3. Staging/ZIP aggiornati ai file separati, con limiti, controllo tipi/percorso,
   difesa da symlink e pubblicazione solo dopo validazione completa. Caricamento
   bundle protetto anche contro allocazioni Lua fuori budget.

## Reverse verificabile

Originale EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

- 146 JAL diretti alla coda `49E40`: 60 codici ricostruiti per blocco locale,
  86 sconosciuti conservati. Non tutti sono Group1.
- 43 siti notification `A9E94`: 34 codici ricostruiti, 9 sconosciuti.
- Ammissione `49E40→65AE0→654B0→49520→48D74`; callback `record+0x0C`
  con esiti0/1/≥2 distinti. Group2 codice23 usa la tabella primaria100644.
- Posizione0xB, reveal0xC e damage-calculation0xD corroborati con effetti
  originali e rami negativi. Filtri per carta nei producer impediscono di
  dichiarare supporto arbitrario; notification non equivale a collector G1.
- Primitive: CA378 banish zona0F; CA94C GY zona0E; CA608/CA64C Deck con
  flag0/00800000; danno BD388, esempio originale F1C0C→F1C2C, contesto proxy.

Prove, caller, byte/istruzioni e controesempi:
`NATIVE_EVENT_REQUEST_AUDIT.md`, `PRIMITIVE_COVERAGE.md` nella handoff.

## REA

CLI ufficiale6.9.0 usata realmente sull'originale: Ghidra rifiuta il PRX Allegrex;
layout, dopo dipendenze Python esatte in ambiente isolato, rifiuta il tipo ELF
PSP fuori dal profilo EXEC/DYN/REL. Nessuna conversione fittizia del binario,
nessuna falsa decompilazione REA, nessun upload. Risultati effettivi tramite byte
originali/ELF e Capstone locale; risposte REA conservate nelle evidenze.

## Test e build

```sh
bash scripts/codex/run_checks.sh --full
python3 tests/test_5g5_runtime_context.py
make all
```

PASS: regressioni sequenziali; binary gates e500 prove deterministic known-bit;
effetti separati con dispatch, un solo G1, ambienti isolati, errore e OOM;
CardRef contraffatti/sostituiti, stop dopo errore nativo, danno relativo ai due
controller, limiti e mancata applicazione dei comandi worker invalidi;
compatibilità runtime/costi on/off; build PSPDEV reale senza warning.

Non esiste rollback generico degli effetti nativi già eseguiti. Il successo del
router significa dispatch, non garanzia di LP inflitti. Le closure Lua sono per
file/tipo carta, non storage per istanza fisica o once-per-turn implicito.

PRX SHA256:
`924a9dd04104b7211b327c45dd5c3ded3967988215a973578d6a9272ff2f7058`.
Log locali: `build/evidence/5g10_69/`. ZIP senza ISO, originali, save o GIM.

## Ancora da fare

La copertura totale non è raggiunta: ammissione custom per ulteriori eventi,
origine Special, operatori off-field e selezioni native, primitive istantanee
residue, effetti temporanei/continui e relativi lifecycle. Effetti continui sui
**giocatori** sono esplicitamente tracciati: destinatari nativi, durata, stacking,
applicazione/rimozione e cambio controller, senza simulazioni come mostri fittizi.
Il registro di copertura e `CODEX_PROGRESS.md` mantengono il contesto e le priorità.

---

## rapporto-5g10-70

# TF1Effects 5G10.70 — 15 novembre 2026

**Analisi binaria, test host e build PSPDEV. Nessun PPSSPP eseguito.**
La copertura totale di eventi e primitive non è ancora raggiunta.
Registro corrente: `docs/CODEX_HANDOFF/EFFECT_SYSTEM_COVERAGE.md`.

## Avanzamenti implementati

Sette ulteriori metodi Lua, tramite gli adattatori nativi già presenti:

```lua
ctx:set_facedown(ctx.targets[1])
ctx:reveal(ctx.targets[1])
ctx:change_to_attack(ctx.targets[1])
ctx:change_to_defense(ctx.targets[1])
ctx:change_counters(ctx.targets[1], -1) -- canale nativo0, delta signed16 nonzero
ctx:discard_random_hand_card("opponent")
ctx:exchange_decks_and_graveyards() -- entrambi i giocatori
```

Restano autenticazione CardRef, seriali fisici, controllo faccia/Token e gate
nativi; reveal non è Flip Summon. I dati dei mostri coperti rimangono mascherati.
Scarto casuale usa RNG e causa nativi; scambio Deck/GY non incorpora costi LP o
la soglia15 della carta originale, ma conserva la guardia SDK sui due GY non vuoti.
Il payload operazione contiene un `int16_t value` esplicito per i contatori;
dimensione8, nessuna modifica all'ABI del binario originale.

Corretto anche un errore di autenticazione: la precedente verifica tramite
`ctx.targets` mutabile accettava tabelle sostituite o un vecchio ctx. Regressione
riprodotta prima del fix e risolta con identità private della singola invocazione,
oltre ai controlli finali nativi. Il caso non permetteva coordinate arbitrarie,
ma poteva reinterpretare un vecchio oggetto come selezione della nuova richiesta.

## REA realmente operativa sul disassemblato

Il MCP ufficiale6.9.0 è collegato. Ghidra continua a rifiutare PRX Allegrex; è ora
operativo il lettore cross-objdump PSPDEV tramite REA, senza rete e con mount
sola lettura. GNU Binutils2.44, originale invariato. Nessun ELF trasformato in un
falso ET_EXEC, nessuna decompilazione Ghidra dichiarata.

Esempi di Evidence complete, exit0 e non troncate:

- Posizione: `ev_ba5448def0e99d55f8bea55ae981c390c4438dd94610c361d62be4e2b688e614`.
- Contatori: `ev_8bb863d3938b053cbae0d7339c148009c11cf34cf6eb24f321cde831ecc58eba`.
- Mano/scambio: `ev_613d8eb44863218925f1b2bb5293983dc3306a09f7dbda30a77096df0ab34115`.
- Dispatcher scambio: `ev_a98cf1a8745306659f9ee353116ff8f054f6eb376d31536c81511c8075c34d36`.
- Controesempio1E: `ev_c712327f3a3f84872aafeeb450e8be170fd6cc9cb8343336837f1b2ae95a496a`.
- Percorso campo1E: `ev_d11ccf2123fe7d529113b69d4f281f0d5d14944cf3322d0a8c472678b7b9e2b5`.

Lettore riutilizzabile: `scripts/codex/psp_objdump_readonly.sh`; comando completo
in `docs/CODEX_HANDOFF/REA_MCP_2026_11_15.md`.

## Scoperte che cambiano il contratto

`0x1E` non significa necessariamente invio al Cimitero: C39D4 lo emette dopo
banishment dalla Mano, mentre BF8E0 seleziona destinazione14 oppure15 prima della
stessa notifica. Lightforce Sword/D.D.Designator e i rami originali forniscono
controesempi esatti. Introdotto `TF1_EVENT_NATIVE_1E`, mantenendo l'alias numerico
storico con avvertenza. Nessun falso alias Lua per GY aggiunto.

Per identità evento, il descrittore va catturato prima del movimento: lo slot
successivo può essere vuoto o contenere un'altra istanza. Non è stato introdotto
un observer universale senza averne dimostrato ammissione e lifecycle nativi.

Altri punti verificati: C2038/C2A10 reveal/set distinti; CMD34 separa posizione
campo+6 e XOR faccia+8; CD700 accoda i quattro argomenti low16 e D1954 legge delta
signed16. Scarto C37E8 usa evento1D distinto da sendGY1E. Scambio comando5B →
tabella10A21C → CDEAC → D6A40 → E9810 su entrambi i giocatori.

## Verifiche

```sh
bash scripts/codex/run_checks.sh --full
python3 tests/test_hand_exchange_contract.py \
  --original originals/gmodule/libduel_eng.prx \
  --rea-evidence build/evidence/5g10_70/rea-hand-exchange-disassembly-full.json
make all
```

PASS: regressioni complete sequenziali; contratti binari/REA; Lua su adattatori
C reali di posizione/contatori e mano/scambio; due controller, bersagli coperti,
seriali sostituiti, Token, delta signed16, cause/recipient, zone vuote/RNG invalido,
rollback dei comandi worker e arresto dopo errore nativo; autenticazione bersaglio
prima FAIL intenzionale/dopo PASS; build PSPDEV senza warning.

SHA256 PRX:
`f0410cf34748bb0fe4a1e5a3df2aa3d7a6f5527334090ff4cf52b38e1077d7e1`.
Evidenze locali: `build/evidence/5g10_70/`. Nessuna pretesa di gameplay provato o
rollback degli effetti nativi già applicati.

## Limiti e prossimi contratti

Continuano a mancare ammissione generalizzata per altri eventi, provenienza
completa degli spostamenti/Special, selezioni off-field e primitive residue.
Restano espliciti effetti continui su carte **e giocatori**, con lifetime,
stacking, rimozione/reinstallazione e cambio controller: un adattatore C non
prova automaticamente questi contratti. La priorità rimane sulle primitive
istantanee prima di generalizzare i continui. Multi-file G1 disgiunti5G10.69 e
vecchi script restano compatibili; trigger sovrapposti e cost/target G1 non sono
abilitati per supposizione.

ZIP completo ricostruito da estrazione pulita con `make all`: PASS, nessun
originale privato necessario per compilare, PRX identico byte per byte alla
build principale. Verificati integrità ZIP, hash del manifest, esclusione degli
asset privati e permessi eseguibili del lettore REA. Makefile è alla radice.

---

## rapporto-5g10-71

# TF1Effects 5G10.71 — binary / host / PSPDEV

2026-11-15. No PPSSPP execution, per current user instruction. Coverage remains
partial: all events, overlapping multi-effects and all continuous/player rules
are not complete. See docs/CODEX_HANDOFF/EFFECT_SYSTEM_COVERAGE.md.

## Implemented

1. Mill/shuffle commands17/18, real Lua bridge to existing native SDK. Fixed
   demonstrated mill cause ABI:BEFEC a2 is recipient!=controller, not controller.
2. Static native one-card selection from own Hand/GY for manual G0/G3. Native
   enumeration and A45F8 selection; selected_to_hand/discard_selected_hand
   commands19/20. No fabricated monster targets for off-field cards.
3. Physical operand/count/zone bounds before native reads and enumeration;
   handles inline5 plus overflow128 entries, preserves native reindex identity.
4. Protected Lua load/evaluate/observer context construction;120 allocation
   fault cases. Failed loads restore unpublished slots, command errors clear
   pending actions. Legacy disabled callbacks now recover at next duel.
5. Expanded binary evidence: summon helper provenance/counters are not unique
   Fusion/Ritual labels. G1 pending entries are copied/compacted and selective
   promotion differs from bulk promotion; no stable pointer origin sidecar.

## Reproduced regressions repaired

Wrong source attribution in mill adapter, corrupt zone-count enumeration,
unprotected Lua allocation panic, and callback-disable lifetime. Before/after
logs reside locally in build/evidence/5g10_71; native instruction proofs and
limitations are in the linked handoff documents. Original PRX remains unchanged.

## Verification

PASS full sequential `bash scripts/codex/run_checks.sh --full` including the
new suites; additional54-word plus native-table queue audit/test PASS. PASS
`python3 tests/test_5g5_runtime_context.py` (runtime/LPcost feature combinations).
PASS `make all` without flags, warnings or compiler errors; five vanilla HERO
cards staged. Current PRX SHA256:
6ad9b58f2f859910221d6ba59433bfd98d4fca3f52720bd700e10523720d2ff1.

Native calls in host tests are controlled ABI mocks, not original MIPS gameplay.
Dispatch does not prove native admission, final destination or animation.
No runtime tests requested from user; no manual test backlog added.

## Native references

- BEFEC/BEC04 mill,844E0 XOR cause construction; C05F8 shuffle/CMD54.
- A3118 operand getter lacks its own count check; A45F8 native selector,
  A3140 overflow mask7F. Original card4842 uses registry slot1=0/slot4=A45F8.
- 219D8 constructor,21BE4 wrapper;10D0A4 working record/10D0BC workflow.
- 49E40 admission65AE0 and insertion49BB0; pending10C9E0,active10CCE0,
  counts10CE70/10CE60;4DE54 bulk and4DF78 selective promotion.

Exact opcodes, caller/negative examples, REA IDs and reproduction commands:
docs/CODEX_HANDOFF/DECK_INSTANT_LUA.md,
OFFFIELD_LUA_SELECTION.md, NATIVE_SUMMON_ORIGIN_AUDIT.md,
NATIVE_G1_QUEUE_LIFETIME.md and research/native_offfield_selection_review.md.

## Next dependencies

Trace deferred command14 and resolve lifetimes before transporting origin data.
Expand native selector contracts for Deck/opponent/filters with exact original
examples. Preserve separate instant/cost protocols. Then typed timed statistics
and player rules require source lifetime, stacking and cleanup evidence; a C
SDK wrapper alone cannot establish continuous-effect correctness.

Clean extracted source ZIP: `make all` PASS, byte-identical PRX, no compiler
warnings. Initial /tmp Docker mount rejection resolved by using a fresh
extraction below the existing shared project/build path. No system changes.

Additional REA: deferred command14 serializes12 bytes and consumerEFEE0
reconstructs mode/actor/code/payload before49BB0 re-entry.54 instruction
anchors + native dispatch-table binding now audited. No queue format changes.

---

## rapporto-5g10-72

# TF1Effects 5G10.72 — reverse evidence tranche

2026-11-15. User scope: binary reverse, documented and reproducible; no PPSSPP.
This milestone adds analysis tools/tests/documentation, not a new plugin feature.
Production PRX is byte-identical to71. Full event/primitive coverage remains open.

## Findings

1. Deferred G1 command staging: F68AC creates envelope header12 + input bytes,
   submits26 bytes for the14-byte serialized command14. Its return1 does not
   check imported submission success. F69F8 has four260-byte readback slots;
   this does not prove a four-command queue capacity.
2. Storage implementation boundary: FC858 is libehsys NID0CEF10F0; FC868 is
   NID82249188. On-disk jr ra/nop are loader-bound stubs, not no-op native
   implementations. All22 supplied PRX export tables contain no libehsys
   provider. Trace can continue when its provider binary is locally available;
   no ISO or remote service was used.
3. Deck→Hand C4248 scans current entries by nine-bit physical key, not printed
   ID/list index. Caller7ABA8 shuffles explicitly through C05F8 after success.
4. Notification1A is shared by Deck→Hand and ordinary GY→Hand. Their G1 paths
   differ: printed6092 gate in Deck core; imported predicate and owner6736 loop
   in GY core. A universal search/recovery G1 trigger is not established.

Exact words/callers/negative paths, six REA Evidence IDs and unknowns:
- docs/CODEX_HANDOFF/NATIVE_DEFERRED_COMMAND_STORAGE.md
- docs/CODEX_HANDOFF/NATIVE_TO_HAND_PATHS.md
- docs/CODEX_HANDOFF/CODEX_PROGRESS.md

## Files and reproducibility

New scripts/codex/audit_deferred_command_storage.py,
inventory_psp_exports.py, audit_deck_selected_to_hand.py and corresponding tests:

```
python3 scripts/codex/inventory_psp_exports.py originals/gmodule
python3 tests/test_deferred_command_storage.py
python3 tests/test_psp_export_inventory.py
python3 tests/test_deck_selected_to_hand.py
bash scripts/codex/run_checks.sh --full
make all
```

PASS34 exact staging instructions + import descriptor/NIDs/stubs;8198 algebraic
transport cases. PASS22-module export inventory and malformed descriptor tests.
PASS49 original Deck/GY path words; all512 physical key values checked from
instruction-derived bit operations. PASS full sequential regressions; PASS
packaging privacy/determinism tests; PASS make all and five HERO staging.
Focused tests rerun after expanding the GY comparison/key cases. No original
MIPS game functions were executed. Local logs/evidence:build/evidence/5g10_72/.

PRX SHA256 unchanged:
6ad9b58f2f859910221d6ba59433bfd98d4fca3f52720bd700e10523720d2ff1.
Original EU PRX unchanged:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

## Next work

Resolve imported predicates by NID when the provider is available. Continue
mapping other event producers/notification consumers independently. For Deck
selection, establish original selector/registration topology and filter rules
before enabling it in Lua. Continuous monster/player rules still require
source lifetime, overlap, duration and cleanup evidence. No unsupported alias,
origin sidecar, new native queue or speculative hook was added.

---

## rapporto-5g10-73

# TF1Effects 5G10.73 — consumer notifiche ed esecuzione MIPS isolata

2026-11-15. Solo reverse/binario e verifiche locali; nessun PPSSPP.
Questa tranche aggiunge strumenti, test e documentazione, senza modificare il
plugin di produzione o dichiarare nuovi eventi completi.

## Scoperte verificate

- Tabella34 elementi10A0F8: il consumerAA0C0 salta1A per tutti gli ID; può
  restituire1 se un'altra notifica pendente passa. Non è un collector G1.
- Contrasti nativi positivi:12/13 indipendenti dall'ID;18 accetta4942,
  19 accetta5404/4947. Verificate anche le esclusioni.
- A9E94 conserva fino a32 notifiche; a saturazione sovrascrive l'ultima
  posizione. La deviazione differita al comando9 precede il blocco locale.
- Il consumer del comando9 aEFCD4 ricostruisce il payload32 e richiamaA9E94:
  iniziale pubblicazione e replay non sono due eventi indipendenti.

Cinque disassemblati REA originali, tutti completi exit0/hash invariato;
38 opcode esatti,34 destinazioni di dispatch e binding del comando9 controllati.
Dettagli: docs/CODEX_HANDOFF/NATIVE_NOTIFICATION_ELIGIBILITY.md.

## Test riproducibili

```
python3 tests/test_notification_eligibility_mips.py
python3 tests/test_notification_buffer_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Unicorn Python2.1.2 già disponibile: eseguite direttamente le istruzioni originali
MIPS dei percorsi delimitati, con registri/memoria controllati.16490 chiamate al
consumer, inclusi8192 ID per ciascun giocatore;86 chiamate al publisher e8
frammenti di replay. Test positivi/negativi,ordine OR,conteggio0/32,codici errati,
limiti delle scritture,assenza letture payload nel consumer e ABI preservata.

L'invioEFA80 è catturato da un mock esplicito. Non sono eseguiti scheduler,
provider importati,loader,duelli o G1 resolve. Questo è più diretto di una sola
simulazione C dell'algoritmo, ma non è prova runtime del gioco.

Log/evidenze locali: build/evidence/5g10_73/. Suite completa PASS exit0; make all PASS exit0, cinque HERO intatti.
Packaging privacy/determinismo PASS. Diario CODEX_PROGRESS.md aggiornato.

## File

Nuovi audit_notification_eligibility.py e due test MIPS; aggiornato runner
sequenziale, mapping e indici. Nessuna modifica src/include; binario plugin
invariato dalla71. Originale proprietario non modificato né incluso nello ZIP.

## Prossime dipendenze

Tracciare completamento notifiche e transizioni del collector; conservare la
separazione soggetto/titolare e prevenire doppie richieste durante replay.
Non applicare una patch alla whitelistAA0C0 come presunto supporto universale.
Restano aperti eventi aggiuntivi, effetti multipli sovrapposti, primitive e
ciclo di vita degli effetti continui sui mostri e sui giocatori.

---

## rapporto-5g10-74

# TF1Effects 5G10.74 — selezione dal proprio Deck

Implementazione reale, verificata host/staticamente, non in PPSSPP.
Il descrittore Lua target={zone="deck",player="self",count=1} riusa il selettore
nativo G0/G3. ctx:selected_to_hand() accetta Deck o Cimitero; shuffle esplicito
con ctx:shuffle_deck(). Nessun filtro/costo/opponent Deck/G1 target aggiunto.

File modificati: include/tf1_lua_native.h, src/tf1_lua_engine.c,
src/tf1_lua_native.c; fixture tests/test_lua_offfield_selection.c e audit Deck.
Documentazione: OFFFIELD_LUA_SELECTION.md e NATIVE_TO_HAND_PATHS.md.

REA B88B4..B8A30 conferma copia del descrittore fisico4 byte e zona0D nel pool,
Evidence ev_2c0325e2d4e6c8a728e90e60215007c1f0be566588a9fff15e8fb7f123605652.
Audit58 opcode PASS;48 casi sul resolver MIPS originale C4248/C4250 PASS, con
mutazioni esterne esplicitamente simulate. Identità fisica, cambio indice,
assenza copia, gate6092, ordine helper/notifica e assenza shuffle implicito.

PASS test Lua/C: entrambi giocatori, copie con ID uguale, cambio zona/player,
callback errata, rollback comandi non eseguiti, failure che impedisce shuffle.
PASS suite completa sequenziale, varianti runtime-context, make all e cinque HERO.
Comandi: bash scripts/codex/run_checks.sh --full; make all.
Log: build/evidence/5g10_74/. PRX74 SHA256:
f9da73608e8a1448e8c9e78e79d24f9c9d35bd717a27eba6c157a541731f023f.

Il contratto resta una scelta manuale senza filtri, non l'implementazione di ogni
ricerca del gioco. Nessuna nuova etichetta evento o metodo di evocazione.

---
