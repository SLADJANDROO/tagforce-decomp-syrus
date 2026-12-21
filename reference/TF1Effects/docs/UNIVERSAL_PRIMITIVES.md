# Primitive universali: catalogo operativo

> Generato da `coverage/primitives.json`; perimetro `TF1-universal-v1`.

**50 primitive censite: 10 assenti, 30 da completare, 10 disponibili nel contratto dichiarato.**
Restano **40 voci da chiudere** nell’implementazione: non sono 40 primitive interamente assenti.

Primitive operative riutilizzabili per gli effetti TF1 EU; catalogo di lavoro finito, non prova di enumerazione esaustiva del motore.

Il numero conta contratti operativi, non carte, effetti originali, callback o test. Pescare 1 e pescare 3 sono una sola primitiva `draw(N, giocatore)`. Una composizione di operazioni non aggiunge una nuova primitiva per ogni carta.

**Implementazione e verifica nel gioco sono due assi separati.** Una prova riuscita su un ramo non chiude tutte le estensioni del contratto; un contratto disponibile non implica una conferma live. Per esempio il danno da effetto ha verifiche locali, senza conferma live attribuita. Le evidenze e i loro limiti restano nel [registro storico](COVERAGE_REGISTER.md).

## Regole di conteggio

- Quantità, giocatore, filtro, nome della carta portante e combinazioni di primitive NON creano nuove primitive.
- Una primitiva è un contratto operativo con parametri. Differenze di semantica/evento possono richiedere primitive distinte: spostare, scartare e distruggere non sono equivalenti.
- Attributo/Tipo/Livello/nome sono parametri di change_characteristic; gli ambiti ancora non supportati sono completamenti della stessa primitiva.
- SET ATK/DEF è stat_set; metà/doppio e ATK/DEF sono parametri di stat_scale; le formule per il numero di attacchi sono parametri di attack_allowance.
- PRESENT significa backend riutilizzabile entro il contratto dichiarato, non tutti i casi limite provati. Validazione live separata dall’implementazione.
- PARTIAL significa primitiva già esistente con estensioni di codice mancanti; non è assente e non va ritestata da zero.
- ABSENT significa nessun adapter autonomo per il contratto; il comportamento può esistere nel gioco vanilla.
- Totali riferiti solo alla versione di questo perimetro; modificare il perimetro richiede una nuova versione e una motivazione.

## Contratti

| ID | Primitiva | Implementazione | Parametri |
|---|---|---|---|
| [draw](#draw) | Pescare | Disponibile nel contratto dichiarato | N, giocatore |
| [shuffle](#shuffle) | Mescolare il Deck | Disponibile nel contratto dichiarato | giocatore |
| [move](#move) | Spostare carte fra zone | Esistente, da completare | carte, zona origine, zona destinazione, cima/fondo/mescola, visibilità |
| [destroy](#destroy) | Distruggere | Disponibile nel contratto dichiarato | carte, destinazione consentita |
| [discard](#discard) | Scartare | Disponibile nel contratto dichiarato | carte/quantità, giocatore, selezione/casuale |
| [release](#release) | Rilasciare / tributare | Esistente, da completare | carte, causa costo/effetto |
| [special_summon](#special_summon) | Evocare Specialmente | Esistente, da completare | carte, origine, destinatario, posizione, profilo di autorizzazione |
| [normal_summon](#normal_summon) | Evocare Normalmente per effetto | Esistente, da completare | mostro, materiali/tributi, permesso aggiuntivo |
| [fusion_summon](#fusion_summon) | Evocare per Fusione con materiali | Assente | ricetta, materiali, mostro Fusione |
| [ritual_summon](#ritual_summon) | Evocare tramite Rituale | Assente | mostro, materiali, requisito livelli |
| [create_token](#create_token) | Creare Segnamostro | Esistente, da completare | N, destinatario, posizione, ATK/DEF, Tipo/Attributo/nome |
| [set_spell_trap](#set_spell_trap) | Settare Magie/Trappole per effetto | Esistente, da completare | carta, origine, zona destinazione |
| [change_control](#change_control) | Cambiare / scambiare controllo | Esistente, da completare | carte, controllore, durata, politica di ripristino |
| [change_position](#change_position) | Cambiare posizione e stato scoperto/coperto | Disponibile nel contratto dichiarato | mostro, Attacco/Difesa, scoperto/coperto, causa |
| [stat_add](#stat_add) | Aggiungere / sottrarre ATK e DEF | Disponibile nel contratto dichiarato | bersagli, ATK/DEF/entrambi, delta, durata supportata |
| [stat_set](#stat_set) | Impostare statistiche | Esistente, da completare | bersaglio, ATK/DEF, valore, livello originale/corrente, durata |
| [stat_scale](#stat_scale) | Moltiplicare / dividere statistiche | Esistente, da completare | bersaglio, ATK/DEF, fattore, livello originale/corrente, arrotondamento |
| [stat_swap](#stat_swap) | Scambiare ATK e DEF | Esistente, da completare | bersaglio, livello originale/corrente, durata |
| [change_characteristic](#change_characteristic) | Cambiare caratteristiche della carta | Esistente, da completare | bersaglio, proprietà Tipo/Attributo/Livello/nome, valore, durata |
| [copy_effect](#copy_effect) | Copiare / sostituire effetti | Assente | fonte, destinatario, effetti, durata |
| [negate_effect](#negate_effect) | Annullare attivazioni / effetti | Esistente, da completare | contesto/bersaglio, tipo di negazione, durata |
| [negate_summon](#negate_summon) | Annullare un’evocazione | Assente | procedura, finestra, destinazione |
| [cancel_attack](#cancel_attack) | Annullare un attacco in corso | Assente | attacco, gestione Battle Phase |
| [redirect_attack](#redirect_attack) | Cambiare il bersaglio di un attacco | Assente | attacco, nuovo bersaglio |
| [restrict_action](#restrict_action) | Consentire / vietare azioni | Esistente, da completare | azione, soggetti, durata, condizione |
| [protect_destruction](#protect_destruction) | Impedire la distruzione | Esistente, da completare | carte, causa battaglia/effetto, fonte, durata |
| [effect_immunity](#effect_immunity) | Rendere immuni agli effetti | Assente | destinatari, fonti, durata |
| [gain_lp](#gain_lp) | Guadagnare LP | Disponibile nel contratto dichiarato | giocatore, quantità |
| [deal_effect_damage](#deal_effect_damage) | Infliggere danno da effetto | Disponibile nel contratto dichiarato | giocatore, quantità, fonte |
| [modify_battle_damage](#modify_battle_damage) | Modificare il danno di battaglia | Assente | battaglia, operazione/fattore, destinatario |
| [modify_counters](#modify_counters) | Modificare segnalini | Esistente, da completare | carta, tipo/canale, delta/quantità |
| [attack_allowance](#attack_allowance) | Definire gli attacchi consentiti | Esistente, da completare | attaccante, N/formula, bersagli ammessi, ripetizioni, durata |
| [piercing](#piercing) | Applicare perforazione | Esistente, da completare | soggetti, durata |
| [inspect_cards](#inspect_cards) | Mostrare / ispezionare carte | Esistente, da completare | carte/zona, osservatore, durata visibilità |
| [reorder_cards](#reorder_cards) | Riordinare carte note nel Deck | Disponibile nel contratto dichiarato | giocatore, N, ordine |
| [random_result](#random_result) | Ottenere un risultato casuale nativo | Disponibile nel contratto dichiarato | moneta/dado, giocatore |
| [declare_value](#declare_value) | Dichiarare un valore / nome | Esistente, da completare | dominio, valori ammessi, giocatore, testo |
| [select_cards](#select_cards) | Selezionare carte / bersagli | Esistente, da completare | zone, filtro, min/max, ruoli, giocatore che sceglie |
| [choose_modes](#choose_modes) | Scegliere effetti da una lista | Esistente, da completare | N, K, ripetizioni, ordine, momento, etichette |
| [read_state](#read_state) | Leggere stato e caratteristiche del duello | Esistente, da completare | soggetto, proprietà, zona, livello originale/corrente |
| [continuous_rule](#continuous_rule) | Applicare una regola / formula continua | Esistente, da completare | fonte, destinatari, formula/regola, lifetime |
| [schedule](#schedule) | Programmare un’operazione futura | Esistente, da completare | operazione, scadenza, soggetti, condizioni |
| [register_trigger](#register_trigger) | Registrare un effetto reattivo | Esistente, da completare | evento, fonte, finestra, condizione, facoltativo/obbligatorio |
| [replace_operation](#replace_operation) | Sostituire un’operazione | Assente | operazione originale, sostituzione, priorità, facoltativo |
| [usage_limit](#usage_limit) | Applicare un limite di utilizzo | Esistente, da completare | soggetto nome/copia/giocatore, N, finestra di reset, punto di consumo |
| [pay_cost](#pay_cost) | Pagare un costo | Esistente, da completare | componenti, quantità, soggetti, modalità pagamento |
| [skip_phase_turn](#skip_phase_turn) | Saltare fasi / turni | Esistente, da completare | giocatore, fase/turno, quando, numero di applicazioni |
| [end_duel](#end_duel) | Terminare il duello per effetto | Assente | esito, giocatore, condizione |
| [equip](#equip) | Equipaggiare / riassegnare / dis-equipaggiare | Esistente, da completare | fonte, destinatario, tipo relazione, operazione |
| [sequence](#sequence) | Comporre operazioni con esiti e memoria | Esistente, da completare | passi, dipendenze, memoria, esiti |

## Bundle corrente: conteggio normalizzato

Le 13 carte esercitano **11 primitive distinte**. 11 percorsi verificano estensioni implementate; 2 mantengono difetti aperti. Il numero di slot non è il numero di primitive introdotte da zero.

| Carta portante | Primitiva |
|---|---|
| 4344 | `change_characteristic` |
| 4345 | `select_cards` |
| 4346 | `set_spell_trap` |
| 4347 | `choose_modes` |
| 4348 | `normal_summon` |
| 4349 | `piercing` |
| 4350 | `pay_cost` |
| 4507 | `select_cards` |
| 4930 | `attack_allowance` |
| 5648 | `equip` |
| 5649 | `continuous_rule` |
| 6420 | `attack_allowance` |
| 6599 | `sequence` |

[Risultati attesi del bundle](CURRENT_TEST_BATCH.md). Nessuna ricompilazione causata dal catalogo.

<a id="draw"></a>
### Pescare (`draw`)

**Disponibile nel contratto dichiarato**. Pescare N carte per un giocatore usando il motore nativo.

**Disponibile:** Pesca parametrica; quantità e giocatore non creano nuove primitive.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h)

**Evidenze / requisiti collegati:** `source_counter_cost`, `redraw_both_hands`

<a id="shuffle"></a>
### Mescolare il Deck (`shuffle`)

**Disponibile nel contratto dichiarato**. Mescolare il Deck del giocatore senza cambiarne il contenuto.

**Disponibile:** Adapter nativo disponibile.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_field_set.h](../include/tf1_field_set.h)

**Evidenze / requisiti collegati:** `deck_shuffle`

<a id="move"></a>
### Spostare carte fra zone (`move`)

**Esistente, da completare**. Spostare copie fisiche mantenendone identità, proprietario e destinazione.

**Disponibile:** Molte rotte terreno/Mano/Deck/GY/Bandite/Fusion Deck già provate.

**Da implementare/completare:** Unificare le rotte ancora non esposte e gli spostamenti di gruppi; non ricontare ogni zona come una primitiva.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_deck_tools.h](../include/tf1_deck_tools.h)

**Evidenze / requisiti collegati:** `deck_to_hand`, `field_to_hand`, `field_send_gy`, `field_banish_pure`, `field_to_deck_bottom`, `field_to_deck_top`, `gy_shuffle_deck`, `banished_to_hand`, `fusion_deck_to_gy`, `deck_banish_facedown`, `opponent_hand_selected_shuffle`, `gy_selected_banish`

<a id="destroy"></a>
### Distruggere (`destroy`)

**Disponibile nel contratto dichiarato**. Distruggere le carte applicando eventi, protezioni e destinazioni native.

**Disponibile:** Distruzione individuale e a maschera, anche distruzione+banimento.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_field_set.h](../include/tf1_field_set.h)

**Evidenze / requisiti collegati:** `destroy_banish`, `monster_batch_destroy`, `spell_trap_batch_destroy`

<a id="discard"></a>
### Scartare (`discard`)

**Disponibile nel contratto dichiarato**. Scartare carte dalla Mano con semantica di scarto.

**Disponibile:** Scarto scelto, casuale e di entrambe le Mani; non semplice invio al GY.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_deck_tools.h](../include/tf1_deck_tools.h), [include/tf1_resolution_inputs.h](../include/tf1_resolution_inputs.h)

**Evidenze / requisiti collegati:** `hand_selected_discard`, `discard_random_opponent`, `redraw_both_hands`

<a id="release"></a>
### Rilasciare / tributare (`release`)

**Esistente, da completare**. Rilasciare carte come costo o operazione di risoluzione.

**Disponibile:** Rilascio come costo già disponibile; rilascio in risoluzione con maschera e contesto reale implementato. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Profili di autorizzazione per rilasci avversari e ricevute degli esiti; supporto generale oltre i release gates nativi.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_monster_tools.h](../include/tf1_monster_tools.h), [include/tf1_field_set.h](../include/tf1_field_set.h)

**Evidenze / requisiti collegati:** `release_cost`, `source_counter_release_cost`, `release_effect_group`

<a id="special_summon"></a>
### Evocare Specialmente (`special_summon`)

**Esistente, da completare**. Evocazione Speciale con autorizzazione, posizione e provenienza corrette.

**Disponibile:** Mano/Deck/GY/Bandite, coperto/scoperto, destinatario avversario e Fusion Deck in percorsi specifici.

**Da implementare/completare:** Generalizzare le combinazioni/procedure ancora non esposte e verificare provenienza e interazioni; Fusion/Ritual propri sono procedure distinte.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_deck_tools.h](../include/tf1_deck_tools.h)

**Evidenze / requisiti collegati:** `gy_special_summon`, `deck_special_summon`, `banished_special_summon`, `hand_special_summon`, `deck_recruit_facedown`, `deck_summon_opponent`, `die_fusion_branch`

<a id="normal_summon"></a>
### Evocare Normalmente per effetto (`normal_summon`)

**Esistente, da completare**. Avviare una Evocazione Normale/Posizionamento con tributi, conteggio e permessi corretti.

**Disponibile:** Procedura nativa aggiuntiva da Mano e enumerazione per serial implementate. Dian confermato nel percorso riportato dopo la correzione Normal/Set; Tributi e tutti i lifetime non automaticamente certificati.

**Da implementare/completare:** Generalizzare autorizzazioni e procedure aggiuntive; percorsi con Tributi e lifetime di evocazione da verificare.

**Fonti:** [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h), [src/tf1_authoring_protocols.c](../src/tf1_authoring_protocols.c)

**Evidenze / requisiti collegati:** `additional_normal_summon`

<a id="fusion_summon"></a>
### Evocare per Fusione con materiali (`fusion_summon`)

**Assente**. Selezionare e pagare materiali ed eseguire una vera Evocazione per Fusione.

**Disponibile:** Evocare dal Fusion Deck senza materiali non soddisfa questo contratto.

**Da implementare/completare:** Procedura completa, restrizioni e storia di evocazione.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `fusion_material_procedure`

<a id="ritual_summon"></a>
### Evocare tramite Rituale (`ritual_summon`)

**Assente**. Pagare materiali e avviare un Rituale valido.

**Disponibile:** Nessun adapter universale attuale.

**Da implementare/completare:** Procedura completa e relative autorizzazioni.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `ritual_material_procedure`

<a id="create_token"></a>
### Creare Segnamostro (`create_token`)

**Esistente, da completare**. Creare N Segnamostro con caratteristiche e posizione dichiarate.

**Disponibile:** Singola Pecora e batch parametrico due Token scoperti Attacco1100/700 confermati live; difetto posizione/statistiche chiuso.

**Da implementare/completare:** Definizione delle caratteristiche oltre la base Pecora e procedure personalizzate dei Token.

**Fonti:** [include/tf1_composition_tools.h](../include/tf1_composition_tools.h)

**Evidenze / requisiti collegati:** `single_sheep_token`, `parameterized_token_batch`, `arbitrary_token_properties`

<a id="set_spell_trap"></a>
### Settare Magie/Trappole per effetto (`set_spell_trap`)

**Esistente, da completare**. Posizionare una carta in una zona S/T applicando le regole di Set.

**Disponibile:** Set dal Deck di Magia non-Terreno osservato. Adapter Hand/Deck/GY per Magie non-Terreno e Trappole implementato; nuova prova Hand Trap.

**Da implementare/completare:** Terreno, sovrascrittura e permessi di Set/attivazione nelle combinazioni non esposte.

**Fonti:** [include/tf1_deck_tools.h](../include/tf1_deck_tools.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `set_deck_spell`, `set_selected_hand_trap`

<a id="change_control"></a>
### Cambiare / scambiare controllo (`change_control`)

**Esistente, da completare**. Trasferire il controllo con durata e ripristino definiti, incluso scambio di zone occupate.

**Disponibile:** Temporaneo e scambio provati; controllo persistente per copia classe5 implementato, live pendente. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Politiche legate alla fonte, sovrapposizioni e precedenze; lifecycle persistente con copertura/uscita dal terreno da verificare.

**Fonti:** [include/tf1_control.h](../include/tf1_control.h), [include/tf1_exchange.h](../include/tf1_exchange.h)

**Evidenze / requisiti collegati:** `control_temporary`, `exchange_selected_pair`, `stacked_control`, `control_persistent_instance`

<a id="change_position"></a>
### Cambiare posizione e stato scoperto/coperto (`change_position`)

**Disponibile nel contratto dichiarato**. Cambiare la posizione applicando i gate e gli eventi nativi.

**Disponibile:** Cambio Attacco/Difesa, copertura e scoperta disponibili; i valori non sono nuove primitive.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_position.h](../include/tf1_position.h)

**Evidenze / requisiti collegati:** `defense_to_attack`, `attack_to_defense`, `set_monster_facedown`, `reveal_monster`

<a id="stat_add"></a>
### Aggiungere / sottrarre ATK e DEF (`stat_add`)

**Disponibile nel contratto dichiarato**. Applicare una variazione numerica, distinta da impostazione o moltiplicazione.

**Disponibile:** Bonus/riduzioni, accumulo, fine turno e durata mentre scoperto già coperti.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_stats.h](../include/tf1_stats.h)

**Evidenze / requisiti collegati:** `stats_add_end_turn`, `stats_onlyface`, `stats_onlyface_repeat_stack`, `zone_count_stats`

<a id="stat_set"></a>
### Impostare statistiche (`stat_set`)

**Esistente, da completare**. Impostare ATK/DEF nel livello scelto del calcolo, senza approssimarlo con un delta.

**Disponibile:** SET del livello corrente implementato, live pendente. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Override generico del livello originale e precedenze fra più trasformazioni.

**Fonti:** [include/tf1_advanced_effects.h](../include/tf1_advanced_effects.h)

**Evidenze / requisiti collegati:** `stats_set_current_atk`, `stats_set_current_def`

<a id="stat_scale"></a>
### Moltiplicare / dividere statistiche (`stat_scale`)

**Esistente, da completare**. Applicare un fattore con livello e arrotondamento dichiarati.

**Disponibile:** Metà ATK originale provato; metà/doppio ATK corrente e metà DEF corrente implementati. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Fattore generico e doppio DEF corrente, oltre le trasformazioni attualmente esposte.

**Fonti:** [include/tf1_monster_rules.h](../include/tf1_monster_rules.h), [include/tf1_advanced_effects.h](../include/tf1_advanced_effects.h)

**Evidenze / requisiti collegati:** `stats_half_original_atk`, `stats_half_current_atk`, `stats_double_current_atk`, `stats_half_current_def`, `stats_double_current_def`

<a id="stat_swap"></a>
### Scambiare ATK e DEF (`stat_swap`)

**Esistente, da completare**. Scambiare i due valori nel livello dichiarato.

**Disponibile:** Originali già provati; scambio dei correnti implementato nel livello nativo con test assembly, live pendente. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Durate ulteriori e precedenze con altre trasformazioni non ancora esposte; non ripetere lo scambio degli originali.

**Fonti:** [include/tf1_monster_rules.h](../include/tf1_monster_rules.h), [include/tf1_advanced_effects.h](../include/tf1_advanced_effects.h)

**Evidenze / requisiti collegati:** `stats_swap_original`, `stats_swap_current`

<a id="change_characteristic"></a>
### Cambiare caratteristiche della carta (`change_characteristic`)

**Esistente, da completare**. Modificare una proprietà dichiarata senza cambiare identità fisica.

**Disponibile:** Attributo fonte, cambio Tipo (Drago) e Livelli in Mano già provati. Implementati setter FIELD di Livello1..12 e Tipo1..21 con consumer propri; backend generico Tipo non confermato live e nessun nuovo test richiesto per il solo parametro Tipo. Livello sul terreno confermato nel percorso Curry del26 ottobre; nessuna conferma aggiuntiva attribuita alle precedenze.

**Da implementare/completare:** Modifica/copia del nome, precedenze fra caratteristiche e procedure non esposte. Non ripetere Livello sul terreno base o cambio Tipo con un altro valore senza difetto concreto.

**Fonti:** [include/tf1_monster_rules.h](../include/tf1_monster_rules.h), [include/tf1_extended_tools.h](../include/tf1_extended_tools.h), [include/tf1_deck_tools.h](../include/tf1_deck_tools.h), [include/tf1_capability_extensions.h](../include/tf1_capability_extensions.h)

**Evidenze / requisiti collegati:** `source_attribute_choice`, `type_dragon`, `hand_level_exact`, `hand_levels_reduce`, `arbitrary_type`, `field_level`

<a id="copy_effect"></a>
### Copiare / sostituire effetti (`copy_effect`)

**Assente**. Copiare o sostituire il comportamento di un effetto con contesto e ammissione validi.

**Disponibile:** Nessun adapter generale; non usare contesti falsificati o semplici puntatori a callback.

**Da implementare/completare:** Copia sicura di comportamento, costi, trigger e ciclo di vita.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `name_effect_copy`

<a id="negate_effect"></a>
### Annullare attivazioni / effetti (`negate_effect`)

**Esistente, da completare**. Annullare l’attivazione o l’effetto nel contesto corretto; distruzione separata.

**Disponibile:** Risposta Contro-Trappola+destroy e negazione nativa dei mostri in Difesa provate.

**Da implementare/completare:** Negate-only, distinzione attivazione/effetto e destinatari/finestre generiche.

**Fonti:** [include/tf1_chain.h](../include/tf1_chain.h), [include/tf1_monster_tools.h](../include/tf1_monster_tools.h)

**Evidenze / requisiti collegati:** `counter_response_native`, `negate_defense_monsters`, `negate_only`

<a id="negate_summon"></a>
### Annullare un’evocazione (`negate_summon`)

**Assente**. Intercettare e annullare una procedura di evocazione nella finestra valida.

**Disponibile:** Nessun adapter generale attuale.

**Da implementare/completare:** Ammissione e operazione di annullamento dell’evocazione.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `negate_summon`

<a id="cancel_attack"></a>
### Annullare un attacco in corso (`cancel_attack`)

**Assente**. Annullare un attacco già dichiarato; distinto dal vietarne la dichiarazione.

**Disponibile:** Il blocco attacco già provato non annulla automaticamente un attacco in corso.

**Da implementare/completare:** Adapter per il contesto di attacco e la sua finestra.

**Fonti:** [include/tf1_attack.h](../include/tf1_attack.h)

**Evidenze / requisiti collegati:** Nessuna conferma live attribuita nel registro.

<a id="redirect_attack"></a>
### Cambiare il bersaglio di un attacco (`redirect_attack`)

**Assente**. Riassegnare un attacco in corso a un bersaglio legale.

**Disponibile:** Nessun adapter generale attuale.

**Da implementare/completare:** Identità dell’attacco, cambio bersaglio e rivalidazione.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** Nessuna conferma live attribuita nel registro.

<a id="restrict_action"></a>
### Consentire / vietare azioni (`restrict_action`)

**Esistente, da completare**. Applicare una restrizione di regola su giocatori o carte per una durata.

**Disponibile:** Gate posizione, rilascio, controllo, bersagliamento, banimento, attacco e lock S/T già coperti.

**Da implementare/completare:** Generalizzare le azioni/zone non esposte e le precedenze; non ripetere tutti i gate già provati.

**Fonti:** [include/tf1_restrictions.h](../include/tf1_restrictions.h), [include/tf1_extended_tools.h](../include/tf1_extended_tools.h)

**Evidenze / requisiti collegati:** `restrict_manual_position`, `restrict_release`, `restrict_control_change`, `restrict_targeting`, `restrict_field_banish`, `prevent_attack`, `prevent_player_attacks`, `lock_spell_trap_activation_set`

<a id="protect_destruction"></a>
### Impedire la distruzione (`protect_destruction`)

**Esistente, da completare**. Proteggere carte dalla distruzione secondo causa e fonte specificate.

**Disponibile:** Protezione per effetto nel gate provata; ramo individuale di battaglia implementato. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Copertura dei percorsi che bypassano i gate e interazioni non ancora esposte.

**Fonti:** [include/tf1_restrictions.h](../include/tf1_restrictions.h), [include/tf1_advanced_effects.h](../include/tf1_advanced_effects.h)

**Evidenze / requisiti collegati:** `restrict_effect_destruction`, `battle_survive_individual`, `player_battle_protection`

<a id="effect_immunity"></a>
### Rendere immuni agli effetti (`effect_immunity`)

**Assente**. Escludere applicazione di effetti in base alla fonte, senza confonderlo con non bersagliabile.

**Disponibile:** I divieti di bersaglio/distruzione non sono immunità completa.

**Da implementare/completare:** Immunità selettiva con copertura delle effettive applicazioni.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `selective_immunity`

<a id="gain_lp"></a>
### Guadagnare LP (`gain_lp`)

**Disponibile nel contratto dichiarato**. Aumentare LP tramite operazione nativa.

**Disponibile:** Percorso stabile già confermato; nessun nuovo test di quantità.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h)

**Evidenze / requisiti collegati:** `lp_gain`

<a id="deal_effect_damage"></a>
### Infliggere danno da effetto (`deal_effect_damage`)

**Disponibile nel contratto dichiarato**. Instradare danno da effetto con fonte e regole native.

**Disponibile:** Adapter nativo implementato e verificato localmente; prova live non attribuita.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_damage.h](../include/tf1_damage.h), [src/tf1_damage.c](../src/tf1_damage.c), [tests/test_damage.c](../tests/test_damage.c)

**Evidenze / requisiti collegati:** Nessuna conferma live attribuita nel registro.

<a id="modify_battle_damage"></a>
### Modificare il danno di battaglia (`modify_battle_damage`)

**Assente**. Alterare il danno della battaglia in corso indipendentemente dalla distruzione.

**Disponibile:** Esiste una protezione globale accoppiata tipo Waboku, non un adapter generale indipendente.

**Da implementare/completare:** Valore/fattore, prevenzione o deviazione nel corretto livello di calcolo.

**Fonti:** [include/tf1_player_rules.h](../include/tf1_player_rules.h)

**Evidenze / requisiti collegati:** `battle_targets_damage`

<a id="modify_counters"></a>
### Modificare segnalini (`modify_counters`)

**Esistente, da completare**. Aggiungere, rimuovere o trasferire N segnalini del tipo dichiarato.

**Disponibile:** Aggiunta/rimozione/pagamento canale nativo provati; trasferimento tra copie con preflight implementato. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Canali/tipi ulteriori e garanzie sugli esiti concorrenti; la quantità non crea nuove primitive.

**Fonti:** [include/tf1_counters.h](../include/tf1_counters.h)

**Evidenze / requisiti collegati:** `native_counter_delta`, `source_counter_cost`, `counter_channels`, `counter_transfer`

<a id="attack_allowance"></a>
### Definire gli attacchi consentiti (`attack_allowance`)

**Esistente, da completare**. Definire limite e politica dei bersagli conservando la storia nativa.

**Disponibile:** Due attacchi provato; ogni mostro, per Equip/GY e limiteN implementati. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Precedenze e composizione fra politiche, storia già iniziata e interazioni intrinseche; live nuovi rami.

**Fonti:** [include/tf1_monster_rules.h](../include/tf1_monster_rules.h), [include/tf1_advanced_effects.h](../include/tf1_advanced_effects.h)

**Evidenze / requisiti collegati:** `attack_twice`, `battle_attack_each`, `battle_attack_per_equip`, `battle_attack_per_gy_copy`, `battle_attack_cap`

<a id="piercing"></a>
### Applicare perforazione (`piercing`)

**Esistente, da completare**. Applicare il danno penetrante ai soggetti dichiarati.

**Disponibile:** Politica nativa a livello giocatore provata. Grant per singolo destinatario e consumer battle43198 confermati nel percorso Scintille riportato il26 ottobre.

**Da implementare/completare:** Generalizzazione a insiemi, composizione delle politiche e interazioni non ancora esposte; non ripetere il caso individuale già accettato.

**Fonti:** [include/tf1_player_rules.h](../include/tf1_player_rules.h), [include/tf1_capability_extensions.h](../include/tf1_capability_extensions.h)

**Evidenze / requisiti collegati:** `player_piercing`, `individual_piercing`

<a id="inspect_cards"></a>
### Mostrare / ispezionare carte (`inspect_cards`)

**Esistente, da completare**. Mostrare un insieme di carte al giocatore dichiarato e ripristinarne la visibilità.

**Disponibile:** Mano avversaria e cima Deck avversario provate.

**Da implementare/completare:** Rivelazione/ispezione generale di insiemi e visibilità persistente.

**Fonti:** [include/tf1_native_procedures.h](../include/tf1_native_procedures.h), [include/tf1_monster_tools.h](../include/tf1_monster_tools.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `inspect_opponent_hand`, `inspect_opponent_deck_top`, `public_reveal_selected`

<a id="reorder_cards"></a>
### Riordinare carte note nel Deck (`reorder_cards`)

**Disponibile nel contratto dichiarato**. Scegliere l’ordine delle prime N carte del Deck tramite UI nativa.

**Disponibile:** Riordino del prefisso disponibile nei limiti nativi1..32; le quantità non sono nuove primitive.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_deck_tools.h](../include/tf1_deck_tools.h)

**Evidenze / requisiti collegati:** `deck_reorder_top`

<a id="random_result"></a>
### Ottenere un risultato casuale nativo (`random_result`)

**Disponibile nel contratto dichiarato**. Eseguire il protocollo nativo di moneta/dado.

**Disponibile:** Moneta con previsione e dado disponibili; ripetizioni non sono nuove primitive.

**Da implementare/completare:** Nessuna estensione richiesta dal contratto attuale.

**Fonti:** [include/tf1_resolution_inputs.h](../include/tf1_resolution_inputs.h)

**Evidenze / requisiti collegati:** `coin_guess`, `die_roll`

<a id="declare_value"></a>
### Dichiarare un valore / nome (`declare_value`)

**Esistente, da completare**. Acquisire una dichiarazione in un dominio valido.

**Disponibile:** Nome carta, Livello1–12 e Attributo in procedure specifiche.

**Da implementare/completare:** Domini/intervalli e testi generici senza spostare il momento della dichiarazione.

**Fonti:** [include/tf1_resolution_inputs.h](../include/tf1_resolution_inputs.h), [include/tf1_expansion_tools.h](../include/tf1_expansion_tools.h)

**Evidenze / requisiti collegati:** `declare_level`, `name_count_mill`, `source_attribute_choice`

<a id="select_cards"></a>
### Selezionare carte / bersagli (`select_cards`)

**Esistente, da completare**. Scegliere copie fisiche con cardinalità e vincoli, rivalidate in risoluzione.

**Disponibile:** Campo, fuori campo,2 esatte/fino a2 e ruoli ordinati coperti. Percorso misto FIELD→OFFFIELD con CardRefs preservati confermato. Coppia FIELD dipendente confermata nel percorso Pozione riportato; nessuna prova negativa non descritta attribuita.

**Da implementare/completare:** Cardinalità e gruppi misti generici, scelte dell’avversario e relazioni oltre una coppia FIELD; esclusione vicoli ciechi/invalidazione in catena non descritti separatamente nel resoconto.

**Fonti:** [include/tf1_card_program.h](../include/tf1_card_program.h), [include/tf1_field_roles.h](../include/tf1_field_roles.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h), [include/tf1_dependent_selection.h](../include/tf1_dependent_selection.h)

**Evidenze / requisiti collegati:** `selection_exact_two`, `selection_up_to_two`, `spell_trap_target`, `exchange_selected_pair`, `selection_general`, `selection_field_then_offfield`, `equipment_source_selection`, `dependent_field_pair`

<a id="choose_modes"></a>
### Scegliere effetti da una lista (`choose_modes`)

**Esistente, da completare**. Scegliere K modalità su N nel momento corretto con disponibilità e stato per attivazione.

**Disponibile:** Una modalità all’attivazione/in risoluzione e K distinte provate. Esecuzione di entrambi i modi ordinati riportata, risultati numerici dei due ordini non dettagliati. Nel nuovo Anima il ramo posizione funziona; il ramo rilascio non ottiene il controllo avversario: difetto aperto.

**Da implementare/completare:** Testi custom e costi/bersagli indipendenti per ciascuna modalità.

**Fonti:** [include/tf1_modes.h](../include/tf1_modes.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `mode_activation_one`, `mode_resolution_one`, `mode_distinct_k_of_n`, `modes_custom_text_order`, `mode_ordered_choices`, `mode_independent_branches`

<a id="read_state"></a>
### Leggere stato e caratteristiche del duello (`read_state`)

**Esistente, da completare**. Interrogare stato nativo identificando copie, proprietà e conteggi.

**Disponibile:** Identità, base, conteggi, LP, posizioni e segnalini disponibili; snapshot nativo di ATK/DEF/Tipo/Attributo/Livello effettivi implementato. Percorso del bundle backend_diversified confermato dall’utente.

**Da implementare/completare:** Dati evento e proprietà effettive delle zone non ancora esposte; letture ricorsive nei provider non supportate.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_deck_tools.h](../include/tf1_deck_tools.h), [include/tf1_counters.h](../include/tf1_counters.h), [include/tf1_state.h](../include/tf1_state.h)

**Evidenze / requisiti collegati:** `read_effective_monster_state`

<a id="continuous_rule"></a>
### Applicare una regola / formula continua (`continuous_rule`)

**Esistente, da completare**. Applicare e rivalutare un contributo finché la fonte/condizione lo permette.

**Disponibile:** Provider statistico nativo e formula dinamica provati. Creazione esplicita di record classe7 con fonte custom implementata; nessuna installazione passiva automatica. Nuova riassegnazione Nero parziale: bonus DEF sugli altri funziona, auto-selezione e trasferimento completo da chiarire.

**Da implementare/completare:** Creazione/lifecycle generici per nuove Continue/Terreno/Equip/Union e tutte le classi.

**Fonti:** [include/tf1_stat_formula.h](../include/tf1_stat_formula.h), [include/tf1_stat_formula_backend.h](../include/tf1_stat_formula_backend.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `source_formula_native_provider`, `source_formula_dynamic`, `generic_source_lifecycle`, `explicit_continuous_source`, `continuous_source_reassignment`

<a id="schedule"></a>
### Programmare un’operazione futura (`schedule`)

**Esistente, da completare**. Eseguire un’operazione una volta alla scadenza dichiarata.

**Disponibile:** Ritorno nativo alla prossima propria Standby provato.

**Da implementare/completare:** Scheduler e scadenze generiche, cancellazione e memoria delle istanze.

**Fonti:** [include/tf1_native_procedures.h](../include/tf1_native_procedures.h)

**Evidenze / requisiti collegati:** `banish_next_standby`, `generic_delays`

<a id="register_trigger"></a>
### Registrare un effetto reattivo (`register_trigger`)

**Esistente, da completare**. Ammettere un effetto su evento/finestra con fonte, obbligatorietà e priorità definite.

**Disponibile:** Riutilizzo di ammissioni native per Flip/battaglia/GY/ignition.

**Da implementare/completare:** Registrazione generica e dati evento, simultaneità e nuove finestre.

**Fonti:** [include/tf1_card_program.h](../include/tf1_card_program.h), [include/tf1_chain.h](../include/tf1_chain.h), [include/tf1_secondary_registry.h](../include/tf1_secondary_registry.h)

**Evidenze / requisiti collegati:** `generic_event_admission`, `simultaneous_triggers`, `counter_response_native`

<a id="replace_operation"></a>
### Sostituire un’operazione (`replace_operation`)

**Assente**. Intercettare un’operazione e sostituirla con precedenze e scelte corrette.

**Disponibile:** Le sostituzioni vanilla sono rispettate; non possiamo ancora definirne di generiche.

**Da implementare/completare:** Sistema di sostituzioni custom per movimento/distruzione/pesca/danno.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `generic_replacements`

<a id="usage_limit"></a>
### Applicare un limite di utilizzo (`usage_limit`)

**Esistente, da completare**. Registrare e controllare una quota nel punto di consumo dichiarato.

**Disponibile:** Limiti per turno/duello, nome e copia fisica provati. Gruppi logici condivisi fra nomi differenti implementati, con namespace separato.

**Da implementare/completare:** Tentativi negati e reset ulteriori con integrazione automatica.

**Fonti:** [include/tf1_usage.h](../include/tf1_usage.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `quota_duel_name_player`, `quota_duel_physical_copy`, `quota_turn_shared`, `quota_logical_group`

<a id="pay_cost"></a>
### Pagare un costo (`pay_cost`)

**Esistente, da completare**. Verificare e pagare componenti prima della risoluzione con semantica corretta.

**Disponibile:** LP, rilascio, scarto, mill e segnalini supportati; pagamento da una carta-risorsa distinta dalla fonte implementato. Percorso del bundle backend_diversified confermato dall’utente. Preflight aggregato e report di dispatch di piani composti implementati. Hinotama con piani alternativi riferito funzionante il26 ottobre; i due rami non descritti separatamente.

**Da implementare/completare:** Altri componenti di costo e ricevute affidabili degli esiti effettivi; rollback non esposto.

**Fonti:** [include/tf1_api.h](../include/tf1_api.h), [include/tf1_monster_tools.h](../include/tf1_monster_tools.h), [include/tf1_deck_tools.h](../include/tf1_deck_tools.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `release_cost`, `source_counter_cost`, `source_counter_release_cost`, `deck_mill_exact_cost`, `generic_payment_outcomes`, `field_counter_payment`, `composite_payment_preflight`, `alternative_payment_plans`

<a id="skip_phase_turn"></a>
### Saltare fasi / turni (`skip_phase_turn`)

**Esistente, da completare**. Impedire o saltare una fase/turno nella posizione temporale dichiarata.

**Disponibile:** Politiche native salto prossima pesca e blocco Battle Phase provate.

**Da implementare/completare:** Politica generale delle altre fasi/turni e scadenze.

**Fonti:** [include/tf1_player_rules.h](../include/tf1_player_rules.h), [include/tf1_extended_tools.h](../include/tf1_extended_tools.h)

**Evidenze / requisiti collegati:** `skip_next_draw`, `prevent_battle_phase`

<a id="end_duel"></a>
### Terminare il duello per effetto (`end_duel`)

**Assente**. Dichiarare vittoria/sconfitta/pareggio nel contesto valido.

**Disponibile:** Nessun adapter generale dell’esito da effetto.

**Da implementare/completare:** Esiti/condizioni alternative native senza simulare la vittoria con LP o Deck vuoto.

**Fonti:** Adapter autonomo assente.

**Evidenze / requisiti collegati:** `native_rules_more`

<a id="equip"></a>
### Equipaggiare / riassegnare / dis-equipaggiare (`equip`)

**Esistente, da completare**. Gestire carta Equip/Union, relazione e modificatori con ciclo di vita corretto.

**Disponibile:** Relazioni e modificatori nativi, riassegnazione/rimozione già provate. Consumatori custom Equipment/Union e relazione da fonte-mostro implementati. Percorso custom Union del Bianco riferito funzionante il26 ottobre; fonte esclusa intenzionalmente dai destinatari. Non è una trasformazione completa in Union/Equip.

**Da implementare/completare:** Procedura completa, più fonti, Union e contributi custom collegati.

**Fonti:** [include/tf1_relations.h](../include/tf1_relations.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `equipment_retarget`, `equipment_detach_records`, `generic_source_lifecycle`, `equipment_formula_custom`, `union_formula_custom`

<a id="sequence"></a>
### Comporre operazioni con esiti e memoria (`sequence`)

**Esistente, da completare**. Riprendere una sequenza per attivazione rispettando condizioni «poi/se lo fai» e identità fisiche.

**Disponibile:** Sequenze specifiche con identità osservata provate; Set→mescola→riscontro copia→bonus Pomodoro confermato, difetto chiuso. Arena per invocazione e ricevute seriali riutilizzabili implementate. Ricevute FIELD e insiemi con maschera esiti parziali implementati, live pendente.

**Da implementare/completare:** Esiti generali delle operazioni, successi parziali/causalità, composizione di procedure con scratch incompatibili e capacità oltre i limiti dichiarati.

**Fonti:** [include/tf1_resolution.h](../include/tf1_resolution.h), [include/tf1_composition_tools.h](../include/tf1_composition_tools.h), [include/tf1_authoring_protocols.h](../include/tf1_authoring_protocols.h)

**Evidenze / requisiti collegati:** `observed_banish_draw`, `observed_recover_disrupt`, `observed_source_summon`, `observed_set_count_buff`, `generic_payment_outcomes`, `invocation_physical_receipts`, `receipt_set_conjunction`
