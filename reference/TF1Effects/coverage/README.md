# Copertura delle primitive universali

La fonte del **conteggio delle primitive** è [primitives.json](primitives.json).
La fonte delle **evidenze dei singoli percorsi** resta [registry.json](registry.json).
Sono due livelli diversi: pescare 1 e pescare 3 appartengono entrambi a `draw`.
Quantità, giocatore, filtro, carta portante e composizione non aumentano il conteggio.

- [Catalogo operativo e contratti](../docs/UNIVERSAL_PRIMITIVES.md).
- [Primitive assenti e incomplete](../docs/MISSING_PRIMITIVES.md).
- [Riepilogo generato](primitive_summary.json), con corrispondenza del bundle alle primitive.
- [Bundle corrente](../docs/CURRENT_TEST_BATCH.md), con istruzioni e identità PRX.
- [Registro delle evidenze](../docs/COVERAGE_REGISTER.md): prove riuscite, difetti,
  percorsi implementati da verificare e requisiti collegati.

Il perimetro `TF1-universal-v1` comprende 50 contratti. I conteggi aggiornati
di assenti, parziali e disponibili sono nel riepilogo generato, senza duplicarli
qui a mano. Le voci parziali non sono primitive completamente assenti. È un catalogo operativo
versionato, non una dimostrazione di enumerazione esaustiva del motore.

## Implementazione e verifica

PRESENT non significa ogni percorso confermato nel gioco. PARTIAL non significa
famiglia da ritestare da zero: usare `available_today` e chiudere solo la lacuna
in `missing_to_close`. Una prova live non si deduce dalla compilazione o dai test
locali. Le conferme restano legate al resoconto, carrier, profilo e hash PRX.

Il vecchio registro comprende operazioni, varianti, composizioni e requisiti;
le sue righe non sono il numero delle primitive. I cataloghi
[nativi](native_card_catalog.csv) e delle [registrazioni](native_registration_review.csv)
restano accessori di ricerca: gli effetti originali non guidano questo lavoro.

## Aggiornare e preparare bundle

1. Registrare il risultato in `registry.json`, conservando le conferme storiche,
   il loro ambito e i difetti. Per il bundle usare lo stesso hash e carrier.
2. Aggiornare in `primitives.json` il contratto effettivamente implementato,
   le lacune e i riferimenti alle evidenze. Cambiare il perimetro richiede una
   nuova versione motivata; un parametro o un probe non basta.
3. Preparare 13 carte portanti: conservare i difetti aperti e sostituire i
   successi con percorsi che chiudano lacune concrete. Ogni percorso deve essere
   collegato alla primitiva; dichiarare separatamente quante primitive tocca.
4. Non ripetere casi già accettati senza una regressione motivata. Nessun nuovo
   test LP o di sola quantità/filtro.
5. Eseguire `make coverage` e `make coverage-check`.

I controlli verificano riferimenti, duplicati, stati, fonti, identità del bundle,
risultati senza evidenza e aggiornamento delle viste. La distinzione semantica
fra contratti richiede revisione umana: non viene dedotta dai nomi.
Le annotazioni del CSV nativo sono conservate dal generatore, ma non certificano
funzioni universali o effetti originali.

`make coverage-check` non richiede Docker e non compila né modifica il PRX.

## Evitare test duplicati per parametri

Il cambio Tipo è già coperto dal test Drago. Passare a Guerriero o un altro
Tipo non giustifica un nuovo slot live, anche se esiste un backend generico
aggiuntivo verificato solo localmente. Quel backend non viene promosso a
confermato nel gioco. Il probe4345 è stato sostituito dalla selezione dipendente
(di due carte in relazione), non da un ulteriore valore/filtro del cambio Tipo.
Un nuovo test deve coprire un comportamento osservabile mancante o un difetto.

Il validatore rifiuta un nuovo slot di sola variazione Tipo; per riproporlo
servirebbe una regressione concreta e motivata, non un nuovo valore.
