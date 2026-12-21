# 5G10.210–212 — Arrivo Special e confronto con il registro C legacy

## Fonti legacy recuperate

La copia locale `TF1Effects_existing_spells_four_phases_v0.4_source`
contiene il sorgente C. In `examples/card_4348_vanilla_bridge.c`,
Dian Keto è registrata con slot di risoluzione C e selezione nativa.
Il callback invoca il resolve vanilla prima della richiesta di pescata
e restituisce il risultato originale. È un esempio di composizione
con il motore. Va tenuto distinto dalle prove documentate nell'handoff
REV4 per la tabella rilocata, il resolve no-op e la chiamata importata.

Il bundle locale
`TF1_COMPLETE_CUSTOM_EFFECTS_HANDOFF_REV4_RUNTIME_PROVEN_GENERIC_SDK_BUNDLE`
raccoglie anche le tre origini dei contesti in sezione 10.1: eventi
accodati, contesti diretti di battaglia e contesti sintetici.
Ne segue che il codice a sei bit da solo ha bisogno di una provenienza
verificata prima di diventare un nuovo evento Lua.

La sezione R4-12.3 conserva un riferimento concreto per Armatura
Sakuretsu (5799). Registro principale gruppo 0, resolve `0x7835C`,
selettore `0x571A0`, condizione `0x6A070`, slot 4 `0xA4988`
e callback secondaria `0xD97C`. Gli indirizzi coincidono con
`research/effect_map_tf1_eu.csv`. REA locale conferma il corpo
della condizione e l'ingresso della secondaria sul PRX EU.

## 210 — Arrivo vs richiesta G1 del soggetto

La fase 8 chiama CD700 a `0x1F914` e scrive lo stato successivo a
`0x1F934`. Il test riusa costruttore, FIFO e consumer originali di 179.
Dopo aver consumato 0x45 e prima della fase 9 verifica owner, slot 2,
ID e chiave a 9 bit in `0x10D0A4` e l'istanza sul terreno.
Il test passa per entrambi i giocatori, cinque array sorgente e due
chiavi fisiche, anche dopo il riordino dell'array.
6550 e 6092 arrivano entrambe. Solo 6550 raggiunge `0x49E40` e
produce una richiesta pendente nella fixture. Il test 6550 conserva i
predicati di condizione controllati del percorso 179.
Questo è un checkpoint candidato per osservare una Special riuscita
anche senza il trigger proprio del soggetto. Serve ancora provare
unicità per istanza e ciclo dell'azione prima di pubblicare un hook.
Le posizioni iniziali sono sintetiche e non provano metodi di evocazione.

## 211 — Salti diretti verso la coda

L'inventario precedente contava le JAL all'ingresso `0x49E40`.
REA mostra anche due J, a `0x317E0` e `0x31808`. Nei 48 casi i
wrapper producono rispettivamente prefissi `0x00500000` e
`0x004E0000`, con lato nel bit 31 e ID mascherato a 16 bit.
Il primo azzera chiave e payload, il secondo passa il terzo argomento
a 16 bit come chiave e azzera il payload. Nei due casi la coda è
intercettata per leggere gli argomenti. I prefissi differiscono dalla
richiesta Special `0x10200000` e l'inventario resta limitato alle
chiamate dirette studiate.

## 212 — Condizione di battaglia recuperata dal legacy

`0x6A070` estrae il codice a sei bit da context+2 e lo confronta
con 0x12. Poi richiede payload non nullo a context+20 e confronta
il lato del titolare con la word di battaglia a `0x10C5A0`.
80 casi MIPS coprono entrambi i lati, payload nullo e non nullo,
e quattro codici di controllo. Si tratta della condizione di un
effetto nativo di gruppo 0. Il test chiama la condizione direttamente.
Il producer, la selezione e il resolve originale restano da comporre.
La secondaria `0xD97C` riconosce 0x12 e 0x13 all'ingresso. Questo
dà una coppia positiva e negativa utile per evitare di confondere
il contesto della secondaria con quello della condizione.

## Riproduzione

```sh
python3 tests/test_native_special_arrival_vs_g1_mips.py
python3 tests/test_native_queue_tail_requests_mips.py
python3 tests/test_native_sakuretsu_condition_mips.py
```

I quattro disassemblati REA sono conservati localmente in
`build/evidence/5g10_210/`. Il confronto riguarda i binari EU e le
prove host. Gli asset originali e il bundle legacy restano locali.

## Come usare la mappa REV4

La tabella storica della sezione 10.3 è un indice di piste.
In particolare chiama 0x1E «Send to Graveyard». Il controesempio
già presente in `tests/test_native_event_1e_counterexample.py`
impedisce di esporlo come sinonimo generico. La sequenza utile
per i prossimi casi è identificare il chiamante nativo, confrontare
la condizione del registro appropriato, seguire il payload fino al
resolve e aggiungere un caso con lo stesso codice in un altro contesto.
Per Sakuretsu, il confronto 0x12/0x13 tra condizione e secondaria
è il primo controllo discriminante.

Regressione cumulativa 210–211 e make all PASS. Il test 212 è stato
aggiunto durante la regressione e ripetuto separatamente con esito PASS.
Log in build/evidence/5g10_210/.
