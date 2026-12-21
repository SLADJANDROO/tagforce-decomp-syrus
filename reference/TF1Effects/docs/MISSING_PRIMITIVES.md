# Primitive mancanti e incomplete

> Generato da `coverage/primitives.json`; perimetro `TF1-universal-v1`.

**50 primitive censite: 10 assenti, 30 da completare, 10 disponibili nel contratto dichiarato.**
Restano **40 voci da chiudere** nell’implementazione: non sono 40 primitive interamente assenti.

Primitive operative riutilizzabili per gli effetti TF1 EU; catalogo di lavoro finito, non prova di enumerazione esaustiva del motore.

Il numero conta contratti operativi, non carte, effetti originali, callback o test. Pescare 1 e pescare 3 sono una sola primitiva `draw(N, giocatore)`. Una composizione di operazioni non aggiunge una nuova primitiva per ogni carta.

**Implementazione e verifica nel gioco sono due assi separati.** Una prova riuscita su un ramo non chiude tutte le estensioni del contratto; un contratto disponibile non implica una conferma live. Per esempio il danno da effetto ha verifiche locali, senza conferma live attribuita. Le evidenze e i loro limiti restano nel [registro storico](COVERAGE_REGISTER.md).

## Assente: 10

| Primitiva | Lavoro necessario |
|---|---|
| [Evocare per Fusione con materiali](UNIVERSAL_PRIMITIVES.md#fusion_summon) | Procedura completa, restrizioni e storia di evocazione. |
| [Evocare tramite Rituale](UNIVERSAL_PRIMITIVES.md#ritual_summon) | Procedura completa e relative autorizzazioni. |
| [Copiare / sostituire effetti](UNIVERSAL_PRIMITIVES.md#copy_effect) | Copia sicura di comportamento, costi, trigger e ciclo di vita. |
| [Annullare un’evocazione](UNIVERSAL_PRIMITIVES.md#negate_summon) | Ammissione e operazione di annullamento dell’evocazione. |
| [Annullare un attacco in corso](UNIVERSAL_PRIMITIVES.md#cancel_attack) | Adapter per il contesto di attacco e la sua finestra. |
| [Cambiare il bersaglio di un attacco](UNIVERSAL_PRIMITIVES.md#redirect_attack) | Identità dell’attacco, cambio bersaglio e rivalidazione. |
| [Rendere immuni agli effetti](UNIVERSAL_PRIMITIVES.md#effect_immunity) | Immunità selettiva con copertura delle effettive applicazioni. |
| [Modificare il danno di battaglia](UNIVERSAL_PRIMITIVES.md#modify_battle_damage) | Valore/fattore, prevenzione o deviazione nel corretto livello di calcolo. |
| [Sostituire un’operazione](UNIVERSAL_PRIMITIVES.md#replace_operation) | Sistema di sostituzioni custom per movimento/distruzione/pesca/danno. |
| [Terminare il duello per effetto](UNIVERSAL_PRIMITIVES.md#end_duel) | Esiti/condizioni alternative native senza simulare la vittoria con LP o Deck vuoto. |

## Esistente, da completare: 30

| Primitiva | Lavoro necessario |
|---|---|
| [Spostare carte fra zone](UNIVERSAL_PRIMITIVES.md#move) | Unificare le rotte ancora non esposte e gli spostamenti di gruppi; non ricontare ogni zona come una primitiva. |
| [Rilasciare / tributare](UNIVERSAL_PRIMITIVES.md#release) | Profili di autorizzazione per rilasci avversari e ricevute degli esiti; supporto generale oltre i release gates nativi. |
| [Evocare Specialmente](UNIVERSAL_PRIMITIVES.md#special_summon) | Generalizzare le combinazioni/procedure ancora non esposte e verificare provenienza e interazioni; Fusion/Ritual propri sono procedure distinte. |
| [Evocare Normalmente per effetto](UNIVERSAL_PRIMITIVES.md#normal_summon) | Generalizzare autorizzazioni e procedure aggiuntive; percorsi con Tributi e lifetime di evocazione da verificare. |
| [Creare Segnamostro](UNIVERSAL_PRIMITIVES.md#create_token) | Definizione delle caratteristiche oltre la base Pecora e procedure personalizzate dei Token. |
| [Settare Magie/Trappole per effetto](UNIVERSAL_PRIMITIVES.md#set_spell_trap) | Terreno, sovrascrittura e permessi di Set/attivazione nelle combinazioni non esposte. |
| [Cambiare / scambiare controllo](UNIVERSAL_PRIMITIVES.md#change_control) | Politiche legate alla fonte, sovrapposizioni e precedenze; lifecycle persistente con copertura/uscita dal terreno da verificare. |
| [Impostare statistiche](UNIVERSAL_PRIMITIVES.md#stat_set) | Override generico del livello originale e precedenze fra più trasformazioni. |
| [Moltiplicare / dividere statistiche](UNIVERSAL_PRIMITIVES.md#stat_scale) | Fattore generico e doppio DEF corrente, oltre le trasformazioni attualmente esposte. |
| [Scambiare ATK e DEF](UNIVERSAL_PRIMITIVES.md#stat_swap) | Durate ulteriori e precedenze con altre trasformazioni non ancora esposte; non ripetere lo scambio degli originali. |
| [Cambiare caratteristiche della carta](UNIVERSAL_PRIMITIVES.md#change_characteristic) | Modifica/copia del nome, precedenze fra caratteristiche e procedure non esposte. Non ripetere Livello sul terreno base o cambio Tipo con un altro valore senza difetto concreto. |
| [Annullare attivazioni / effetti](UNIVERSAL_PRIMITIVES.md#negate_effect) | Negate-only, distinzione attivazione/effetto e destinatari/finestre generiche. |
| [Consentire / vietare azioni](UNIVERSAL_PRIMITIVES.md#restrict_action) | Generalizzare le azioni/zone non esposte e le precedenze; non ripetere tutti i gate già provati. |
| [Impedire la distruzione](UNIVERSAL_PRIMITIVES.md#protect_destruction) | Copertura dei percorsi che bypassano i gate e interazioni non ancora esposte. |
| [Modificare segnalini](UNIVERSAL_PRIMITIVES.md#modify_counters) | Canali/tipi ulteriori e garanzie sugli esiti concorrenti; la quantità non crea nuove primitive. |
| [Definire gli attacchi consentiti](UNIVERSAL_PRIMITIVES.md#attack_allowance) | Precedenze e composizione fra politiche, storia già iniziata e interazioni intrinseche; live nuovi rami. |
| [Applicare perforazione](UNIVERSAL_PRIMITIVES.md#piercing) | Generalizzazione a insiemi, composizione delle politiche e interazioni non ancora esposte; non ripetere il caso individuale già accettato. |
| [Mostrare / ispezionare carte](UNIVERSAL_PRIMITIVES.md#inspect_cards) | Rivelazione/ispezione generale di insiemi e visibilità persistente. |
| [Dichiarare un valore / nome](UNIVERSAL_PRIMITIVES.md#declare_value) | Domini/intervalli e testi generici senza spostare il momento della dichiarazione. |
| [Selezionare carte / bersagli](UNIVERSAL_PRIMITIVES.md#select_cards) | Cardinalità e gruppi misti generici, scelte dell’avversario e relazioni oltre una coppia FIELD; esclusione vicoli ciechi/invalidazione in catena non descritti separatamente nel resoconto. |
| [Scegliere effetti da una lista](UNIVERSAL_PRIMITIVES.md#choose_modes) | Testi custom e costi/bersagli indipendenti per ciascuna modalità. |
| [Leggere stato e caratteristiche del duello](UNIVERSAL_PRIMITIVES.md#read_state) | Dati evento e proprietà effettive delle zone non ancora esposte; letture ricorsive nei provider non supportate. |
| [Applicare una regola / formula continua](UNIVERSAL_PRIMITIVES.md#continuous_rule) | Creazione/lifecycle generici per nuove Continue/Terreno/Equip/Union e tutte le classi. |
| [Programmare un’operazione futura](UNIVERSAL_PRIMITIVES.md#schedule) | Scheduler e scadenze generiche, cancellazione e memoria delle istanze. |
| [Registrare un effetto reattivo](UNIVERSAL_PRIMITIVES.md#register_trigger) | Registrazione generica e dati evento, simultaneità e nuove finestre. |
| [Applicare un limite di utilizzo](UNIVERSAL_PRIMITIVES.md#usage_limit) | Tentativi negati e reset ulteriori con integrazione automatica. |
| [Pagare un costo](UNIVERSAL_PRIMITIVES.md#pay_cost) | Altri componenti di costo e ricevute affidabili degli esiti effettivi; rollback non esposto. |
| [Saltare fasi / turni](UNIVERSAL_PRIMITIVES.md#skip_phase_turn) | Politica generale delle altre fasi/turni e scadenze. |
| [Equipaggiare / riassegnare / dis-equipaggiare](UNIVERSAL_PRIMITIVES.md#equip) | Procedura completa, più fonti, Union e contributi custom collegati. |
| [Comporre operazioni con esiti e memoria](UNIVERSAL_PRIMITIVES.md#sequence) | Esiti generali delle operazioni, successi parziali/causalità, composizione di procedure con scratch incompatibili e capacità oltre i limiti dichiarati. |

Una variante di quantità/filtro o un caso già riuscito non diventa un nuovo test. I prossimi bundle devono indicare quale lacuna concreta chiudono, mantenendo solo i difetti ancora aperti.
