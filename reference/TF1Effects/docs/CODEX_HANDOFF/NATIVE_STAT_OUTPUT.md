# 5G10.203–204 — Risultato ATK e DEF del calcolo nativo

Il test host continua dal lettore della 5G10.200 fino alle scritture nel
contesto delle statistiche. REA locale ha verificato il tratto
`0xEE264–0xEE430` sul PRX EU. L'osservazione originale è in
`build/evidence/5g10_203/rea-stat-tail.json`.

## 5G10.203 — Record e scrittura del risultato

Il consumer 0x36 costruisce la lista dello slot. La fixture preleva
l'indice dalla testa e inizializza il frame al punto `0xECD54`.
Il MIPS segue i successori da `0xEE264` e accumula i record 6550 di
tipo 3 nel ramo già verificato a `0xED258`. Il frame sintetico
predispone ATK base 1000, DEF base 800 e contributi separati 200 e 100.

- `0xEE280` seleziona somma o sottrazione in base a `sp+0x70`.
- `0xEE2A4/0xEE2B4` e `0xEE2D0/0xEE2DC` scrivono ATK e DEF a
  `s3+0x14` e `s3+0x18`.
- `0xEE2E0` interroga la presenza della carta 6481. Con risposta
  positiva e campo tipo 4, l'ATK viene azzerato.
- `0xEE3E8–0xEE400` limita a zero i risultati negativi. Il test
  termina prima dell'epilogo a `0xEE404`.

32 casi coprono entrambi i giocatori, liste vuota/singola/doppia,
valore unsigned 65535, somma/sottrazione e azzeramento condizionale.
I due record 300 e 900 portano il contributo ATK a 1200. Il valore
65535 percorre anche il ramo di saturazione inferiore in sottrazione.
Questi input sono casi interni del motore e non definiscono i limiti
della statistica mostrata in duello.

## 5G10.204 — Dimezzamenti

`0xEE358` chiede il numero di record relativi a 4993.
`0xEE36C–0xEE374` dimezza soltanto l'ATK una volta per risposta.
Le due query per 6405 a `0xEE390` e `0xEE3A4` alimentano un secondo
ciclo che dimezza entrambe le statistiche. Entrambi i cicli usano
`(valore + 1) >> 1`. I 18 casi usano 1001 ATK e 801 DEF,
0–2 iterazioni per ciclo e entrambi i giocatori.

Le query di regola restano controllate, incluso il ramo di raddoppio
che in questi casi rimane inattivo. Le prove partono da un frame
predisposto e si fermano prima dell'epilogo. Il chiamante completo
e la visualizzazione in PPSSPP restano da verificare.

```sh
python3 tests/test_native_g1_stat_output_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Regressione cumulativa e make all PASS con i cinque HERO.
Log in build/evidence/5g10_203/.

## 5G10.205 — Calcolo dall'ingresso al ritorno

`0xEB5A8` alloca un frame di 256 byte e riceve giocatore, slot e puntatore
di output. `0xEB61C` legge l'ID effettivo tramite `0xDF3F0`.
Slot vuoto e slot fuori dalla zona mostri seguono uscite anticipate.
Nel percorso studiato `0xEB734` chiama `0xEAF98`, che carica i valori
base dagli import `0xFC120` e `0xFC128` e li scrive a output+0x1C/+0x20.
`0xEB740` e `0xEB748` li copiano nelle statistiche correnti.
`0xECD48` legge la testa della lista dello slot e `0xECD4C` entra nel
ciclo di lettura. La funzione completa ripristina stack e registri
salvati al ritorno, verificati dalla fixture.

Il test usa entrambi i giocatori e tre slot per tre liste (vuota, 300,
300+900). La routine originale ritorna ATK 2200, 2500 o 3400 e DEF 1400.
Ogni scenario verifica anche lo slot vicino vuoto e poi occupato da
un'altra copia 6550 priva di bonus. Quest'ultima mantiene ATK 2200.
Sono 18 scenari con 54 invocazioni complessive del calcolo.

Il test crea i record attraverso il consumer 0x36. Controlla gli import
dei valori base, i metadati iniziali `0xEEE90`, `0xEF344`, `0xEEA84`
e le risposte di regola elencate in `tests/test_native_g1_stat_entry_mips.py`.
I valori 2200 e 1400 sono input della fixture. La prova copre la funzione
`0xEB5A8`, mentre la catena dei chiamanti fino all'interfaccia resta aperta.

Comando: `python3 tests/test_native_g1_stat_entry_mips.py`.
Osservazioni REA locali in `build/evidence/5g10_205/`.

I getter `0xEEA04` e `0xEEA44` chiamano `0xEB5A8` con un buffer
a `sp+0x14` e restituiscono le parole a `sp+0x28` e `sp+0x2C`
rispettivamente. REA verifica i callsite `0xEEA0C` e `0xEEA4C`.
I 18 scenari aggiungono 36 chiamate ai getter e verificano gli stessi
risultati. L'estensione ai getter è stata provata separatamente dopo
il passaggio del wrapper iniziale nella suite cumulativa. La prima
prova del getter ATK ha incontrato uno stub storico della fixture a
`0xEEA04`. La configurazione finale abilita il corpo originale e
`a.call` controlla che venga effettivamente eseguito.

5G10.205: regressione cumulativa e make all PASS con i cinque HERO.
L’estensione ai getter è PASS nella prova mirata finale.
Log in build/evidence/5g10_205/.

## 5G10.206 — Statistiche in base al punto di vista

Il wrapper originale `0x143C` confronta il proprietario richiesto con
la word `0x10C384`. Se coincidono, `0x1454` chiama `0x12D8`.
Altrimenti `0x1464` chiama `0x1348`. Nei due rami il buffer di output
del chiamante è inoltrato alla routine selezionata.

Nella seconda via, `0x1384` legge l'halfword dello slot a +8.
Quando è già diverso da zero, `0x1420` chiama il calcolo completo.
Con halfword zero, `0x13B8` testa il bit 7 della word a +16.
Se il bit è impostato, `0x13C8` chiama `0xEB5A8` con l'halfword
temporaneamente a 1, poi `0x13D4` lo riporta a zero.
Altrimenti il codice chiama l'import `0xFC100`. Con risposta inferiore
a 5 scrive 1200/1000. Con risposta pari o superiore a 5 scrive
2100/1800. Le scritture `0x1410–0x141C` azzerano le prime tre word
del buffer, incluso l'ID.

Il test crea un record da 900 con il consumer `0x36`. Copre entrambi
i proprietari, tutti e cinque gli slot mostro e i due valori del bit 7.
Ogni scenario esegue quattro query, per un totale di 80. Le risposte
controllate 4 e 5 discriminano i due risultati stimati. La vista diretta,
la via con bit 7 impostato e la via con halfword già attivo restituiscono
3100/1400 a partire dai valori base controllati di 2200/1400.
Il test verifica anche che l'halfword conservi il valore iniziale
dopo ciascuna chiamata. La prima fixture lo lasciava a 1 e raggiungeva
il calcolo anche nel caso previsto come stima. Il test finale copre
esplicitamente sia 0 sia 1.

`python3 tests/test_native_g1_stat_view_mips.py` riproduce i 20 scenari.
I due riscontri REA sono `rea-callers.json` e `rea-direct-view-entry.json`
in `build/evidence/5g10_206/`. Le prove iniziano al wrapper
`0x143C`. Il collegamento a una schermata specifica e la conferma
in duello restano da verificare.

## 5G10.207 — Scansione dell'ATK massimo

`0x1478` riceve proprietario, slot da escludere e selettore di regola.
`0x14C8` salta lo slot escluso e `0x14E8` salta gli slot vuoti.
`0x1500` o `0x1514` interrogano `0xE4ED0` o `0xE5020`
con (proprietario, slot, 1). Uno zero scarta il candidato.
`0x152C` chiama `0x143C` e `0x1534` legge l'ATK dal buffer.
Il confronto è signed e il massimo iniziale è -1, restituito
quando nessun candidato passa.

Il test usa tre carte dello stesso ID con ATK 2500, 3100 e 3700.
La risposta di regola esclude la carta da 3700. Escludendo anche lo
slot da 3100 il risultato è 2500. Senza esclusione torna 3100.
Quando la regola respinge tutti torna -1. Venti scenari coprono i
due proprietari, cinque slot da escludere e i due predicati,
con 60 scansioni. Il calcolo e la scansione sono originali e i
predicati sono controllati. Il chiamante della scansione e il
significato completo delle due politiche restano da verificare.

`python3 tests/test_native_g1_max_attack_mips.py` riproduce la prova.
REA locale in `build/evidence/5g10_206/rea-view-caller.json`.

Regressione cumulativa fino alla 5G10.206 e make all PASS. Il wrapper
5G10.207 è stato aggiunto durante la regressione e provato separatamente.
Log in build/evidence/5g10_206/.

## 5G10.208 — Il massimo ATK in una decisione nativa

`0x1580` calcola il proprietario opposto a `0x15BC` e chiama
`0x1478` da `0x15C8` con slot escluso -1 e selettore 0.
La scansione attraversa `0x143C` e `0xEB5A8`, legge il record
dello slot e restituisce l'ATK al chiamante.

Con la query per 5113 a zero, `0x1698–0x16A8` porta a 1500
i valori inferiori. `0x16AC` sottrae il secondo argomento del
chiamante. Nel percorso provato, con secondo argomento 1400,
terzo argomento 0 e soglia 100, il passaggio da 1500 a 1501
cambia il ritorno da 0 a 1. Il confronto è stretto. La prima
ipotesi del test trattava 1500 come un tetto. L'esecuzione con
massimo 900 ha mostrato che è un minimo e il test è stato corretto.

50 casi coprono due proprietari, cinque slot e cinque bonus
(0, 599, 600, 601, 900) con ATK base controllato a 900.
I record sono creati dal consumer originale 0x36. I ritorni
attesi sono 0, 0, 0, 1, 1. La fixture controlla l'ammissibilità
`0xE5020`, le risposte di `0x6064`, `0xE2354` e `0xE3C50`
oltre alle query già controllate nelle prove ATK. Il significato
dei ritorni nel chiamante successivo e i rami di decisione
fuori da questa matrice rimangono aperti.

Riproduzione: `python3 tests/test_native_g1_atk_comparison_mips.py`.
Evidenze REA in `build/evidence/5g10_208/`.

I riscontri REA `rea-upstream.json` e `rea-upstream-entry.json`
mostrano il chiamante successivo. `0x1C24` o `0x1C40` calcolano
le statistiche nel buffer a sp+36. `0x1C4C/0x1C50` caricano le
parole ATK e DEF e `0x1C54` le passa a `0x1580`. Questo collegamento
è statico e la prova 208 invoca direttamente `0x1580`.

5G10.208: regressione cumulativa e make all PASS, cinque HERO inclusi.
Log in build/evidence/5g10_208/.

## 5G10.209 — Confronto a partire dallo slot del giocatore

`0x17F0` riceve proprietario e slot. `0x1810` legge l'ID effettivo.
Nel percorso provato `0x1C10` legge il valore dello slot a +8.
Se è zero, `0x1C38` lo porta a 1 per il calcolo e `0x1C48` lo
ripristina. Con valore 1 il calcolo passa direttamente da `0x1C24`.
Entrambe le vie usano `0xEB5A8` originale. `0x1C54` passa
le statistiche appena scritte a `0x1580`.

40 scenari coprono due proprietari, cinque slot, valori iniziali
0/1 per lo stato dello slot e bonus avversari 600/601. Ognuno
esegue due confronti con lo stesso ATK proprio di 1400.

| ATK massimo avversario | DEF proprio 0 | DEF proprio 1500 |
|---:|---:|---:|
| 1500 | 0 | -1 |
| 1501 | 1 | 1 |

Il test verifica i callsite originali, il ritorno e il ripristino
dell'halfword. I valori base, le query di contesto e l'ammissione
sono controllati. I significati a valle dei tre ritorni restano aperti.
Le prove seguono il MIPS e rispettano il perimetro di reverse locale.

Riproduzione: `python3 tests/test_native_g1_atk_slot_comparison_mips.py`.
Riscontri REA in `build/evidence/5g10_209/` e
`build/evidence/5g10_208/rea-upstream.json`.

REA ha verificato anche il callsite `0x9580`. La branch `0x958C`
invia i ritorni diversi da 1 a `0x9734`, mentre 1 raggiunge
`0x9594`. Questo riscontro è statico, in `rea-next-caller.json`.
Il test 209 termina al ritorno di `0x17F0`.

5G10.209: regressione completa e make all PASS con i cinque HERO.
Log in build/evidence/5g10_209/.
