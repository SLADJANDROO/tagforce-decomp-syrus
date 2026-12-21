# 5G10.218–219 — Produzione del codice 0x12 in battaglia

Analisi REA locale sul PRX EU e prove sul MIPS originale.
Le prove entrano in frammenti del producer con registri di battaglia
predisposti. La coda e la pubblicazione sono intercettate per controllarne
gli argomenti. Il collegamento fino al matcher di gruppo 0 resta aperto.

## 218 — Richiesta G1 legata all'attaccante

`0x34534` legge l'ID effettivo con `0xDF3F0`. Il ramo raggiunge la
JAL `0x34658` per 6484 e 5452. Per 5517 la raggiunge con
`0x10C5B8 == 0`. Il confronto 6092 salta la chiamata.
`0x34658` passa `0x24200000 | lato<<31 | slot<<16 | ID` come
intestazione, la chiave fisica del descrittore in a1 e il booleano
`0x10C5B8 == 0` in a2. Il terzo argomento non contiene la chiave.
I 240 casi includono entrambi i lati, cinque slot, due chiavi,
quattro ID e valori della word 0/1/2.

## 219 — Scansione di osservatori e pubblicazione

`0x34760` entra nel ciclo sugli slot 5–9 del lato passato in s0.
`0x347A8–0x347D8` seleziona gli ID 6449, 5439 e 5113.
`0x347DC–0x347F8` applica i bit 5 e 1 della word di stato
all'halfword di attività. È un controllo bitwise: il valore
sintetico 2 con entrambi i bit impostati passa.
`0x34848` usa intestazione G1 codice 0x12, ma lato, slot, ID e
chiave riguardano la carta della scansione. Due copie con lo
stesso ID e chiavi 258/511 producono richieste distinte.

Dopo la scansione, `0x34870` chiama `0xA9E94(0x12, booleano)`.
La notifica avviene anche quando la scansione non produce richieste.
Il producer azzera `0x10CE68` e avanza la word `0x111CA0`.
I 120 casi coprono entrambi i lati, tre ID ammessi e un controllo,
cinque stati del campo e tre input per il payload. L'inventario e
REA individuano inoltre una JAL G1 a `0x34758` e una pubblicazione
0x13 a `0x348C4`. Questi rami restano fuori dai frammenti eseguiti.

La condizione di Sakuretsu 0x6A070 richiede un payload non nullo e
legge il lato dell'attaccante da `0x10C5A0`. Il booleano osservato è
compatibile con questa condizione. Per dimostrare il collegamento
mancano il buffering, il matcher del gruppo 0 e la creazione del
contesto della trappola nella stessa prova.

```sh
python3 tests/test_native_attack_g1_producer_mips.py
python3 tests/test_native_attack_observer_scan_mips.py
```

Evidenze REA e inventario locale in `build/evidence/5g10_218/`.

## 220 — Pubblicazione originale nel buffer

La variante finale della matrice 219 esegue `0xA9E94` originale in
modalità locale non bufferizzata, con coda G1 ancora intercettata.
Per tutti i 120 scenari scrive count 1 a `0x10CFB0`, codice 0x12
a `0x10CFB8` e payload 0/1 a `0x10CFD8`. La word di routing
`0x10D060` conserva il valore corrente letto da `0x111C60`.
La fixture imposta questo valore a un lato diverso da quello dello scan,
così i test distinguono le due fonti. Il buffer riceve la notifica
anche in assenza di richieste G1. Il matcher e il resolve di gruppo 0
restano da eseguire nella stessa prova.

La 220 è stata verificata in un run mirato separato dopo il passaggio
della 219 nella suite. Il disassemblato del publisher è
`build/evidence/5g10_218/rea-publish-body.json`.

Regressione cumulativa 218–219 e make all PASS con cinque HERO.
La 220 è PASS nella prova mirata finale. Log in build/evidence/5g10_218/.

## 5G10.221 — Dal buffer alla richiesta di Armatura Sakuretsu

Il matcher di gruppo 0 `0x49ECC` riceve la carta candidata e la
sua chiave a 9 bit. Legge il numero di notifiche da `0x10CFB0`,
il codice da `0x10CFB8 + i` e il payload da `0x10CFD8 + 4*i`.
A `0x4A004`, l’opcode `0x0C012548` invoca l’ammissione originale
`0x49520`. Il delay slot scrive il payload a `context+20`.
Per Sakuretsu (5799), l’ammissione passa dalla condizione `0x6A070`
e dalla verifica del candidato `0x571A0`.

Al primo esito positivo il matcher chiama `0x49BB0` da `0x4A0A0`
(opcode `0x0C0126EC`, modalità 0) e termina la scansione. La richiesta
da 24 byte a `0x10C9E0` conserva carta, lato e slot della trappola,
codice 0x12, chiave della trappola e payload originale. La chiave viene
dal candidato e il payload dal buffer. Le prove con valori distinti
rendono osservabile la differenza. Il publisher `0xA9E94` sostituisce
la notifica locale se `0x10CFA8` vale zero, oppure aggiunge una voce
quando il flag è attivo e c’è spazio.

`python3 tests/test_native_attack_group0_matcher_mips.py` esegue 224
casi host MIPS con entrambi i lati, due slot e due chiavi. Copre buffer
vuoto, codice errato, payload zero, attaccante dello stesso lato,
sostituzione e più notifiche in append. Gli ultimi casi verificano
che una notifica respinta venga saltata e che, tra due accettabili,
entri in coda la prima. I predicati foglia e la notifica finale alla
UI sono controllati dalla fixture. Le prove con payload 258 e 511
verificano il trasferimento della word. Il producer d’attacco osservato
nella 220 emette 0 o 1.

112 casi invocano il matcher direttamente. Gli altri 112 passano dalla
callback originale `0x2FCB8` allo stato 2 con conferma positiva e
argomento secondario zero. Il JAL `0x0C0127B3` a `0x2FDB8` inoltra
lato e slot dai globali `0x111CDC` e `0x111CE8`, carta e chiave da
`0x111CB8` e `0x111CBC`. La callback azzera poi `0x111CC8`.
Il test predispone lo stato di selezione. Restano da comporre la
selezione iniziale e il consumo della richiesta nella stessa prova.

REA locale in `build/evidence/5g10_221/rea-matcher.json` e
`rea-matcher-callers.json`. Stato host-only.

## 5G10.222 — Promozione e dispatch della richiesta di Sakuretsu

La prova riprende la richiesta prodotta dalla callback di conferma
`0x2FCB8`. La promozione originale `0x4DE54` copia tutti i 24 byte
da `0x10C9E0` a `0x10CCE0` e riduce a zero il contatore pending.
Con una richiesta respinta, il contatore active resta a zero.

Il dispatcher di preparazione `0x496C4` legge `row+20` a `0x496E0`
(opcode `0x8C420014`) e chiama `0xA4988` via `jalr` a
`0x496F0`. Sakuretsu prepara l’operando a `entry+8`: lato e
slot dell’attaccante, chiave fisica e generazione. La word a
`entry+20` conserva il payload della notifica. La fixture usa una
chiave dell’attaccante diversa da entrambe le chiavi della trappola
e dai payload di prova.

Il dispatcher di risoluzione `0x49744` legge `row+4` a `0x497D4`
(opcode `0x8C420004`) e chiama `0x7835C` via `jalr` a
`0x497E4`. Nello stesso slot, con carta dello stesso ID e chiave
fisica diversa da quella preparata, il resolve termina prima di
calcolare la maschera di movimento. Con l’attaccante invariato
raggiunge `0xCA0C0` con il solo bit di quello slot.

`python3 tests/test_native_attack_group0_matcher_mips.py` aggiunge
224 scenari host MIPS, di cui 64 producono una richiesta e arrivano
al dispatch. Per ogni richiesta ammessa vengono provati sia
l’attaccante invariato sia la sostituzione fisica. La fixture
invoca promozione e dispatcher direttamente, controlla predicati e
memcpy e intercetta il calcolo della maschera a `0xCA0C0`. Restano
da collegare la selezione iniziale, il ciclo di catena e il
movimento finale nella stessa prova. Evidenza REA locale in
`build/evidence/5g10_222/rea-dispatch.json`. Stato host-only.

Per integrare il ciclo di catena, la scansione allineata delle
sezioni eseguibili trova tre JAL diretti verso `0x496C4`:
`0x2F74C`, `0x4B2E8`, `0xA9228`. Nel primo, il delay slot
inoltra `s0` e il ramo positivo imposta il bit 0 di `entry+4`
e avanza lo stato a `0x10C9DE`. Nel frame di risoluzione,
`0x4D200` chiama `0x49744(s5,s1)` dopo il controllo di
differimento, poi salva il risultato a `0x10CF88`. I due
frammenti sono documentati dagli output REA locali
`rea-prepare-caller.json` e `rea-frame-calls.json`. Questi
callsite sono verificati staticamente.

## 5G10.223 — Dalla richiesta al Cimitero tramite FIFO nativa

La prova estende la 222 oltre `0xCA0C0`. Il motore esegue il
calcolo della maschera e percorre `0xC9D80 → 0xC9564`. Nel
buffer a `0x10D0C8` si osserva prima il comando 0x29 della
preparazione con lato, slot, chiave e generazione, seguito dal
comando 0x31 di movimento con destinazione 14 e flag 0x100.
Il pump originale `0xCE07C` consuma entrambi, passando dai
consumer `0xD1D80` e `0xD203C`. Il test verifica lo svuotamento
dello slot e l'inserimento nel Cimitero con ID e chiave conservati.

Dopo la sostituzione dell'attaccante con un'altra copia dello
stesso ID, resta in coda il solo 0x29 già emesso durante la
preparazione. Il 0x31 non viene accodato, la copia sostitutiva
resta sul campo e i contatori di entrambi i Cimiteri restano a
zero. Nelle prove il bit 13 del descrittore codifica il
proprietario e partecipa alla chiave fisica a 9 bit. La fixture
allinea proprietario e controllore in questa matrice.

`python3 tests/test_native_attack_group0_matcher_mips.py` aggiunge
224 casi host, di cui 32 spostamenti e 32 sostituzioni dopo
l'ammissione. La fixture predispone la conferma, invoca
promozione e dispatcher direttamente e controlla la preparazione
della maschera a `0xC7B2C`, alcuni predicati foglia, le import e
le notifiche secondarie emesse durante la risoluzione. Selezione
iniziale e frame di catena restano da comporre. Stato host-only.
Output REA locali `build/evidence/5g10_223/rea-masked-dispatch.json`
e `rea-fifo-consumers.json`.

Per il seguito, REA registra in `rea-deferred-preparation.json`
un percorso che seleziona il contesto attivo con `0x10CE64`.
`0x2F6A4` usa lo stato a `0x10C9DE` per preparare e
serializzare tramite comando 0x1B. `0x2F7B8` usa lo stato
separato a `0x10C9DF` per la risoluzione e la serializzazione
0x19. Questa ricognizione è statica. La corrispondenza fra il
percorso differito e il frame locale di Sakuretsu va verificata
prima di usarlo per colmare il passaggio mancante.

## 5G10.224 — Frame di risoluzione, stadi 5–6

La prova predispone lo stadio 5 dopo la promozione e la
preparazione. Da quel punto esegue due invocazioni di `0x4BA48`.
La prima seleziona la richiesta attiva in `0x10CE6C`, porta
`0x10CF84` a 6 e inizializza `0x10CF88` a 128. La seconda
raggiunge il JAL `0x0C0125D1` a `0x4D200` e il dispatch
`0x49744(0x10CCE0, 0)`. Il secondo argomento nel delay slot
è il puntatore alla richiesta precedente, nullo in questi casi.
Il frame conserva il risultato zero del callback in `0x10CF88`
e avanza allo stadio 7.

La variante aggiunge 224 casi host MIPS alla stessa regressione
della 223. Tra le richieste ammesse, 32 raggiungono il Cimitero
e 32 verificano la sostituzione con lo stesso ID. Rimangono
predisposti lo stato iniziale di catena, il completamento della
selezione e alcuni predicati foglia. Il frame di catena dopo lo
stadio 6 resta fuori da questa prova. Evidenza REA locale
`build/evidence/5g10_224/rea-chain-stage6.json`.

## 5G10.225 — Conferma di una trappola già sul campo

La callback di campo `0x2FA20` ricava lo slot sommando
`0x111CE0` e `0x111CE4`. Se il mezzo word di stato a
`field+8` è zero, il JAL `0x0C030915` a `0x2FAA0` chiama
`0xC2454` e imposta il gruppo a 0 nel delay slot. Il producer
emette `{0x35 | (lato << 15), slot, 1, 4}` nella FIFO.
La callback scrive temporaneamente 1 nello stato dello slot,
chiama il matcher `0x49ECC` da `0x2FB60` quando l'argomento
di conferma vale zero, ripristina lo stato e azzera `0x111CC8`.

112 casi MIPS in `tests/test_native_attack_group0_matcher_mips.py`
verificano entrambi i lati, gli slot 5 e 9, due chiavi, il comando
0x35 e l'ammissione dal buffer con i controesempi già in uso.
La scelta dello slot è predisposta. Il consumer del comando
0x35 e il collegamento completo con il frame sono ancora da
eseguire in questa variante. La voce 0x35 nella tabella
`0x10A21C` punta a `0xCDC4C`, che chiama `0xD11FC`.
Evidenza REA locale `build/evidence/5g10_225/rea-field-confirmation.json`.

## 5G10.226 — Conferma sul campo, comando 0x35 e risoluzione

La matrice usa la conferma di campo della 225, poi lascia
consumare il comando 0x35 a `0xCE07C` prima della promozione.
La tabella invia il comando a `0xCDC4C`, dove il JAL
`0x0C03447F` chiama `0xD11FC`. Lo stato della trappola a
`field+8` passa da 0 a 1 dopo il consumo. Questo cambiamento
avviene anche se il matcher dell'evento non accetta la
richiesta, perché il comando è emesso prima del match.

Per le richieste ammesse, la stessa prova attraversa gli stadi
5–6 e verifica i comandi di movimento. Su 224 scenari host,
32 arrivano al Cimitero e 32 verificano che una sostituzione
fisica con lo stesso ID resti sul terreno. Gli altri coprono
le notifiche respinte. La fixture predispone la scelta dello
slot, invoca promozione e preparazione e parte dallo stadio 5.
Le dipendenze foglia restano controllate come nella 223.
Riproduzione: `python3 tests/test_native_attack_group0_matcher_mips.py`.
Disassemblato REA locale in
`build/evidence/5g10_226/rea-command35-consumer.json`.

La versione finale della fixture passa lato, base e offset a
`0x314B8` e usa il puntatore originale ottenuto da `0xD761C`.
`0x31528` scrive l'ID letto dal descrittore, `0x31578` scrive
la chiave ricomposta dal bit 13 e dai bit 22–29. Le prove
verificano entrambe le scritture prima di confermare. La scelta
della posizione viene fornita come argomento alla routine
nativa. Evidenza REA in `rea-selection-writes.json`.

## 5G10.227 — Ingresso del frame allo stadio 0

Dopo conferma, consumo di 0x35, promozione e preparazione,
la fixture avvia `0x4BA48` allo stadio 0. Nei 64 casi
ammessi il binario avanza autonomamente
`0 → 2 → 4 → 5 → 6 → 7`. Fino allo stadio 5 non invoca
il resolver. Lo stadio 6 consegna la richiesta attiva con
fase 128 al dispatcher nativo. Sono verificati sia il
movimento al Cimitero sia il rifiuto della copia sostitutiva.

La matrice aggiunge 224 casi host. Restano predisposti la
scelta iniziale, la promozione, la preparazione e l'ingresso
nel frame. I confini controllati includono `0x66ED0`,
`0xA32E0` e la risposta di `0xFC188`, chiamata con JAL
`0x0C03F062` a `0x4CE84`. Il percorso osservato salta gli
stadi 1 e 3. Evidenza REA in
`build/evidence/5g10_227/rea-frame-entry.json`.
Riproduzione: `python3 tests/test_native_attack_group0_matcher_mips.py`.

## 5G10.228 — Selezione di due copie sul campo

`0x10C20(lato, riga, argomento)` esamina gli slot 0–10
cercando l'ID presente nella riga. Ricostruisce la chiave
fisica dal descrittore a `0x10DE4–0x10E24` e invoca il
predicato della riga a `0x10E68`. Se il predicato rifiuta,
prosegue allo slot successivo. Se accetta, `0x10E8C`
(JAL `0x0C00C52E`) invoca `0x314B8` con lato, slot,
offset zero e modalità 3 nel delay slot.

`python3 tests/test_native_set_trap_selector_mips.py` verifica
otto scenari, entrambi i lati con due Sakuretsu dello stesso
ID negli slot 5 e 9 e con chiavi distinte. Copre la prima
copia, il rifiuto della prima seguito dalla seconda, entrambe
ammesse e nessuna ammessa. Nei casi positivi la conferma
`0x2FA20` usa i dati scritti dal selettore e produce una
singola richiesta con lo slot e la chiave attesi. Il caso
senza vincitore non inizializza la selezione o la coda.
La riga del selettore e il suo predicato, le verifiche foglia
e il fallback Mano sono controllati. Resta da identificare
la provenienza della riga e la gestione della risposta
interattiva. Questo è un percorso nativo di scelta del
candidato con predicato controllato. Stato host-only.
REA locale: `build/evidence/5g10_228/rea-selector.json`.

I JAL diretti al selettore sono `0x11024`, `0x110A4`,
`0x1112C` e `0x1C9F0`. Passano righe da 8 byte delle
tabelle a `0x10E1C0`, `0x10E9C8` e `0x0FF458`.
La scansione statica delle righe indirizzate da questi loop
non trova 5799 come prima word. Il risultato evita di
attribuire a Sakuretsu il percorso tabellare originale in
base alla sola riuscita con la riga di prova. Il percorso
di scelta effettivo della carta rimane da trovare. Evidenza
REA supplementare in `rea-selector-table-callers.json`.

## 5G10.229 — Disponibilità di risposta e dispatch di conferma

`0xAA698(lato, filtro)` scansiona gli slot 0–10 di entrambi
i lati e, per uno slot occupato, chiama `0x63FE0` al JAL
`0x0C018FF8` di `0xAA6EC`. La fattibilità riceve un
contesto con lato dello slot, posizione, ID e chiave fisica.
Se la fattibilità passa e il filtro è attivo, `0xAA708`
chiama `0xAA0C0`. Nei 96 casi di prova `0x12` passa
quel filtro con payload 0 o 1, mentre `0x1A` viene saltato.
Con il filtro spento, basta la fattibilità positiva. Il
risultato è un booleano e la coda rimane vuota. La
fattibilità finale di campo e il fallback sono controllati.

La prova delle due copie entra anche nel gestore
`0xAAD84` allo stato 11, impostato dalla fixture. Con
selezione attiva in modalità 3 avanza allo stato 30 senza
accodare. La chiamata successiva instrada lo slot di campo
a `0x2FA20` da `0xAB1B8` (JAL `0x0C00BE88`) e
aggiorna `0x10D068` a 1 e `0x10D064` a 0. Con
selezione assente, lo stato 11 torna a 5 senza accodare.
La scelta interattiva a monte e l'annullamento utente
restano da riprodurre. La prova usa ancora la riga di
selezione controllata della 228.

Riproduzione: `python3 tests/test_native_attack_response_scan_mips.py`
e `python3 tests/test_native_set_trap_selector_mips.py`.
Evidenze REA locali in `build/evidence/5g10_229/`.

## 5G10.230 — Classificazione dei trigger di battaglia

| Codice | Trigger | Contratto del producer osservato |
|---|---|---|
| `0x12` | Dichiarazione d'attacco, `EVENT.ATTACK_DECLARED` | `0x34870` pubblica il booleano `0x10C5B8 == 0`. Il payload non identifica il mostro. Il lato e lo slot dell'attaccante sono in `0x10C5A0` e `0x10C5BC` nel punto osservato. |
| `0x13` | Passaggio separato del Battle Step | `0x348C4` pubblica zero quando `0x10CE68` è attivo nel ramo osservato. Il matcher di Sakuretsu respinge questo codice. |
| `0x14` | Ingresso nel Damage Step, `EVENT.DAMAGE_STEP_STARTED` | `0x35800` pubblica la word costruita a `0x3492C–0x34978`: da byte basso a byte alto contiene lato attaccante, slot attaccante, lato bersaglio e slot bersaglio. |

Il confronto `python3 tests/test_native_battle_trigger_codes_mips.py`
esegue 24 combinazioni dei frammenti originali di pubblicazione
sullo stesso buffer in append. I frammenti sono avviati
separatamente con lo stato di battaglia predisposto. L'ordine
in buffer è imposto dalla fixture e serve a confrontare i payload.
Le prove 218–229 forniscono i casi indipendenti di producer,
ammissione di Sakuretsu e risposta. `0x12` è classificato come
dichiarazione, mentre la risposta di Sakuretsu richiede anche
payload non nullo e lato avversario.

I simboli Lua per `0x12` e `0x14` esistono già. Il producer
G1 di `0x12` applica filtri nativi per ID e usa la chiave
della carta accodata. Una notifica nel buffer non dimostra
l'ammissione G1 di ogni carta custom. Per estendere la copertura,
la priorità è un producer separato che conservi attaccante e
titolare dell'effetto, non l'interfaccia di conferma della trappola.
Evidenze locali REA in `build/evidence/5g10_230/`.

## 5G10.231 — Ammissione G1 con attaccante separato

La prova esegue `0x49E40 → 0x65AE0 → 0x654B0 → 0x49520`
sul PRX EU. Usa una riga G1 già esistente a `0x1071E4`
(ID 6484) e sostituisce in memoria della fixture solo i
puntatori di condizione e scansione dei bersagli. Il
dispatcher legge la condizione da `row+12` a `0x49558`
e la invoca con `jalr` a `0x49570`.

Negli otto casi, due copie dello stesso ID su lati opposti
hanno chiavi distinte 258 e 511, scambiate tra le prove.
Il callback riceve il titolare nei campi sorgente e
l'attaccante nel payload a `context+20`, codificato
secondo il tag già usato dagli observer. L'esito zero
lascia pending vuota. L'esito uno inserisce la richiesta
e conserva il payload originale. La riga di prova
simula il contratto del broker senza eseguire Lua o
installare un hook nel PRX. La stessa ricerca ha trovato
che l'ID 6092 compare nella tabella di un altro gruppo,
perciò è inadatto come riga G1 di riferimento.

Riproduzione:
`python3 tests/test_native_attack_custom_admission_mips.py`.
Evidenza REA locale in `build/evidence/5g10_231/rea-g1-admission.json`.

## 5G10.255 — Dichiarazione d’attacco e ingresso nel Damage Step per Lua

Il plugin aggancia due JAL indipendenti al publisher originale `0xA9E94`.
Per `EVENT.ATTACK_DECLARED`, `0x34870` contiene `0x0C02A7A5` e il
delay slot `0x34874` contiene `0x38450001`. L’attaccante è letto da
`0x10C5A0` e `0x10C5BC`, rispettivamente lato e slot. Per
`EVENT.DAMAGE_STEP_STARTED`, `0x35800` contiene la stessa JAL e il
delay slot `0x35804` contiene `0x24040014`. Una richiesta nativa
separata chiama `0x49E40` a `0x357F4`. Il lato e lo slot
dell’attaccante sono i due byte meno significativi del payload del
publisher. I due byte superiori descrivono il bersaglio e vengono
consegnati intatti al publisher.

I wrapper catturano l’identità fisica prima di invocare il publisher
originale una volta con gli argomenti nativi. Poi esaminano i mostri
scoperti di entrambi i lati e accodano le sottoscrizioni tramite
`0x49E40`, con una sola registrazione G1 per carta. In Lua
`event.card` identifica l’attaccante e `ctx.self` il titolare.
Il confronto fra i due separa copie dello stesso ID. L’installatore
convalida la JAL rilocata e conserva il delay slot. Ogni sito è
opzionale e il suo esito è registrato con `[TF1OBS]`.

Evidenze REA locali in `build/evidence/5g10_255/`, con provider
PSP objdump in container senza rete. Riproduzione host con
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
La distruzione in battaglia resta un percorso distinto. PPSSPP
non eseguito in questa fase.

Per la distruzione in battaglia, REA conferma il ramo `0x37FAC`,
che salta la richiesta se s1 è zero. La chiamata
`0x37FEC → 0x49E40` costruisce il codice G1 `0x16` con il lato
da `s2+0`, lo slot da `s2+4`, l’ID da `s2+0x10` e la
chiave da `s2+0xC`. Il terzo argomento viene da `sp+0x94`.
Per un nuovo observer va ancora provato quando quel descrittore
rappresenta il distrutto e se la chiave resta risolvibile dopo
la transizione di zona. Evidenza locale `rea-battle-destroyed.json`.

Il controllo a monte è specifico per carta. `0x37DB4` legge
`s2+0x10`, `0x37DC0` azzera s1 e i rami successivi scelgono
se impostarlo o copiarlo da s6 prima dell’accesso a `0x37FAC`.
Il solo hook a `0x37FEC` erediterebbe quindi il filtro nativo e
non coprirebbe le distruzioni di mostri arbitrari. Evidenza locale
`rea-battle-destroyed-setup.json`.

## 5G10.256 — Distruzione in battaglia per Lua

Le due JAL dirette a `0xCAAD0` sono `0x37DAC` e `0x38A2C`.
Il primo ramo costruisce il payload dal distrutto in s3, il
secondo dal distrutto in s2. I due builder compilano chiave a
9 bit, lato al bit 9, slot ai bit 10–13 e indicatore di
distruzione al bit 15. Il filtro per carta della richiesta
G1 originale rimane attivo e indipendente dalla pubblicazione.

`0xCABA0` contiene la JAL `0x0C02A7A5` a `0xA9E94`, con
delay slot `0x24040016`. Segue `0xCABCC → 0xC8844` con
puntatore del distrutto, lato e slot. Nel wrapper, il
soggetto viene acquisito prima del publisher e accettato
solo se slot e chiave combaciano con l’istanza sul terreno.
La coda nativa continua a ricevere il riferimento al
titolare G1. In una condizione Lua `event.card` indica il distrutto e
`ctx.self` il titolare dell’effetto. Il bit 15 è usato
all’interno di questo publisher di battaglia, dove è
verificata la provenienza. Il campo destinazione rimane
opaco al wrapper.

`python3 tests/test_native_battle_destruction_reason_mips.py`
verifica 16 contrasti di payload e 18 casi originali d’ordine
publisher/movimento con endpoint controllati, inclusi cambi
di destinazione e slot fuori dai mostri. I test scoped
verificano copie con lo stesso ID, chiave non più valida,
bit di distruzione assente e installazione rilocata.
Evidenze REA in `build/evidence/5g10_256/`. PPSSPP non eseguito.

## 5G10.285 — Evento Lua del Battle Step

`EVENT.BATTLE_STEP` usa il sito `0x348C4 → 0xA9E94`,
JAL `0x0C02A7A5` e delay `0x00002821`. Nel ramo
osservato, `0x3259C` deve restituire zero e
`0x10CE68` deve essere attivo. Il producer pubblica
`0x13` con payload zero e azzera il flag.
L'hook conserva la chiamata originale e verifica
l'identità presente nel lato e slot dell'attaccante
a `0x10C5A0` e `0x10C5BC`. La condizione Lua
riceve l'attaccante come `event.card`.

La sequenza resta distinta dalle pubblicazioni
`0x12` e `0x14`. Il trigger segnala il passaggio
nativo osservato. L'ammissione G0 della risposta
Sakuretsu segue il proprio percorso.
REA e log in `build/evidence/5g10_285/`.

## 5G10.286 — Notifica di calcolo del danno per Lua

`EVENT.DAMAGE_CALCULATION` usa il codice esatto
`0x0D` da `0x35FB0 → 0xA9E94`. Il delay
`0x2404000D` è conservato e il payload nativo
da sp+44 passa intatto. Le richieste originali
a `0x35F40` e `0x35FA4` rimangono separate
dal publisher. Il wrapper riusa la lettura delle
coordinate native dell'attaccante. Una condizione
Lua riceve `event.card` con l'attaccante fisico.
La notifica non espone l'importo del danno e
non introduce un meccanismo di modifica del calcolo.

REA e log in `build/evidence/5g10_286/`.
Prove con `tests/test_native_notification_batch_mips.py`,
test scoped C/Lua e `make all`. PPSSPP non eseguito.
