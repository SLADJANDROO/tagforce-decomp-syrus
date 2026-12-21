# Bundle di test corrente

Profilo: `capability_gaps_relational_probe`.
PRX SHA256: `decdb6945c94442061e01054c173e8cda4ed02621d11610c25bdbf2ceec11649`.

**Risultati congelati al 2026-10-26. Lavoro in pausa: nessun nuovo probe o fix applicato.**

[Istruzioni complete e risultati attesi](../release/capability_gaps_relational_live_probe/TEST.md)

[Resoconto della sessione congelata](../docs/RESULTS_FREEZE_2026-10-26.md)

| Carta | Capacità del registro | Stato attuale | Risultato / punto aperto |
|---|---|---|---|
| 4344 — Curry di Mooyan | `field_level` — Modifica Livello di un mostro già sul terreno | **Confermato** | Livello sul terreno: OK. |
| 4345 — Pozione Rossa | `dependent_field_pair` — Selezione dipendente di una coppia con esclusione dei vicoli ciechi | **Confermato** | Selezione dipendente: funziona. |
| 4346 — Cura Segreta Goblin | `set_selected_hand_trap` — Set di Magia/Trappola fuori campo nella zona S/T | **Non testato** | Non testato: campo lasciato vuoto dall’utente. |
| 4347 — Anima del Puro | `mode_independent_branches` — Menu singolo con rami e cardinalità indipendenti | **Parziale / da chiarire** | Cambio posizione riuscito. Nel secondo ramo il sacrificio avviene, ma non viene acquisito il mostro avversario. |
| 4348 — Dian Keto il Curatore | `additional_normal_summon` — Evocazione Normale aggiuntiva tramite effetto | **Confermato** | Evocazione Normale aggiuntiva: OK. |
| 4349 — Scintille | `individual_piercing` — Perforazione per singolo destinatario | **Confermato** | Perforazione individuale: funziona. |
| 4350 — Hinotama | `alternative_payment_plans` — Pagamento a piani alternativi senza mescolare risorse | **Confermato** | Funziona; i due pagamenti alternativi non sono descritti separatamente. |
| 4507 — Insetto Mangia-Uomini | `equipment_source_selection` — Selezionare una fonte Equip fra più fonti | **Non testato** | Non testato: campo lasciato vuoto dall’utente. |
| 4930 — Pomodoro Mistico | `battle_attack_per_equip` — Attacchi aggiuntivi per Equipaggiamenti vivi | **Non testato** | Non testato: campo lasciato vuoto dall’utente. |
| 5648 — Abile Mago Bianco | `union_formula_custom` — Contributo custom Union nel consumatore classe11 | **Confermato** | Funziona. Esclusione di se stesso prevista. |
| 5649 — Abile Mago Nero | `continuous_source_reassignment` — Riassegnazione contributo continuo per fonte fisica | **Parziale / da chiarire** | Bonus DEF sugli altri riuscito. Su se stesso osservato ATK invariato, ma era prevista DEF: auto-selezione e riassegnazione completa da chiarire. |
| 6420 — Kozaky Gigante | `battle_attack_per_gy_copy` — Attacchi aggiuntivi per copie del destinatario nel GY | **Non testato** | Non testato: campo lasciato vuoto dall’utente. |
| 6599 — Insetto Sega Elettrica | `receipt_set_conjunction` — Ricevute congiunte e riscontri parziali di più istanze | **Non testato** | Non testato: campo lasciato vuoto dall’utente. |

Tredici carte: **6 confermati, 2 parziali, 0 falliti, 5 non testati**.
Gli esiti si riferiscono ai percorsi riportati; nessuna conferma automatica dei rami negativi o delle durate non descritti.
I motivi iniziali di inclusione e le parole originali dell’utente restano in coverage/registry.json; non sono lo stato attuale del test.
Il cambio Tipo già verificato con Drago non deve essere riproposto con un altro Tipo. Nessun nuovo test LP.
