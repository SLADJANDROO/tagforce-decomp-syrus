# Stato e release

## project-status

# Stato del progetto — 26 ottobre 2026

**Risultati congelati; sviluppo e prove in pausa su richiesta dell’utente.**
Questa pulizia aggiorna organizzazione e documentazione, senza modificare gli
effetti o ricompilare il plugin.

Il riferimento corrente è `capability_gaps_relational_probe`, commit sorgenti
`819be24`, PRX SHA256
`decdb6945c94442061e01054c173e8cda4ed02621d11610c25bdbf2ceec11649`.

- [Tabella corrente: risultati e punti aperti](../CURRENT_TEST_BATCH.md).
- [Resoconto congelato del26 ottobre](../RESULTS_FREEZE_2026-10-26.md).
- [Risultati attesi del bundle](../../release/capability_gaps_relational_live_probe/TEST.md).
- [Pacchetto conservato](../../release/TF1Effects_CAPABILITY_GAPS_RELATIONAL_LIVE_PROBE.zip).

## Punto raggiunto

| Stato | Carte |
|---|---|
| Confermate nel percorso riportato | Dian Keto, Curry, Pozione Rossa, Scintille, Hinotama, Abile Mago Bianco |
| Parziali | Anima del Puro, Abile Mago Nero |
| Non testate | Cura Segreta, Pomodoro Mistico, Kozaky Gigante, Insetto Mangia-Uomini, Insetto Sega Elettrica |

Anima cambia posizione e sacrifica, ma non acquisisce il mostro avversario.
Il Nero applica DEF sugli altri; auto-selezione e riassegnazione completa restano
da chiarire. Il payload previsto era DEF, non ATK. Il Bianco esclude se stesso
intenzionalmente. I campi vuoti non sono fallimenti.

## Libreria e criteri

Il catalogo operativo conta50 contratti: [primitive universali](../UNIVERSAL_PRIMITIVES.md)
e [lacune](../MISSING_PRIMITIVES.md). Non costituisce una promessa di copertura
completa di ogni meccanismo nativo. Le righe del registro, i parametri e i probe
non aumentano il numero delle primitive. Il cambio Tipo è già coperto con Drago:
non chiedere una nuova prova solo perché il Tipo di destinazione cambia.

Alla ripresa, partire dai due casi parziali e dai cinque non testati; mantenere
le conferme già ottenute. Nessuna correzione è stata applicata dopo il resoconto.

## Orientarsi nel repository

- `src/`, `include/`: libreria comune; `probes/`: sorgenti dei diversi esperimenti.
- `coverage/registry.json`: evidenze e risultati; `coverage/primitives.json`: contratti.
- `docs/CURRENT_TEST_BATCH.md`: tabella generata con `make coverage`.
- `release/`: artifact verificati e relativi log; conservare lo storico.
- `build/`, file `.o` e cache Python: output rigenerabili, non fonte dello stato live.
- [Diario storico precedente](../history/PROJECT_STATUS_LEGACY.md): evidenze datate;
  eventuali vecchi PENDING non prevalgono sul registro corrente.

Verifica della documentazione: `make coverage-check`. Questa verifica non compila
né modifica il PRX.

## New Cards groundwork (2026-10-28; not a playable new-card release)

Added optional `Tf1NewCard` descriptor, new-card registry and validators,
Fusion/Ritual packers, full 34-bit persistent Genre names, three GIM pointers,
asset embedding tool, opt-in compilation, and effectless card registration.
`make host-test` passed with new regressions. Native Deck Editor/CIP atlas/
EBOOT hook and save tests remain open. `src/new_cards/generated/card_4661_images.h`
currently contains one user-supplied GIM repeated in all three slots solely
as a **compilation placeholder**, not correct high/medium/thumbnail art.

---

## release-notes-v02

# TF1Effects — Existing Spell Authoring v0.2

**Base:** `TF1Effects_existing_spells_filters_v0.1_source.zip`.
**Scope:** only existing Yu-Gi-Oh! GX Tag Force 1 EU Spell IDs 4344–4350.

## Added

- `tf1_spells.h/.c`: fixed native-backed activation costs, safe combination
  with custom off-field feasibility, revalidated on-field operations.
- Three declarative C recipes for existing Spell overrides and an optional
  fixed-cost variant.
- `examples/card_4348_discard_cost_variant.c`: opt-in **replacement** for
  original card_4348.c, excluded from the plugin build.
- `tests/test_spell_authoring.c`: host tests for all seven card callback
  layouts and effects, predicate preservation, invalid targets, invalid costs,
  2-valued off-field feasibility and all six supported field actions.

## Migrated in place

`src/cards/card_4344.c` … `card_4350.c` contain shorter source code based on
shared recipes. They still provide seven original-ID primary-group overrides,
not custom card IDs or added effects. `card_4347` and `card_4350` continue to
use `Tf1CardFilter`, preserving their exact previous filters and summon policy.

## Safety/compatibility

`src/main.c`, `src/tf1_api.c`, `src/tf1_candidate_registry.c`,
`src/tf1_registry.c`, both `.S` files and `include/constants.h` are
byte-identical to the v0.1 baseline. `Makefile.psp` only adds
`src/tf1_spells.o`. No persistent candidate hook, new MIPS patch, reworked
native dispatcher, new Card ID or new native effect primitive is introduced.

## Test status

`./tests/run_host_tests.sh`: PASS (existing registry, candidate scoped hooks,
filter unit tests, authoring callback/semantic unit tests and compile-only
modified existing-Spell cost example). Native PSPDEV compilation and PPSSPP
live validation were **not** performed in this environment. Do not promote
the v0.2 packaging to a runtime-proven baseline until these checks complete.

## Next gate

Compile `make` in PSPDEV. In PPSSPP: free Graveyard browsing for both players;
4344 Deck->Hand, 4345 GY->Hand, 4346 Banished->Hand, 4347 STANDARD Special
Summon filtered, 4348 target -> Deck top, 4349 target -> Deck bottom and 4350
Golem Special Summon with conditions ignored. Validate no selector freezes and
normal activation/cleanup. Only then proceed to more Spell templates.

---

## release-notes-v04

# TF1Effects v0.4 — generic four-phase authoring of existing Spells

**Scope:** existing Yu-Gi-Oh! GX Tag Force 1 EU Spell Card IDs only.

Changes from v0.3:

- Single `TF1_SPELL_REGISTER(ID, NAME, SELECTION, CONDITIONS, COST, SELECT, RESOLVE)`.
- Selection topology defined once via `TF1_SPELL_TARGETS_NONE/FIELD/OFFFIELD`.
- `NO_SELECTION` effects with no slot1, slot4 or off-field enumerator.
- Optional condition/cost callbacks bound from non-NULL function pointers,
  without duplicated enable flags.
- Explicit `accept_any` for an unrestricted off-field candidate list (no
  dangerous implicit broad selection from a missing filter).
- Native main group is recovered at build time from the original effect
  mapping, without asking the card author to identify its group or subtype.
  429 mapped Spell IDs have a unique group; 47 have multiple main groups and
  30 have none, and are intentionally rejected by the one-group authoring API.
- All 7 test-carrier Spells migrated without changing backend callbacks.
- Host test: no-target composed draw+LP effect, unfiltered Deck selection,
  existing seven-card registry, cost handling and physical target revalidation.
- Build-time conservative verification that every compiled card ID corresponds
  to an existing Spell in the supplied EU research map.
- Inventory of 506 mapped existing Spell IDs, including group/secondary refs,
  with a reproducible audit script.
- Native registry/hook/relocation backend unchanged from v0.3.

**Evidence:** host tests PASS with `-Werror`; no PSPDEV/PPSSPP validation
performed on this revision. This is not full effect coverage: continuous,
equip, Quick-Play, Ritual and secondary registrations still require native
work. The four authored function signatures are intentionally stable.

---

