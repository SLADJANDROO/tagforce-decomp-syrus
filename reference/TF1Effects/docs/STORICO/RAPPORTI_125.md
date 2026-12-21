# Rapporti 125

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## rapporto-5g10-125

# TF1Effects5G10.125 — terzo dei tre passi richiesti

Percorso naturale configurato chiuso fino al ritorno idle0 della pompa
originale4E0A0. Pop101,richiesta restante con nuova ricerca fisica,cleanup
vuoto102,attesa103 e chiusura104 eseguiti senza salti di fase.
64 casi del ciclo e64 tramite pompa originale PASS nelle prove mirate.
Controlli su ordine,chiavi,payload,prevpointer e assenza di doppie richieste.

Primi due passi: [123](RAPPORTI_100.md#rapporto-5g10-123) e [124](RAPPORTI_100.md#rapporto-5g10-124).
[Analisi e limiti](../CODEX_HANDOFF/NATIVE_DRAW_COMPLETE_FRAME_CYCLE.md).
Helper/constructor/UI/barriere rimangono controllati;nessuna prova nel gioco
o nuova funzionalità Lua. Build/regressioni finali nel registro progressi.

Final validation: all four focused64-case matrices PASS, full sequential
host regressions PASS, make all PASS with five HERO scripts staged.
Logs: build/evidence/5g10_125/{full-checks-final,make-all-final}.log.

---

## rapporto-5g10-126

# TF1Effects5G10.126 — Preflight nativo nel ciclo

Passo1/4 della continuazione richiesta. 64 cicli +66 casi limite: flag, registro originale, firma fisica9-bit e bypass group2.
Prove mirate PASS, MIPS originale EU verificato con REA locale.
[Analisi, offset, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_DRAW_NATIVE_DEPENDENCIES.md).

Nessuna modifica C/Lua del prodotto; import e constructor restano in parte
controllati. Nessuna prova nel gioco o nuovo evento Lua. Stato delle regressioni
cumulative e della build nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione finale cumulativa126–129:493 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla125.

---

## rapporto-5g10-127

# TF1Effects5G10.127 — Bookkeeping nativo con scritture reali

Passo2/4 della continuazione richiesta. 192 cicli: classificazioni controllate0/22/23, gate giocatore/route e bit3/4 a10C380.
Prove mirate PASS, MIPS originale EU verificato con REA locale.
[Analisi, offset, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_DRAW_NATIVE_DEPENDENCIES.md).

Nessuna modifica C/Lua del prodotto; import e constructor restano in parte
controllati. Nessuna prova nel gioco o nuovo evento Lua. Stato delle regressioni
cumulative e della build nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione finale cumulativa126–129:493 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla125.

---

## rapporto-5g10-128

# TF1Effects5G10.128 — Snapshot nativo e guardie

Passo3/4 della continuazione richiesta. 64 cicli +24 casi limite: stati0/1/2/3/4/6/7/8/9, priorità e scrittura110454.
Prove mirate PASS, MIPS originale EU verificato con REA locale.
[Analisi, offset, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_DRAW_NATIVE_DEPENDENCIES.md).

Nessuna modifica C/Lua del prodotto; import e constructor restano in parte
controllati. Nessuna prova nel gioco o nuovo evento Lua. Stato delle regressioni
cumulative e della build nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione finale cumulativa126–129:493 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla125.

---

## rapporto-5g10-129

# TF1Effects5G10.129 — Controllo sorgente nativo

Passo4/4 della continuazione richiesta. 64 cicli +19 casi limite: gate5533/6073, posizione fisica e query controllate.
Prove mirate PASS, MIPS originale EU verificato con REA locale.
[Analisi, offset, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_DRAW_NATIVE_DEPENDENCIES.md).

Nessuna modifica C/Lua del prodotto; import e constructor restano in parte
controllati. Nessuna prova nel gioco o nuovo evento Lua. Stato delle regressioni
cumulative e della build nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione finale cumulativa126–129:493 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla125.

Quattro passi completati:

| Milestone | Corpo originale ora nel ciclo | Prove mirate |
|---|---|---:|
|[126](RAPPORTI_125.md#rapporto-5g10-126)|65BF0 +49808 preflight|64 cicli +66 casi limite|
|[127](RAPPORTI_125.md#rapporto-5g10-127)|486FC bookkeeping|192 cicli|
|[128](RAPPORTI_125.md#rapporto-5g10-128)|47BB0 +47A90/47B1C snapshot|64 cicli +24 casi limite|
|129|66ED0 controllo sorgente|64 cicli +19 casi limite|

Risultato concreto: quattro corpi nativi sostituiscono altrettante risposte
simulate nel ciclo configurato. Le classificazioni e le query rimangono
controllate: la provenienza reale dei loro valori e il constructor sono i
prossimi confini da rimuovere. Non è ancora un nuovo trigger Lua utilizzabile.

---

## rapporto-5g10-130

# TF1Effects5G10.130 — Conteggio globale sui due lati

Passo1/10: `E0F04`; 530 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_global_count_mips.py`.
Log: `build/evidence/5g10_130/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-131

# TF1Effects5G10.131 — Ricerca del primo indice5..10

Passo2/10: `E0988`; 75 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_field_index_mips.py`.
Log: `build/evidence/5g10_131/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-132

# TF1Effects5G10.132 — Conteggio per giocatore con esclusione

Passo3/10: `E0C90`; 531 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_player_count_mips.py`.
Log: `build/evidence/5g10_132/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-133

# TF1Effects5G10.133 — Conteggio nella mano tramite predicato importato

Passo4/10: `EA298`; 33 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_hand_count_mips.py`.
Log: `build/evidence/5g10_133/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-134

# TF1Effects5G10.134 — Filtro da posizione a record

Passo5/10: `DAF9C`; 60 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_position_filter_mips.py`.
Log: `build/evidence/5g10_134/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-135

# TF1Effects5G10.135 — Conteggio occupazione dei cinque slot

Passo6/10: `E2354`; 128 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_occupied_count_mips.py`.
Log: `build/evidence/5g10_135/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-136

# TF1Effects5G10.136 — Maschera dai bersagli e rami originali

Passo7/10: `DDB88`; 36 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_context_mask_mips.py`.
Log: `build/evidence/5g10_136/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-137

# TF1Effects5G10.137 — Identità effettiva letta dal terreno

Passo8/10: `DF3F0`; 130 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_effective_id_mips.py`.
Log: `build/evidence/5g10_137/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-138

# TF1Effects5G10.138 — Ricerca nella catena di record

Passo9/10: `DAB1C`; 201 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_record_query_mips.py`.
Log: `build/evidence/5g10_138/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-139

# TF1Effects5G10.139 — Ciclo e snapshot con query native

Passo10/10: `query integrate`; 86 scenari mirati PASS su istruzioni MIPS
originali EU, hash verificato.
Comando: `python3 tests/test_native_query_integrated_queries_mips.py`.
Log: `build/evidence/5g10_139/focused.log`.

[Analisi REA, contratti, opcode, controesempi e limiti](../CODEX_HANDOFF/NATIVE_STATE_QUERY_HELPERS.md).
Sorgenti C/Lua del prodotto invariati. Database/import e constructor restano
in parte controllati. Nessun nuovo evento Lua o conferma nel gioco.
Regressioni/build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Dieci passi completati:

| Milestone | Risultato | Scenari PASS |
|---|---|---:|
|[130](RAPPORTI_125.md#rapporto-5g10-130)|Conteggio globale E0F04|530|
|[131](RAPPORTI_125.md#rapporto-5g10-131)|Primo indice E0988|75|
|[132](RAPPORTI_125.md#rapporto-5g10-132)|Conteggio per giocatore E0C90|531|
|[133](RAPPORTI_125.md#rapporto-5g10-133)|Conteggio in mano EA298|33|
|[134](RAPPORTI_125.md#rapporto-5g10-134)|Filtro posizione/record DAF9C|60|
|[135](RAPPORTI_125.md#rapporto-5g10-135)|Occupazione E2354|128|
|[136](RAPPORTI_125.md#rapporto-5g10-136)|Maschera bersagli DDB88|36|
|[137](RAPPORTI_125.md#rapporto-5g10-137)|ID effettivo DF3F0|130|
|[138](RAPPORTI_125.md#rapporto-5g10-138)|Catena record DAB1C|201|
|139|Ciclo e snapshot/source con query native|86|

Totale1810. Il passo139 comprende64 cicli naturali e22 integrazioni con
esiti positivi/negativi. Nove corpi originali sostituiscono endpoint prima
simulati; proprietà/classificazioni DB, constructor e altri import restano
controllati. Non è ancora un nuovo trigger Lua pronto all'uso.

Validazione cumulativa finale130–139:1810 scenari mirati PASS, suite host
completa sequenziale PASS, `make all` incrementale PASS; cinque HERO presenti.
PRX e186 file C/header/assembly del prodotto invariati rispetto alla129.

---

## rapporto-5g10-140

# TF1Effects5G10.140 — Disponibilità e blocchi degli slot

Passo1/10: `E2AC4 / E2778`; 110 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_slot_gate_mips.py`.
Log: `build/evidence/5g10_140/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-141

# TF1Effects5G10.141 — Ordine nativo di scelta dello slot

Passo2/10: `E2D00`; 64 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_slot_order_mips.py`.
Log: `build/evidence/5g10_141/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-142

# TF1Effects5G10.142 — Ricerca della carta fisica fra le zone

Passo3/10: `DEA14`; 131 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_locator_mips.py`.
Log: `build/evidence/5g10_142/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-143

# TF1Effects5G10.143 — Constructor con dipendenze native

Passo4/10: `21BE4 /219D8`; 66 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_constructor_mips.py`.
Log: `build/evidence/5g10_143/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-144

# TF1Effects5G10.144 — Predicato originale di inversione del lato

Passo5/10: `1D54C`; 8192 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_origin_policy_mips.py`.
Log: `build/evidence/5g10_144/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-145

# TF1Effects5G10.145 — Scrittura e richiesta dei flag del giocatore

Passo6/10: `C0AF4 /D7FD0`; 24 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_flag_producer_mips.py`.
Log: `build/evidence/5g10_145/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-146

# TF1Effects5G10.146 — Submission locale e remota del record

Passo7/10: `213DC`; 26 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_submission_mips.py`.
Log: `build/evidence/5g10_146/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-147

# TF1Effects5G10.147 — Ricezione dei record protocollo15/16

Passo8/10: `EFB1C /EFC64`; 18 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_receive15_mips.py`.
Log: `build/evidence/5g10_147/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-148

# TF1Effects5G10.148 — Consumer originale del comando22

Passo9/10: `CD8C4 /D5D50`; 49 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_flag_consumer_mips.py`.
Log: `build/evidence/5g10_148/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---

## rapporto-5g10-149

# TF1Effects5G10.149 — Ciclo naturale e percorso constructor/ricevitore

Passo10/10: `constructor integrato`; 64 scenari mirati PASS su MIPS originale
EU, hash verificato, evidenze REA locali.
Comando: `python3 tests/test_native_constructor_integrated_constructor_mips.py`.
Log: `build/evidence/5g10_149/focused.log`.

[Analisi, opcode, contratti e limiti](../CODEX_HANDOFF/NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Nessuna modifica C/Lua del prodotto. Provider DB, trasporto e altri endpoint
restano controllati. Non è una prova di movimento/arrivo della carta nel gioco.
Regressioni e build cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Dieci passi completati:

| Milestone | Risultato | Casi PASS |
|---|---|---:|
|[140](RAPPORTI_125.md#rapporto-5g10-140)|Disponibilità e blocchi slot|110|
|[141](RAPPORTI_125.md#rapporto-5g10-141)|Preferenza slot2,3,1,4,0|64|
|[142](RAPPORTI_125.md#rapporto-5g10-142)|Posizione per chiave fisica|131|
|[143](RAPPORTI_125.md#rapporto-5g10-143)|Constructor con dipendenze native|66|
|[144](RAPPORTI_125.md#rapporto-5g10-144)|Predicato lato:intero dominio ID13-bit|8192|
|[145](RAPPORTI_125.md#rapporto-5g10-145)|Flag del giocatore:scrittura e comando|24|
|[146](RAPPORTI_125.md#rapporto-5g10-146)|Submission e snapshot chiavi bersagli|26|
|[147](RAPPORTI_125.md#rapporto-5g10-147)|Ricezione protocollo15/16|18|
|[148](RAPPORTI_125.md#rapporto-5g10-148)|Consumer comando22 e ripetizioni|49|
|149|48 cicli +16 percorsi constructor/ricevitore|64|

Totale8744, dei quali8192 sul piccolo predicato a quattro confronti:il numero
non misura la percentuale di motore coperta. Risultato concreto:native query,
constructor e submission ora eseguiti insieme nei limiti documentati.

La pompa G1 può tornare0 mentre il record di azione è ancora pendente.
Non abbiamo eseguito rimozione della sorgente, inserimento sul terreno o
arrivo dell'evocazione. Questo consumer è il prossimo confine di reverse.

Validazione cumulativa finale140–149:8744 casi mirati PASS (8192 sul singolo
predicato ID), suite host completa sequenziale PASS, make all incrementale PASS.
Cinque HERO presenti;186 file C/header/assembly e PRX invariati rispetto alla139.

---
