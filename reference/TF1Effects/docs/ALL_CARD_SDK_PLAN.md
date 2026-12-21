# All-card SDK — scope authorized by user

> **Stato corrente — 18 ottobre2026:** [registro unico](COVERAGE_REGISTER.md),
> [lacune](REMAINING_EFFECTS.md), [bundle corrente](CURRENT_TEST_BATCH.md).
> La fonte degli stati è [coverage/registry.json](../coverage/registry.json).
> I checkpoint e le diciture PENDING sottostanti sono storici: non prevalgono sulle conferme successive.


The user's new request supersedes the previous Spell-only scope. Target remains
TF1 EU ULES00600, native engine and external plugin. No remote repository.
“Arbitrary” means expressions supported exactly by verified native adapters;
unknown mechanics must remain explicitly unsupported, never approximated.
The four public phases remain the authoring contract; event and lifetime
metadata must be declarative and raw slots/offsets remain backend-private.

## Completion criteria

- Existing Monster, Spell and Trap effect-bearing IDs can be registered using
  their original main groups, including multiple groups and secondary policies.
- Trigger/chain admission, costs, selections, resolution and persistent source
  lifetime have native adapters with precise evidence and negative cases.
- A per-card/family matrix identifies every unsupported path. No blanket
  completeness claim follows from a count of registrations or one runtime test.
- Full coverage requires reproducible PSPDEV builds and live validation of
  representative native paths and regression controls, supplied by the user.
- The supplied effect map is not the complete static card database; absent
  IDs and missing card kinds require original binary/data evidence.

## Correzione inventario — 18 ottobre2026

Non rimettere nella lista delle primitive mancanti cambio Attributo della fonte,
Tipo Drago, bonus ATK/DEF, scambio statistiche originali, metà ATK originale,
livello esatto/riduzione livelli in Mano: l'utente li ha già confermati.
L'audit con carrier/hash è in ALL_CARD_COVERAGE_MATRIX.md. Una limitazione di
parametri o destinatari non rende di nuovo assente un'intera famiglia provata.
SET/HALF/DOUBLE del livello corrente sono nuove operazioni della famiglia
statistica, non nuove famiglie da contare separatamente.

## Work order

Current family gaps and exact live/pending cases are tracked in
`ALL_CARD_COVERAGE_MATRIX.md`. The per-card static inventory remains
`research/all_card_registration_inventory.json`; its semantic coverage is
unassessed and must not be inferred from registration counts.
The original primary-table audit in `research/primary_binary_audit.json` now
verifies all 1610 registrations and 4231 callback relocations against the EU
module, including exact agreement with the effect-map projection. This closes
the static registration identity gap, not activation/semantic coverage.

1. Preserve runtime-tested baseline in local Git (done).
2. Inventory all mapped kinds/groups/secondary callbacks and unknown records.
3. Generalize four-phase registration with explicit original-group validation;
   keep the Spell API compatible and reject ambiguous routing by default.
4. Add multiple main-group registration with per-context programs and safe
   vanilla fallback, including meaningful host tests for duplicate routing.
5. Recover and integrate secondary policies, first preserving native semantics.
6. Validate remaining existing selection/summon profiles in focused live probes.
7. Implement event admission and Quick-Play/Trap/monster timing from research.
8. Integrate persistent records, equip/union/field lifecycle and stat consumers;
   do not resurrect invalidated R6.13 automatic installation.
9. Add procedures, cardinality, asynchronous sequencing, negation/replacement,
   combat and immunity using the historical evidence ledger and new audits.
10. Differential native validation and full per-family/per-card coverage review.

Keep prior working plugin installed until a focused replacement is prepared
for a specific user test. Live reports apply to exact PRX hashes only.


## Piano operativo concordato — 15 ottobre 2026

Obiettivo: una libreria per gli effetti delle carte esistenti di TF1 EU,
con quattro fasi pubbliche (conditions, cost, select, resolve) e backend
verificati. Questa roadmap non certifica copertura completa del gioco.
La revisione semantica carta per carta rimane un requisito finale.

### Checkpoint attuale: primo test da eseguire

- Commit sorgenti/pacchetto: `288efaa`.
- Profilo: `restrictions_turn_probe`.
- PRX: `release/restrictions_turn_live_probe/PSP/PLUGINS/TF1Effects/TF1Effects.prx`.
- SHA256: `98c4546ad63911958f535f35bacf5469b2c29680c554f519579dce9e80a7dc27`.
- Istruzioni: `release/restrictions_turn_live_probe/TEST.md`.
- Stato: build PSPDEV, host test, audit originale e trampoline PASS;
  tutte le sette prove successivamente confermate dall’utente sui percorsi riportati. Il precedente bundle
  selection_extensions è accettato sui percorsi riportati dall'utente.

| Carta | Capacità da verificare |
|---|---|
| Curry di Mooyan | Divieto temporaneo di cambio posizione manuale |
| Pozione Rossa | Divieto temporaneo di rilascio/tributo |
| Cura Segreta del Goblin | Protezione temporanea dalla distruzione per effetto |
| Anima del Puro | Divieto temporaneo di cambio controllo |
| Dian Keto | Protezione temporanea dal bersagliamento |
| Scintille | Pesca con quota condivisa per nome/giocatore e reset per turno |
| Hinotama | Invio della carta scelta dalla Mano al Cimitero; non prova lo scarto |

Le protezioni valgono per i gate implementati, non per ogni comando interno.
Verificare scadenza a fine turno e condizioni iniziali nelle istruzioni.
Non aggiungere al pacchetto corrente funzioni non ancora implementate.

### Ordine dei prossimi traguardi

| Fase | Risultato richiesto | Criterio di uscita |
|---|---|---|
| P0 — Stabilizzazione corrente | Raccogliere i sette risultati, correggere eventuali difetti e registrare i limiti osservati | Risultati legati all'hash, nessun difetto noto nei percorsi dichiarati |
| P1 — Scelte e selezioni | Modalità 1 di N, selezioni generiche, scelte successive e stato per singola attivazione | Scelta conservata fra callback, opzioni illegali escluse, cancellazione e attivazioni concorrenti corrette |
| P2 — Risoluzione e costi | Risultato effettivo delle operazioni, sequenze asincrone, costi composti e movimenti/scarto distinti | Distinguere dispatch da successo; dipendenze «poi»/«se lo fai» e pagamento verificati |
| P3 — Eventi e catena | Registrazione e ammissione di trigger/effetti rapidi, dati dell'evento, negazioni distinte | Esempi rappresentativi Mostro/Magia/Trappola e finestre positive/negative verificate |
| P4 — Persistenza | Stato e durate, effetti continui/Terreno/Equip/Union, aure e livelli statistici | Vita della fonte, rivalutazione e cleanup verificati; niente reintroduzione di R6.13 |
| P5 — Procedure e combattimento | Fusione/Rituale/altre evocazioni native, Segna-Mostro, attacchi e danno da combattimento | Materiali, restrizioni, eventi e procedure rappresentative verificate |
| P6 — Meccaniche residue | Sostituzioni, immunità, controllo avanzato, segnalini, casualità e modifiche alle regole | Ogni API dichiara esattamente ambito, limiti e stato di evidenza |
| P7 — Audit finale | Confronto di tutti gli effetti delle carte esistenti con le capacità della libreria | Ogni caso mappato a primitive verificate oppure esplicitamente non supportato |

L'ordine indica dipendenze e priorità; la ricerca indipendente può procedere
mentre il test live è in attesa, preservando il pacchetto già consegnato.
Nessuna scadenza o percentuale di completamento è dedotta da questa tabella.

### Requisito esplicito: scegliere 1 di N effetti

Prima integrazione disponibile nel bundle choices_deck, ancora LIVE PENDING:
menu nativo2..4 voci, scelta all'attivazione/costo, maschera delle opzioni e
scelta associata al contesto. Sono supportati testi nativi e programmi con
al massimo2 operand/cardref, riservando due celle interne. Il caso Dian Keto
instrada costo, bersaglio e risoluzione secondo la modalità. Testi liberi,
scelta durante la risoluzione, scelte multiple e storage generale rimangono
NON IMPLEMENTATI; questa integrazione non completa da sola P1.
Richiede un menu nativo con descrizioni delle modalità, disponibilità calcolata
per ogni opzione e scelta memorizzata nella singola attivazione. Ogni modalità
può avere condizioni, costi, selezioni e risoluzione propri, mantenendo le
quattro fasi pubbliche e gli offset interni al backend.

Il testo dell'effetto determina se scegliere all'attivazione oppure durante
la risoluzione. Non si può spostare arbitrariamente quel momento. Estensioni:
scegliere più modalità, vietare ripetizioni e determinarne l'ordine.

Prima dell'implementazione servono esempi nativi e audit del menu/ABI, della
persistenza della scelta e della ripresa delle callback. Poi prove per:
opzione disponibile/indisponibile, annullamento quando consentito, percorso
con costo, percorso con bersaglio, opzione senza bersaglio, negazione e
attivazioni distinte. Il menu da solo non soddisfa il requisito.

### Inventario delle lacune da mantenere

Le seguenti sono famiglie da completare, non dichiarazioni che tutte le loro
operazioni siano assenti. La matrice di copertura conserva quanto già esiste.

1. Selezioni N, gruppi da più zone, scelte dell'avversario, numeri/nomi e casualità.
2. Effetti a modalità alternative 1 di N e scelte multiple.
3. Informazioni nascoste, rivelazione, prime N carte, riordino e gruppi.
4. Movimenti fra zone non ancora generalizzati, movimenti simultanei e Fusion Deck.
5. Scarto per effetto distinto da invio e costo, anche casuale/multiplo/avversario.
6. Costi composti, rimozione di carte/segnalini, rivelazione e pagamento completo.
7. Fusione, Rituale, procedure speciali, evocazioni aggiuntive/multiple e provenienza.
8. Creazione e restrizioni dei Segna-Mostro supportati dal motore.
9. Eventi, trigger obbligatori/facoltativi, finestre rapide, attore/causa e simultaneità.
10. Negare attivazione/effetto/evocazione, negare senza distruggere e negazioni persistenti.
11. Effetti continui, Terreno, Equip/Union, scelta fra più fonti e ciclo di vita completo.
12. Impostazione/scambio/moltiplicazione ATK/DEF, livelli statistici e caratteristiche/copie.
13. Attacchi aggiuntivi/diretti/obbligati, bersagli, perforazione, danno e fine Battle Phase.
14. Protezioni ulteriori, immunità selettive e divieti su azioni/zone/numero di applicazioni.
15. Sostituzioni di distruzione, destinazione, pesca e danno, con scelta e precedenze.
16. Controllo permanente/scambiato/legato alla fonte e sovrapposizione delle politiche.
17. Durate personalizzate, operazioni ritardate, memoria e quote sui tentativi negati.
18. Tipi nativi di segnalino, distribuzione, quantità, costi ed eventi.
19. Monete/dadi, salti di fasi/turni e altre regole/condizioni di vittoria native supportabili.
20. Sequenze per attivazione, esito reale, dipendenze, successi parziali e concorrenza.

### Regole dei bundle di verifica

- Tredici carte per bundle, usando le portanti già concordate; mantenere i difetti aperti e sostituire i percorsi riusciti con capacità mancanti.
- Ciascuna prova deve verificare una capacità nuova o correggere un difetto noto.
  Non riempire gli slot con filtri equivalenti o test LP già accettati.
- Un solo caso rappresentativo per un filtro riutilizzabile, salvo difetti concreti.
- Per ogni carta: preparazione, azione, risultato atteso e limiti della verifica.
- Conservare PRX, hash, profilo, log e istruzioni; registrare le conferme live sul
  preciso artifact. Non modificare silenziosamente un pacchetto in prova.
- Test host e audit non sostituiscono PPSSPP. Un successo live non prova ogni variante.
- Backup Git locale dei checkpoint; nessuna repository remota.


### Checkpoint successivo: choices_deck

Il bundle restrictions_turn è confermato dall'utente per tutte e sette le carte
sui percorsi riportati. Il nuovo bundle contiene scelte modali, scarto per
effetto, mill, riordino delle prime carte, scambio di controllo, scelta dalla
Mano avversaria e rimozione dal Cimitero. Stato LIVE PENDING.
Istruzioni: `release/choices_deck_live_probe/TEST.md`.


### Anima fix and native monster rules

Choices/Deck feedback: all reported paths accepted except Anima, which swaps
then reverts. Fix uses the native recognized control policy5162 instead of
carrier4347. The new monster_rules batch contains that correction and six
new capabilities: original-stat swap/half, two attacks, Dragon type, banish
protection and GY→shuffled Deck. All seven new paths remain LIVE PENDING;
see `release/monster_rules_live_probe/TEST.md`. Generic stat/type policies,
N attacks and stacked control remain open. No repeat of accepted LP/selector
probes is requested; P1's unrestricted selection/storage work is still open.


### Chiusura monster_rules — 16 ottobre 2026

L'utente conferma tutte e sette le carte sui casi riportati, inclusa Anima
corretta e Scintille bersagliabile ma non rimovibile. Non riproporre questi
casi base nei prossimi bundle senza un difetto concreto. Anima mantiene il
limite intenzionale di un unico mostro proprio; resta aperta la selezione
indipendente di due ruoli fra più candidati, insieme agli altri requisiti P1.
Ulteriori interazioni, permanenze e scadenze non descritte restano distinte
dalle conferme esplicite. Il binario del bundle resta invariato.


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


### Checkpoint 2026-10-17: mixed_monsters
12/13 confermati dall'utente; Kozaky unico fallimento. Corretto il decoder
seriale della fonte fisica (512 combinazioni host). Nuove API costo mill
esatto e banish coperto dal Deck: profilo deck_cost_hidden_probe, live pending.
Non trasferire i risultati host a conferme live e non riproporre i12 positivi.


### Bundle esteso su tutte le13 carte — 2026-10-17

Profilo extended_mixed_probe: Kozaky corretto + i2 nuovi Deck probe ancora
non provati, più10 capacità nuove sugli altri10 slot. Riferimento operativo:
release/extended_mixed_live_probe/TEST.md; evidenza research/extended_mixed_abi.md.
Native turn policies, batch S/T return/destruction, Attribute UI/source layer,
Hand serial Level, Fusion Deck movement e actual-destination recruiter sono
implementati e host/static/build PASS, tutti LIVE PENDING. Le quattro fasi
pubbliche restano conditions/cost/select/resolve. Scelte/persistenza/evocazioni
arbitrarie non sono dichiarate complete da questi adapter mirati.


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
