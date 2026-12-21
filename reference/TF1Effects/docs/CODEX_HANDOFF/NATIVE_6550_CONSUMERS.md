# 5G10.197–198 — Scritture native delle richieste 0x36 e 0x33

Le prove host eseguono il MIPS originale EU con import controllati e
pacchetti attivi predisposti dalla fixture. La 5G10.196 copre separatamente
la produzione dei pacchetti dalla callback 6550.

| Comando | Dispatch | Scrittura verificata |
|---|---|---|
| 0x36 | 0xCDC5C, opcode 0x0C03455A, verso 0xD1568 | Record di tipo 3 collegato allo slot della carta |
| 0x33 | 0xCDC2C verso 0xD3710 | Rimozione GY e inserimento banish nella fase 2 |

## 0x36 — 56 casi

Per ID con bit 15 libero, 0xD15CC chiama 0xD8D2C. L’allocatore
0xD8AB0 cerca dal record 1 il primo byte di tipo con nibble basso zero.
Il codice aggiunge il record alla fine della lista che parte da
`player_base + 0x3A + 20*slot`. Il pool è a `0x110C58`, con record da
otto byte. Il record scritto per 6550 contiene ID, tipo 3, valore di 16 bit
e link zero. Il consumer emette la notifica 0x24 e libera il pacchetto attivo.

54 casi coprono entrambi i giocatori, slot 0/2/4, liste con 0/1/2 record
e valori 0/300/1500. Altri due passano un ID con bit 15 impostato:
il dispatcher rimuove quel bit e inoltra la richiesta a 0xD8DEC, controllato
nel test. Restano da verificare il lettore del tipo 3, il calcolo dell’ATK
e la durata del record. L’allocatore è provato con slot liberi disponibili.

## 0x33 — 4 casi

In fase 2, la risposta controllata di 0xF75D0 mantiene l’attesa o permette
l’avanzamento. Il consumer copia il descrittore in `0x10D8D8`, chiama
0xE0650 a 0xD3B74 per rimuoverlo e 0xE07F8 a 0xD3BFC per inserirlo.
La rimozione GY e l’inserimento via 0xE8FA0 eseguono il codice originale.
Nei casi pronti, il conteggio GY scende da due a uno e l’altra copia
rimane in GY. La zona banish riceve il descrittore con ID e chiave fisica
attesi. Il consumer avanza a fase 3. La ricerca della posizione 0xDEA14,
il helper 0xE8D68 e gli import esterni restano controllati nella fixture.
La prova segue anche le fasi 3 e 4 fino al rilascio del pacchetto,
con attesa e ripartenza controllate. Usa una richiesta attiva alla volta.

## Riproduzione

```sh
python3 tests/test_native_g1_bonus_consumer_mips.py
python3 tests/test_native_g1_banish_consumer_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Evidenze REA e log locali in `build/evidence/5g10_197/`. La fixture verifica
l’hash del PRX EU. I risultati sono host, con posizione e notifiche
controllate. La verifica PPSSPP resta fuori dal perimetro corrente.

Regressione cumulativa e make all PASS. Build e staging dei cinque HERO
verificati. Log in build/evidence/5g10_197/.
