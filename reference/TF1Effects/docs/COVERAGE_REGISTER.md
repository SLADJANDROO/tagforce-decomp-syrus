# Registro di copertura degli effetti

> Generato da `coverage/registry.json`: modificare il registro, poi `make coverage`.

[Conteggio delle primitive universali](UNIVERSAL_PRIMITIVES.md) · [Primitive mancanti](MISSING_PRIMITIVES.md).
Questo registro conserva evidenze, varianti e requisiti: le sue righe NON sono primitive universali.
Conferma live = percorso riferito dall’utente sul relativo artifact; non prova di tutti i casi limite.
Un probe custom su una carta NON certifica l’effetto originale di quella carta.

| Stato | Voci registrate |
|---|---:|
| Provato: percorso riportato | 124 |
| Implementato, live da verificare | 10 |
| Difetto aperto / fix live da verificare | 2 |
| Requisito aperto | 21 |
| Infrastruttura verificata staticamente | 1 |

I conteggi mescolano operazioni, composizioni, infrastruttura e requisiti: **non sono una percentuale di completamento né un numero di primitive residue**.

[Bundle corrente](CURRENT_TEST_BATCH.md) · [Lacune concrete](REMAINING_EFFECTS.md) · [Regole e catalogo nativo](../coverage/README.md)

## Audit semantico

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `native_card_semantic_audit` | Analisi originale carta per carta e collegamento alle capacità | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Caratteristiche

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `type_dragon` | Trattare un mostro come Tipo Drago | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Politica nativa Tribù D: non selezione di un Tipo arbitrario. Cambio Tipo già coperto: non richiedere un nuovo test solo perché cambia il Tipo di destinazione. |
| `source_attribute_choice` | Cambiare Attributo della fonte tramite scelta nativa | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `hand_level_exact` | Impostare Livello della copia scelta in Mano | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `hand_levels_reduce` | Ridurre i livelli dei mostri in Mano tramite politica nativa | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `arbitrary_type` | Cambio Tipo arbitrario oltre la politica Drago | requirement | Implementato, live da verificare | Roadmap; nessuna prova live attribuita | Setter generico implementato/verificato localmente, senza conferma live attribuita a questo backend. Probe Guerriero RITIRATO come ridondante su richiesta utente: la capability cambio Tipo è già coperta da Drago. Non riproporre valori diversi come test nuovo. |
| `field_level` | Modifica Livello di un mostro già sul terreno | requirement | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. |
| `name_effect_copy` | Cambio/copia di nome, caratteristiche ed effetti | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Catena e negazioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `negate_only` | Negazione senza distruzione e distinzione attivazione/effetto | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `negate_summon` | Negazione delle evocazioni e relative finestre | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `counter_response_native` | Risposta Contro-Trappola con annullamento/distruzione e seguito custom | operation | Provato: percorso riportato | [counter_response_probe, e306b101](../release/counter_response_live_probe/BUILD.json) | Utente conferma il test e+500 LP dopo risoluzione; pagamento netto/distruzione e negativi non separatamente descritti. Non è negazione generica o negate-only. |
| `negate_defense_monsters` | Annullare temporaneamente effetti dei mostri in Difesa | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Politica nativa globale per mostri in Difesa; non negazione arbitraria del singolo mostro. |

## Combattimento

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `attack_twice` | Due attacchi tramite la politica nativa supportata | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `player_piercing` | Perforazione per i mostri del giocatore nel turno | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `player_battle_protection` | Protezione globale da distruzione in battaglia e danno | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `battle_survive_individual` | Protezione individuale dalla sola distruzione in battaglia | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `battle_attack_each` | Attaccare ogni mostro avversario una volta con storia bersagli | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `battle_attack_per_equip` | Attacchi aggiuntivi per Equipaggiamenti vivi | operation | Implementato, live da verificare | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Protocollo backend_expansion implementato ma mai confermato live. Ora da provare su destinatario fresco nella propria Battle Phase. HOST/STATIC/BUILD, live pendente. |
| `battle_attack_per_gy_copy` | Attacchi aggiuntivi per copie del destinatario nel GY | operation | Implementato, live da verificare | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Protocollo backend_expansion mai confermato live; copie del nome del destinatario, non della fonte. HOST/STATIC/BUILD, live pendente. |
| `battle_attack_cap` | Limite attacchi ai mostri e percorso diretto alternativo | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |
| `battle_targets_damage` | Attacchi obbligati/deviazioni e modifiche/sostituzioni del danno | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `individual_piercing` | Perforazione per singolo destinatario | operation | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. |

## Composizioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `observed_banish_draw` | Banish Mano → riscontro stessa copia → pesca | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `observed_recover_disrupt` | Recupero GY → riscontro in Mano → scarto avversario | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `observed_source_summon` | Fonte GY → Mano → Evocazione Speciale coperta | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `die_fusion_branch` | Dado con due percorsi sulla copia scelta nel Fusion Deck | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `name_count_mill` | Nome dichiarato + conteggio GY + mill calcolato | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `zone_count_stats` | Bonus area da conteggi di zone | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `paid_counter_snapshot` | Costo variabile in segnalini conservato prima della scelta | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `source_posture_followup` | Fonte in Difesa dopo battaglia → mill calcolato | composition | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Conferma del percorso custom riportato; non una ricevuta generica di successo né tutti i rami/interazioni. |
| `observed_set_count_buff` | Set dal Deck → riscontro copia → bonus DEF area | composition | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `read_effective_monster_state` | Leggere statistiche effettive di un mostro | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `invocation_physical_receipts` | Storage per invocazione e osservazione fisica generalizzata | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |

## Controllo

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `control_temporary` | Prendere temporaneamente un mostro avversario | operation | Provato: percorso riportato | [integration_probe, 5157966d](../release/integration_live_probe/BUILD.json) | Confermato trasferimento fino a fine turno; sovrapposizione di politiche esclusa. |
| `exchange_selected_pair` | Scambio controllo con scelta separata dei due mostri | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `stacked_control` | Controllo legato alla fonte e ripristino di politiche sovrapposte | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `control_persistent_instance` | Controllo persistente legato alla copia | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |

## Costi

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `release_cost` | Rilascio selezionato come costo | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `deck_mill_exact_cost` | Inviare esattamente le prime3 carte del Deck al GY come costo | operation | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Rifiuto preflight se le carte non possono raggiungere il GY; nessuna garanzia universale di pagamento atomico. |
| `generic_payment_outcomes` | Pagamento completo e ricevute affidabili per successi parziali | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `source_counter_cost` | Pagare segnalini nativi dalla fonte prima della risoluzione | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Costo fonte nel percorso riportato, non tutte le transazioni. |
| `source_counter_release_cost` | Costo composto: segnalino e rilascio della stessa fonte | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Entrambe le precondizioni controllate; non rollback universale. |
| `field_counter_payment` | Pagare segnalini da una risorsa diversa dalla fonte | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `composite_payment_preflight` | Preflight aggregato di costi composti | operation | Implementato, live da verificare | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Utente menziona i mostri avversari, destinatario previsto. Non attribuito successo completo di costi aggregati o rifiuto pagamento parziale. |
| `alternative_payment_plans` | Pagamento a piani alternativi senza mescolare risorse | composition | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. |

## Deck

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `deck_mill_effect` | Mandare le prime N carte del Deck al Cimitero per effetto | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `deck_reorder_top` | Riordinare le prime carte del Deck | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `exchange_deck_gy` | Scambio Deck/Cimitero di entrambi i giocatori | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |

## Effetti continui

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `source_formula_native_provider` | Sostituire il contributo statistico di un provider continuo nativo | operation | Provato: percorso riportato | [continuous_formula_probe, 0d508901](../release/continuous_formula_live_probe/BUILD.json) | Provider Magia Ombra4675: non equivale a lifecycle generico di nuove Continue/Terreno/Equip/Union. |
| `source_formula_dynamic` | Formula dinamica al variare dei mostri sul campo, legata alla fonte | operation | Provato: percorso riportato | [integration_probe, 5157966d](../release/integration_live_probe/BUILD.json) | Magia Ombra4675 nel percorso integration; non ogni formula o classe di record. |
| `generic_source_lifecycle` | Lifecycle e rivalutazione generici Continue/Terreno/Equip/Union | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `explicit_continuous_source` | Creazione esplicita di contributi continui legati a fonte | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |
| `continuous_source_reassignment` | Riassegnazione contributo continuo per fonte fisica | composition | Difetto aperto / fix live da verificare | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Selezionando il Nero stesso, utente riferisce nessun cambio ATK; il payload previsto è DEF, non ATK. Su un altro mostro il bonus DEF funziona. Auto-selezione e riassegnazione completa restano da chiarire: non classificati come successo totale né come difetto diagnosticato. Nessuna correzione applicata. |

## Eventi

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `generic_event_admission` | Registrare nuovi trigger/finestre rapide senza dipendere dal carrier nativo | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `simultaneous_triggers` | Eventi simultanei, ordinamento e dati attore/causa | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Evocazioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `deck_summon_opponent` | Evocare un proprio mostro del Deck sul terreno avversario | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `fusion_material_procedure` | Fusione completa con scelta materiali e corretta storia evocazione | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `ritual_material_procedure` | Rituale completo con materiali e restrizioni | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `additional_normal_summon` | Evocazione Normale aggiuntiva tramite effetto | operation | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. |
| `deck_recruit_facedown` | Trigger di distruzione in battaglia: reclutare dal Deck coperto in Difesa | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | La posizione coperta è quella prevista dal nuovo probe, non un difetto. |

## Informazioni e casualità

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `declare_level` | Dichiarare Livello1–12 tramite UI nativa | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | UI/range nativi; conferma del percorso osservato, non distribuzione casuale o ogni esito. |
| `coin_guess` | Lancio moneta con previsione nativa | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | UI/range nativi; conferma del percorso osservato, non distribuzione casuale o ogni esito. |
| `die_roll` | Lancio dado nativo | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | UI/range nativi; conferma del percorso osservato, non distribuzione casuale o ogni esito. |
| `inspect_opponent_deck_top` | Ispezionare la cima del Deck avversario nel trigger di battaglia | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Solo UI e trigger nativi supportati. |
| `public_reveal_selected` | Rivelare pubblicamente una copia fuori campo | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |

## Infrastruttura

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `registration_inventory` | Inventario statico main/secondary e registrazioni originali | infrastructure | Infrastruttura verificata staticamente | Roadmap; nessuna prova live attribuita | Audit statico delle registrazioni; non equivale a copertura semantica dei loro effetti. |

## LP

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `lp_gain` | Guadagno LP: percorso stabile, escluso da nuovi test ripetitivi | operation | Provato: percorso riportato | [release, 451d7225](../release/M1_DISCARD_DESTROY_BUILD.json) | Baseline Dian2000 LP confermata; non tutti i percorsi di danno/sostituzione. |

## Mano

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `discard_random_opponent` | Scarto casuale dalla Mano avversaria | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `redraw_both_hands` | Scartare entrambe le Mani e ripescare le quantità iniziali | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `inspect_opponent_hand` | Ispezione temporanea della Mano avversaria | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |

## Modalità

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `mode_activation_one` | Scegliere una modalità durante attivazione/costo | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Testi nativi e storage limitato; non testi custom o modalità multiple. |
| `mode_resolution_one` | Scegliere una modalità durante risoluzione | operation | Provato: percorso riportato | [resolution_inputs_probe, a9af9434](../release/resolution_inputs_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `mode_distinct_k_of_n` | Scegliere K opzioni distinte su N | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite. Testi dei menu non corretti: lacuna UI separata ancora aperta. |
| `modes_custom_text_order` | Testi custom, ordine delle modalità e costi/bersagli indipendenti | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `mode_ordered_choices` | Scelte ordinate con esecuzione nell’ordine richiesto | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermata esecuzione di entrambi i modi, prevista dal probe. Nessun risultato numerico distinto per i due ordini fornito. Testi del menu segnalati errati; UI generica resta aperta. |

## Movimenti

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `field_to_hand` | Terreno → Mano del proprietario | operation | Provato: percorso riportato | [next_primitives_probe, f0a24201](../release/next_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `field_send_gy` | Invio dal terreno al Cimitero senza distruzione | operation | Provato: percorso riportato | [next_primitives_probe, f0a24201](../release/next_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `gy_special_summon` | Evocazione Speciale dal proprio Cimitero | operation | Provato: percorso riportato | [next_primitives_probe, f0a24201](../release/next_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `field_banish_pure` | Bandire dal terreno senza distruzione | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `field_to_deck_bottom` | Terreno → fondo Deck | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `banished_to_hand` | Bandite → Mano | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `deck_special_summon` | Evocazione Speciale dal proprio Deck | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `banished_special_summon` | Evocazione Speciale dalle proprie Bandite | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `destroy_banish` | Distruzione con destinazione Bandite | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `monster_batch_destroy` | Distruzione collettiva dei mostri | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `monster_batch_hand` | Ritorno collettivo dei mostri alle Mani dei proprietari | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `deck_shuffle` | Mescolare il Deck | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `field_to_deck_top` | Terreno → cima Deck | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `hand_special_summon` | Evocazione Speciale dalla Mano | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `hand_send_gy` | Invio della carta scelta dalla Mano al Cimitero | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `gy_shuffle_deck` | Carta scelta nel GY → Deck mescolato | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `deck_banish_facedown` | Carta scelta dal Deck → Bandite coperte | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `source_gy_to_hand` | Recuperare la copia fisica della fonte dal GY in Mano | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `fusion_deck_to_gy` | Carta scelta nel Fusion Deck → GY | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `spell_trap_batch_hand` | Ritorno collettivo di S/T e Terreno alle Mani | operation | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `spell_trap_batch_destroy` | Distruzione collettiva di S/T e Terreno | operation | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `set_deck_spell` | Settare una Magia non-Terreno dal Deck | operation | Provato: percorso riportato | [custom_composition_probe, 0b3a5a5d](../release/custom_composition_live_probe/BUILD.json) | Set esplicitamente riuscito nel resoconto parziale; il bonus successivo NON è riuscito. |
| `opponent_hand_selected_shuffle` | Carta scelta dalla Mano avversaria → Deck mescolato | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Selezione avversaria supportata nel percorso scelto; non ogni scelta di gruppi. |
| `gy_selected_banish` | Bandire la carta scelta dal Cimitero | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Carta singola; non esiti di tutte le sostituzioni. |
| `hand_selected_discard` | Scarto per effetto della carta scelta dalla Mano | operation | Provato: percorso riportato | [choices_deck_probe, c69cd832](../release/choices_deck_live_probe/BUILD.json) | Accettazione globale «tutto tranne Anima»; trigger Mondo Oscuro non confermato separatamente. |
| `release_effect_group` | Rilasciare in risoluzione con contesto reale | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `set_selected_hand_trap` | Set di Magia/Trappola fuori campo nella zona S/T | operation | Implementato, live da verificare | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Adapter Hand/Deck/GY con serial e slot libero, non-Terreno; nuova prova Hand Trap e lifetime di attivazione. HOST/STATIC/BUILD, live pendente. |
| `receipt_set_conjunction` | Ricevute congiunte e riscontri parziali di più istanze | composition | Implementato, live da verificare | Roadmap; nessuna prova live attribuita | Ricevute FIELD/offfield, maschera del sottoinsieme osservato. Followup solo se tutte arrivate; non prova di causalità. |

## Posizione

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `reveal_monster` | Scoprire un mostro senza cambiare la posizione di battaglia | operation | Provato: percorso riportato | [five_primitives_probe, 46a095e9](../release/five_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `prevent_attack` | Impedire temporaneamente di attaccare | operation | Provato: percorso riportato | [five_primitives_probe, 46a095e9](../release/five_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `set_monster_facedown` | Mettere un mostro coperto con esclusione dei Token | operation | Provato: percorso riportato | [five_primitives_probe, 46a095e9](../release/five_primitives_live_probe/BUILD.json) | Il percorso coperto è accettato nei resoconti successivi; il difetto posizione di Dian di quel batch era distinto. |
| `defense_to_attack` | Difesa scoperta → Attacco scoperto con filtro corretto | operation | Provato: percorso riportato | [more_primitives_probe, 671c14fa](../release/more_primitives_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `attack_to_defense` | Attacco scoperto → Difesa scoperta | operation | Provato: percorso riportato | [field_operations_probe, 3a1238af](../release/field_operations_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |

## Quote

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `quota_duel_name_player` | Quota per nome/giocatore nella sessione di duello | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Quota consumata dal programma in risoluzione, non limite generico sui tentativi negati. |
| `quota_duel_physical_copy` | Quota per copia fisica nella sessione di duello | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Quota consumata dal programma in risoluzione, non limite generico sui tentativi negati. |
| `quota_turn_shared` | Quota condivisa per nome/giocatore con reset per turno | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `quota_logical_group` | Gruppo di utilizzo condiviso fra nomi diversi | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |

## Regole

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `native_rules_more` | Salti di fasi/turni e condizioni di vittoria ulteriori | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Relazioni Equip/Union

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `equipment_retarget` | Riassegnare una relazione Equipaggiamento esistente | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Probe con una sola fonte Equip identificata; non una procedura Equip/Union completa o selezione fra fonti multiple. |
| `equipment_detach_records` | Rimuovere relazione e modificatori della fonte Equipaggiamento | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Probe con una sola fonte Equip identificata; non una procedura Equip/Union completa o selezione fra fonti multiple. |
| `equipment_formula_custom` | Contributo custom Equip/Union con ciclo di vita nativo | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |
| `union_formula_custom` | Contributo custom Union nel consumatore classe11 | operation | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. Fonte Bianco esclusa dalla selezione: previsto dal probe; nessuna richiesta di correzione. |

## Restrizioni e protezioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `restrict_manual_position` | Divieto di cambio posizione manuale | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Gate specifico e durata del probe: non immunità universale né protezione da comandi che bypassano il gate. |
| `restrict_release` | Divieto di rilascio/tributo | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Gate specifico e durata del probe: non immunità universale né protezione da comandi che bypassano il gate. |
| `restrict_effect_destruction` | Protezione dalla distruzione per effetto nel gate supportato | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Gate specifico e durata del probe: non immunità universale né protezione da comandi che bypassano il gate. |
| `restrict_control_change` | Divieto di cambio controllo | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Gate specifico e durata del probe: non immunità universale né protezione da comandi che bypassano il gate. |
| `restrict_targeting` | Divieto di bersagliamento | operation | Provato: percorso riportato | [restrictions_turn_probe, 98c4546a](../release/restrictions_turn_live_probe/BUILD.json) | Gate specifico e durata del probe: non immunità universale né protezione da comandi che bypassano il gate. |
| `restrict_field_banish` | Protezione dal banimento nel gate di campo supportato | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `prevent_battle_phase` | Impedire la Battle Phase tramite politica nativa | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `prevent_player_attacks` | Impedire le dichiarazioni di attacco del giocatore | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `lock_spell_trap_activation_set` | Blocco nativo di attivazione/Set Magie e Trappole | operation | Provato: percorso riportato | [extended_mixed_probe, 29b14acf](../release/extended_mixed_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `selective_immunity` | Immunità selettive complete oltre i gate già coperti | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Segnalini

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `native_counter_delta` | Aggiungere/rimuovere segnalini del canale nativo | operation | Provato: percorso riportato | [next_primitives_probe, f0a24201](../release/next_primitives_live_probe/BUILD.json) | Solo canale nativo supportato; non tutti i tipi di segnalino. |
| `counter_channels` | Tipi/canali di segnalino oltre quello nativo supportato | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `counter_transfer` | Trasferire segnalini fra due copie distinte | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |

## Segnamostro

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `single_sheep_token` | Creare un Segna-Pecora nativo | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `parameterized_token_batch` | Batch di Token base Pecora con posizione/statistiche configurabili | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `arbitrary_token_properties` | Definizione di nome/Tipo/Attributo dei Token oltre la base nativa | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Selezioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `deck_to_hand` | Selezione dal Deck e aggiunta alla Mano | operation | Provato: percorso riportato | [common_api_probe, f1f183c6](../release/common_api_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `spell_trap_target` | Selezione di Magia/Trappola sul terreno | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `selection_exact_two` | Scelta di esattamente2 carte fuori campo | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `selection_up_to_two` | Scelta fino a2 carte fuori campo | operation | Provato: percorso riportato | [selection_extensions_probe, d1b4233d](../release/selection_extensions_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `selection_general` | Cardinalità arbitrarie, zone miste e scelte dell’avversario | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `selection_field_then_offfield` | Selezione mista terreno e fuori campo | operation | Provato: percorso riportato | [authoring_protocols_probe, f190c61d](../release/authoring_protocols_live_probe/BUILD.json) | Confermato nel solo percorso riferito del bundle authoring_protocols. Nessuna prova aggiuntiva attribuita a redirect, negazione, durata o reset non descritti. Hash installato non verificato indipendentemente. |
| `mode_independent_branches` | Menu singolo con rami e cardinalità indipendenti | composition | Difetto aperto / fix live da verificare | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Cambio posizione del proprio mostro confermato. Ramo rilascio/controllo: selezione e sacrificio avvengono, ma il mostro avversario non viene acquisito. Difetto aperto; nessuna correzione applicata. Testi non commentati in questo resoconto. |
| `equipment_source_selection` | Selezionare una fonte Equip fra più fonti | composition | Implementato, live da verificare | Roadmap; nessuna prova live attribuita | Discovery validata della fonte scelta e ruoli FIELD. Chiude il limite della precedente identificazione automatica con un solo Equip; non una nuova primitiva filtro. |
| `dependent_field_pair` | Selezione dipendente di una coppia con esclusione dei vicoli ciechi | composition | Provato: percorso riportato | [capability_gaps_relational_probe, decdb694](../release/capability_gaps_relational_live_probe/BUILD.json) | Confermato nel percorso riferito il26 ottobre2026; nessun ramo negativo, durata o caso limite non descritto viene automaticamente certificato. Hash installato non verificato indipendentemente. |

## Sostituzioni

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `generic_replacements` | Sostituzioni configurabili con precedenze, scelte ed esiti | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |

## Statistiche

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `stats_add_end_turn` | Bonus additivo ATK/DEF fino a fine turno | operation | Provato: percorso riportato | [stat_boost, 1e0638a5](../release/stat_boost_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `stats_swap_original` | Scambiare ATK/DEF ORIGINALI fino a fine turno | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `stats_half_original_atk` | Dimezzare ATK ORIGINALE fino a fine turno | operation | Provato: percorso riportato | [monster_rules_probe, d01ea704](../release/monster_rules_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `stats_set_current_atk` | Impostare ATK corrente nel livello nativo | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `stats_set_current_def` | Impostare DEF corrente nel livello nativo | operation | Implementato, live da verificare | [backend_expansion_probe, 5252707f](../release/backend_expansion_live_probe/BUILD.json) | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| `stats_half_current_atk` | Dimezzare ATK corrente nel livello nativo | operation | Implementato, live da verificare | [backend_expansion_probe, 5252707f](../release/backend_expansion_live_probe/BUILD.json) | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| `stats_double_current_atk` | Raddoppiare ATK corrente nel livello nativo | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `stats_half_current_def` | Dimezzare DEF corrente nel livello nativo | operation | Implementato, live da verificare | [backend_expansion_probe, 5252707f](../release/backend_expansion_live_probe/BUILD.json) | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| `stats_swap_current` | Scambiare ATK/DEF correnti nel livello nativo | operation | Provato: percorso riportato | [backend_diversified_probe, b853a289](../release/backend_diversified_live_probe/BUILD.json) | Confermato dall’utente nel percorso del bundle backend_diversified. Non estende la conferma a tutti i casi limite.  |
| `stats_double_current_def` | Raddoppio DEF corrente nel livello appropriato | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
| `stats_onlyface` | Bonus ATK/DEF mentre il mostro resta scoperto | operation | Provato: percorso riportato | [onlyface_stats_probe, fa3922bf](../release/onlyface_stats_live_probe/BUILD.json) | Questa evidenza riguarda selezione/durata/cleanup; il vecchio difetto delle ripetizioni è corretto nel checkpoint successivo. |
| `stats_onlyface_repeat_stack` | Ripetizione su più mostri e accumulo sulla stessa copia | operation | Provato: percorso riportato | [onlyface_repeat_fix, 6bc8f01b](../release/onlyface_repeat_fix/BUILD.json) | Fix verificato nel percorso riportato; non riaprire il vecchio difetto risolto. |

## Tempi e durate

| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |
|---|---|---|---|---|---|
| `banish_next_standby` | Bandire con ritorno nella prossima propria Standby nativa | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `skip_next_draw` | Saltare la prossima pesca normale tramite politica nativa | operation | Provato: percorso riportato | [mixed_monsters_probe, c948d45d](../release/mixed_monsters_live_probe/BUILD.json) | Confermato nel percorso riportato; non estendere automaticamente a tutti i casi limite, sostituzioni o durate. |
| `generic_delays` | Durate e operazioni ritardate arbitrarie, memoria per istanza | requirement | Requisito aperto | Roadmap; nessuna prova live attribuita | Lacuna di supporto generale; non annulla le capacità specifiche già provate della stessa famiglia. |
