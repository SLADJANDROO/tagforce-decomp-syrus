# Prove storiche

## dian-keto-deck-test

# Dian Keto — mostro dal Deck alla Mano

Target TF1 EU ULES00600. Solo carta 4348 modificata. Nessun costo o guadagno LP.
La descrizione della carta resta originale. Riavviare il gioco dopo la sostituzione.

1. Con un mostro nel proprio Deck, attivare Dian Keto.
2. La lista deve offrire soltanto i mostri del proprio Deck.
3. Scegliere 1 mostro: deve passare alla Mano una sola volta, senza evocazione.
4. Verificare normale risoluzione della Magia, nessun costo e nessuna modifica LP.
5. Se non ci sono mostri nel Deck, l'attivazione deve essere impedita.
6. Verificare entrambi i Cimiteri e un'altra Magia vanilla dopo l'effetto.

Log previsto: registry groups=1,0,0,0; candidate backend ready custom=1.
Segnalare selezione, trasferimento e possibili blocchi con il nuovo log PPSSPP.
Test host e build non equivalgono alla conferma live di questa variante.
La precedente versione è conservata in release/baseline_m1_graveyard.

---

## dian-keto-gy-test

# Dian Keto — mostro dal proprio Cimitero alla Mano

Target TF1 EU ULES00600. Solo 4348 modificato. Nessun costo o guadagno LP.
La descrizione resta originale. Riavviare il gioco dopo la sostituzione del PRX.

1. Mettere almeno un mostro e una Magia/Trappola nel proprio Cimitero.
2. Attivare Dian Keto: la lista deve offrire soltanto i propri mostri.
3. Selezionare 1 mostro: deve passare alla Mano una sola volta, senza evocazione.
4. Verificare normale risoluzione della Magia e nessuna modifica ai LP.
5. Con Cimitero vuoto o contenente solo Magie/Trappole non deve attivarsi.
6. Con mostri solo nel Cimitero avversario non deve attivarsi.
7. Aprire liberamente entrambi i Cimiteri prima e dopo l'effetto; verificare liste.
8. Provare una Magia vanilla e controllare assenza di blocchi/crash.

Log previsto: registry groups=1,0,0,0; candidate backend ready custom=1.
In caso di errore fornire il nuovo log PPSSPP e risultato osservato.
Build e test host superati; questa variante resta in attesa del test live.
Baseline precedenti conservate negli ZIP e in baseline_m1_discard_destroy.

---

## dian-keto-m1-test

# M1 — Dian Keto: scarta 1, distruggi un mostro

Target: TF1 EU ULES00600. Solo la carta 4348 è modificata.
Questo plugin sostituisce la precedente prova +2000 LP: non deve guadagnare LP.
La descrizione originale della carta non viene aggiornata.

Installare TF1Effects.prx con plugin.ini nella cartella del plugin PPSSPP,
disabilitare altre copie e riavviare completamente il gioco.
La baseline precedente è conservata in baseline_dian_2000lp e nello ZIP +2000 LP.

## Prova principale

1. Avere Dian Keto e almeno un'altra carta scartabile in Mano e un mostro
   legalmente selezionabile e distruttibile sul Terreno.
2. Attivare Dian Keto: scegliere esattamente una carta da scartare come costo.
3. Scegliere un mostro: atteso distruzione del mostro scelto una sola volta.
4. Verificare: uno scarto, zero guadagno LP, normale cleanup della Magia.

## Controlli negativi e regressioni

- Con Dian Keto come unica carta in Mano, l'attivazione deve essere impedita
  perché non si può pagare lo scarto. Non contarla come proprio costo.
- Senza mostri legalmente selezionabili, l'attivazione deve essere impedita.
- Aprire entrambi i Cimiteri e verificare le liste; provare una Magia vanilla.
- Se facilmente riproducibile, rimuovere il bersaglio con una risposta:
  non deve essere distrutto un altro mostro che occupi successivamente lo slot.
- Annotare eventuali possibilità di annullamento e comportamento osservato.

Log atteso: registry groups=1,0,0,0; candidate backend ready custom=0.
Segnalare blocchi, scarti ripetuti, bersagli mancanti, LP modificati o crash,
allegando il nuovo log PPSSPP. Non basta la build per attestare il test live.

---

## dian-keto-test

# Dian Keto +2000 LP — prova PPSSPP

Target: Yu-Gi-Oh! GX Tag Force 1 EU, ULES00600.
La build usa `ACTIVE_CARD_IDS=4348`: soltanto Dian Keto viene riscritto.
Le altre sei carte restano fixture per i test host.

Compilazione: `make probe`, quindi `make package`.
Installare `release/PSP/PLUGINS/TF1Effects` sotto `PSP/PLUGINS/`
della memoria emulata. Disabilitare eventuali vecchie copie del plugin,
abilitare quello nuovo per ULES00600 e riavviare il gioco.
Conservare una copia dei salvataggi prima della prova.

1. Annotare i LP prima di attivare Dian Keto.
2. Atteso: aumento di **2000 LP esattamente una volta**.
3. Verificare normale risoluzione e trasferimento della Magia al Cimitero.
4. Aprire liberamente entrambi i Cimiteri e verificare che mostrino le carte.
5. Provare un'altra Magia originale: deve mantenere il proprio effetto.
6. Verificare anche l'avvio di un duello con un NPC della terza pagina.

La descrizione della carta resta originale e può indicare +1000 LP.
Con il plugin disattivato il controllo atteso è +1000 LP.
Se con il plugin attivo ottieni +1000, conservare il log PPSSPP con le righe
`TF1M`: può indicare caricamento o fallback vanilla.
Per la build isolata il registro atteso è `registry groups=1,0,0,0`
e il backend candidati, se pronto, riporta `custom=0`.

Registrare versione PPSSPP, hash del PRX, LP iniziali/finali, risultato
dei controlli e log. I test host superati non attestano il comportamento live.

---

## host-validation-5g2

# 5G.2 host validation — 2026-11-01

**Passed**: `make lua-minimal-host-test`: actual Lua 5.4 bridge compiled and executed, accepts `gain_lp(1500)` and `gain_lp(2000)` without rebuilding C, rejects unsupported/invalid steps, survives 3 simulated duel generations, and resets cleanly. Compiled real `src/tf1_registry.c` and opt-in `src/cards_lua/card_4348.c`; verified no override if plan missing, one override if ready, and native `effect_gain_lifepoints` callback invocation using a stubbed engine operation.

**Passed**: `python3 tests/test_5f1_bridge.py` and `python3 tests/test_5f0_lua.py`: prior Lua host regressions.

**Passed**: original EU registration validation for card 4348 and host C syntax checks.

**Not available**: PSPDEV native MIPS build in this environment. No PPSSPP runtime verification of this revision.

**Other legacy check**: `make coverage-check` cannot complete from the 5F.1 source archive because `release/common_api_live_probe/BUILD.json` is absent. This is not a new code regression; no missing manifest was synthesized. The packaging/build target is independent of that host check.

All runtime tests in PPSSPP must be performed by the user. If the first duel fails, restore the working 5F.1 PRX and provide the current-session log.

---

## host-validation-5g3

# 5G.3 host validation — 2026-11-01

Executed successfully in this environment:

- `python3 tests/test_5g3_native.py`: compiles real Lua 5.4 bridge, native registry, shared resolver; tests two existing IDs, Lua validation, multiple simple operations, automatic discovery, unsupported syntax, vanilla fallback, 3 duel lifecycles, clean reinitialization.
- `python3 tests/test_5f1_bridge.py`: original worker-only Lua bridge regression.
- `python3 tests/test_5g2_minimal.py`: regression of unchanged 5G.2 legacy opt-in path.

**NOT performed**: PSPDEV cross-compile or PPSSPP gameplay. This machine has neither Docker nor PSPDEV. No compiled PRX is included. Please test one duel with only `cards/4348/effect.lua` after compiling on Fedora, keeping 5G.2.2 as the rollback.

Boundary: 1322 original-card IDs are uniquely routed according to an EU research table, but the mapping is not proof of universal effect compatibility; only basic no-cost/no-selection LP or draw plans are accepted. In-game proof is currently limited to the 5G.2.2 (ID 4348) with +1500/+1900 LP.

---

