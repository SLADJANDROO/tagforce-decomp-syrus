# TF1Effects 5G10.196 — Dispatcher e richieste native della carta 6550

Il dispatcher originale `0x49744` raggiunge `0xF15D0` dal registro G1.
Il test riproduce il formato della richiesta nativa con byte 3 pari a
`0x12`, osservato nella coda. La prima fixture azzerava quel byte e il
dispatcher non raggiungeva la callback. Il test usa un contesto predisposto
con lo stesso formato e invoca direttamente il dispatcher.

| Checkpoint per entrambi i giocatori | Esito host |
|---|---|
| Fase 0 | Ritorno 0, coda e conteggio invariati |
| Fase 129 | Ritorno 0, coda e conteggio invariati |
| Fase 128 con regola respinta | Ritorno 0 prima di azzerare il conteggio |
| Fase 128 senza operandi | Ritorno 127 e conteggio azzerato |
| Fase 128 con riferimento GY 258 | Pacchetto 0x33 con chiave 258 |
| Fase 128 con riferimento GY 511 | Pacchetto 0x33 con chiave 511 |
| Fase 128 con posizione risolta fuori dal GY | Nessun pacchetto 0x33 |
| Fase 127 con copia attiva e chiave uguale | Pacchetto 0x36 con 900 |
| Fase 127 con altra copia dello stesso ID | Coda vuota |
| Fase 127 con copia inattiva | Coda vuota |

Sono 20 verifiche di esecuzione in una milestone. In fase 128,
`0xF1610` richiama la regola `0xD8914`. `0xF164C` legge l’operando
con `0xA3118` e `0xF1654` ne risolve la posizione con `0xDEA14`.
Per la zona 14, `0xF1674` ottiene il descrittore con `0xD761C` e
`0xF1698` chiama `0xC40F4`. Il pacchetto usa il bit di owner del
descrittore e conserva la chiave a 9 bit. Il terzo halfword indica se
il bit di owner differisce da quello del titolare dell’effetto. La fixture
varia separatamente questi campi per verificare da quale sorgente il codice
li legge.

In fase 127, `0xF1740` confronta la chiave fisica della carta sul terreno
e `0xF1760` controlla il suo halfword di attività. `0xF1790` chiama
`0xC14B4`, che accoda `0x36` con slot, modalità 3, ID e
`(300 × conteggio) & 0xffff`. Entrambi i produttori raggiungono
`0xCD700` originale. La tabella di dispatch `0x10A21C[0x33]`
punta a `0xCDC2C`, che esegue `0x0C034DC4` verso `0xD3710`.
Il consumer è stato disassemblato in parte, fino a `0xD3A00`.

Le risposte di `0xD8914` e `0xDEA14` sono controllate in questa
composizione, insieme a `0xC08C4`, `0xC0A10` e all’import
`0xF7468`. La verifica host arriva alla coda dei comandi 0x33 e 0x36.
Il consumo e l’aggiornamento delle statistiche richiedono una prova separata.

Evidenze REA locali sotto `build/evidence/5g10_196/`. Il PRX EU è
verificato dalla fixture con SHA-256
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

```sh
python3 tests/test_native_g1_6550_resolve_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Due prove aggiuntive eseguono anche il dispatcher del comando 0x33 e
`0xD3710` nelle fasi 0 e 1. La fixture inserisce il pacchetto attivo e
fornisce una posizione controllata. Per entrambi i proprietari, il consumer
riordina il GY, resta in fase 1 mentre `0xF75D0` segnala attesa e
inoltra la notifica 0x1F quando passa alla fase 2. Il conteggio del GY
rimane a due. Queste prove si fermano prima della mutazione finale.

Suite cumulativa e make all PASS. Le due prove supplementari sul
consumer sono state eseguite separatamente dopo il passaggio del wrapper
nella suite. Log in build/evidence/5g10_196/.
