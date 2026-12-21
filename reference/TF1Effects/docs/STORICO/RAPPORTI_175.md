# Rapporti 175

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## rapporto-5g10-175

# TF1Effects5G10.175 — Inserimento S/T nativo

Passo16/20. `DE84C`: 48 scenari mirati PASS sul MIPS originale
EU,hash verificato,REA locale.
Comando: `python3 tests/test_native_after_st_place_mips.py`.
Log: `build/evidence/5g10_175/focused.log`.

[Evidenze,offset/opcode,contratti e limiti](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).
Provider DB/UI e alcuni predicati nativi restano controllati. Nessun gioco,
resolve Lua,nuova API o modifica C del prodotto. Stato delle regressioni
cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.

---

## rapporto-5g10-176

# TF1Effects5G10.176 — Ricerca record filtrata

Passo17/20. `DAB78`: 144 scenari mirati PASS sul MIPS originale
EU,hash verificato,REA locale.
Comando: `python3 tests/test_native_after_filtered_record_mips.py`.
Log: `build/evidence/5g10_176/focused.log`.

[Evidenze,offset/opcode,contratti e limiti](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).
Provider DB/UI e alcuni predicati nativi restano controllati. Nessun gioco,
resolve Lua,nuova API o modifica C del prodotto. Stato delle regressioni
cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.

---

## rapporto-5g10-177

# TF1Effects5G10.177 — Consumer nativo del comando45

Passo18/20. `CB5D4`: 32 scenari mirati PASS sul MIPS originale
EU,hash verificato,REA locale.
Comando: `python3 tests/test_native_after_arrival_consumer_mips.py`.
Log: `build/evidence/5g10_177/focused.log`.

[Evidenze,offset/opcode,contratti e limiti](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).
Provider DB/UI e alcuni predicati nativi restano controllati. Nessun gioco,
resolve Lua,nuova API o modifica C del prodotto. Stato delle regressioni
cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.

---

## rapporto-5g10-178

# TF1Effects5G10.178 — FIFO originale e due movimenti

Passo19/20. `CD700 /CE07C`: 2 scenari mirati PASS sul MIPS originale
EU,hash verificato,REA locale.
Comando: `python3 tests/test_native_after_fifo_move_mips.py`.
Log: `build/evidence/5g10_178/focused.log`.

[Evidenze,offset/opcode,contratti e limiti](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).
Provider DB/UI e alcuni predicati nativi restano controllati. Nessun gioco,
resolve Lua,nuova API o modifica C del prodotto. Stato delle regressioni
cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.

---

## rapporto-5g10-179

# TF1Effects 5G10.179 — Cinque sorgenti fino alla coda G1

Passo 20/20. `percorso composto`: 20 scenari mirati PASS sul MIPS originale
EU, hash verificato, REA locale.
Comando: `python3 tests/test_native_after_integrated_sources_mips.py`.
Log: `build/evidence/5g10_179/focused.log`.

[Evidenze,offset/opcode,contratti e limiti](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).
Provider DB/UI e alcuni predicati nativi restano controllati. Nessun gioco,
resolve Lua,nuova API o modifica C del prodotto. Stato delle regressioni
cumulative nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

Il risultato centrale è una prova composta: la FIFO originale trasporta i
comandi `0x22`, `0x60`, `0x2D`, `0x45` e completa il movimento da cinque zone
sorgente sintetiche fino alla richiesta G1. Due copie dello stesso ID restano
distinte tramite chiave fisica anche riordinando l’array dopo l’accodamento.
La condizione della carta 6550 è eseguita con due query controllate: la richiesta
rimane pending, senza dimostrare prepare/resolve o legalità di ogni sorgente.

Venti passi completati:

| Milestone | Risultato | Casi PASS |
|---|---|---:|
|[160](RAPPORTI_150.md#rapporto-5g10-160)|Gate del terreno|264|
|[161](RAPPORTI_150.md#rapporto-5g10-161)|Attesa e avanzamento della fase9|16|
|[162](RAPPORTI_150.md#rapporto-5g10-162)|Predicati Special e payload fisico|48|
|[163](RAPPORTI_150.md#rapporto-5g10-163)|Callback nativa della carta6550|12|
|[164](RAPPORTI_150.md#rapporto-5g10-164)|Ammissione e coda G1 originali|11|
|[165](RAPPORTI_150.md#rapporto-5g10-165)|Rimozione dall’array GY|24|
|[166](RAPPORTI_150.md#rapporto-5g10-166)|Rimozione banish e sidecar|24|
|[167](RAPPORTI_150.md#rapporto-5g10-167)|Rimozione dall’array Deck|24|
|[168](RAPPORTI_150.md#rapporto-5g10-168)|Rimozione dall’array Extra|24|
|[169](RAPPORTI_150.md#rapporto-5g10-169)|Wrapper multi-zona e alias dopo compattazione|32|
|[170](RAPPORTI_150.md#rapporto-5g10-170)|Selezione cleanup per chiave fisica|16|
|[171](RAPPORTI_150.md#rapporto-5g10-171)|Lettori di stato della sorgente|56|
|[172](RAPPORTI_150.md#rapporto-5g10-172)|Ricerca di esistenza nei record|192|
|[173](RAPPORTI_150.md#rapporto-5g10-173)|Ordine cleanup e azzeramento|4|
|[174](RAPPORTI_150.md#rapporto-5g10-174)|Selezione cleanup per posizione|48|
|[175](RAPPORTI_175.md#rapporto-5g10-175)|Inserimento S/T nativo|48|
|[176](RAPPORTI_175.md#rapporto-5g10-176)|Ricerca record filtrata|144|
|[177](RAPPORTI_175.md#rapporto-5g10-177)|Consumer nativo del comando45|32|
|[178](RAPPORTI_175.md#rapporto-5g10-178)|FIFO originale e due movimenti|2|
|[179](RAPPORTI_175.md#rapporto-5g10-179)|Cinque sorgenti fino alla coda G1|20|

Totale: 1041 scenari. Il percorso179 usa davvero la FIFO originale per tutti i comandi
22/60/2D/45 e raggiunge la coda G1 nel caso studiato. Condizione6550 eseguita
con due query interne controllate;nessun resolve Lua o risultato nel gioco.
Il caso di alias169 seleziona cleanup sulla cella dopo compattazione:osservato
in fixture,non dichiarato bug del gioco. Originali privati,PRX prodotto invariato.

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.

---

## rapporto-5g10-180

# TF1Effects 5G10.180 — Gate di regola della condizione

16 scenari mirati PASS sul MIPS originale EU, tramite REA locale.
[Evidenze, contratti, offset e limiti](../CODEX_HANDOFF/NATIVE_G1_CONDITION_QUERIES.md).

Il batch180–183 contiene542 casi mirati. Nessuna modifica C/Lua del prodotto.
Condizione G1 più ampia eseguita in host; query di regola interne e classificazione
restano controllate. Nessun prepare/resolve o risultato PPSSPP dimostrato.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale180–183

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS.
`make all` reale PSPDEV/Docker:PASS,cinque HERO presenti nello staging.
Durante il cumulativo è stata affinata soltanto la fixture mista182:classificazione
deterministica per ID6092/6093 invece che per occorrenza. Dopo il cumulativo
sono stati rieseguiti in sequenza tutti e quattro i wrapper nella versione
finale:16+366+96+64=542 PASS. Nessuna modifica a fixture condivise precedenti
o codice prodotto. py_compile PASS;186 file C/header/assembly/include invariati
rispetto a179 e PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Log:build/evidence/5g10_180/full-checks.log,make-all.log,focused-*.log.
Sette osservazioni REA conservate localmente;una pista AE670 esplicitamente
esclusa. Nessun test PPSSPP eseguito nello scope corrente.

---

## rapporto-5g10-181

# TF1Effects 5G10.181 — Lookup callback originale

366 scenari mirati PASS sul MIPS originale EU, tramite REA locale.
[Evidenze, contratti, offset e limiti](../CODEX_HANDOFF/NATIVE_G1_CONDITION_QUERIES.md).

Il batch180–183 contiene542 casi mirati. Nessuna modifica C/Lua del prodotto.
Condizione G1 più ampia eseguita in host; query di regola interne e classificazione
restano controllate. Nessun prepare/resolve o risultato PPSSPP dimostrato.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale180–183

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS.
`make all` reale PSPDEV/Docker:PASS,cinque HERO presenti nello staging.
Durante il cumulativo è stata affinata soltanto la fixture mista182:classificazione
deterministica per ID6092/6093 invece che per occorrenza. Dopo il cumulativo
sono stati rieseguiti in sequenza tutti e quattro i wrapper nella versione
finale:16+366+96+64=542 PASS. Nessuna modifica a fixture condivise precedenti
o codice prodotto. py_compile PASS;186 file C/header/assembly/include invariati
rispetto a179 e PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Log:build/evidence/5g10_180/full-checks.log,make-all.log,focused-*.log.
Sette osservazioni REA conservate localmente;una pista AE670 esplicitamente
esclusa. Nessun test PPSSPP eseguito nello scope corrente.

---

## rapporto-5g10-182

# TF1Effects 5G10.182 — Enumerazione GY e contatore temporaneo

96 scenari mirati PASS sul MIPS originale EU, tramite REA locale.
[Evidenze, contratti, offset e limiti](../CODEX_HANDOFF/NATIVE_G1_CONDITION_QUERIES.md).

Il batch180–183 contiene542 casi mirati. Nessuna modifica C/Lua del prodotto.
Condizione G1 più ampia eseguita in host; query di regola interne e classificazione
restano controllate. Nessun prepare/resolve o risultato PPSSPP dimostrato.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale180–183

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS.
`make all` reale PSPDEV/Docker:PASS,cinque HERO presenti nello staging.
Durante il cumulativo è stata affinata soltanto la fixture mista182:classificazione
deterministica per ID6092/6093 invece che per occorrenza. Dopo il cumulativo
sono stati rieseguiti in sequenza tutti e quattro i wrapper nella versione
finale:16+366+96+64=542 PASS. Nessuna modifica a fixture condivise precedenti
o codice prodotto. py_compile PASS;186 file C/header/assembly/include invariati
rispetto a179 e PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Log:build/evidence/5g10_180/full-checks.log,make-all.log,focused-*.log.
Sette osservazioni REA conservate localmente;una pista AE670 esplicitamente
esclusa. Nessun test PPSSPP eseguito nello scope corrente.

---

## rapporto-5g10-183

# TF1Effects 5G10.183 — Condizione originale integrata in G1

64 scenari mirati PASS sul MIPS originale EU, tramite REA locale.
[Evidenze, contratti, offset e limiti](../CODEX_HANDOFF/NATIVE_G1_CONDITION_QUERIES.md).

Il batch180–183 contiene542 casi mirati. Nessuna modifica C/Lua del prodotto.
Condizione G1 più ampia eseguita in host; query di regola interne e classificazione
restano controllate. Nessun prepare/resolve o risultato PPSSPP dimostrato.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale180–183

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS.
`make all` reale PSPDEV/Docker:PASS,cinque HERO presenti nello staging.
Durante il cumulativo è stata affinata soltanto la fixture mista182:classificazione
deterministica per ID6092/6093 invece che per occorrenza. Dopo il cumulativo
sono stati rieseguiti in sequenza tutti e quattro i wrapper nella versione
finale:16+366+96+64=542 PASS. Nessuna modifica a fixture condivise precedenti
o codice prodotto. py_compile PASS;186 file C/header/assembly/include invariati
rispetto a179 e PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Log:build/evidence/5g10_180/full-checks.log,make-all.log,focused-*.log.
Sette osservazioni REA conservate localmente;una pista AE670 esplicitamente
esclusa. Nessun test PPSSPP eseguito nello scope corrente.

---

## rapporto-5g10-184

# TF1Effects 5G10.184 — Query del terreno nella condizione G1

1372 scenari mirati PASS sul binario EU originale,REA locale.
[Evidenze,contratti e limiti](../CODEX_HANDOFF/NATIVE_FIELD_RULE_G1_PROMOTION.md).
Il batch184–186 contiene1504 scenari mirati. Nessuna modifica C/Lua del prodotto.
Import di catalogo e copia restano controllati;nessuna prova prepare/resolve
o PPSSPP. Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Chiusura184–187

1534 casi mirati finali PASS,py_compile PASS. Suite cumulativa PASS prima
dell’aggiunta del wrapper187;poi tutti e quattro i wrapper rieseguiti in
sequenza e make all finale PASS,cinque HERO preparati. L’ultima asserzione
della riga registro187 verificata separatamente PASS. Corretta distinzione
CSV file offset107304 vs VA1072A4 (differenza60hex):non modifica al binario.
186 file prodotto identici a183,PRX invariato. Nessuna prova PPSSPP.
Log in build/evidence/5g10_184/:full-checks.log,focused-*.log,make-all-final.log.
Archivio187 e patch contro183 in build/distributions/,senza originali privati.

---

## rapporto-5g10-185

# TF1Effects 5G10.185 — Ammissione G1 con query native del terreno

128 scenari mirati PASS sul binario EU originale,REA locale.
[Evidenze,contratti e limiti](../CODEX_HANDOFF/NATIVE_FIELD_RULE_G1_PROMOTION.md).
Il batch184–186 contiene1504 scenari mirati. Nessuna modifica C/Lua del prodotto.
Import di catalogo e copia restano controllati;nessuna prova prepare/resolve
o PPSSPP. Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Chiusura184–187

1534 casi mirati finali PASS,py_compile PASS. Suite cumulativa PASS prima
dell’aggiunta del wrapper187;poi tutti e quattro i wrapper rieseguiti in
sequenza e make all finale PASS,cinque HERO preparati. L’ultima asserzione
della riga registro187 verificata separatamente PASS. Corretta distinzione
CSV file offset107304 vs VA1072A4 (differenza60hex):non modifica al binario.
186 file prodotto identici a183,PRX invariato. Nessuna prova PPSSPP.
Log in build/evidence/5g10_184/:full-checks.log,focused-*.log,make-all-final.log.
Archivio187 e patch contro183 in build/distributions/,senza originali privati.

---

## rapporto-5g10-186

# TF1Effects 5G10.186 — Promozione di due richieste G1 ammesse

4 scenari mirati PASS sul binario EU originale,REA locale.
[Evidenze,contratti e limiti](../CODEX_HANDOFF/NATIVE_FIELD_RULE_G1_PROMOTION.md).
Il batch184–186 contiene1504 scenari mirati. Nessuna modifica C/Lua del prodotto.
Import di catalogo e copia restano controllati;nessuna prova prepare/resolve
o PPSSPP. Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Chiusura184–187

1534 casi mirati finali PASS,py_compile PASS. Suite cumulativa PASS prima
dell’aggiunta del wrapper187;poi tutti e quattro i wrapper rieseguiti in
sequenza e make all finale PASS,cinque HERO preparati. L’ultima asserzione
della riga registro187 verificata separatamente PASS. Corretta distinzione
CSV file offset107304 vs VA1072A4 (differenza60hex):non modifica al binario.
186 file prodotto identici a183,PRX invariato. Nessuna prova PPSSPP.
Log in build/evidence/5g10_184/:full-checks.log,focused-*.log,make-all-final.log.
Archivio187 e patch contro183 in build/distributions/,senza originali privati.

---

## rapporto-5g10-187

# TF1Effects 5G10.187 — Callback slot4: fasi native di selezione

30 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_FIELD_RULE_G1_PROMOTION.md).
Fasi0–3 della callbackA5A54 eseguite direttamente su contesto sintetico; query
candidati nativa, UI/risposte di selezione/A300C controllati. Nessuna selezione
completa, banishment o modifica statistiche dimostrata. Batch184–187:1534 casi
mirati. Nessuna modifica C/Lua del prodotto o prova PPSSPP.

### Chiusura184–187

1534 casi mirati finali PASS,py_compile PASS. Suite cumulativa PASS prima
dell’aggiunta del wrapper187;poi tutti e quattro i wrapper rieseguiti in
sequenza e make all finale PASS,cinque HERO preparati. L’ultima asserzione
della riga registro187 verificata separatamente PASS. Corretta distinzione
CSV file offset107304 vs VA1072A4 (differenza60hex):non modifica al binario.
186 file prodotto identici a183,PRX invariato. Nessuna prova PPSSPP.
Log in build/evidence/5g10_184/:full-checks.log,focused-*.log,make-all-final.log.
Archivio187 e patch contro183 in build/distributions/,senza originali privati.

---

## rapporto-5g10-188

# TF1Effects 5G10.188 — Getter di selezione per rank

90 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_SELECTION_OPERANDS_AND_FIFO.md).
Batch188–191:262 casi mirati. Nessuna modifica C/Lua del prodotto.
UI/classificazione/import di memoria restano controllati;nessun consumer29
o effetto applicato dimostrato. Stato finale nel
[registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale188–191

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS
con tutti e quattro i wrapper registrati prima dell’avvio,262 casi mirati
inclusi nel log. `make all` reale PSPDEV/Docker:PASS,staging cinque HERO integro.
py_compile PASS. Log:build/evidence/5g10_188/full-checks.log,make-all.log,
focused-*.log. Sei osservazioni REA locali con digest EU verificato.
186 file C/header/assembly/include del prodotto invariati rispetto a187;
PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessuna prova PPSSPP,consumer29 o applicazione effettiva di un effetto.
Archivio191 completo e patch contro187 in build/distributions/:Makefile
alla radice,cinque HERO e sorgenti,nessun binario originale del gioco.

---

## rapporto-5g10-189

# TF1Effects 5G10.189 — Operando e richiesta nativi

144 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_SELECTION_OPERANDS_AND_FIFO.md).
Batch188–191:262 casi mirati. Nessuna modifica C/Lua del prodotto.
UI/classificazione/import di memoria restano controllati;nessun consumer29
o effetto applicato dimostrato. Stato finale nel
[registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale188–191

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS
con tutti e quattro i wrapper registrati prima dell’avvio,262 casi mirati
inclusi nel log. `make all` reale PSPDEV/Docker:PASS,staging cinque HERO integro.
py_compile PASS. Log:build/evidence/5g10_188/full-checks.log,make-all.log,
focused-*.log. Sei osservazioni REA locali con digest EU verificato.
186 file C/header/assembly/include del prodotto invariati rispetto a187;
PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessuna prova PPSSPP,consumer29 o applicazione effettiva di un effetto.
Archivio191 completo e patch contro187 in build/distributions/:Makefile
alla radice,cinque HERO e sorgenti,nessun binario originale del gioco.

---

## rapporto-5g10-190

# TF1Effects 5G10.190 — Fase3 fino alla coda nativa

16 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_SELECTION_OPERANDS_AND_FIFO.md).
Batch188–191:262 casi mirati. Nessuna modifica C/Lua del prodotto.
UI/classificazione/import di memoria restano controllati;nessun consumer29
o effetto applicato dimostrato. Stato finale nel
[registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale188–191

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS
con tutti e quattro i wrapper registrati prima dell’avvio,262 casi mirati
inclusi nel log. `make all` reale PSPDEV/Docker:PASS,staging cinque HERO integro.
py_compile PASS. Log:build/evidence/5g10_188/full-checks.log,make-all.log,
focused-*.log. Sei osservazioni REA locali con digest EU verificato.
186 file C/header/assembly/include del prodotto invariati rispetto a187;
PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessuna prova PPSSPP,consumer29 o applicazione effettiva di un effetto.
Archivio191 completo e patch contro187 in build/distributions/:Makefile
alla radice,cinque HERO e sorgenti,nessun binario originale del gioco.

---

## rapporto-5g10-191

# TF1Effects 5G10.191 — Inizializzatore di selezione originale

12 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_SELECTION_OPERANDS_AND_FIFO.md).
Batch188–191:262 casi mirati. Nessuna modifica C/Lua del prodotto.
UI/classificazione/import di memoria restano controllati;nessun consumer29
o effetto applicato dimostrato. Stato finale nel
[registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale188–191

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS
con tutti e quattro i wrapper registrati prima dell’avvio,262 casi mirati
inclusi nel log. `make all` reale PSPDEV/Docker:PASS,staging cinque HERO integro.
py_compile PASS. Log:build/evidence/5g10_188/full-checks.log,make-all.log,
focused-*.log. Sei osservazioni REA locali con digest EU verificato.
186 file C/header/assembly/include del prodotto invariati rispetto a187;
PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessuna prova PPSSPP,consumer29 o applicazione effettiva di un effetto.
Archivio191 completo e patch contro187 in build/distributions/:Makefile
alla radice,cinque HERO e sorgenti,nessun binario originale del gioco.

---

## rapporto-5g10-192

# TF1Effects 5G10.192 — Lookup dei riferimenti fisici completi

52 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_COMMAND29_SOURCE_REORDER.md).
Batch192–195:136 casi mirati. Corretto un errore di lettura precedente:
il riferimento nativo conserva9bit,non7. Comando29 riordina le zone testate
senza diminuirne il conteggio;non è prova di banishment.
UI/notifiche/import restano controllati. Nessuna modifica C/Lua o prova PPSSPP.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale192–195

Suite completa corretta `bash scripts/codex/run_checks.sh --full`:PASS
sequenziale con tutti e quattro i nuovi wrapper,136 casi mirati inclusi.
Prima suite:FAIL per aspettativa errata nel test192,conservata separatamente;
non è un fallimento del plugin. `make all` reale PSPDEV/Docker:PASS con
staging cinque HERO. py_compile PASS;regressione vecchio190 aggiornata PASS.
Log:build/evidence/5g10_192/full-checks-initial-failed.log,full-checks-final.log,
make-all.log,focused-*.log,regression-stage3.log.
186 file C/header/assembly/include prodotto e PRX identici a191;SHA256 PRX:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessun nuovo evento/API Lua o effetto completo,nessuna prova PPSSPP.
Archivio195 e patch contro191 in build/distributions/,Makefile alla radice
e cinque HERO inclusi,senza binari originali del gioco.

---

## rapporto-5g10-193

# TF1Effects 5G10.193 — Riordino nativo GY e banish

48 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_COMMAND29_SOURCE_REORDER.md).
Batch192–195:136 casi mirati. Corretto un errore di lettura precedente:
il riferimento nativo conserva9bit,non7. Comando29 riordina le zone testate
senza diminuirne il conteggio;non è prova di banishment.
UI/notifiche/import restano controllati. Nessuna modifica C/Lua o prova PPSSPP.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale192–195

Suite completa corretta `bash scripts/codex/run_checks.sh --full`:PASS
sequenziale con tutti e quattro i nuovi wrapper,136 casi mirati inclusi.
Prima suite:FAIL per aspettativa errata nel test192,conservata separatamente;
non è un fallimento del plugin. `make all` reale PSPDEV/Docker:PASS con
staging cinque HERO. py_compile PASS;regressione vecchio190 aggiornata PASS.
Log:build/evidence/5g10_192/full-checks-initial-failed.log,full-checks-final.log,
make-all.log,focused-*.log,regression-stage3.log.
186 file C/header/assembly/include prodotto e PRX identici a191;SHA256 PRX:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessun nuovo evento/API Lua o effetto completo,nessuna prova PPSSPP.
Archivio195 e patch contro191 in build/distributions/,Makefile alla radice
e cinque HERO inclusi,senza binari originali del gioco.

---

## rapporto-5g10-194

# TF1Effects 5G10.194 — Consumer29 e ring dei metadata

24 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_COMMAND29_SOURCE_REORDER.md).
Batch192–195:136 casi mirati. Corretto un errore di lettura precedente:
il riferimento nativo conserva9bit,non7. Comando29 riordina le zone testate
senza diminuirne il conteggio;non è prova di banishment.
UI/notifiche/import restano controllati. Nessuna modifica C/Lua o prova PPSSPP.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale192–195

Suite completa corretta `bash scripts/codex/run_checks.sh --full`:PASS
sequenziale con tutti e quattro i nuovi wrapper,136 casi mirati inclusi.
Prima suite:FAIL per aspettativa errata nel test192,conservata separatamente;
non è un fallimento del plugin. `make all` reale PSPDEV/Docker:PASS con
staging cinque HERO. py_compile PASS;regressione vecchio190 aggiornata PASS.
Log:build/evidence/5g10_192/full-checks-initial-failed.log,full-checks-final.log,
make-all.log,focused-*.log,regression-stage3.log.
186 file C/header/assembly/include prodotto e PRX identici a191;SHA256 PRX:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessun nuovo evento/API Lua o effetto completo,nessuna prova PPSSPP.
Archivio195 e patch contro191 in build/distributions/,Makefile alla radice
e cinque HERO inclusi,senza binari originali del gioco.

---

## rapporto-5g10-195

# TF1Effects 5G10.195 — Selezione fino al consumer29 tramite FIFO

12 scenari mirati PASS sul MIPS originale EU tramite REA locale.
[Evidenze,offset e limiti](../CODEX_HANDOFF/NATIVE_COMMAND29_SOURCE_REORDER.md).
Batch192–195:136 casi mirati. Corretto un errore di lettura precedente:
il riferimento nativo conserva9bit,non7. Comando29 riordina le zone testate
senza diminuirne il conteggio;non è prova di banishment.
UI/notifiche/import restano controllati. Nessuna modifica C/Lua o prova PPSSPP.
Stato finale nel [registro](../CODEX_HANDOFF/CODEX_PROGRESS.md).

### Verifica finale192–195

Suite completa corretta `bash scripts/codex/run_checks.sh --full`:PASS
sequenziale con tutti e quattro i nuovi wrapper,136 casi mirati inclusi.
Prima suite:FAIL per aspettativa errata nel test192,conservata separatamente;
non è un fallimento del plugin. `make all` reale PSPDEV/Docker:PASS con
staging cinque HERO. py_compile PASS;regressione vecchio190 aggiornata PASS.
Log:build/evidence/5g10_192/full-checks-initial-failed.log,full-checks-final.log,
make-all.log,focused-*.log,regression-stage3.log.
186 file C/header/assembly/include prodotto e PRX identici a191;SHA256 PRX:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessun nuovo evento/API Lua o effetto completo,nessuna prova PPSSPP.
Archivio195 e patch contro191 in build/distributions/,Makefile alla radice
e cinque HERO inclusi,senza binari originali del gioco.

---
