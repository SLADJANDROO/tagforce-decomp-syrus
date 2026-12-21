# 5G10.213–215 — Armatura Sakuretsu dal registro al bersaglio

Il caso di gruppo 0 recuperato dal legacy è stato verificato sul PRX
EU con REA locale. Il record a VA `0x103284` (offset file `0x1032E4`)
contiene ID 5799 e i callback originali. La condizione a `0x6A070`
è documentata nella 5G10.212.

| Passo | Percorso verificato | Casi |
|---|---|---:|
| 213 | Predicato candidato, argomenti della preparazione e rami del resolve | 130 |
| 214 | Lookup originale del registro, callback candidato e maschera della richiesta | 40 |
| 215 | Preparazione originale, coda 0x29 e rilettura dell'identità al resolve | 80 |

La condizione candidata `0x571A0` respinge il lato del titolare,
slot >=5, ID nullo, slot inattivo, lato diverso da `0x10C5A0` e
slot diverso da `0x10C5BC`. I due helper a `0x57270` e `0x5728C`
restano controllati. Il primo deve restituire nonzero e il secondo zero.

Lo slot 4 `0xA4988` passa lato e slot di battaglia a `0xA2EAC`.
`0xA2D1C` scrive l'operando inline a contesto+8. Il formato verificato
per il primo operando è lato al bit 0, slot ai bit 1–4, chiave ai
bit 5–13 e due bit di metadati ai bit 14–15. `0xA2F64` emette
`0x29` con lato, slot, chiave e ordinale 1 tramite `0xC45C8` e
la coda originale `0xCD700`.

`0x7835C` chiama `0x780D8` e restituisce sempre zero. Il helper
legge il primo operando con `0xA3174`, richiama il predicato del
registro tramite `0x48F78`, poi invoca `0xCA1AC`. La rilettura
confronta chiave e metadati con lo slot presente. Cambiare chiave
mantenendo l'ID, cambiare i bit dei metadati o svuotare lo slot
impedisce anche la chiamata a `0x48F78`. Chiavi 258/511 ed entrambi
i giocatori sono coperti.

`0xCA1AC` interroga `0xE8290` e passa a `0xCA0C0` la maschera
`1 << (16*lato + slot)`. Il helper restituisce 1 se il bit
richiesto rimane nella risposta. L'oracolo iniziale per la maschera
respinta lasciava il bit richiesto attivo ed è stato corretto prima
della regressione. `0xE8290` e `0xCA0C0` restano controllati.
La coda di preparazione contiene il pacchetto 0x29. La prova termina
alla richiesta di distruzione e non esegue il suo consumer, la
creazione del contesto di battaglia o la finestra della trappola.
I metadati a due bit sono parte del riscontro di identità su questo
percorso e non costituiscono un contatore illimitato.
I risultati riguardano il reverse host.

Riproduzione: `python3 tests/test_native_sakuretsu_callbacks_mips.py`.
Evidenze REA locali in `build/evidence/5g10_213/`.

Il disassemblato `rea-destruction-wrapper.json` conferma anche che
`0xCA0C0` salta a `0xC9D80` con destinazione 14 e argomento
di modalità 2. Questo è il raccordo statico con la procedura
comune di movimento a maschera, già studiata nei test del motore.

Regressione completa e make all PASS con i cinque HERO.
Log in build/evidence/5g10_213/.

## 5G10.216–217 — Movimento a maschera e Cimitero

`0xCA0C0` inoltra la maschera a `0xC9D80` con destinazione 14 e
modalità 2. La 216 esegue `0xC9D80`, `0xC7A50`, `0xC77F4` e
la gestione della batch. In 20 casi, per entrambi i lati e i cinque
slot, la fixture controlla `0xC7B2C` e `0xC9564`. Il resolve
riporta successo quando il bit dello slot rimane nella maschera.

La 217 esegue anche `0xC9564`. Nei dieci casi pronti accoda il
pacchetto `(0x31 | lato<<15, slot, 0x10E, chiave)` tramite
`0xCD700`. La tabella a `0x10A21C` instrada 0x31 attraverso
`0xCDC0C` al consumer `0xD203C`. La FIFO originale consuma il
pacchetto. Lo slot si svuota e il Cimitero riceve ID 6092 e la stessa
chiave. `0xE0650`, `0xE07F8` e l'append a `0xE8EFC` eseguono
il MIPS originale. La fixture usa riferimenti con bit proprietario
coerente con il lato per distinguere la destinazione. Un primo
tentativo riusava la chiave pari su entrambi i lati e ha evidenziato
la differenza fra lato corrente e bit proprietario del descrittore.

La prova predispone l'operando e controlla ancora `0xC7B2C`,
vari predicati, notifiche e import. Il producer di battaglia e
l'interazione con la finestra della trappola restano da eseguire.
I riscontri REA locali sono in `build/evidence/5g10_216/`.

Riproduzione: `python3 tests/test_native_sakuretsu_masked_movement_mips.py`.

La prima regressione è partita durante l'estensione del consumer e
ha fermato il test sulla routine `0xDE618`, ancora fuori dalla lista
di indirizzi ammessi dalla fixture. Il log iniziale è conservato
separatamente. La prova finale include quella routine e le dipendenze
del percorso e ha superato i test mirati prima della nuova suite.

Regressione cumulativa finale e make all PASS con i cinque HERO.
Log in build/evidence/5g10_216/.
