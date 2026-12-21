# TF1Effects — Specifica tecnica di `card.toml`

**Identificativo:** TF1-META-SPEC-001  
**Versione del documento:** 1.0 (bozza tecnica consolidata)  
**Data:** 30 ottobre 2026  
**Target:** Yu-Gi-Oh! GX Tag Force 1, versione EU ULES00600, TF1Effects 4V → architettura 5A+  
**Stato:** **SPECIFICA PROGETTUALE, NON IMPLEMENTAZIONE PSP**. Lo schema qui descritto è verificabile con il validatore *host* della revisione 5A, ma la 4V non legge `card.toml` dal disco.  
**Decisioni fissate:** discovery per directory ID all'avvio; TOML per dati statici; `effect.prx` per codice nativo; nessuna VM; nessuna ricompilazione del core necessaria dopo che registry/hook saranno generalizzati.

> **Regola d'interpretazione:** questa specifica distingue sempre **[4V]** (comportamento sorgente o runtime già verificato), **[HOST]** (validazione Python corrente), **[5A]** (comportamento contrattuale progettato) e **[FUTURO]** (decisione o hook ancora da definire). Un test HOST non dimostra la compatibilità con il motore PSP.

## Indice

1. Scopo e confini del formato
2. Modello della directory e autodiscovery
3. Sintassi TOML, tipi e convenzioni
4. Schema generale e campi comuni
5. `[properties]` e validazione condizionale
6. `tags` e categorie di ricerca
7. Ricette Fusione: `[[fusion.recipes]]`
8. Ricette Rituale: `[[ritual.recipes]]`
9. Localizzazione e testi
10. Immagini e risorse di una carta
11. Rapporto con `effect.prx`, effetti multipli ed evocazioni
12. Flusso di caricamento, cache e database
13. Errori, limiti, sicurezza e compatibilità
14. Esempi completi e casi invalidi
15. Validazione, test e diagnostica
16. Registro delle questioni aperte e criteri di completamento
17. Mappatura delle fonti e riferimenti

---

## 1. Scopo e confini del formato

`card.toml` è il **manifesto dichiarativo di una singola carta personalizzata**. Fornisce al core i dati persistenti necessari a identificare e rappresentare la carta nei database e nelle interfacce di Tag Force. Il file **non contiene** codice, espressioni da valutare, script, condizioni di attivazione, scelta dei bersagli, algoritmi di costo, procedure di evocazione, callback del motore o istruzioni per manipolare la memoria.

### 1.1 Separazione delle responsabilità

| Componente | Responsabilità | Momento d'uso previsto |
|---|---|---|
| Directory `cards/<id>/` | Identità della carta e autodiscovery | Scansione all'avvio |
| `card.toml` | ID, testi, proprietà native, restrizione, tag, eventuali ricette **statiche** | Parsing e validazione una volta all'inizializzazione |
| `cardh.gim` | Artwork ad alta risoluzione | Caricamento/cache grafica, secondo necessità |
| `cardm.gim` | Artwork a risoluzione media | Caricamento/cache grafica, secondo necessità |
| `thumbnail.gim` | Artwork miniatura | Caricamento/cache grafica, secondo necessità |
| `effect.prx` (facoltativo) | Programmi d'effetto, callback, procedure di evocazione, logica dipendente dal duello | Caricamento nativo **prima** dell'uso in duello |
| `TF1Effects.prx` | Discovery, validation, CardInfo, registry, dispatcher, hook, gestione moduli | Avvio e runtime |

**[5A]** Il core legge TOML e produce strutture C residenti in RAM. **Non compila TOML** e non lo rilegge a ogni `conditions`, `select` o `resolve`. `effect.prx` è codice PSP MIPS già compilato, non un file di dati TOML né un ELF arbitrario. **[4V]** Oggi le carte sono ancora definite/compilate staticamente: l'intero percorso TOML → registro dinamico deve essere realizzato.

### 1.2 Il principio del minimo necessario

Una carta dichiara **soltanto i campi pertinenti**. Un mostro Rituale non deve avere `fusion.recipes`; una Magia non deve avere `atk`, `def` o `level`; una carta senza comportamento personalizzato non deve avere `effect.prx`. Omettere un campo non pertinente è la forma corretta, non una configurazione incompleta.

Distinguere sempre **proprietà** (es. tipo Rituale) da **comportamento** (es. come e quando quel mostro può essere evocato). Avere `[properties].kind = 4` **non implementa** l'Evocazione Rituale; inserire una ricetta Fusione non esegue di per sé una Fusione.

---

## 2. Modello della directory e autodiscovery

### 2.1 Layout previsto

```text
ms0:/PSP/PLUGINS/TF1Effects/
├── TF1Effects.prx
└── cards/
    ├── 4661/
    │   ├── card.toml
    │   ├── cardh.gim
    │   ├── cardm.gim
    │   ├── thumbnail.gim
    │   └── effect.prx       # solo se la carta ha logica nativa
    ├── 4662/
    │   └── ...
    └── 4663/
        └── ...
```

**[5A]** Una cartella rappresenta una carta, identificata dal nome decimale. La scansione usa `sceIoDopen`, `sceIoDread` e `sceIoDclose`; **non** invoca `ls` via shell. L'identità è l'ID numerico, mai l'indice nel risultato della directory.

Regole progettate:

1. Sono candidati soltanto i figli diretti di `cards/` che siano **directory**, non file o symlink, con nome decimale canonico (`4661` è valido; `04661`, `+4661`, `4661-test`, `.`, `..` no).
2. Il valore decimale della directory deve coincidere esattamente con `id` nel TOML.
3. `card.toml` deve esistere, essere leggibile e superare parsing + validazione.
4. L'ID non deve coincidere con una carta vanilla occupata nella mappa `CARD_IntID`, né con un'altra carta custom; vanno controllati gli ID originali realmente presenti, **non soltanto** un intervallo numerico.
5. Le password devono essere uniche rispetto alle altre custom e, ove applicabile, rispetto agli originali. La collisione è un errore di installazione da segnalare.
6. L'elenco validato è ordinato per ID, indipendentemente dall'ordine restituito dal filesystem.
7. I record sono **pubblicati nel database solo dopo** che il relativo stato è coerente; non si espongono puntatori parzialmente inizializzati.
8. Cartelle non numeriche possono essere ignorate con diagnostica; le cartelle numeriche invalide devono produrre un errore esplicito. La policy di rifiuto di una sola carta vs abortire l'intero set sarà configurata e testata nella 5A (vedi §13).

**[4V]** L'ID esterno è usato dalla mappa nativa `CARD_IntID`; l'offset `EBOOT+0x4743C` consulta la mappa indicizzata in funzione dell'ID, non dell'ordine di elenco. **[5A]** Le nuove carte vanno iniettate senza alterare le voci vanilla.

### 2.2 Identificativo e intervallo

**[4V/HOST]** Intervallo iniziale ammesso: **4007..6957** incluso, stabilito dalle costanti `TF1_NEW_CARD_ID_MIN/MAX` e dal range di immagini della prima milestone. **Questo non significa che tutti gli ID dell'intervallo siano disponibili.** Il test di occupazione va eseguito sul database del gioco. Gli ID di altri titoli o di altre regioni non sono automaticamente validi.

---

## 3. Sintassi TOML, tipi e convenzioni

**[5A]** Il file segue la sintassi **TOML 1.0.0**, con un profilo di schema più restrittivo. TOML è case-sensitive, usa UTF-8, commenti `#`, tabelle `[name]` e array di tabelle `[[name]]`. Nella sintassi generale TOML una chiave non può essere definita due volte; gli array possono essere multilinea. Le **regole dello schema** sono aggiuntive alle regole del formato. Specifica ufficiale: https://toml.io/en/v1.0.0.

```toml
# commento: le stringhe vanno tra virgolette
schema_version = 1     # intero
id = 4661              # intero
password = "22222222"   # stringa, non intero
name = "Custom Dragon"
tags = ["fusion_material"]

[properties]            # tabella
kind = 0
atk = 1800

# Ogni [[fusion.recipes]] crea una nuova ricetta
```

### 3.1 Tipi previsti dallo schema v1

| Tipo TOML | Applicazione | Regola |
|---|---|---|
| Intero | `id`, `kind`, `level`, `atk`, `def`, selettori materiali | Senza decimali; controllare limite prima di convertire a C |
| Stringa | `name`, `description`, `password`, `restriction`, tag | UTF-8; `password` sempre **otto cifre testuali** |
| Array di stringhe | `tags` | Solo nomi riconosciuti, senza ripetizioni |
| Tabella | `[properties]` | Una per carta |
| Array di tabelle | `[[fusion.recipes]]`, `[[ritual.recipes]]` | Solo dove ha senso per il `kind` |
| Boolean, float, date e oggetti arbitrari | Nessuno nel contratto v1 corrente | Non accettati come sostituti dei tipi attesi |

**[HOST]** Il validatore usa `tomllib` di Python 3.11+, che legge TOML standard. **[FUTURO]** Il loader PSP dovrà scegliere un parser C compatibile o documentare con precisione un sottoinsieme, senza spacciare un semplice lettore INI per un parser TOML completo. Dimensione massima provvisoria del file host: **65.536 byte**; il limite definitivo di memoria PSP e quello dei singoli campi sono ancora da misurare.

### 3.2 Regole sui valori assenti

Un campo è (a) **obbligatorio**, (b) **facoltativo con default esplicito**, (c) **facoltativo senza effetto quando manca**, oppure (d) **vietato** per il tipo di carta. Non è consentito riempire automaticamente un campo di gioco con `0` solo perché una `struct C` viene inizializzata a zero, senza averne verificato la semantica in `CARD_Prop`.

### 3.3 Ordine e formato canonico

Per leggibilità: chiavi comuni prima di `[properties]`, poi eventuali array di ricette; per TOML le chiavi del livello radice devono precedere l'apertura della prima tabella. ID e campi numerici in decimale; password racchiusa tra virgolette per conservare gli zeri iniziali. Nessuna dipendenza semantica dall'ordine delle chiavi né dall'ordine delle cartelle.

---

## 4. Schema generale e campi comuni

### 4.1 Tabella dei campi radice

| Campo | Tipo | Obbligo | Valore/range | Comportamento |
|---|---|---|---|---|
| `schema_version` | integer | **Sì** | `1` | Versione del contratto TOML; sconosciuta → rifiuto |
| `id` | integer | **Sì** | `4007..6957` nel primo profilo | Chiave persistente; deve uguagliare la directory; collisioni vietate |
| `name` | string | **Sì** | Non vuota | Nome della carta da adattare ai testi nativi |
| `description` | string | **Sì** | Non vuota in HOST | Testo della carta, **non** codice eseguibile |
| `password` | string | **Sì** | Regex `^[0-9]{8}$` | Identificativo password; da verificare collisioni con vanilla |
| `restriction` | string | No | `unlimited` / `limited` / `semi_limited` / `forbidden` | Default `unlimited`; limite copie **della custom** |
| `tags` | array string | No | Voci elencate al §6 | Default `[]`; categorie informative/UI, non regole |
| `[properties]` | table | **Sì** | §5 | Campi dipendenti da `kind` |
| `[[fusion.recipes]]` | array of tables | No | §7 | Solo tipo Fusione; dati statici di ricetta |
| `[[ritual.recipes]]` | array of tables | No | §8 | Solo tipo Rituale; dati statici di ricetta |
| `[locales]` | table | **Riservato** | §9 | HOST lo accetta senza validarlo; non usarlo come contratto stabile |

**[HOST]** Chiavi radice sconosciute sono rifiutate; il validatore **non è ancora ricorsivamente rigoroso** su ogni sottotabella: questo è un difetto da correggere prima del loader PSP. Non aggiungere `[[effects]]`, `[[effect_groups]]` o `[[summons]]` come linguaggio di comportamento: la revisione 1 ha ritirato questa impostazione.

### 4.2 Significato della password

La rappresentazione TOML è una stringa di otto cifre (`"00001234"` è distinta come testo da `"1234"`). **[4V]** `Tf1CardProperties.password` conserva un `uint32_t` decimale e il codice nativo richiede `<= 99999999`. **[4V]** La funzione di ricerca per password rifiuta zero, mentre il validatore host attuale accetta testualmente `"00000000"`: **incoerenza da risolvere**. Politica raccomandata **[5A]**: rifiutare password numericamente zero se si promette recupero tramite macchina password; non trattarlo come ID di carta valido o default automatico. I duplicati vanno intercettati prima della pubblicazione dei record.

### 4.3 Restrizioni e carte mancanti

| `restriction` | Copie ammesse per custom | Enumerazione C |
|---|---:|---|
| `unlimited` | 3 | `TF1_RESTRICTION_UNLIMITED` |
| `limited` | 1 | `TF1_RESTRICTION_LIMITED` |
| `semi_limited` | 2 | `TF1_RESTRICTION_SEMI_LIMITED` |
| `forbidden` | 0 | `TF1_RESTRICTION_FORBIDDEN` |

**[4V]** Questa restrizione non modifica la banlist originale su disco. **[5A]** Dopo la disinstallazione di una carta, i dati presenti nei salvataggi devono essere gestiti in modo controllato; un ID assente non deve essere rimappato arbitrariamente a un'altra carta.

---

## 5. `[properties]` e validazione condizionale

### 5.1 Rappresentazione e range ricavati dalla 4V

```toml
[properties]
kind = 0
attribute = 2
type = 1
level = 4
icon = 0
rarity = 0
atk = 1800
def = 1200
```

| Campo | Valore ammesso nel prototipo HOST | Note |
|---|---|---|
| `kind` | `0..9`, `13`, `14` | `10..12` riservati/rifiutati; discriminante del tipo carta |
| `attribute` | `0..9` | Solo mostri; raw nativo finché non verifichiamo tutti gli enum |
| `type` | `0..24` | Solo mostri; **tipo/razza** nativi, non il discriminante `kind` |
| `level` | `0..15` | Solo mostri; corretta semantica dei livelli particolari da verificare |
| `icon` | `0..6` | Facoltativo; uso su Magie/Trappole e altri casi da verificare |
| `rarity` | `0..7` | Facoltativo; default PSP da verificare |
| `atk` | `-1` oppure `0..5100`, multipli di 10 | `-1` = valore `?` (raw packed `0x1ff`) |
| `def` | Come `atk` | Non si accettano float, stringhe né multipli non validi |

La codifica è nel sorgente `Tf1CardProperties` e nella funzione `tf1_new_card_pack_prop`: **non usare automaticamente etichette come `"DARK"` al posto di `attribute = 2`** finché il mapping simbolico di tutte le varianti non è stato validato. Il nome `type` indica il campo nativo razza/tipo, mentre `kind` distingue Mostro/Magia/Trappola e sottoclassi. Nei test 4661 `kind=0` è Mostro Normale DARK/Dragon e `kind=1` è usato nel prototipo per un Mostro con effetti; non si generalizzi da due esempi l'intera tabella 0..9.

### 5.2 Matrice per famiglia

| Famiglia | `kind` | Obbligatori dentro `[properties]` | Facoltativi | Vietati |
|---|---|---|---|---|
| Mostri ordinari e altre sottoclassi ammesse | `0..9` | `kind`, `attribute`, `type`, `level`, `atk`, `def` | `icon`, `rarity` | Sezioni ricetta non pertinenti |
| Fusione | `2`, `3` | Come gli altri mostri | `icon`, `rarity`, `fusion.recipes` | `ritual.recipes` |
| Rituale | `4`, `5` | Come gli altri mostri | `icon`, `rarity`, `ritual.recipes` | `fusion.recipes` |
| Magia | `13` | `kind` | `icon`, `rarity` | `attribute`, `type`, `level`, `atk`, `def`, ricette |
| Trappola | `14` | `kind` | `icon`, `rarity` | `attribute`, `type`, `level`, `atk`, `def`, ricette |

**[HOST]** Questa è la matrice validata dal prototipo, non una classificazione definitiva di tutte le sottoclassi originali. L'esatto significato dei valori `kind` e i default di `icon` e `rarity` per la serializzazione PSP richiedono controlli su originali rappresentativi. Non assumere che un `kind` basti per sbloccare una procedura di evocazione.

### 5.3 Packing in `CARD_Prop` (riferimento tecnico)

**[4V]** Il codice attuale genera due parole little-endian da 32 bit a partire dal descrittore C:

```c
A = 0x80000000u | card_id | (packed_atk << 13) | (packed_def << 22);
B = kind | (attribute << 4) | (level << 8)
         | (icon << 12) | (type << 15) | (rarity << 20);
packed_atk = (atk == -1) ? 0x1ff : atk / 10;
packed_def = (def == -1) ? 0x1ff : def / 10;
```

Questo **non** è un algoritmo da implementare nel TOML: serve al loader C per produrre il record nativo e per verificare overflow e range. Gli interi TOML vanno validati **prima** del cast a 8/16 bit e prima dell'assemblaggio della parola. I campi assenti delle Magie/Trappole vanno tradotti in valori nativi corretti, non accettati per convenienza in TOML.

### 5.4 Regole incrociate

- Non ammettere una Fusione con `[[ritual.recipes]]` né un Rituale con `[[fusion.recipes]]`.
- Non richiedere ricette a ogni Fusione/Rituale: potrebbero esistere condizioni o procedure speciali implementate in codice.
- Non richiedere `effect.prx` a ogni mostro con tipo apparentemente «effetto»: l'assenza del modulo significa che nessun codice custom è disponibile, **non** che il core inventi una meccanica.
- `tags = ["fusion_material"]` non trasforma automaticamente la carta in materiale legale per una procedura; segnala una categoria.
- `type` e `attribute` restano numeri raw fino alla verifica delle tabelle originali.

---

## 6. `tags`: categorie `CARD_Genre`

**[4V]** Il progetto mappa 34 categorie persistenti ai bit `1..34` di un `uint64_t` (`TF1_GENRE_BIT`). **[HOST]** Il TOML accetta solo i seguenti identificatori in minuscolo, senza duplicati:

La corrispondenza **autoritativa** fra nomi TOML e bit nativi è:

```text
 1 remove_from_play         18 return_card
 2 destroy_spell_trap       19 draw
 3 destroy_monster          20 search_deck
 4 deck_destruction         21 recover_from_graveyard
 5 hand_destruction         22 change_atk_def
 6 lv_monster               23 pierce
 7 toon                     24 indestructible
 8 spirit                   25 restrict_attack
 9 union                    26 direct_attack
10 fusion_material          27 multiple_attack
11 token                    28 damage_lp
12 flip                     29 lp_recovery
13 change_position          30 spell_counter
14 take_control             31 gamble
15 negate_effect            32 special_summon
16 attribute                33 no_normal_summon
17 type                     34 game_original
```

**[5A]** Il parser deve utilizzare questo elenco numerato; non deve esporre valori di bit non verificati né inventare categorie nuove. Questi tag supportano classificazione e UI; non attivano trigger, callback, condizioni o costi.

Esempio:

```toml
tags = ["fusion_material", "special_summon"]
```

---

## 7. Ricette Fusione — `[[fusion.recipes]]`

Una ricetta dichiara **quali selettori di materiale costituiscono una combinazione convenzionale**. Non descrive l'operazione di selezione, l'uso delle zone, gli effetti che avviano l'evocazione, la gestione di materiali sostitutivi, il pagamento, la chain o la storia dell'evocazione.

```toml
# Solo dentro una carta con properties.kind = 2 o 3
[[fusion.recipes]]
materials = [4661, 4663]

# Eventuale seconda ricetta alternativa
[[fusion.recipes]]
materials = [4661, 4663, 4661]
```

| Regola HOST | Vincolo |
|---|---|
| Tipo carta | `kind = 2` o `kind = 3` |
| Numero materiali | **2 oppure 3** selettori |
| Valore selettore | Intero `1..8191` |
| Chiavi ammesse per ricetta | **Solo** `materials` |
| Cardinalità ricette | Zero o più nel modello; limite concreto di RAM da stabilire |

**[4V]** `Tf1FusionRecipe` contiene quattro `uint16_t`: `fusion_monster_id`, `material_1`, `material_2`, `material_3` (8 byte). Il loader riempie `fusion_monster_id` usando **l'ID della cartella**, non una seconda chiave ridondante; con due materiali il terzo selettore è `0` nella struct C. Nel validatore C attuale i selettori `1..20` sono trattati come codici di *tipo mostro*, quelli `>=21` come ID carta. **[FUTURO]** Questa semantica va ricontrollata contro più ricette originali prima di dichiararla interfaccia pubblica definitiva.

**[4V/static audit]** `libduel_eng.prx+0xA0454` usa una tabella originale a `+0x10ACB4` di **94 record da 8 byte**. I validatori/lookup in TF1Effects non equivalgono a un hook runtime che aggiunge nuove ricette al gioco. **[FUTURO]** Implementare e provare l'iniezione dei record e le vere procedure di Fusione; eventuali condizioni non esprimibili come ricetta stanno nel PRX.

---

## 8. Ricette Rituale — `[[ritual.recipes]]`

Una ricetta Rituale convenzionale lega un mostro Rituale a una Magia Rituale e a un valore di livello richiesto. Non risolve tributi, selezioni, limitazioni, costi alternativi o procedure di gioco.

```toml
# Solo dentro una carta con properties.kind = 4 o 5
[[ritual.recipes]]
spell = 4300
required_level = 8
```

| Regola HOST | Vincolo |
|---|---|
| Tipo carta | `kind = 4` o `kind = 5` |
| `spell` | ID intero `1..8191` (esempio non garantito esistente) |
| `required_level` | Intero `0..63` |
| Chiavi ammesse | Esattamente `spell`, `required_level` |
| Vincolo temporaneo HOST | `required_level == properties.level` |

**[4V]** `Tf1RitualRecipe` comprende `ritual_monster_id`, `ritual_spell_id`, `required_level`; il packer C usa campi bit da `13+13+6`. Il limite `required_level == level` è una **semplificazione del validatore della 4V**, non una legge generale delle Evocazioni Rituali. Il contratto 5A deve essere ampliato **solo dopo** aver analizzato e verificato i casi originali reali. Un Rituale con procedura complessa può **omettere del tutto** `[[ritual.recipes]]` e avere il comportamento in `effect.prx`.

**[FUTURO]** Il percorso di lookup Rituale originale e i suoi hook non sono ancora completamente ricostruiti; non attribuire alla mera presenza della sezione TOML l'esecuzione dell'Evocazione Rituale.

---

## 9. Localizzazione e testi

**[4V]** La versione EU ha sei archivi CardInfo identificati: `eng`, `ita`, `fra`, `ger`, `spa`, `jpn`. La milestone 4C ha verificato differenze di lunghezza fra gli archivi; il testo autore della 4661 è attualmente in inglese per tutte le lingue. Un cambio lingua mentre il gioco è aperto richiede riavvio per ricostruire il CardInfo; il codice già esistente rifiuta di riutilizzare clone di locale incoerente.

**[5A]** `name` e `description` al livello radice sono i testi **di fallback**. Proponiamo un futuro blocco `[locales.<codice>]` solo dopo aver definito:

- Codici accettati e fallback (`eng`, `ita`, `fra`, `ger`, `spa`, `jpn` oppure altro mapping canonico dichiarato).
- Campi obbligatori/facoltativi e regola «la traduzione manca».
- Caratteri supportati e conversione verso la codifica nativa dei buffer di testo (i dati di authoring sono UTF-8).
- Dimensioni massime in byte dei nomi/descrizioni e gestione della terminazione.
- Cambio lingua a runtime e invalidazione cache/overlay.
- Verifica di testi lunghi, apostrofi, accenti, kana e controlli Unicode.

**ATTENZIONE:** il validatore host della revisione 1 include `locales` tra le chiavi radice consentite, ma **non ne convalida contenuto né struttura**. Non usare ancora `locales` come contratto documentato e funzionante. Un esempio sintattico puramente futuro, **non supportato**:

```toml
[locales.ita]
name = "Drago personalizzato"
description = "Descrizione italiana."
```

---

## 10. Immagini e risorse della carta

**[4V LIVE]** Per la 4661, caricate correttamente immagini GIM esterne in `cardh`, `cardm` e `thumbnail`; miniature verificate dall'utente in **Deck Editor, Rent, Deck Swap e Recipes**. La 4V non ha dimostrato il caricamento per N ID arbitrari: gli hook contengono ancora riferimenti specifici alla 4661 e alla donatrice 4007.

| Nome del file | Campione 4V verificato | Note |
|---|---|---|
| `cardh.gim` | GIM DXT1, 128×64, 4.224 byte | File esterno; rendering grande |
| `cardm.gim` | GIM DXT1, 64×64, 2.176 byte | File esterno; rendering medio |
| `thumbnail.gim` | GIM DXT1, 32×32, **640 byte** | Artwork visibile 22×30, posto in alto a sinistra; padding ai bordi |

Le dimensioni qui riportate sono quelle del **percorso 4V sperimentato**, non specifiche universali di qualsiasi GIM PSP. Il tool `tools/thumbnail_gim.py` della 4V converte un PNG da **22×30** in thumbnail DXT1 32×32 da 640 byte. Il normale GIM DXT1 22×30 da 512 byte **non è accettato dal validatore della 4V**.

**[5A]** Risoluzione dei path per convenzione `cards/<id>/cardh.gim`, `cardm.gim`, `thumbnail.gim`. Nessuna necessità di ripetere i percorsi nel TOML. La politica per singolo asset mancante deve essere esplicita: un'immagine assente non autorizza a mostrare dati di un'altra carta per errore. Il fallback vanilla/donatrice è lecito solo se controllato e non distruttivo. Il core deve gestire allineamento dei buffer, durata dei puntatori e cache. Nessuna modifica persistente di CIP/CPM/ISO/GIM originali.

---

## 11. `effect.prx`: codice, effetti multipli e procedure di evocazione

### 11.1 Non inserire logica di gioco nel TOML

TOML non specifica `conditions`, `select`, `resolve`, `cost`, `can_summon`, loop dei materiali, scelte alternative, sequenze di pagamento né condizioni di timing. Tutti questi comportamenti devono rimanere **funzioni C/MIPS in `effect.prx`** oppure operazioni native riusate dal core. **Nessuna VM, niente DSL o bytecode.**

### 11.2 API preesistente da riutilizzare

**[4V]** `Tf1Effect` possiede **cinque** ruoli nativi:

1. `check_feasibility` (condizione/ammissibilità);
2. `accept_candidate` (filtro dei candidati);
3. `prepare_cost` (costo/preparazione);
4. `select_operands` (selezione);
5. `resolve` (risoluzione, che può avere più step).

Nei probe la forma autore comune è `conditions/select/resolve`, con callback aggiuntivi facoltativi. Conservare `Tf1Effect`, `Tf1EffectContext` e le primitive esistenti. **[FUTURO]** Un modulo PRX dovrà registrare un **descrittore ABI versionato** con N programmi e, separatamente, N procedure di evocazione; il formato esatto di export/import è ancora da prototipare su PPSSPP.

### 11.3 Multi-effetto

**[4V]** Il lookup principale del gioco identifica un effetto tramite **(Card ID, gruppo effettivo)**: i gruppi nativi sono 0, 1, 2, 3, con un caso particolare gruppo 2/evento `0x23` che viene ricondotto a 0. Non esistono doppie righe native per la stessa coppia ID+gruppo. Esistono anche registri secondari e uno separato per gli enumeratori dei candidati.

**[FUTURO]** Una carta può avere più effetti dalla Mano e dal Terreno, dalla medesima zona o in gruppi diversi, con trigger e istanze differenti. Il descrittore PRX li registra e un **router C** interno sceglie il programma sulla base di gruppo, evento, fase, zona, identità fisica e stato; TOML non deve duplicare la lista degli effetti. Il routing multi-effetto nello stesso gruppo non è completamente implementato.

### 11.4 Procedure di evocazione: famiglia distinta

**[FUTURO]** Non esiste una mini-tabella TOML universale per una procedura di evocazione. Devono essere possibili condizioni e costi variabili, scelta dei materiali/tributi e delle zone, casi con più alternative, legalità dipendente dal duello, cancellazione/ripresa, negazione e cronologia di evocazione corretta. Alcune evocazioni sono **procedure intrinseche** (non passano necessariamente per una normale risoluzione di catena); altre sono **effetti attivati** che evocano.

Il modulo potrà esporre callback addizionali pertinenti alla procedura realmente necessaria, mantenendo tempi e transazioni governati dal motore originale. Non si fissa in questo documento una sequenza rigida e universale `check → pay → summon`. `[[summons]]` e `procedure = "..."` della proposta iniziale sono **ritirati**.

### 11.5 Caricamento in stile DLL

**[5A]** La discovery rileva ID e metadati all'avvio; il codice PRX necessario viene caricato **prima del duello** (o in un punto sicuro di preparazione) e resta residente finché possono esistere callback/operazioni pendenti. Durante `resolve` il dispatcher fa un semplice lookup e una chiamata al puntatore a funzione nativo: nessuna lettura del disco e nessun `sceKernelLoadModule` nell'hot path.

**Non ancora dimostrato:** caricamento di PRX figli nel contesto PPSSPP/PSPModBase, import/export simboli, registrazione dinamica dell'ABI, unloading sicuro. Un PRX separato è codice nativo fidato, **non una sandbox**.

---

## 12. Flusso di caricamento, cache e database

### 12.1 Macchina a stati proposta

```text
BOOT
  │ sceIoDopen / sceIoDread / sceIoDclose
  ▼
DISCOVERED (ID + directory)
  │ lettura/parsing TOML
  ▼
VALIDATED (metadati coerenti)
  │ attesa CardInfo, costruzione record/indice, commit atomico
  ▼
PUBLISHED (visibile nei lookup del gioco)
  │ richieste grafiche → cache GIM indipendente
  │ preparazione del duello → caricamento effect.prx, handshake ABI
  ▼
EFFECT_READY (solo se c'è il modulo e la sua ABI è valida)
  │ callback di gioco → lookup e chiamata nativa
  ▼
DUEL_ACTIVE → fine duello / scaricamento sicuro → PUBLISHED
```

Gli stati sono **nomi progettuali**, non enum già presenti nella 4V. Il core deve mantenere separate validità del TOML, visibilità nel database, disponibilità delle texture e disponibilità dei callback.

### 12.2 Adattamento ai record originali

**[4V]** `Tf1NewCard` contiene card ID, name/description, `Tf1CardProperties`, restriction, mask `tags`, GIM, effetti, ricette Fusione e Rituale. Gli overlay già realizzati per la 4661 usano strutture originali `CARD_Prop`, `CARD_Pass`, `CARD_Genre`, `CARD_IntID`, `CARD_Indx` e testi. Il database della 4V è ancora impostato sulla carta di test: **[5A]** va generalizzato per N carte, rispettando capacità e puntatori nativi e verificando salvataggi e enumerazione.

**[5A]** I valori testuali TOML devono essere copiati o mantenuti in buffer posseduti dal registry con vita sufficiente; gli offset dei record CardInfo devono puntare a memoria valida. Riordinare gli elementi del registry non deve mai cambiare gli ID esterni né la mappatura salvata.

### 12.3 Pubblicazione, invalidazione e shutdown

- Non esporre una carta ai lookup del gioco se i record obbligatori non sono pronti.
- Se l'asset grafico manca, il database può comunque essere valido secondo la policy adottata; loggare la risorsa assente e usare un fallback esplicito.
- Non scaricare `effect.prx` con puntatori di funzione conservati da dispatcher, catena, registri secondari o selezioni ancora attive.
- **Niente hot-reload** nella prima release: aggiunte/rimozioni TOML/GIM/PRX diventano attive solo dopo riavvio completo. Evitare savestate obsoleti durante prove di struttura.
- Le carte vanilla devono continuare a usare i percorsi originali se non sono nel registry.

---

## 13. Errori, limiti, sicurezza e compatibilità

### 13.1 Politica di convalida proposta

Le regole vanno applicate in ordine: validità TOML → schema_version → campi e tipi → condizioni per kind → numeri/packing → ricette → unicità custom → collisioni native → capacità/CardInfo → pubblicazione. Prima di ogni conversione a `uint8_t`, `uint16_t` o `int16_t`, verificare l'intero originale.

| Errore | Risposta desiderata 5A |
|---|---|
| Directory non canonica | Non registrare; log diagnostico |
| `card.toml` mancante/malformato | Non registrare la carta |
| Versione schema sconosciuta | Rifiuto esplicito, no tentativi euristici |
| ID del TOML diverso dalla directory | Rifiuto |
| ID vanilla già occupato o doppione custom | Rifiuto; mai sovrascrivere vanilla |
| Password duplicata/inutilizzabile | Rifiuto o errore di build dell'intero set; scelta ancora da fissare |
| Campo numerico fuori range o con tipo errato | Rifiuto prima di packing |
| Ricetta non pertinente al `kind` | Rifiuto |
| Un GIM opzionale assente/non valido | Segnalazione e fallback per asset, senza compromettere altri record |
| `effect.prx` mancante | Carta senza comportamento nativo custom (ove semanticamente ammissibile) |
| `effect.prx` presente ma non caricabile/ABI incompatibile | Disabilitare la funzionalità di codice, non chiamare puntatori invalidi |
| Memoria/slot insufficienti | Nessuna pubblicazione parziale; diagnostica |

**Decisione da chiudere:** su un insieme di N carte, adottare un caricamento *best effort* carta-per-carta oppure un avvio *all-or-nothing*. Per una prima release consigliamo **validazione completa e commit atomico dell'intero set di carte valide**, ma il comportamento alla prima carta malformata va fissato e testato. Non attribuire oggi una policy che non è stata ancora implementata.

### 13.2 Limiti di sicurezza

- Enumerare solo sotto la root fissata `ms0:/PSP/PLUGINS/TF1Effects/cards`.
- Rifiutare separatori, dot components, directory alias e nomi non canonici; evitare path traversal e concatenazioni senza controllo di lunghezza.
- Imporre limiti a file, numero carte, numero ricette, lunghezza stringhe, numero/size dei PRX, consumo dei GIM e buffer totali dopo misurazione PSP.
- Controllare UTF-8, NUL e conversioni in formato nativo; non fidarsi di valori validati solo sul PC.
- Parser TOML e immagini sono dati non fidati: devono essere validati prima di usare offset, array o puntatori.
- `effect.prx` è codice MIPS nativo, eseguito nel processo senza sandbox: installare soltanto moduli da fonti affidabili.
- Nessuna scrittura permanente di ISO/EBOOT/CIP/CPM/EHP o database originali.
- **Mantenere obbligatoriamente `PADDING_SIZE=0x400000`** nei profili di test correnti; misurare il costo memoria complessivo per N carte e N moduli.

### 13.3 Versioning

`schema_version=1` identifica **il contratto TOML proposto**. Deve evolvere indipendentemente dalla versione ABI di `effect.prx`: un file TOML valido non garantisce che un vecchio modulo PRX sia compatibile, e viceversa. Cambi che rompono la sintassi o il significato dei campi richiedono una decisione di migrazione esplicita. Nessuna compatibilità retroattiva implicita o conversione silenziosa di campi sconosciuti.

---

## 14. Esempi completi e casi invalidi

Gli esempi sono **didattici**: non attestano che il gioco supporti già queste carte o che esistano tutti gli ID dei materiali/Spell indicati. I cinque TOML in `examples/` derivano dalla revisione 5A; sono verificati dal validatore host. I dettagli delle procedure e degli effetti non compaiono in TOML.

### 14.1 Mostro Normale — 4661

```toml
schema_version = 1
id = 4661
name = "Custom Dragon"
description = "A dragon added through TF1Effects (example)."
password = "22222222"
restriction = "unlimited"
tags = ["fusion_material"]

[properties]
kind = 0
attribute = 2
type = 1
level = 4
icon = 0
rarity = 0
atk = 1800
def = 1200
```

### 14.2 Mostro Fusione convenzionale — 4662

```toml
schema_version = 1
id = 4662
name = "Example Fusion"
description = "A hypothetical Fusion monster."
password = "22222223"

[properties]
kind = 2
attribute = 2
type = 1
level = 6
atk = 2200
def = 1600

[[fusion.recipes]]
materials = [4661, 4663]
```

La ricetta è soltanto un dato; non equivale a un effetto di Evocazione. I materiali devono essere verificati nel contesto reale.

### 14.3 Mostro con effetti dalla Mano e dal Terreno — 4663

```toml
schema_version = 1
id = 4663
name = "Example Dual-Context Monster"
description = "Native callbacks live in effect.prx."
password = "22222224"
tags = ["special_summon"]

[properties]
kind = 1
attribute = 2
type = 1
level = 4
atk = 1600
def = 1200
```

Il codice può definire più effetti e router diversi **senza** ripetere alcuna definizione di callback nel TOML.

### 14.4 Mostro Rituale senza ricetta dichiarata — 4664

```toml
schema_version = 1
id = 4664
name = "Example Ritual Monster"
description = "The summoning procedure is native code."
password = "22222225"

[properties]
kind = 4
attribute = 2
type = 1
level = 8
atk = 2800
def = 2000
```

Nessun `fusion.recipes`. Non è obbligatorio avere nemmeno `ritual.recipes` quando la procedura non è descrivibile con il formato statico corrente.

### 14.5 Magia — 4665

```toml
schema_version = 1
id = 4665
name = "Example Spell"
description = "The spell logic is implemented in effect.prx."
password = "22222226"

[properties]
kind = 13
icon = 0
```

ATK, DEF, livello, razza e attributo non sono pertinenti.

### 14.6 Trappola — 4666 (nuovo esempio)

```toml
schema_version = 1
id = 4666
name = "Example Trap"
description = "A trap with native effect code if needed."
password = "22222227"

[properties]
kind = 14
icon = 0
```

### 14.7 Errori frequenti

```toml
# ERRORE: la password non è una stringa e perde gli zeri iniziali
password = 1234

# ERRORE: una Magia ha statistiche da mostro
[properties]
kind = 13
atk = 1000

# ERRORE: TOML non è un linguaggio per condizioni/costi
[[summons]]
method = "ritual"
cost = "tribute_two_monsters"

# ERRORE: materiale Fusione su un mostro Rituale
[[fusion.recipes]]
materials = [4661, 4663]
```

Questi frammenti sono esempi isolati di errori, non un documento TOML unico valido. Anche `id = "4661"`, `level = 4.0`, `atk = 1755`, `tags = ["draw", "draw"]` e la duplicazione di una chiave violano il contratto.

---

## 15. Validazione, test e diagnostica

### 15.1 Test host esistente

Il pacchetto 5A revisione 1 contiene `tools/validate_cards.py`, un validatore **Python 3.11+**, basato su `tomllib`. Eseguire dalla root dei documenti:

```bash
python3 tools/validate_cards.py examples
```

Verifica sintassi TOML, ID e corrispondenza cartella, campi di base, password e univocità tra custom nel set, proprietà condizionali, range degli interi, tag, restrizioni e ricette semplici. Impone un tetto di **65.536 byte per file**.

**Limiti del validatore attuale:**

- Non legge il `CARD_IntID` reale; **non può rilevare collisioni con vanilla**.
- Non carica né controlla il `effect.prx`.
- Non prova grafica né gameplay in PPSSPP, e non simula il database nativo.
- Non valida ancora il contenuto della tabella `locales`.
- Valida la presenza/struttura nota di `fusion.recipes` e `ritual.recipes` ma non **tutte** le chiavi ignote eventualmente presenti nelle tabelle padre.
- Richiede una `password` non vuota di otto cifre, ma non esclude ancora il caso tutto-zero che il lookup C tratta come assente.
- Non controlla limiti reali dei record/salvataggi né la capacità multi-carta della 4V.

Il validatore è una **base tecnica da irrigidire**, non una prova che il contratto sia implementato nel gioco.

### 15.2 Matrice dei test necessaria per il rilascio

| Test | HOST | STATIC binario | PSPDEV | PPSSPP LIVE |
|---|---|---|---|---|
| Sintassi TOML e campi condizionali | Necessario | — | Parser C | Bootstrap |
| Scansione `cards/` con 0,1,N carte | Mock filesystem | — | I/O PSP | Avvio/riavvio |
| ID/password duplicati e vanilla occupati | Validazione custom | CARD_IntID | Lookup/overlay | Ricerca carta |
| Packing stats/tags e testi | Confronti bit | CARD_Prop/CardInfo | Build | Card view + ricerca |
| Ricette Fusione/Rituale | Schema | Tabelle originali | Hook | Evocazioni reali |
| Grafica multi-ID | Validazione GIM | Hook 4V | Build | Deck/Rent/Deck Swap/Recipes |
| PRX dinamico ed effetti multipli | Stub ABI | Registri effetto | Caricamento | Duello e fallback |
| Procedure di evocazione | Mock | Timing/legality | Build | Casi positivi e negativi |
| Salvataggi e disinstallazione carta | Simulazione | Layout | — | Backup-save e replay |

**[4V]** La miniatura della carta 4661 è confermata visivamente in tutte le schermate citate. Questo **non** chiude automaticamente i test del registry multi-ID.

### 15.3 Diagnostica suggerita per il loader

Ogni rifiuto dovrebbe includere ID, path e un codice stabile (mai un crash):

```text
[TF1M] discovery id=4661 status=found
[TF1M] toml id=4661 schema=1 status=ok
[TF1M] registry id=4661 status=published
[TF1M] toml id=4662 status=invalid field=properties.level reason=out_of_range
[TF1M] effect id=4663 status=not_loaded reason=before_duel
```

Queste stringhe sono **esempi di log desiderati**, non righe già prodotte dalla 4V. Conservarne il numero limitato nei percorsi frequenti per non rallentare PPSSPP.

---

## 16. Registro delle questioni aperte e criteri di completamento

La specifica deve restare collegata a `TRACKER.md`; i seguenti elementi sono da considerare **aperti** fino a prova nel gioco.

| Priorità | Tema | Decisione / verifica ancora richiesta |
|---|---|---|
| P0 | Parser C TOML PSP | Libreria, conformità 1.0, memoria, errori e limiti file/stringhe |
| P0 | Schema `kind` | Confermare semantica di ogni valore 0..9 e default per kind 13/14 |
| P0 | Collisioni native | Occupazione `CARD_IntID` e password originali; policy duplicati |
| P0 | Multi-carta | CardInfo/indici/capacità, pubblicazione atomica, stabilità salvataggi |
| P1 | Localizzazione | Contratto `[locales]`, conversione testo nativo, fallback 6 lingue |
| P1 | Graphic registry | Generalizzare 4V senza toccare fallback vanilla; gestione asset incompleti |
| P1 | Effect PRX | Caricamento reale PSP, handshake/export, ABI versionata, unload sicuro |
| P1 | Multi-effetti | Router stesso gruppo, eventi da Mano/Terreno/GY, policy secondarie |
| P1 | Ricette Fusione | Verifica semantica materiali e aggancio tabella native 94×8 |
| P1 | Ricette Rituale | Ricostruzione lookup e superamento vincoli del validatore attuale |
| P1 | Summon procedures | Legality, scelte/costi variabili, negazioni, proper summon, resume |
| P2 | Robustezza | Path traversal, stringhe malformate, capacità, RAM con padding |
| P2 | Release | 4V regression suite, 0/1/2/10 carte, moduli e salvataggi |

**Criterio minimo per chiamare `card.toml` “supportato”:** almeno due directory custom con ID differenti devono essere scoperte e pubblicate in CardInfo **senza ricompilare** il core, con statistiche/testi corretti, collisioni respinte e nessuna regressione alla 4V. Per dichiarare supporto a ricette o procedure di evocazione sono obbligatorie verifiche LIVE specifiche aggiuntive.

---

## 17. Mappatura delle fonti e riferimenti

### Sorgenti locali 4V analizzati

- `include/tf1_new_card.h` — `Tf1NewCard`, `Tf1CardProperties`, restrizioni, 34 tag, ricette, immagini, limiti ID.
- `src/tf1_new_card.c` — validazioni correnti, lookup, packer `CARD_Prop` e Rituale.
- `src/new_cards/card_4661.c` — dati reali della dimostrazione 4661.
- `include/tf1_effect.h` — cinque callback e contesto ABI.
- `docs/TF1_EFFECT_ABI.md` — lookup `(ID,group)`, gruppi 0..3, registri e callback.
- `docs/NEW_CARD_LOCALE_MILESTONE4C.md` — sei archivi EU e dipendenza dalla lingua.
- `tools/thumbnail_gim.py` — PNG 22×30 → GIM DXT1 32×32 da 640 byte.
- `docs/REMAINING_EFFECTS.md`, `docs/CURRENT_TEST_BATCH.md` — limiti e probe delle primitive di gameplay.

### Ricerca precedente 5A

- `ADR_0002_METADATA_VS_BEHAVIOR.md` — decisione: dati in TOML, comportamento in codice nativo; niente DSL evocazioni.
- `CARD_TOML_PROPOSAL.md` — bozza di schema condizionale rev. 1.
- `NATIVE_EVIDENCE.md` — disassemblato `EBOOT+0x4743C`, `libduel_eng+0x48D74` e `+0xA0454`.
- `TRACKER.md` — backlog verifiche 5A–5F.
- `tools/validate_cards.py` — validatore host Python, non loader PSP.

### Specifiche esterne

- TOML 1.0.0: https://toml.io/en/v1.0.0
- PSPSDK File I/O (`sceIoDopen`, `sceIoDread`, `sceIoDclose`): https://pspdev.github.io/pspsdk/group__FileIO.html

### Nota finale di correttezza

Questa specifica non sostiene che la presenza di un file TOML installi una carta nella versione 4V o che una ricetta dichiarata evochi il mostro. Definisce il **contratto che implementeremo in 5A+**, preservando come riferimento verificato la 4V. Prima di ogni nuova milestone bisogna confrontare il comportamento reale con la matrice dei test, non soltanto con il compilatore.
