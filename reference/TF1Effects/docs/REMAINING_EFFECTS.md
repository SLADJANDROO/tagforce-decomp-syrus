# Lacune e verifiche ancora aperte

> Vista generata dal registro; non riaprire automaticamente intere famiglie già provate.

## Difetti noti

| Capacità | Stato preciso |
|---|---|
| Menu singolo con rami e cardinalità indipendenti | Cambio posizione del proprio mostro confermato. Ramo rilascio/controllo: selezione e sacrificio avvengono, ma il mostro avversario non viene acquisito. Difetto aperto; nessuna correzione applicata. Testi non commentati in questo resoconto. |
| Riassegnazione contributo continuo per fonte fisica | Selezionando il Nero stesso, utente riferisce nessun cambio ATK; il payload previsto è DEF, non ATK. Su un altro mostro il bonus DEF funziona. Auto-selezione e riassegnazione completa restano da chiarire: non classificati come successo totale né come difetto diagnosticato. Nessuna correzione applicata. |

## Implementato ma non confermato live

| Capacità | Nota |
|---|---|
| Impostare DEF corrente nel livello nativo | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| Dimezzare ATK corrente nel livello nativo | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| Dimezzare DEF corrente nel livello nativo | Host, statica, bridge e build verificati; nessuna conferma nel gioco di questo nuovo percorso. |
| Attacchi aggiuntivi per Equipaggiamenti vivi | Protocollo backend_expansion implementato ma mai confermato live. Ora da provare su destinatario fresco nella propria Battle Phase. HOST/STATIC/BUILD, live pendente. |
| Attacchi aggiuntivi per copie del destinatario nel GY | Protocollo backend_expansion mai confermato live; copie del nome del destinatario, non della fonte. HOST/STATIC/BUILD, live pendente. |
| Cambio Tipo arbitrario oltre la politica Drago | Setter generico implementato/verificato localmente, senza conferma live attribuita a questo backend. Probe Guerriero RITIRATO come ridondante su richiesta utente: la capability cambio Tipo è già coperta da Drago. Non riproporre valori diversi come test nuovo. |
| Set di Magia/Trappola fuori campo nella zona S/T | Adapter Hand/Deck/GY con serial e slot libero, non-Terreno; nuova prova Hand Trap e lifetime di attivazione. HOST/STATIC/BUILD, live pendente. |
| Preflight aggregato di costi composti | Utente menziona i mostri avversari, destinatario previsto. Non attribuito successo completo di costi aggregati o rifiuto pagamento parziale. |
| Selezionare una fonte Equip fra più fonti | Discovery validata della fonte scelta e ruoli FIELD. Chiude il limite della precedente identificazione automatica con un solo Equip; non una nuova primitiva filtro. |
| Ricevute congiunte e riscontri parziali di più istanze | Ricevute FIELD/offfield, maschera del sottoinsieme osservato. Followup solo se tutte arrivate; non prova di causalità. |

## Requisiti mancanti o da generalizzare

Ogni riga è un requisito, potenzialmente composto da più primitive. Non è un test pronto.

| ID | Requisito |
|---|---|
| `fusion_material_procedure` | Fusione completa con scelta materiali e corretta storia evocazione |
| `ritual_material_procedure` | Rituale completo con materiali e restrizioni |
| `generic_event_admission` | Registrare nuovi trigger/finestre rapide senza dipendere dal carrier nativo |
| `simultaneous_triggers` | Eventi simultanei, ordinamento e dati attore/causa |
| `negate_only` | Negazione senza distruzione e distinzione attivazione/effetto |
| `negate_summon` | Negazione delle evocazioni e relative finestre |
| `generic_source_lifecycle` | Lifecycle e rivalutazione generici Continue/Terreno/Equip/Union |
| `generic_replacements` | Sostituzioni configurabili con precedenze, scelte ed esiti |
| `selective_immunity` | Immunità selettive complete oltre i gate già coperti |
| `name_effect_copy` | Cambio/copia di nome, caratteristiche ed effetti |
| `stats_double_current_def` | Raddoppio DEF corrente nel livello appropriato |
| `selection_general` | Cardinalità arbitrarie, zone miste e scelte dell’avversario |
| `modes_custom_text_order` | Testi custom, ordine delle modalità e costi/bersagli indipendenti |
| `generic_payment_outcomes` | Pagamento completo e ricevute affidabili per successi parziali |
| `generic_delays` | Durate e operazioni ritardate arbitrarie, memoria per istanza |
| `stacked_control` | Controllo legato alla fonte e ripristino di politiche sovrapposte |
| `arbitrary_token_properties` | Definizione di nome/Tipo/Attributo dei Token oltre la base nativa |
| `counter_channels` | Tipi/canali di segnalino oltre quello nativo supportato |
| `battle_targets_damage` | Attacchi obbligati/deviazioni e modifiche/sostituzioni del danno |
| `native_rules_more` | Salti di fasi/turni e condizioni di vittoria ulteriori |
| `native_card_semantic_audit` | Analisi originale carta per carta e collegamento alle capacità |

## Inventario nativo accessorio (escluso dal conteggio delle primitive)

1521 carte mappate, 2551 registrazioni native: 0 descritte semanticamente.
Registrazioni e singoli effetti non sono in rapporto uno a uno. Il catalogo non comprende automaticamente ogni carta del database.
La revisione semantica è in [native_registration_review.csv](../coverage/native_registration_review.csv).
