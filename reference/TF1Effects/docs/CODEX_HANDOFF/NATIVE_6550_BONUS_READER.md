# 5G10.199–200 — Accumulatore ATK e selezione per la pulizia

Analisi REA locale del PRX EU verificato. Il test host compone il consumer
originale 0x36 con il frammento originale di lettura usando l’indice
scritto nella lista dello slot.

- `0xECD6C` legge l’ID del record, `0xECD70` legge il tipo e
  `0xECD74` carica il valore come halfword unsigned. La tabella
  `0x10A578[3]` porta a `0xECDC4`.
- `0xED1C0` confronta l’ID 6550. Il salto a `0xED1C4` raggiunge
  `0xED258` (`02308821`) e somma il valore a `s1`, accumulatore ATK.
  `s5`, accumulatore DEF, conserva il valore iniziale. Il test termina
  all’ingresso di `0xEE264`, prima del resto della formula.
- 48 casi coprono entrambi i giocatori, slot 0 e 4, valori 0/300/1500/65535
  e confronti con chiave 0x6400 di tipo 3 e chiave 6550 di tipo 14.
  Le due combinazioni di confronto lasciano entrambi gli accumulatori
  al valore iniziale nel binario originale.
- `0xD9730` percorre la lista in presenza di un ID nello slot e invia
  i record di tipo 2, 3, 7 e 9 a `0xD8AE0` da `0xD9804`.
  Otto casi verificano l’ordine e gli slot vuoti. La liberazione e
  `0xD8ED4` sono controllate. La durata completa e il percorso attraverso
  il comando di copertura restano aperti.

`python3 tests/test_native_g1_bonus_reader_mips.py` riproduce entrambi i
gruppi di casi. Evidenze e log locali in `build/evidence/5g10_199/`.
Il perimetro verificato arriva all’accumulatore ATK e alla chiamata di
pulizia. Formula finale, limiti, scheduler e PPSSPP richiedono prove proprie.

Regressione cumulativa e make all PASS con staging dei cinque HERO.
Log in build/evidence/5g10_199/.

## 5G10.201 — Scollegamento dalla lista

Dodici casi eseguono `0xD9730` e `0xD8AE0` originali con il bonus in
testa, al centro o in coda, per entrambi i giocatori e due slot.
`0xD8B04` salva il successore prima che l’import `0xF7644` azzeri gli
otto byte del record. `0xD8B6C` aggiorna il puntatore di testa e
`0xD8C10` sostituisce i link nel pool. Il test verifica che il bonus
sparisca dalla lista, che i due record di tipo 1 conservino il contenuto
e che l’ultimo link sia zero. L’azzeramento importato e `0xD8ED4` sono
controllati. La routine di pulizia è chiamata direttamente.

Comando: `python3 tests/test_native_g1_bonus_unlink_mips.py`.
Il disassemblato e il log locali sono in `build/evidence/5g10_201/`.

## 5G10.202 — Copertura tramite il comando originale

La tabella `0x10A21C[0x35]` porta a `0xCDC4C`, che chiama
`0xD11FC` con opcode `0x0C03447F`. In fase 2, `0xD142C`
attende la risposta di `0xF75D0`. Con flag del pacchetto a zero
`0xD1448–0xD1454` inverte lo stato visibile del mostro.
Quando il nuovo stato è zero, `0xD1480` chiama `0xD9730`.
Quest'ultima richiama il codice originale `0xD8AE0` per scollegare
il record di tipo 3. La transizione inversa aggiorna lo stato visibile
senza chiamare la routine di pulizia.

Sei scenari coprono i due giocatori e gli slot 0, 2 e 4. Una prima prova
predispone il pacchetto attivo in fase 2 per verificare che l'attesa
mantenga intatti record e stato visibile. Ripreso il comando, il bonus
sparisce. Una nuova transizione scopre lo stesso mostro senza
ricreare il record. La seconda prova accoda `0x36` e `0x35`
tramite `0xCD700` e usa la FIFO originale fino al rilascio di
entrambi i pacchetti, con verifica dello stato finale della carta e
del pool. Entrambe le prove usano risposte controllate per attese e
notifiche, azzeramento importato e helper `0xD8ED4` e `0x48688`.

`python3 tests/test_native_g1_cover_bonus_mips.py` riproduce i casi.
Le osservazioni REA sono in `build/evidence/5g10_202/rea-cmd35.json`.
Il risultato documenta il contratto host per la copertura e la scopertura
della stessa istanza. Il valore visualizzato in duello e le altre cause
di cessazione del bonus richiedono prove separate.

Regressione completa e make all PASS, inclusi i cinque HERO.
Log in build/evidence/5g10_202/.
