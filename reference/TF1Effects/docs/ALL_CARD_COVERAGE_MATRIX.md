# All-card SDK coverage and remaining work

> **Primitive universali — 18 ottobre 2026:** [catalogo e conteggio](UNIVERSAL_PRIMITIVES.md),
> [assenti e incomplete](MISSING_PRIMITIVES.md), [bundle corrente](CURRENT_TEST_BATCH.md).
> Fonte del conteggio: `coverage/primitives.json`. Il [registro delle prove](COVERAGE_REGISTER.md)
> conserva i risultati storici; varianti e composizioni non aumentano il numero di primitive.
> Le diciture PENDING sottostanti sono storiche: non prevalgono sulle conferme successive.


This matrix describes the current SDK, not completion of arbitrary effects.
Host tests prove adapter behavior against fixtures/stubs. Static audits prove
specific original layouts/instructions. PSP compilation proves a build. Live
reports prove only the reported scenario on its exact PRX. None substitutes for
the others. Historical prototypes are research evidence, not current coverage.

## Audit delle conferme su caratteristiche e statistiche — 18 ottobre2026

Queste capacità NON vanno elencate come mancanti né riproposte senza un difetto:

| Capacità già provata nel gioco | Probe / evidenza |
|---|---|
| Modifica Attributo con scelta nativa | Mago Nero5649, extended_mixed_probe, PRX29b14acf75e43c4b66534d9cb47fc5e3eab50e5cff5c76b4a2bf930042b2cc6a; utente «nero: funziona»; manifest positive_ids contiene5649 |
| Trattare un mostro come Tipo Drago fino a fine turno | Dian4348, monster_rules_probe, PRXd01ea704f6a0978c2b3b1a8976e4e36ce698f084657a5f8c024dfe41c3fe0b97; conferma completa del16 ottobre |
| Incrementi/decrementi ATK/DEF e bonus temporanei | Probe stat/ONLYFACE e formule; conferme utente conservate nelle rispettive sezioni |
| Scambio ATK/DEF ORIGINALI | Curry4344, stesso monster_rules_probe confermato |
| Dimezzamento ATK ORIGINALE | Pozione4345, stesso monster_rules_probe confermato |
| Livello esatto su una carta scelta in Mano | Mago Bianco5648, extended_mixed_probe; positive_ids contiene5648 |
| Riduzione nativa dei livelli dei mostri in Mano | Curry4344, extended_mixed_probe; positive_ids contiene4344 |
| Formula statistica dinamica con fonte | Magia Ombra4675, conferma utente nel percorso integration; non dimostra ogni lifecycle generico |

Le vecchie intestazioni LIVE PENDING nelle sezioni storiche descrivono il
momento di preparazione del pacchetto. Le conferme successive hanno precedenza.
In particolare extended_mixed ha10 percorsi positivi e3 fallimenti estranei
alle caratteristiche(Mill Dian, batch S/T Scintille/Insetto).

Residui precisi: cambio Tipo arbitrario oltre la policy Drago; Livello su un
mostro già sul campo; cambio/copia nome ed effetti; scambio ATK/DEF CORRENTI
e raddoppio DEF corrente; lifecycle/precedenze generali delle caratteristiche.
La scelta Attributo sulla fonte è già provata: estenderla ad altri destinatari
non va presentato come una nuova famiglia di effetto.

Il backend_expansion corrente NON ripete cambio Attributo, Drago, scambio
originali o dimezzamento originale. I cinque slot statistici aggiungono SET
ATK/DEF correnti, HALF/DOUBLE ATK corrente e HALF DEF corrente nel livello
nativo. Sono cinque operazioni della STESSA famiglia, non cinque famiglie
indipendenti. Tutti i percorsi di quel nuovo PRX restano LIVE PENDING.

## Matrice storica di progettazione — non registro degli stati correnti

Le indicazioni di stato di questa tabella precedono vari feedback. Per gli
esiti consolidati usare COVERAGE_REGISTER.md, non dedurre nuovi test da queste righe.

| Family | Current implementation/evidence | Remaining requirements |
|---|---|---|
| Original main-group registration | Common four-phase programs, multiple original groups, validation and fallback; host tested and PSP compiled; all 1610 original rows/4231 callback relocations statically audited | Representative Monster and Trap admission/resolution live; unknown/absent card metadata |
| Secondary policies | Ordered 941-row registry and selective override/restore manager; host tests and original row/relocation audit | Integrate authored policies into lifecycle; live callback ABI and RAM verification |
| Deck/GY selection to Hand | Scoped candidate routing; Dian Keto paths live confirmed | Other zones, candidate/cardinality combinations and cross-context regressions |
| Field targets | Native gates, live revalidation and face-state filters; base selection live, restricted face filter pending | Spell/Trap targets, combined legality and all-card candidate routes |
| LP gain | Native adapter; Dian Keto +2000 live | Explicit-player and other amount/path live controls |
| Effect damage | Source-aware native router adapter, host tests and original ABI audit | Live damage/prevention/redirection cases; custom replacement policies and damage-applied outcome semantics |
| Draw and field movement | Native adapters declared for draw, destroy, banish, Hand/Deck/GY movement; discard+destroy live on reported path | Separate live cases for each operation, destinations, replacements and restrictions |
| Costs | Discard, LP and release helpers; discard+destroy path live | LP/release live, composite costs, selected operands and full payment/rollback semantics |
| Special Summon | Zone selection and native authorization adapters | Focused live validation, summon history, legality and exceptional procedures |
| Ritual/Fusion/Tribute/other procedures | Historical evidence; no universal current adapter | Materials, restrictions, destination, summon admission and resumable procedure execution |
| Chain response and negation | Active-record inspection, common Spell/Trap response checks, native negate+destroy; host tested/PSP compiled | Counter Trap +500 refund resolution live confirmed; remaining negative/payment/regression cases, other windows, speeds, Monster/Summon negation and negate-only |
| Event classification | Native event enum and context query | Event admission/registration, event actor/payload decoding, timing and mandatory/optional triggers |
| Temporary stat changes | Additive ATK/DEF bridge and class-2 records; +500 BOTH End-Turn path live | Negative/single-stat/stacking/limits live; replacement layers and interactions |
| ONLYFACE stat changes | Class-3 adapter, five lifetime/selection cases and repeat-fix multi-target/stacking user-confirmed | Other deltas/stat modes, remaining regressions and independent monster cases |
| Relations | Shared native helper plus direct command/event adapter; lookup, retarget and cleanup; host tested/PSP compiled | Live relation lifecycle and native event timing; custom source setup and complete Equip/Union procedures |
| Continuous/source-bound stats | Audited continuous-class consumer, immutable formula evaluator, opt-in binding and assembled bridge tests | Authored record creation/declarative registration, Equipment/Union consumer, all stat layers, source lifetime and live reevaluation |
| Immunity/prevention/replacement | Five temporary gate-specific restrictions: position, Release, effect destruction, control, targeting; host/PSP/original audit pass | New restriction live tests; commands bypassing gates, battle immunity, replacement policies and full effect immunity |
| Counters and once-per-turn limits | Native default-channel counters live on reported path; duel quotas accepted; native-sequence per-turn quota host/PSP tested | Per-turn live reset; automatic activation-attempt limits and other reset windows |
| Combat and attacks | Native temporary attack gate user-confirmed on tested path; event classification | Attack admission, damage calculation modifiers, attack-count rules and prevention/replacement |
| Face-down position | Native Book of Moon helper adapter, identity/face validation, host tests, 15 original anchors and PSP build pass | Live operation, exceptional targets and event/cleanup interactions |
| Control, copy, transform and capture | Explicit native temporary-control policy adapter with eligibility/identity checks; host tests, 14 anchors, PSP build pass | Live transfer/expiry/restoration and stacked control; arbitrary policies, copy/transform/capture |
| Tokens and extra-deck manipulation | No universal current implementation | Native creation/movement/procedure APIs and lifecycle validation |
| Effect composition | Four callbacks, individual lifecycle results and caller-owned resumable resolve sequence; host tested | Per-invocation native storage/lifecycle integration, multiple simultaneous operands, choice/branch state and live scheduler validation |

The per-card inventory is `research/all_card_registration_inventory.json`:
1521 mapped IDs, each with original main/secondary registrations and
`semantic_coverage: NOT_ASSESSED`. These counts are not a full static card
database or a count of supported effects. A registration mask is not proof that
the printed effect can be implemented or that a new effect has a legal window.

`python3 tools/audit_primary_registry.py ORIGINAL_PRX --output REPORT.json`
verifies the pristine EU module hash, each row/slot in all four primary tables,
all non-null callback R_MIPS_32 relocations and an exact projection onto the
authoring effect map. Current result: `research/primary_binary_audit.json`.
Card kinds, names and printed rules are not independently proved by this audit.

## Exact live cases and pending probes

| Card/program | PRX SHA-256 | Evidence scope |
|---|---|---|
| Dian Keto, common Deck-to-Hand API | `f1f183c60a9bbbf375e0ed24a265e38000e40e2acb9dbe64eef31a231660caa9` | User confirms monster Deck→Hand and normal game operation; secondary RAM log still pending |
| Dian Keto, +500 BOTH End Turn | `1e0638a526d3c36b77842af87b9c2a6a9704813c77c9f5418c0f4bfae02f8221` | User confirms +500 ATK/DEF and retirement, including face-down target |
| Seven Tools, pay1000/negate Trap/refund500 | `e306b101c4cc4155bb6b52dedfa4554546566175a726a97ce236139115a4ef76` | User confirms successful test and +500 LP after resolution; exact payment, destruction and negative/regression controls not separately reported |
| Dian Keto, +500 BOTH ONLYFACE | `fa3922bf55c77c3ee53f5f08413cab83e75bf6a6445f585cdc0c395854922a73` | Five selection/lifetime cases user-confirmed; stacking reported non-cumulative |
| Mago della Fede, +1000 LP in original group 1 | `195c8c729d8aabe0199579a87396feaadac1af4cbbd566cb2f7e9de9b5401320` | User confirms +1000 LP replacing Spell retrieval, battle reveal including destruction, no Spell prerequisite, Set/normal face-up Summon negatives and second duel without crash; opposing controller unverified |

Earlier live probe manifests remain under `release/` and describe their exact
paths. The current `build/` output is not necessarily the installed plugin.

Priorities after the pending tests are source-bound formula/lifecycle
integration, representative Monster admission, remaining summon/selection
profiles and resumable multi-operation composition. Full completion still
requires the families above and per-card semantics review, not just these
priorities. The original scope in ALL_CARD_SDK_PLAN.md remains unchanged.

| Dian Keto, ONLYFACE repeat-fix | `6bc8f01bf2189fdb7070e568adb58c949579d7682e6b91b525b29586de455624` | Repeated applications on different monsters and cumulative +1000 BOTH user-confirmed; live JIT diagnostic log pending |

| Shadow Spell continuous formula +500 ATK/+300 DEF | `0d5089019d5ad75d377615d937f3f6234c9f07d159c78dadf032ef0e87d57d8d` | User confirms target-only bonus, persistence next turn, source removal cleanup, repeated activation, Graveyards and second duel; other provider families/formulas unverified |

| Shadow Spell dynamic +200*N ATK/-100*N DEF | `32bde06574b4654eafb890125562d76708a785566ee8b4e282f934feafd43031` | Host: 1024 occupancy combinations and transitions; PSP/assembled bridges/native audit pass; live pending |

| Integrated Spell/Monster/Counter/dynamic formula | `d2fb4872e6113d504e802fc544488bea2fd8b083c1b188737e717e298e925937` | All host tests, PSP build, actual bridges and damage audit pass; user deferred live test; checklist in release/integration_live_probe/TEST.md |

| New paths only: damage/recovery and dynamic formula | `a553fb1a19bbecfa0f0c5066bd9382629e192a5ee97e5b86d77c049a86f0fd8b` | Host/PSP/assembled continuous bridge pass; prior Monster/Counter tests excluded as requested; live pending |

| New-family combined probe: face-down position, damage/recovery, dynamic formula | `12bbd05c63079a59efe60f731c0290b5daca0db7f7a965168017994a82aace16` | Host/PSP/static audits pass; only pending new paths included; live pending |

| New-family bundle without LP probes | `5157966d74cd17013b04c05d76919990ea93492e44830db4f3786a2ee316287e` | Control policy, face-down position and dynamic formula; host/PSP/audits pass; live pending |

User report for `5157966d74cd17013b04c05d76919990ea93492e44830db4f3786a2ee316287e`: Shadow Spell works; Curry control lasts until End Turn; Red Medicine works except Tokens incorrectly selectable. Other negative/second-duel cases not separately reported. Token selection and resolution fix requires a new live confirmation.

| Five healing-card primitive bundle | `46a095e9c244715d219aa7dbc1f9db42814137904e81f25fb014f91d5db4d46e` | Token-safe cover, reveal, face-up Attack, native counter add/remove, temporary attack gate; host/PSP/24-anchor audit/assembled trampoline pass; LIVE PENDING |

User report for five-card artifact46a095e9c244715d219aa7dbc1f9db42814137904e81f25fb014f91d5db4d46e: reveal, Token-safe cover and attack restriction work; counters untested; face-preserving Attack FAILED. Corrected next batch includes only pending paths.

| Next five-card batch | `4878ee29beb4473dae54c6c0b6e3bef3a3b0e82a4dee50b993cd6a368635d1f0` | Face-mask fix, single counters, banish/owner Hand/Deck bottom movement paths; host/PSP/30-anchor audit pass; live pending |

| Extended seven-card batch | `f0a24201de754f747918acd3f4f27d70b0e5d9ec0d14634266165c94c910e2e5` | Adds field send-to-GY without destruction and ordinary own-GY Special Summon; all host/PSP/original off-field audit pass; live pending |

User report for seven-card artifactf0a24201de754f747918acd3f4f27d70b0e5d9ec0d14634266165c94c910e2e5: GY summon, field Hand, banish destination, non-destruction GY destination, counters confirmed; Dian battle change confirmed with invalid Attack targets; Deck-bottom appears top and remains unresolved. Owner-versus-controller, destruction protection, full-field and other negative cases not separately inferred.

| More primitive procedures and corrective probes | `671c14fa9f7d92e386b070a0e2377507185a3d590cca3eecb1a622ac50c32d4f` | Host/PSP pass; Release/draw, Banished Hand, Deck/Banished summon; bottom order diagnostic unresolved; all new artifact live pending |

User confirms all seven more-primitives paths on671c14fa9f7d92e386b070a0e2377507185a3d590cca3eecb1a622ac50c32d4f, including bottom Deck and pure banish without destruction animation. Special protection/owner-versus-controller/negative and second-duel cases are not separately inferred. Destruction+banishment is now an explicit flags2 adapter, distinct from pure flags0 banishment.

| Field operations seven-card batch | `3a1238af7633c2ffbf2eec74c4cf41a003cd3fcaef02047bd2bec3f9d455e8a1` | Field-set destruction/GY, owner Hand, destruction/Banished, shuffle, face-up Defense, Deck top, Hand summon; host/PSP/15-anchor audit pass; live pending |

User confirms all seven field-operations card effects on3a1238af7633c2ffbf2eec74c4cf41a003cd3fcaef02047bd2bec3f9d455e8a1. Specific protection, control-versus-owner, random-order logs and negative cases are not separately inferred.

| One ST filter test and exact2 selection | `921c1b32e2805a7bd995e99a1db6ceffe30ffd00a2d5e58f13bcf9166431a01b` | Host scope/gates and PSP build pass; original selector ABI inspected; native phase/UI persistence LIVE PENDING |

| Seven advanced selection/relation/quota probes | `d1b4233d9807035a1c82f813485c09963b881c2b8019a3502358a703529ff346` | One ST filter; exact2/upTo2; Equipment retarget/remove; two quota scopes. Host/PSP/original selector audit pass; native UI, relations and quotas reset LIVE PENDING |

User report2026-10-15 for advanced artifactd1b4233d9807035a1c82f813485c09963b881c2b8019a3502358a703529ff346: ST filter, exact2, upTo2, retarget with unique Equipment, detach/removal of bonus (source remains unassigned) and CardID quota work. Hinotama identity quota remains unresolved pending whether a separate second copy was blocked. Multi-source choice and proper Unequip lifecycle remain unsupported by these probes.

Clarification2026-10-15: Hinotama test used the SAME recovered card; it remained blocked as intended. Distinct-copy availability and second-duel reset still require confirmation; no cross-copy quota failure is established.


## New restriction/turn/Hand bundle — 2026-10-15

The user accepts the previous selection/Equipment/quota bundle as behaving as expected. This supersedes the pending clarification above on the reported scenario; no separate quota logs supplied.

New PRX `98c4546ad63911958f535f35bacf5469b2c29680c554f519579dce9e80a7dc27`, profile `restrictions_turn_probe`: five temporary native legality gates (manual position, Release, effect destruction mode1, control transfer, targeting), per-turn quota by controller/CardID, selected Hand-to-GY dispatch. Host suite, 41 original anchors, five assembled trampolines and full PSPDEV build PASS. **All seven new paths LIVE PENDING.** These are gate-specific restrictions, not universal immunity; Hand movement is not advertised as discard. Detailed setup/expected results: `release/restrictions_turn_live_probe/TEST.md`.


## Piano operativo aggiornato

La roadmap ordinata, l'inventario delle lacune, le regole dei bundle da sette
carte e il requisito autonomo degli effetti a scelta 1 di N sono formalizzati
in `ALL_CARD_SDK_PLAN.md`, sezione «Piano operativo concordato — 15 ottobre 2026».
Il menu modale e il suo instradamento delle quattro fasi restano non implementati;
non fanno parte del PRX restrictions_turn attualmente in attesa di test.


Conferma successiva dell’utente per PRX `98c4546ad63911958f535f35bacf5469b2c29680c554f519579dce9e80a7dc27`: tutte e sette le carte funzionano. Stato LIVE CONFIRMED sui percorsi riportati; nessun log o dettaglio indipendente per ogni sottocaso. Il successivo bundle deve coprire nuove primitive.


## Choices/Deck batch — LIVE PENDING

PRX `c69cd83289c5de2ced1523444dcf9f4b6cbbd81f9895f88bd3b8b4041a09484f`, profile `choices_deck_probe`: seven carriers4344..4350.
Added activation-time modal menu with native labels and per-context choice/mask,
first-N Deck candidate pools and native reorder callback, opponent-owned pools,
effect discard with native event1D, top-Deck mill, native control exchange and
selected Hand-to-shuffled-Deck/GY-to-Banished paths. Full host suite including
actual modal program branches, scoped restoration and prefix-before-filter
checks PASS; PSPDEV build and247 original anchors/native labels PASS.
All seven new paths require live validation; no arbitrary text, resolution-time
choice, unrestricted modal operand storage or general stacked control is claimed.
Setup/results: `release/choices_deck_live_probe/TEST.md`.


## Choices/Deck feedback and next checkpoint

User confirms Curry, Hinotama, Cura, Scintille and Dian Keto. Anima FAILS:
swap immediately reverts. Blanket «all except Anima» also accepts the bundle
otherwise, but no separate Red Medicine discard-trigger result was supplied.
The old artifactc69cd83289c5de2ced1523444dcf9f4b6cbbd81f9895f88bd3b8b4041a09484f
must retain that failure status. Its old ZIP binary is preserved.

Root cause: control reconciliationE7754/E77E0 recognizes native policy5162,
not arbitrary carrier4347; class5 record values under an unknown key are ignored.
Fixed exchange adapter uses5162; host asserts both records use that policy.
New artifact `d01ea704f6a0978c2b3b1a8976e4e36ce698f084657a5f8c024dfe41c3fe0b97`, `monster_rules_probe`: Anima fix plus native original-stat
swap, original-ATK half, second attack, Dragon type, field banish protection and
selected GY→shuffled owner Deck. Host/PSP/203-anchor audit and six assembled
trampolines PASS; **all new paths LIVE PENDING**. These are bounded native
policies; not generic arithmetic, any-N attacks/type choice, complete immunity
or stacked-control management. Setup: `release/monster_rules_live_probe/TEST.md`.


## Conferma utente — 16 ottobre 2026

Tutte e sette le carte funzionano sui percorsi riportati. Anima: con più di un
mostro proprio non si attiva (limite intenzionale del probe); con un solo mostro
funziona e permette di scegliere un mostro avversario scoperto. Non viene più
segnalato il doppio scambio. Curry: scambio statistiche fino a fine turno.
Pozione: confermata. Cura: due attacchi fino a fine turno. Dian: confermata.
Scintille: il mostro è selezionabile ma non viene rimosso dal gioco. Hinotama:
confermata. Nessun log né resoconto separato della permanenza di Anima al turno
successivo o di ogni scadenza/interazione aggiuntiva è stato fornito.

Questa conferma chiude il bundle sui casi riportati. La selezione libera di
entrambi i mostri nello scambio resta da implementare; la protezione dalla
rimozione non equivale a immunità generale agli effetti.

Artifact: `d01ea704f6a0978c2b3b1a8976e4e36ce698f084657a5f8c024dfe41c3fe0b97`, profile `monster_rules_probe`. Nessuna nuova build richiesta per registrare il risultato.


## Resolution inputs / ordered roles — 16 ottobre 2026 (LIVE PENDING)

Nuovo bundle `resolution_inputs_probe`, SHA256 `a9af9434f30d77ccbab5c68a3f4d800b1e83fa0f264aaa5de35587875322dd88`.
Sette carrier: Anima sceglie prima un proprio mostro poi quello avversario;
Dian sceglie il modo durante la risoluzione dopo costo/bersaglio; Cura dichiara
un Livello1–12; Curry lancia una moneta; Pozione lancia un dado; Scintille
scarta casualmente dalla Mano avversaria; Hinotama scambia Deck/Cimitero
di entrambi e mescola i nuovi Deck. Suite host completa, PSPDEV e audit636
ancore PASS. Nessuna nuova conferma live attribuita a questi percorsi.
Istruzioni: `release/resolution_inputs_live_probe/TEST.md`.
ABI: `research/resolution_inputs_abi.md`. Restano aperti selezione min/max,
zone miste, menu/testi/range arbitrari e le altre famiglie della roadmap.
Anima supera il limite del solo mostro proprio nel nuovo probe; il precedente
binario confermato e i suoi limiti non vengono riscritti. Nessuna ripetizione
delle prove LP/statistiche già accettate.


## Conferma utente — 16 ottobre 2026

Sul PRX `a9af9434f30d77ccbab5c68a3f4d800b1e83fa0f264aaa5de35587875322dd88`
l’utente conferma tutte e sette le carte: Anima perfetta; Dian funziona;
Cura perfetta; Curry, Pozione, Scintille e Hinotama funzionano. Per Cura
la finestra chiede di selezionare un Livello: il numero viene applicato
correttamente, ma il testo nativo è semanticamente inadatto al mill.
La primitiva validata resta una dichiarazione di Livello1–12; una finestra
per numeri generici con testo appropriato resta da sviluppare.
Non riproporre questi sette casi base senza un difetto concreto. La conferma
non certifica separatamente entrambi i rami di Dian, tutte le scadenze,
entrambi gli esiti della moneta, CPU o distribuzione statistica casuale.
Il binario resta invariato; aggiornati soltanto gli esiti e la documentazione.


## Turn rules and procedures — 16 ottobre 2026 (LIVE PENDING)

Nuovo PRX `518f2ac1303a23e032b72755eec0576802e2c0f7d1b8debfeadecaf0c5b18eab`, profilo `turn_procedures_probe`.
Sette nuove capacità: Curry perforazione per i propri mostri; Pozione
rimozione temporanea con ritorno nativo nella prossima propria Standby;
Cura protezione Waboku all'avversario per provare battaglia/danno; Anima
scarto di entrambe le Mani e pesca delle dimensioni originali; Dian creazione
di un Segna-Pecora; Scintille salto della prossima pesca normale avversaria;
Hinotama ispezione temporanea della Mano avversaria.
Suite host completa, audit1173 ancore EU e compilazione PSPDEV PASS.
Tutte le sette prove di questo preciso artifact sono LIVE PENDING.
Istruzioni: `release/turn_procedures_live_probe/TEST.md`; evidenza ABI:
`research/turn_procedures_abi.md`. Nessuna ripetizione del precedente bundle
confermato. Le durate e i ritorni restano da verificare sul nuovo binario.
Sono adapter di politiche native precise: restano aperti token arbitrari,
scheduler ritardato generico, salti di fasi arbitrari, negazioni/ammissioni
Mostro/Trappola generiche, procedure Fusione/Rituale e gli altri punti del piano.


## Bundle unico Magie/Mostri — 17 ottobre 2026 (LIVE PENDING)

Profilo `mixed_monsters_probe`, PRX `c948d45dd42f413b6bd91b17a1069b385c373ebff4199fc36aada6970c38683b`.
Include i sette programmi Magia del precedente turn_procedures, identici
nei sorgenti, più sei nuovi Mostri: Nero5649 paga2 segnalini/pesca1; Bianco5648
paga1 e sacrifica se stesso/pesca2; Insetto4507 SCOPRI applica annullamento
in Difesa; Insetto6599 al combattimento ispeziona la cima del Deck avversario;
Kozaky6420 recupera la fonte fisica dal Cimitero; Pomodoro4930 conserva il
trigger nativo facoltativo e recluta coperto in Difesa, poi mescola.
Gruppi previsti7,2,2,2; due sole alternative secondarie dei Maghi nel gruppo6
sostituiscono il requisito della vecchia ricetta dal Deck. Il ciclo di vita
del piano secondario viene dimenticato soltanto dopo unload del modulo.
Suite host completa, PSPDEV, audit817 nuove ancore+1173 precedenti PASS.
Tutti13 i percorsi di questo nuovo artifact richiedono prova live; nessuna
conferma delle vecchie build viene trasferita automaticamente.
Forza d'Attacco Goblin5145 e Jirai Gumo rimangono nativi, senza nuova prova:
rami dedicati/identificazione ancora da integrare, non registrazioni inventate.
Istruzioni: `release/mixed_monsters_live_probe/TEST.md`. ABI e limiti:
`research/mixed_monsters_abi.md`. Nessuna chiusura generale delle famiglie
trigger, annullamento, costi composti o procedure di evocazione è dedotta.


## Esiti parziali utente — 17 ottobre 2026

Artifact `c948d45dd42f413b6bd91b17a1069b385c373ebff4199fc36aada6970c38683b`:
9 percorsi confermati: Dian, Curry, Insetto Sega Elettrica, Pozione Rossa,
Scintille, Hinotama, Anima del Puro, Abile Mago Bianco e Abile Mago Nero.
Kozaky Gigante si autodistrugge e non infligge danno, ma NON torna in Mano.
Dopo Cura l'utente non riesce ad attaccare; il successivo nome «Insetto
Mangia-Uomini» è interpretato come il mostro usato per attaccare, in risposta
alla domanda precedente. Non è una conferma della prova di annullamento.
Restano senza esito esplicito Insetto Mangia-Uomini e Pomodoro Mistico.
Non è ancora distinto se Cura impedisca Battle Phase o il comando Attacca,
né sono noti posizione del mostro, turno di posizionamento o attacchi già fatti.
Nessuna causa tecnica viene dedotta prima dell'analisi; niente nuovi test
richiesti sui nove casi positivi senza un difetto concreto. Durate, negativi,
log secondari e secondo duello non riportati restano separati.
PRX invariato; questo checkpoint registra soltanto il feedback.


## Extended mixed checkpoint — 2026-10-17

| New representative capability | Probe | Evidence |
|---|---|---|
| Exact top-Deck activation cost | Dian Keto4348 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Selected Deck face-down banish + yield/shuffle | Hinotama4350 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Physical source GY return, split serial repair | Kozaky6420 | HOST512 serials PASS; LIVE PENDING |
| Hand Level reduction native5575 | Curry4344 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Battle Phase admission denial native5616 | Pozione4345 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Attack declaration denial native6278 | Cura4346 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Global Spell/Trap activation/Set lock native5127 | Anima4347 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Both players S/T/Field batch return | Scintille4349 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Both players S/T/Field batch destruction at Flip | Insetto4507 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Attribute choice and physical source layer | Mago Nero5649 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Exact Level on selected Hand serial | Mago Bianco5648 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Selected Fusion Deck physical card to GY | Sega6599 | HOST/STATIC/BUILD PASS; LIVE PENDING |
| Own Deck recruit to opponent face-up Defense | Pomodoro4930 | HOST/STATIC/BUILD PASS; LIVE PENDING |

Previous mixed_monsters user feedback is12 positive paths/Kozaky negative;
none is relabeled as live validation of these new programs. No further LP
amount tests. See research/extended_mixed_abi.md for exact native-policy bounds.


## Expansion Two — 18 ottobre 2026, LIVE PENDING

Feedback su29b14acf:10 percorsi positivi (Hinotama, Kozaky, Curry, Pozione,
Cura, Anima, Nero, Bianco, Sega, Pomodoro);3 difetti: Dian bandisce invece di
inviare al Cimitero; Scintille non ritorna S/T; Mangia-Uomini non distrugge S/T.
Cause dimostrate: BEFF4 forza destinazione15, non un flag di costo; il getter
usato per i batch legge solo zone Mostri. Corretto mill con BEFEC e preflight
D87B8 per le tre carte; banish-top preservato con nome esplicito. Getter nuovo
per zone0..10; vecchio getter Monster-only invariato. Test collega reader e
batch reali, evitando il mock che nascondeva il difetto.

Richiesta confermata: stesse13 carte, effetti nuovi (non nuovi ID).
Profilo expansion_two_probe, PRX SHA256
949ca8cc14478d87ed01f30715b76f3e22b72e0f3ca87ab977e6d4ec2f353bf1.
Dian/Scintille/Insetto4507 conservano i test corretti; gli altri10 slot cambiano
payload: Curry Fusion Deck summon senza materiali/non proper-Fusion; Pozione
blocco nome Magia proprio per duello; Cura3 Segna-Ojama avversari; Anima
nome dichiarato→ricerca Deck; Hinotama Hand banish coperto; Kozaky fonteGY→
resurrezione coperta; Nero ritorno proprietari; Bianco attacco diretto400;
Sega limite Mano7; Pomodoro Set Magia non-Terreno dal Deck.

Suite host completa, audit726 ancore e PSPDEV PASS. Tutti13 i nuovi percorsi
LIVE PENDING; nessuna chiusura generale delle famiglie, nessuna certificazione
di eventi costo/effetto, UI/CPU o scadenze non riportate dall'utente.
Istruzioni release/expansion_two_live_probe/TEST.md; evidenza
research/expansion_two_abi.md. Il precedente PRX rimane invariato, con i10
positivi e3 fallimenti annotati nel manifest e nelle istruzioni storiche.
Non riproporre i10 payload precedenti; Goblin/Jirai rimangono nativi.


## Custom compositions — 18 ottobre 2026, LIVE PENDING

User steering: mantenere gli stessi13 ID; non copiare effetti native classici.
Nuovo profilo custom_composition_probe; SHA256 PRX
0b3a5a5dcdc8dd5065327257be2435c0158a5a3c5352190203c60a30c2b14808.
Tre correzioni4348/4349/4507 conservate byte-per-byte nei programmi; altri10
slot sostituiti da composizioni custom: Token batch parametrico (base Sheep,
effective1100/700, quantità2, proprio Attacco), movimenti confermati per seriale
con seguito condizionale, recupero fonteGY→Hand→SS coperta, dado e branch sulla
stessa Fusione, dichiarazione nome+conteggio GY+mill avversario, formule area
snapshot su Mano/GY, costo segnalini1..3 con quantità pagata conservata,
stato Difesa della fonte dopo battaglia+mill calcolato, Set Deck Spell con
conferma fisica+bonus area calcolato. Nessun payload nativo fisso riutilizzato
come nuovo test sui10 slot. Le vecchie API native ristrette restano disponibili.

Suite host, due configurazioni Token con destinatari/posizioni/statistiche
diversi, actual White cost/resolve/secondary e API backend PASS; audit nativi
1173+726 (sovrapposizione possibile) e PSPDEV PASS. Tutti13 percorsi LIVE
PENDING. Expansion Two non testato viene superato da questo pacchetto.
Dettagli release/custom_composition_live_probe/TEST.md e
research/custom_composition_design.md. Token nome/race/Attributo non arbitrari;
formule snapshot non aure continue; menu2-su3 e scheduler/durate arbitrarie
non aggiunti. Osservare la destinazione non equivale a una ricevuta universale
di successo dell'effetto. Nessuna dichiarazione di completezza SDK.


## Feedback live custom_composition — 2026-10-18

PRX SHA256 0b3a5a5dcdc8dd5065327257be2435c0158a5a3c5352190203c60a30c2b14808.
Utente conferma i percorsi Dian, Scintille, Mangia-Uomini, Hinotama, Pozione,
Kozaky, Curry, Anima, Nero, Bianco e Sega. Cura crea due Token ma coperti in
Difesa e0/0, anziché scoperti Attacco1100/700. Pomodoro esegue il Set ma
non applica il bonus. Non promuovere questi ultimi due come riusciti.
Causa Cura: wrapper passava219D8(dest,descriptor,!attack,1,1), invertendo
faceUp e battlePosition. Corretta chiamata a(1,!attack,1); host stub precedente
aveva gli stessi nomi invertiti e quindi non intercettava il difetto.
Pomodoro richiede diagnosi del seguito condizionale, non del solo Set.


## Field algorithms — 18 ottobre2026, LIVE PENDING

Profilo field_algorithms_probe, PRX SHA256 7c564ffacd2a82c903d0e8db4d4087847cd5c3aa4a98b0a5d341c834a833bb39.
Stesse13 carte:11 payload nuovi dopo i relativi esiti positivi del precedente
custom_composition; Cura con ABI faceUp/battlePosition corretta e Pomodoro
con Set→shuffle→controllo arrivo→bonus. Causa originale Pomodoro non dimostrata:
probe strumentato, non correzione runtime certificata. Nessun test LP.
Nuove operazioni riusabili: raccolta snapshot Monster Zone, riduzioni min/max
con tutti i pari merito, somma proprietà BASE con controllo overflow,
convergenza Mano limitata con target congelato e controllo di avanzamento,
rimescolamento Mano con seguito solo dopo arrivo fisico nel Deck, recupero
fonte confermato con trasformazione posizione dell'armata.
Si tratta di query/composizioni sopra backends nativi, non11 nuove famiglie
di eventi né completezza generica del motore. Valori stampati, non statistiche
effettive; istantanee, non aure.
Suite host completa PASS (inclusi5 programmi carta reali collegati agli
algoritmi reali), audit1173+726 e buildPSPDEV PASS.
Pacchetto release/TF1Effects_FIELD_ALGORITHMS_LIVE_PROBE.zip; tabella completa
release/field_algorithms_live_probe/TEST.md; ricerca research/field_algorithms_design.md.
Tutti13 i percorsi del nuovo PRX restano da provare nel gioco.


## Backend expansion — 18 ottobre2026, LIVE PENDING

Il precedente FIELD_ALGORITHMS è stato rifiutato dall'utente per lo scope:
compilato/host-tested, MAI confermato live. Non riproporlo come lavoro completato.
Nuovo bundle unico13 carte: Cura4346 e Pomodoro4930 conservati come casi aperti;
altri11 slot = nuove operazioni backend, non filtri/valori/composizioni:
5 trasformazioni del livello corrente(SET ATK/DEF, HALF/DOUBLE ATK, HALF DEF),
5 protocolli di battaglia(protezione individuale distruzione; attacco ogni
mostro con storia; numero da Equip vivi; numero da copie del destinatario GY;
limite parametrico attacchi ai mostri con alternativa diretto), scelta K
opzioni DISTINTE su N con maschere che disabilitano le scelte già fatte.
Tre famiglie API con11 capacità semantiche: non11 famiglie complete né SDK100%.
Nessun installer passivo automatico R613: solo record temporanei espliciti.
15 bridge runtime con ownership e rilocazioni J26/HI16/LO16, preflight atomico.
Suite host, esecuzione simulata15 bridge, C relocation reale, MIPS statistico
assemblato e regressione additiva PASS; audit421/1173/726; buildPSPDEV PASS.
Profilo backend_expansion_probe, SHA256 PRX 5252707f35f50ca379a28cb927be4ef76992eaaf8452040521cfcab3c76783e7.
Tutti13 percorsi LIVE PENDING. Pomodoro rimane strumentato: causa non provata.
Tabella release/backend_expansion_live_probe/TEST.md; pacchetto
release/TF1Effects_BACKEND_EXPANSION_LIVE_PROBE.zip; ricerca
research/advanced_backend_design.md. Etichette UI native prese in prestito,
non testi custom; combinazioni con multiattacchi intrinseci o sovrapposti OPEN.
Materiali Fusion/Ritual, ammissioni eventi/finestre, sostituzioni e durate
arbitrarie restano aperti. Nessuna dichiarazione di copertura universale.
