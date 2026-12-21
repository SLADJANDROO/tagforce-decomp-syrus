# Rapporti 075

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## rapporto-5g10-75

# TF1Effects 5G10.75 — banish della carta selezionata nel Cimitero

2026-11-15. Questa sessione implementa due estensioni reali:74 selezione dal
proprio Deck con trasferimento in Mano;75 banish della carta scelta nel proprio
Cimitero. Nessun PPSSPP, nessuna dichiarazione di copertura universale.

## Nuovo contratto Lua

```
return effect {
    target = {zone="graveyard", player="self", count=1},
    resolve = function(ctx) ctx:banish_selected_graveyard() end,
}
```

Nuovo comando21; riuso selezione nativa G0/G3, CardRef fisico e SDK esistente.
Metodo senza argomenti, solo propria GY; nessun filtro/costo/target G1/opponent.
Rifiuta Hand/Deck e riferimenti spostati. Fallimenti bloccano i comandi successivi;
errori Lua eliminano quelli non eseguiti. Nessun rollback di mutazioni già inviate.
74 consente target zone="deck", selected_to_hand(), poi shuffle_deck() esplicito.

## Reverse

REA C40F4/C4140: comando33, sorgente0E, seriale fisico9 bit. Il primo helper
normalizza la causa a booleano, il secondo conserva i flag16 bit. Il bridge usa
la causa relativa selected.player!=controller, non il numero assoluto del player.
Caller originale5E4D8 passa causa0. Nessuna falsa etichetta di distruzione/evento.
Evidenze complete e limiti: SELECTED_GRAVEYARD_BANISH_LUA.md nella cartella
handoff. Il reverse continua a mantenere distinti producer, notifiche e G1.

## Test e build

Log locali:build/evidence/5g10_74 e5g10_75.
-74:58 opcode,48 resolver MIPS isolati; Lua/C per entrambi giocatori, selezione,
  copie ID uguale/reindex, shuffle esplicito e failure. Suite completa/make all PASS.
-75:6144 leaf MIPS originali su512 chiavi/entrambi giocatori/cause0,1,2.
-75:SDK C reale verifica pointer/reindex/cause relativa e rifiuti; fixture Lua
  usa worker/bridge/registry reali e mutazioni controllate. Suite completa finale
  PASS exit0, varianti Lua PASS, make all PASS. Build da ZIP estratto pulito PASS
  e PRX byte-identico; test privacy/determinismo packaging PASS.

PRX finale SHA256:
9230678f7e24f100bdec0dc6ed6c8692f75b3c44560f7dd821f28f7899635d8b.
Tentativi falliti di fixture/runner sono preservati nel diario/log e distinti
dalla verifica finale riuscita.

Gli effetti esterni durante CPU test sono mock espliciti; nessuna prova di
ammissione della coda, animazione o banish nel gioco. Originali privati invariati.

```
python3 tests/test_lua_offfield_selection.py
python3 tests/test_deck_to_hand_mips.py
python3 tests/test_selected_gy_banish_mips.py
python3 tests/test_selected_gy_banish_sdk.py
bash scripts/codex/run_checks.sh --full
make all
```

## File e limiti

Engine/native/header, fixture condivise e runner aggiornati; nuovi test SDK/MIPS,
report74/75, contratti e diario. Vecchi script e cinque HERO conservati.
Restano aperti all-events, sovrapposizione di più effetti sullo stesso trigger,
filtri/costi off-field, evocazioni e lifecycle continuo su carte/giocatori.

---

## rapporto-5g10-76

# TF1Effects 5G10.76 — rimettere e mescolare la carta scelta

Implementato ctx:shuffle_selected_into_deck(), comando22, per una carta scelta
nella propria Mano o Cimitero con selettore statico G0/G3. Riusa i due adattatori
SDK e lo shuffle nativo. Non è il ritorno in cima/fondo, non è un costo, non
accetta Deck/opponent né filtri nuovi. Dettagli:SELECTED_SHUFFLE_LUA.md.

REA: C3068 usa indice corrente Mano; C310C chiave fisica e gate di rifiuto.
La destinazione alternativa resta nativa. Callback originale7B714 richiama
C310C(mode1), con registrazione4310 a file10794C. Due nuovi record REA completi.

PASS:4100 esecuzioni MIPS isolate, inclusa EXT originale, con chiamate esterne
mock; SDK C reale su indice/identità, reindex/failure e mutazione parziale; Lua/C
su entrambi controller, origini, argomenti errati, failure stopping e shuffle.
Suite completa PASS, varianti Lua PASS, make all PASS. Nessun PPSSPP.

File:engine/native/header, shared fixture, test SDK/MIPS,runner,report/contratto.
Log:build/evidence/5g10_76/. PRX76 SHA256:
c42c5b024217861cad5d12a3939240d613d470c824399c4a68c268fe3830a241.
Nessuna nuova funzione continua o evento G1 dichiarato completo.

---

## rapporto-5g10-77

# TF1Effects 5G10.77 — nuove primitive istantanee native

2026-11-15. Due implementazioni in questa sessione, con REA e tracciamento.

## 76: rimettere e mescolare una carta scelta

ctx:shuffle_selected_into_deck(), comando22, propria Mano o Cimitero,
una carta via selettore statico G0/G3. Riusa adattatori originali e shuffle
nativo; conserva destinazioni alternative e rifiuti. Dettagli nel rapporto76
e SELECTED_SHUFFLE_LUA.md.4100 esecuzioni MIPS isolate più SDK/Lua e regressioni.

## 77: bandire coperta una carta scelta in Mano

ctx:banish_selected_hand_facedown(), comando23. Solo propria Mano, nessun
argomento/flag arbitrario/costo/ritorno differito. API e getter reali verificano
identità fisica, indice corrente e limiti prima di C39D4(...,0x80).
Conservata la notifica originale1E senza chiamarla GY-only.

Contratto:docs/CODEX_HANDOFF/SELECTED_HAND_FACEDOWN_LUA.md.

```
return effect {
    target = {zone="hand", player="self", count=1},
    resolve = function(ctx) ctx:banish_selected_hand_facedown() end,
}
```

## Risultati

4096 casi sul MIPS originale77 (512 chiavi/entrambi giocatori/flag0,1,80,81),
con enqueue/notifica esplicitamente mock. SDK77 collega tf1_api.c e il getter
fisico reale; solo lookup/resolve/mutazione nativa sostituiti con stub ABI x86
in memoria di prova. Rifiuti verificati per copia fisica diversa con stessoID,
conteggio/operando assente e motore assente; reindex corretto.
Worker/bridge/registry Lua reali:entrambe origini76, entrambi controller,
wrongzone/argomenti, error rollback e failure stopping. Nessun campo segreto
esportato tramite ctx.targets. SDK76 verifica fallimento dopo movimento prima
shuffle come mutazione parziale, senza inventare undo.

PASS full regressioni76 e77, varianti Lua, make all76/77, cinque HERO intatti.
Build da ZIP estratto pulito PASS, PRX byte-identico alla build principale;
nessun warning/error di compilazione. Test packaging privacy/determinismo PASS.
Nessuna conferma PPSSPP/gameplay; istruzioni isolate non provano G1 admission,
animazioni o stato finale del duello. Originali privati invariati.

PRX77 SHA256:
32d3b18f11a7bf2e1dc71f3e4f8f8433fb4d764f93b3eaef2daf168d1344f9bc.
Comandi: bash scripts/codex/run_checks.sh --full; make all.
Log:build/evidence/5g10_76 e5g10_77. Report e diario mantengono le prove REA,
indirizzi/campi, contratti e limiti. ZIP esclude PRX originali/ISO/salvataggi.

## Limiti e prossime dipendenze

Non sono completati tutti gli eventi, i filtri/costi off-field, le evocazioni,
gli effetti multipli sovrapposti e il lifecycle continuo su carte/giocatori.
Le nuove primitive sono manuali G0/G3; nessun dispatcher parallelo, patch per
carta o simbolo evento ipotetico introdotto. Proseguire su contratti nativi
indipendenti mentre rimane aperta l'ammissione degli altri eventi.

---

## rapporto-5g10-78

# TF1Effects 5G10.78 — filtro Mostri e dipendenze header

Aggiunto target.kind="monster" al selettore nativo statico propria Mano/GY/Deck.
Nessun kind mantiene tutte le carte. Predicato C nativo, ricontrollato sulla
scelta e prima della risoluzione; nessun callback Lua sul thread del motore.
Contratto e prove:OFFFIELD_KIND_FILTERS.md (esteso alle Magie in79).

REA ADBCC/Monster Reborn distingue FC150 dal gate separato di rianimazione.
CPU test originale verifica positivi/negativi e ordine, con import/pool mock.
Lua focused/full78 PASS; make all78 PASS. Il primo fixture SDK aveva un byte
in eccesso nel codice stub host: non era PASS, corretto e rieseguito in79.

Aggiunte dipendenze -MMD/-MP, inclusione/cleanup .d e marker config per ricompilare
oggetti preesistenti. Riproduzione prima-fix su estrazione77: manca registry.d.
Verifica PSPDEV effettiva dopo-fix:PSP_HEADER_DEPENDENCIES.md e rapporto79.

PRX78 SHA2565c41b8b0eaab38805adf6fa77a7468f6da9587b3d2a2753200a4440c02701a7a.
Solo static/host/CPU isolata/PSPDEV, nessuna prova PPSSPP o completamento eventi.

---

## rapporto-5g10-79

# TF1Effects 5G10.79 — selezioni tipizzate native

2026-11-15. Implementazioni reali78/79 e correzione build; nessun PPSSPP.

## Nuovo contratto

```
return effect {
    target = {zone="graveyard", player="self", count=1, kind="spell"},
    resolve = function(ctx) ctx:selected_to_hand() end,
}
```

kind="monster" o "spell", opzionali. Senza kind si mantiene la selezione
precedente. Propria Mano/GY/Deck, una carta, G0/G3; nessun filtro Lua generico,
costo/opponent/G1 nuovo. Il predicato limita il pool nativo ed è ricontrollato
sulla carta selezionata, oltre a player/zona/identità fisica/count.

## Reverse verificato

-78: Monster Reborn4842, enumeratoreADBCC, FC150 adADC20 prima del distinto
  gate rianimazioneE9A88. Nessuna regola di rianimazione importata nel filtro.
-79: enumeratoreAD5E0 confronta FC0F0==22 adAD624/AD62C. Binding originali
 4434/Mago della Fede e5354/Riproduzione Magica byte-verificati.
Due record REA completi, originali invariati. Offset/opcode, esempi positivi e
negativi, limiti:docs/CODEX_HANDOFF/OFFFIELD_KIND_FILTERS.md.

## Build robusta

Prima della correzione gli oggetti PSP non tracciavano gli header: prova su
estrazione77 fallita perché registry.d assente. Makefile.psp genera e include
.d con -MMD/-MP e marker config per aggiornare gli oggetti preesistenti.
Campo kind aggiunto dopo zone, preservando l'offset precedente.
Test su estrazione79: toccare solo include/tf1_lua_native.h ricompila realmente
registry.o e mantiene il PRX identico. Dettagli:PSP_HEADER_DEPENDENCIES.md.

## Test

PASS full regressioni78/79; varianti runtime-context PASS; focused finali PASS.
SDK reale per tutti3 i contenitori ed entrambi i player: positivi/negativi,
zero ID, assenza motore, compatibilità senza filtro. Worker/registry reali:
wrong kind, modifica tipo dopo selezione, pool senza corrispondenze, valori
numerici/funzioni/tabelle e stringhe con NUL rifiutati.
Enumeratori originali eseguiti in Unicorn con getter/gate/insert esplicitamente
mock; separata verifica dei binding originali. Nessuna prova gameplay/UI/queue.
Primi errori nelle fixture C (indentazione/initializer stub host) conservati,
corretti e distinti dai risultati finali, senza dichiararli PASS.

PASS make all, cinque HERO; build ZIP pulito identica; test dipendenze header
PASS dopo-fix; nessun warning/error dei due build log. Packaging privacy e
determinismo PASS. Originali proprietari esclusi dallo ZIP.
PRX79 SHA256:
d5f19ad24a4711d4a87050817ba1114ba92d06bab19d783ff76eefe5303af2cb.

```
python3 tests/test_lua_offfield_selection.py
python3 tests/test_offfield_monster_predicate_sdk.py
python3 tests/test_native_monster_enumerator_mips.py
python3 tests/test_native_spell_enumerator_mips.py
bash scripts/codex/run_checks.sh --full
make all
# Solo su estrazione isolata già compilata:
python3 tests/test_psp_header_dependencies.py build/clean-79-source
```

Log/evidenze:build/evidence/5g10_78 e5g10_79. Diario continuo:CODEX_PROGRESS.md.
Modificati engine/native/candidate registry/header, Makefile.psp, fixture/runner,
.gitignore; aggiunti test SDK/MIPS/build, contratti e rapporti. Nessun nuovo
hook o dispatcher. Eventi completi, filtri più ricchi/costi, effetti multipli
sovrapposti e lifecycle continuo su carte/giocatori rimangono aperti.

---

## rapporto-5g10-80

# TF1Effects 5G10.80 — filtro Trappole

Aggiunto kind="trap" al selettore statico propria Mano/GY/Deck, una carta,
G0/G3. Usa il predicato SDK base-type23, sia nel pool sia nella verifica della
carta fisica selezionata. Nessun effetto originale/costo/timing importato.

REA: enumeratore originaleB1010 di Un Gatto della Sfortuna, binding5520 a
file10B418, chiamataFC0F0/confronto23 prima dell'inserimento nel proprio Deck.
Test MIPS originale e SDK reale su entrambi controller PASS; import/insert
del test CPU esplicitamente mock. Regressioni complete e make all PASS.
PRX80 ac7ea4d4f0554a7138812562a56f65756e157c1145c74562ed0d7d5ed741431a.

Prove/contratto:docs/CODEX_HANDOFF/TRAP_FIELD_KIND_FILTERS.md.
Log:build/evidence/5g10_80. Nessun PPSSPP/gameplay proof o evento nuovo.

---

## rapporto-5g10-81

# TF1Effects 5G10.81 — Magie Terreno e altre Magie

Aggiunti kind="field_spell" / "nonfield_spell". Entrambi richiedono prima
base-type22, poi FC108==2 / !=2. kind="spell" mantiene tutte le Magie native.
Propria Mano/GY/Deck,count1,G0/G3; filtro nel pool e ricontrollo fisico.

Il frammento originaleF1AA8 dimostra classificazione/instradamento, non rifiuto:
Field2 usa slot10, altri sottotipi testati usano helper S/T. Non copiamo questa
collocazione come effetto automatico del filtro. Sei frammenti MIPS isolati PASS,
con helper esterni mock. Matrice SDK reale: tutti5 filtri+ANY,tutti3 contenitori,
entrambi player; una Trap con sottotipo2 non diventa Field Spell. Lua/registry
reali verificano selezione valida e cambio classificazione prima del resolve.

Regressioni complete81 PASS, make all PASS, varianti runtime-context PASS.
PRX81 4ad2301a90ab2470d31726b7bb19ef798ef717e41c6e85d90ba3bdecd0c0f214.
Contratto/REA:TRAP_FIELD_KIND_FILTERS.md. Log:build/evidence/5g10_81.
Nessun PPSSPP o completamento di tutte le famiglie evento.

---

## rapporto-5g10-82

# TF1Effects 5G10.82 — filtri più espressivi e validazione rigorosa

Questa sessione implementa80/81 e corregge una regressione del parser82.
Nessun PPSSPP; evidenze native tramite REA e CPU isolata, test C/Lua e PSPDEV.

## Nuove selezioni

kind="trap", "field_spell", "nonfield_spell" aggiunti a monster/spell.
Propria Mano/GY/Deck,count1,G0/G3; filtro nel pool nativo e ricontrollo sul
riferimento fisico. Spell conserva tutte le Magie; nessun kind conserva ANY.
Nessun costo/opponent/G1/callback filtro generico o nuova etichetta evento.

REA: enumeratoreB1010 di5520 verifica FC0F0==23 per le Trappole. F1AA8 instrada
Field2 allo slot10: è una distinzione di collocazione, non un rifiuto. Il nuovo
filtro Field richiede base-type22 e sottotipo2; nonfield richiede22 e !=2.
Non copiamo regole native di collocazione, costi o attivazione nel filtro.

Contratto, opcode, binding e cinque Evidence ID:
docs/CODEX_HANDOFF/TRAP_FIELD_KIND_FILTERS.md.

## Bug riprodotto e corretto

La chiave ["kind\0extra"] era accettata dal whitelist C, ma non letta da Lua
come "kind": il filtro opzionale poteva sparire. Riprodotto FAIL prima e PASS
dopo. Corretto anche il prefisso NUL nei valori zone/player del descrittore.
Stringhe valide e comportamento legacy preservati; nessun programma parziale
pubblicato per input malformato. Dettagli:LUA_DESCRIPTOR_BYTE_VALIDATION.md.

## Verifiche

80/81: full regressioni e make all PASS; matrice API reale su cinque filtri+ANY,
3 zone,2 player. Trap con sottotipo2 non diventa Field Spell. CPU test del Trap
enumeratore originale e6 frammenti di routing Field con import/helper mock.
82: log prima/dopo conservati; suite completa finale PASS exit0, varianti Lua
PASS, make all PASS. Build da ZIP pulito PASS con PRX identico; nessun warning
o errore di compilazione. Packaging privacy/determinismo PASS.
PRX82 SHA256:
142dca2d383999d73922faa44ca0ce06d2fdd2c9f89cd3954ef86726d80d7358. I test non provano UI, G1 admission o stato finale del gioco.

```
bash scripts/codex/run_checks.sh --full
python3 tests/test_5g5_runtime_context.py
make all
```

Modifiche:API/header SDK, parser/engine, native bridge/candidate registry,
fixture e runner; test Trap/Field MIPS e regressione input; rapporti80/81/82,
contratti, coverage e diario. Log:build/evidence/5g10_80..82.
ZIP completo con Makefile radice e cinque HERO; originali/ISO/salvataggi esclusi.

Restano aperti eventi completi, selezioni/costi G1, filtri più ricchi, effetti
multipli sovrapposti e lifecycle continuo sui mostri/giocatori. Questi progressi
non sono dichiarati completamento dell'obiettivo generale.

---

## rapporto-5g10-83

# TF1Effects 5G10.83 — selezione dalla zona bandite

Implementato zone="banished",player="self",count=1 sul selettore nativo G0/G3;
kind non ammesso. selected_to_hand riusa il percorso SDK C3E40. Nessuna nuova
coda, registrazione, etichetta evento o esposizione dei dati segreti via targets.

REA verifica pool B8A18, resolver DEB74, recovery C3E40 e caller originale9676C
Seme Primordiale5846. Non si copia la selezione originale di2 carte. Recupero
con destinazione alternativa resta nativo;1 indica dispatch, non carta in Mano.

PASS host Lua e API reale,8194 chiamate MIPS isolate,full runner,make all.
Getter/queue/property esterni mock espliciti nei test CPU; nessun PPSSPP.
Limiti e riproduzione:BANISHED_SELECTION_LUA.md. Log:build/evidence/5g10_83.
UI/visibilità carte coperte non verificate; filtri tipizzati bandite esclusi.

---

## rapporto-5g10-84

# TF1Effects 5G10.84 — recupero e ritorno delle carte bandite

Questa sessione aggiunge due percorsi reali83/84, con REA e tracciamento.

```
return effect {
    target = {zone="banished", player="self", count=1},
    resolve = function(ctx) ctx:shuffle_selected_into_deck() end,
}
```

Oppure selected_to_hand(). Proprie bandite, una carta, G0/G3, senza kind/costi/
callback filtro/opponent. Riferimenti fisici ricontrollati; indici non trattenuti.
Nuovo SDK return-to-Deck C41B0(player,key), seguito dallo shuffle nativo.
Comandi Lua19/22 esistenti, nessun nuovo opcode o hook/evento ipotetico.

## Prove e limite di timing

Pool/resolver/recovery verificati con6 record REA e originale invariato.
8194 esecuzioni isolate C3E40 e2050 C41B0, import/enqueue/helper mock espliciti;
API C reale e worker/bridge/registry Lua reali verificati separatamente.
Matrice:2 player,512 chiavi,owner/soggetto separati,lookup assente,destinazione
alternativa,reindex,rifiuti,failure stopping e mutazione parziale senza undo.

Il caller originale F31D4/F31E4 separa movimento e shuffle in fasi; il nuovo
SDK segue il batch immediato già usato per Mano/GY. L'ordine d'invio è testato,
non l'equivalenza temporale completa, RNG o completamento intermedio. Supporto
nativo generale a yield/continuazioni resta aperto. UI/visibilità delle bandite
coperte non verificata; perciò nessun filtro di tipo aggiunto a questa zona.

Contratto/offset/opcode/Evidence ID:BANISHED_SELECTION_LUA.md nella handoff.
Log:build/evidence/5g10_83 e84. Nessuna conferma PPSSPP/gameplay dichiarata.
Full regressioni83/84 PASS, varianti Lua e SDK legacy PASS; make all PASS.
Build da ZIP pulito PASS, PRX byte-identico, nessun warning/error nei due
build log; packaging privacy/determinismo PASS. PRX84 SHA256:
181c14cc615324516f9f5612cc992d76dbf25174ea2dc4011cf3de0d288daff9.

Modificati header/API Deck,engine/native,fixture/runner e report/coverage;
cinque HERO preservati. ZIP completo esclude originali/ISO/salvataggi.
All-events, selezioni/costi G1, multi-effetti sovrapposti e lifecycle continuo
rimangono incompleti: questi sono avanzamenti parziali, non il completamento.

---

## rapporto-5g10-85

# TF1Effects 5G10.85 — protocollo nativo completo

REA ricostruisce F30E4/Electrum6639: entrambe le pile bandite, ultima carta per
prima, fasi80/7F/7E/7D, shuffle dopo svuotamento e batch nativo C08C4/C0A10.
Non è la routine per una singola carta. Condizione originale76C34 separata.

Test CPU originale:8 scenari completi con applicazione coda esplicitamente
modellata; counterexample senza completamento riemette la stessa carta.
Batch originali verificati su nesting/reset/preservazione pending, command10
differito e precedenza block. Close non bilanciato produce underflow originale;
nessuna API Lua libera begin/end viene introdotta.

Due Evidence ID e limiti:NATIVE_PHASED_BANISHED_PROCEDURE.md. Nessun PPSSPP,
nessuna prova di esecuzione dello scheduler originale o RNG finale.
Implementazione Lua autonoma di questo protocollo nella86.

---

## rapporto-5g10-86

# TF1Effects 5G10.86 — prima procedura Lua a fasi native

```
return effect {
    resolve = {native="shuffle_all_banished"},
}
```

Delega il resolver originaleF30E4 e ne propaga intatte le fasi, invece di
simulare attese o rieseguire Lua. Procedura autonoma manuale G0/G3; entrambe le
pile bandite nell'ordine nativo. Nessun costo/condizione/target/on/observe né
azioni aggiuntive. Non è un yield generico né una nuova famiglia evento.
I vecchi adapter singola-carta restano batch con il limite temporale già noto.

Verifiche: parser/registry/bridge reali,8 scenari MIPS completi controllati e
counterexample senza completamento, batch nativi normal/nested/deferred/blocked.
Lookup/queue consumer/import restano mock o modelli espliciti. Non si dichiara
runtime del gioco. Contratto/evidenze:NATIVE_PHASED_BANISHED_PROCEDURE.md.

Corretto inoltre un residuo NUL nelle whitelist radice5/6/7: la chiave
cost\0extra poteva essere accettata e poi ignorata. FAIL riprodotto prima,
PASS dopo; estensione del fix82. Log prima/dopo conservati. Nuovo log READY
usa due argomenti, adatto ai limiti console PSP.

File:engine/native/header e costanti,fixture/runner; test CPU/procedura,rapporti
e mapping/coverage/diario. Nessuna patch per-carta, nuovo dispatcher o globale
di stato plugin. Il batch/frame resta gestito dal codice originale.
Verifica finale: regressioni host sequenziali PASS; varianti runtime Lua/costi
abilitati e disabilitati PASS; `make all` PASS senza warning/errori del compilatore.
Build ripetuta dall’archivio estratto PASS, PRX identico byte per byte.
SHA-256 PRX: `b9cc0be9153df0350305855f617de4282508fb5cebff2ddfe9928e41b627e2ea`.
Hash originale EU invariato. Archivio completo con Makefile in radice e cinque
HERO; materiali originali esclusi. Test nel gioco non eseguiti, come richiesto.
Restano aperti conferma in gioco G0/G3, continuazioni componibili, costi/target G1,
eventi completi, multi-effetti sovrapposti e lifecycle continuo su carte/giocatori.

---

## rapporto-5g10-87

# 5G10.87 — protocollo originale delle continuazioni

Ricostruiti con REA il frame4BA48, il dispatcher49744 e il gate49B6C.
Il frame ricava current/previous da record di24byte; stage6 conserva il valore
esatto del resolver in10CF88 e avanza solo quando è0. FFFFFFFF resta sospeso.

Nuovo test `tests/test_native_resolver_frame_mips.py`: istruzioni originali,
16 integrazioni frame stage6 + F30E4, profondità1/2, entrambi i giocatori,
pile vuote/singole/entrambe; inoltre assenza registro/callback,8 combinazioni
side-bit, eccezione6517, SP/registri e inizializzazione scratch. PASS.
Regressioni host complete sequenziali PASS (exit0).

Lookup/import/consumo coda restano controllati. Eseguire il codice MIPS su host
non equivale a provarlo nel gioco. Nessuna nuova famiglia evento o yield Lua
pubblico introdotto. Altri stati del frame e interleaving restano aperti.

Evidenze/offset/contratto:
[Native resolver continuations](../CODEX_HANDOFF/NATIVE_RESOLVER_CONTINUATIONS.md).

---

## rapporto-5g10-88

# 5G10.88 — completamento e serializzazione del resolver differito

REA ha identificato2F7B8 e il suo chiamante2F8B0. Il protocollo10C9DF
inizializza/riprende il resolver e, nell'invocazione successiva alla conclusione,
serializza il comando nativo0x19 con24byte di contesto o48 includendo il frame
precedente. Il chiamante cancella bit6 di10C9D1 soltanto dopo tale passaggio.
Questo comando0x19 NON è l'opcode19 decimale della DSL Lua.

Nuovo test `tests/test_native_deferred_resolver_mips.py`: codice originale dei
due driver e del dispatcher, fasi esatte, scratch, indici0/1/3, payload24/48,
registro assente e controesempio di doppio invio. PASS. Il chiamante originale
impedisce il reinvio tramite il bit di completamento: verificato su host.

Nessun cambiamento al comportamento PSP di produzione in87–88. Aggiunti test,
runner ed evidenze/documentazione. Non è ancora un'API di continuazioni
componibili: replay del comando, admission/cleanup e salvataggio delle fasi
annidate restano da ricostruire. Nessun test PPSSPP eseguito, come richiesto.

Dettagli e Evidence ID:
[Protocollo differito](../CODEX_HANDOFF/NATIVE_DEFERRED_RESOLVER_PROTOCOL.md).
Verifica finale: regressioni host complete sequenziali PASS; `make all` PASS;
ricompilazione dall’archivio estratto PASS senza warning/errori. PRX identico
alla86, SHA256 b9cc0be9153df0350305855f617de4282508fb5cebff2ddfe9928e41b627e2ea.
ZIP completo verificato con Makefile in radice, test nuovi e cinque HERO;
originali e immagini del gioco esclusi. Tutti i risultati tracciati nel diario.

---

## rapporto-5g10-89

# 5G10.89 — ripristino nativo dei contesti dopo la continuazione

REA ha individuato la tabella10A5D0 e il consumatore F0328 del comando0x19.
Il codice azzera la fase e ripristina gli ultimi24/48byte dei frame attivi;
non richiama il resolver e non avanza direttamente lo stage.

Test sul codice originale PASS:9 roundtrip producer/encoder/consumer, contatori
con wrap,14 lunghezze incoerenti, comando diverso e blocco. Memcpy/trasporto
controllati. I casi incoerenti provano precondizioni del protocollo, non traffico
malformato osservato nel gioco. Nessuna modifica al binario originale.

Contratto/Evidence ID: docs/CODEX_HANDOFF/NATIVE_RESOLVER_COMMAND_REPLAY.md.
Log: build/evidence/5g10_89/command-replay-mips.log.

---

## rapporto-5g10-90

# 5G10.90 — preparazione e ammissione del resolver differito

Ricostruiti con REA comando0x18/F01FC e controllo65BF0/49808. Il percorso copia
un frame, verifica la disponibilità del resolver e le condizioni native, poi
abilita il lavoro differito o richiede una conclusione vuota. Il confronto della
firma fisica e le eccezioni native restano nel motore originale.

Nuovo test MIPS PASS:50 scenari controllati, inclusi identità fisica errata,
callback assente, entrambi i giocatori e posizioni/indici distinti. Lookup,
classificazione, setup e trasporto restano controllati. Nessuna verifica nel gioco.

In89–90 aggiunti test, runner e documentazione; nessuna nuova API Lua dichiarata
completa. Restano setup, lifecycle dei frame, cleanup e proprietà delle fasi
annidate prima delle continuazioni componibili. Risultati finali di regressione,
build e archivio nel diario docs/CODEX_HANDOFF/CODEX_PROGRESS.md.

Evidenze: docs/CODEX_HANDOFF/NATIVE_RESOLVER_COMMAND_REPLAY.md.

Verifica finale: suite host completa PASS; estensione finale del test a50 casi
PASS. make all e ricompilazione dall’archivio estratto PASS senza warning/errori;
PRX identici e invariati rispetto alla86. ZIP completo con Makefile in radice e
cinque HERO, CRC e hash manifest verificati, materiali originali esclusi.

---

## rapporto-5g10-91

# 5G10.91 — effetti collaterali della preparazione nativa

REA486FC e48508/48574/48688: ricostruiti gate di lato, flag e contatori modificati
prima dell'ammissione. Eseguiti i helper originali, non mock dei contatori.

PASS47 scenari MIPS controllati, richiamo ripetuto e overflow32bit. La preparazione
non è idempotente: ripeterla incrementa nuovamente i contatori. Nessuna API di
rollback o once-per-turn ricavata da questo comportamento. Import DB controllati;
nessuna prova nel gioco o semantica inventata per le chiavi numeriche.

Dettagli/Evidence ID: docs/CODEX_HANDOFF/NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md.

---

## rapporto-5g10-92

# 5G10.92 — controllo della sorgente all'ingresso del cleanup

Ricostruiti con REA4D240 e policy4A6AC. Prima di richiedere C0B88(side,pos,2,1),
il codice verifica posizione, firma fisica9bit e policy originale con eccezioni.

PASS84 casi MIPS: entrambi i lati, posizioni0/4/10 contro11, firme alte/diverse,
flag, categorie e ID originali. C0B88 catturato senza eseguirne il corpo; resto
dello stage7 ancora aperto. Non è una dichiarazione di cleanup completo.

In91–92 aggiunti test, runner, rapporti e mapping; comportamento PSP di produzione
invariato. Nessun PPSSPP usato. Risultati finali di regressione/build/archivio
nel diario docs/CODEX_HANDOFF/CODEX_PROGRESS.md.

Evidenze: docs/CODEX_HANDOFF/NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md.

Verifica finale: regressioni host complete PASS; make all e build dall’archivio
estratto PASS senza warning/errori, PRX identici alla86. ZIP con Makefile in
radice e cinque HERO verificato, senza originali proprietari.

---

## rapporto-5g10-93

# 5G10.93 — richiesta del bit di stato della sorgente

REA C0B88/D8044 e consumatore D5E0C: il percorso imposta un bit nella posizione
sorgente e richiede il comando nativo0x2A. Non è una prova di spostamento al GY.

PASS72 casi producer/consumer e84 casi integrati del controllo sorgente fino al
writer originale. Enqueue/signal controllati; nessuna prova della coda completa.
Il producer sopprime la richiesta già soddisfatta; il consumer non ricontrolla
la firma fisica e ripete la chiamata al helper36 in caso di replay.

Evidenze: docs/CODEX_HANDOFF/NATIVE_SOURCE_STATUS_AND_STAGE7_EXIT.md.

---

## rapporto-5g10-94

# 5G10.94 — uscita limitata dallo stage7 verso100

REA e24 esecuzioni originali dell'intera funzione frame, su percorsi senza
scansioni/target e con classificazioni controllate: stage7 passa a100, mantenendo
conteggio frame, fase e scratch. Questo passaggio non è ancora il rilascio frame.

In93–94 aggiunti test, runner, rapporti e mapping. Comportamento PSP invariato;
nessun PPSSPP usato. Resto stage7, stati100–103, teardown e proprietà delle fasi
annidate restano da ricostruire. Non aggiunta una primitiva Lua non dimostrata.

Dettagli: docs/CODEX_HANDOFF/NATIVE_SOURCE_STATUS_AND_STAGE7_EXIT.md.
Risultati finali regressioni/build/archivio nel diario CODEX_PROGRESS.md.

Verifica finale: suite host sequenziale completa PASS; make all e build da ZIP
estratto PASS senza warning/errori, PRX identici alla86. Archivio con Makefile
in radice e cinque HERO verificato; materiali originali esclusi.

---

## rapporto-5g10-95

# 5G10.95 — rilascio dei frame nativi

REA stati100–104:101 decrementa il conteggio; con altri frame riparte da1,
dopo l'ultimo esegue102, poi attende103 e chiude il latch in104. Ricostruiti
anche i due passaggi di cleanup e le chiamate native, senza inventarne i record.

Test sul codice originale PASS:24 configurazioni sorgente, barriere, pop,
cleanup non vuoto, bit clear e scratch preservati. CPU24Kc esegue le EXT
standard originali senza patch; non è una simulazione completa Allegrex.

Evidenze/limiti: docs/CODEX_HANDOFF/NATIVE_FRAME_RELEASE_AND_ACTION39.md.

---

## rapporto-5g10-96

# 5G10.96 — consumatore action39 e sblocco dello stato100

REA D1794: su slot occupato incrementa111C5C, memorizza low16 nel record campo,
cancella bit1 e richiama helper36. Il percorso integrato originale ora prova
che ciò consente100->101; dequeue/signal restano controllati.

PASS casi integrati, overflow/troncamento, replay che aggiorna di nuovo il
contatore e slot vuoto negativo. Nessuna API Lua o semantica timestamp inventata.

In95–96 aggiunti test/runner, mapping e rapporti; produzione PSP invariata.
Rimangono record lifetime, busy/coda completa e scansioni stage7. Nessun PPSSPP.
Verifiche finali build/archivio nel diario CODEX_PROGRESS.md.

Dettagli: docs/CODEX_HANDOFF/NATIVE_FRAME_RELEASE_AND_ACTION39.md.

Verifica finale: regressioni host sequenziali complete PASS; make all e build
da ZIP estratto PASS senza warning/errori. PRX identici alla86. Archivio con
Makefile in radice e cinque HERO verificato; nessun originale proprietario.

---

## rapporto-5g10-97

# 5G10.97 — lookup e selezione dei record nel cleanup

REA C16C8/DADC0/DAAC8 e action37: ricerca e rimozione operano sul gruppo
classe<6. Il primo test ha corretto una lettura preliminare invertita del salto;
nessun codice originale o di produzione è stato modificato.

PASS64 casi classe/lato/posizione, liste miste/adiacenti e negativi. Inoltre72
casi CA8C8 provano il descrittore e la maschera fino a C9D80 controllato, senza
attribuire una destinazione o trattarlo da remover generico.

Evidenze: docs/CODEX_HANDOFF/NATIVE_CLEANUP_RECORD_WALKERS.md.

---

## rapporto-5g10-98

# 5G10.98 — rimozione nativa e riparazione degli alias

Eseguito il corpo originale D8AE0: azzera8byte e aggiorna i riferimenti uguali
verso il successore salvato. Verificati head dei due lati, alias ausiliari,
indici fisici e next record1..511;0 escluso. Record adiacenti rimossi e alias
non pertinenti preservati. Allocatore/generazioni/gioco non eseguiti.

PASS test di selezione e unlink reale con helper di azzeramento, coda e signal
controllati. Nessuna API Lua o modifica al comportamento PSP; nessun PPSSPP.
Risultati finali regressione/build/archivio nel diario CODEX_PROGRESS.md.

Dettagli: docs/CODEX_HANDOFF/NATIVE_CLEANUP_RECORD_WALKERS.md.

Verifica finale: regressioni host complete PASS; make all e ricompilazione da
ZIP PASS senza warning/errori, PRX identici alla86. Archivio con Makefile in
radice e cinque HERO verificato, senza originali proprietari.

---

## rapporto-5g10-99

# 5G10.99 — orchestrazione delle azioni native per maschera

REA C9D80/C7A50:192 combinazioni per modalità, più casi fonte0 e tracker,
verificano ordine, argomenti, conversioni di destinazione e batch originali.
Preparazione e routing usano due convenzioni distinte per il lato sorgente.
Il risultato è XOR del tracker, non una ricevuta della destinazione finale.

Un risultato0 può comunque accompagnare un reset del batch pendente. I test
mantengono C7B2C/C9564 controllati: nessuna prova completa di movimento o rollback.
Nessuna nuova API Lua né modifica al comportamento PSP.

Evidenze: docs/CODEX_HANDOFF/NATIVE_MASKED_ACTION_AND_ADMISSION.md.

---
