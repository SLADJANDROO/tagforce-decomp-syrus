# Lotto A · CMD `0x38` (riscrittura record di relazione)

**Revisione**: 5G10.814. **PRX**: `originals/gmodule/libduel_eng.prx`, SHA-256 `6867fb17…bcf91` verificato.
**Strumenti**: REA rifiuta il PRX (`architecture_unsupported`, vedi CODEX_PROGRESS «REA setup»), quindi
disassemblaggio Capstone 6.0.0 sui byte originali (coordinate = indirizzi virtuali delle sezioni, come
`tests/native_draw_completion_fixture.py`) e replay Unicorn 2.1.2 con la fixture esistente.
**Stato prove**: RE statica + replay MIPS host. PPSSPP non eseguito.

## Conclusione

Il CMD `0x38` non è un evento di duello osservabile da Lua. È **manutenzione di un record di relazione**:
converte un record agganciato a *coordinate* (classi 6/7/10) in un record agganciato all'*ID carta*
(classe 5), oppure lo rinnova o lo azzera. **Nessun evento Lua da aggiungere**: nessuna transizione di
duello nuova, solo il passaggio di chiave di un record già esistente.

| Transizione | Condizione in `0xD98D8` | Effetto sul record `BASE+0x276C+8*idx` |
|---|---|---|
| Creazione | classe pacchetto `a3` ≠ 0, classe attuale ≥ 6, `a3` < 6 | `word0` ← ID carta (13 bit) del mostro in (lato, slot) letti dalle coordinate di `word0`; classe ← `a3`; `+4` ← valore |
| Rinnovo | `a3` ≠ 0, classe attuale < 6 | `word0` invariato; classe ← `a3`; `+4` ← valore |
| Rimozione | `a3` = 0 | `word0` ← 0; classe ← 1; `+4` ← valore |

Struttura del record (8 byte, indice 0 = terminatore, catena per slot con testa a `slot+0x0A`):
`+0` hword ref, `+2` byte con classe nel nibble basso, `+4` hword valore, `+6` hword indice successivo.
Il pacchetto è `[cmd|lato<<15, slot | idx_record<<8, classe, valore]`.

## Tabella per sito

| Sito | Opcode | Target | Delay slot | Ruolo | Raggiungibilità |
|---|---|---|---|---|---|
| `0xC182C` | JAL | `0xCD700` | `move a3,$zero` | producer P1 `0xC17E0`: cerca con `0xDAE78` il record della catena con `word0==a2 && +4==a3` e classe < 6, poi invia classe 0 / valore 0 (rimozione) | **nessun caller**: né J/JAL, né puntatore in dati, né coppia `lui/addiu`. Non raggiunto staticamente |
| `0xC1874` | J (tail) | `0xCD700` | `move a3,t0` | producer P2 `0xC1848`: forwarda (lato, slot, idx, classe, valore) | un solo caller, `0xC1E0C` dentro `0xC1C10`, sempre con classe 5 |
| `0xCDC7C` | JAL | `0xD15FC` | `nop` | consumer: legge il pacchetto a `0x10D0C0`, chiama `0xD98D8`, poi UI `0xF7588(0x24,0,0,0)` e azzera `0x10D8CC` | slot CMD `0x38` del dispatcher `0xCD8C4` |

Catena: scansione per slot `0xBD0F4` (funzione `0xBCCF4`, entrambi i lati × 5 slot) → `0xC1C10(lato, slot)`
→ `0xC1848` → `0xCD700` → FIFO → `0xCD8C4` → `0xD15FC` → `0xD98D8`.

**Guardie in `0xC1C10`** (tutte verificate col replay): record di classe 7 (o 6, 10; altre classi si saltano);
bersaglio in (`ref&1`, `ref>>8`) con ID ≠ 0, `+0x38` ≠ 0 e **bit 5 di `+0x40` azzerato**; poi l'ID del bersaglio
(`0xDF3F0`) deve essere uno tra 6338/6337/6336/6335 (le quattro Ammaliatrici), 5098, 6812 (Raggio Lavacervello),
6263 (Manipola Mente), 5786, 5222, 4898, 6251/5059 (ramo Gearfried, non replicato). Se nessuno, nessun CMD.
Il valore inviato è l'ID/lato scelto (`s1`); nei casi replicati è il lato del bersaglio.

**Lettore**: la classe 5 è letta dal walker statistico `0xEB5A8` (handler `0xED5CC`, tabella a `0x10A578`):
con `word0 == 0x13A6` (5030, Behemoth Bifronte) scrive 1000 in `s3+0x14` e `s3+0x18`. È coerente con
`NATIVE_STAT_OUTPUT.md` (5G10.203–204). Le classi 6–9 (`0xED5EC`) usano `word0` come coordinate.

## Payload verificato

| Campo | Valore |
|---|---|
| Lato | bit 15 di `cmd` |
| Slot | byte basso di `a1` (`0x302` → slot 2) |
| Record | byte alto di `a1` (3) |
| Classe / valore | `a2`=5, `a3`=1 nei casi replicati |
| Seriale fisico, titolare, causa | **non presenti**: il record identifica lo slot, non un'istanza |
| Ignoti | semantica delle classi 6/7/10 e chi le scrive (writer non tracciati in questo lotto) |

## Positivo e negativo (replay)

`python3 docs/CODEX_HANDOFF/PARALLEL_RE/claude/replay_A_cmd38.py` → `PASS A: 12 positivi e 5 negativi`.

- **Positivi (12)**: carte 0x1877/0x169A/0x1466/0x1322 × classi 7/6/10 → un solo CMD `0x38`, pacchetto
  `0x302`, classe 5, valore 1; dopo il consumer originale il record ha classe 5, valore 1 e `word0` = ID carta
  del bersaglio (`0x1877`). Il secondo invio è idempotente.
- **Transizioni**: crea (`ref 0x1877`, classe 5, valore 1) → rinnova (ref invariato, valore 0) → rimuove
  (`ref 0`, classe 1).
- **Negativi (5)**, ciascuno differisce dal positivo in un solo campo, nessun CMD: classe già 5; `+0x38`=0;
  bit 5 di `+0x40` acceso; ID non di controllo; slot bersaglio vuoto.
- Copia dello stesso ID: nel positivo il bersaglio è identificato da (lato, slot), non dall'ID. Una seconda copia
  in un altro slot non interferisce, ma questo caso **non è stato replicato** (limite).

## Limiti e helper sostituiti

- `0xCD700` è intercettato (si registrano gli argomenti e il pacchetto è iniettato nel consumer): la FIFO
  nativa non è verificata qui; il test di Codex per CMD 09 la copre.
- `0xDF3F0` (ID carta) è stubbato con `snapshot_queries`; `0xF7588` (UI) è un endpoint finto.
- `0xC1C10` è chiamata direttamente: **il gate di `0xBD0F4`** (`slot+0x38` e ciclo sui due lati) **non è replicato**.
- Non tracciati: i writer dei record di classe 6/7/10, i rami Gearfried e `0x13EA` (`lw s1,0x3C`) di `0xC1C10`.

## Righe di matrice proposte

| Sito | Prima | Dopo | Motivazione |
|---|---|---|---|
| `0xC182C` | unknown | **excluded** (con riserva) | producer P1 senza caller statici; se un jr calcolato lo raggiungesse, va riaperto |
| `0xC1874` | unknown | partial | percorso completo fino al record; `lua_event` vuoto (nessun evento) |
| `0xCDC7C` | unknown | partial | consumer e tre transizioni replicate; writer 6/7/10 aperti |

Conteggio: 3 siti univoci trattati su 3 (1 excluded, 2 partial). Eventi Lua coinvolti: nessuno (0 nomi).
Famiglia senza etichetta: relazione-record CMD `0x38`.

## Prossimo dubbio discriminante

Chi scrive i record di classe 6/7/10 e con quale semantica (controllo temporaneo? equipaggiamento?). Basta
tracciare i store a `+2` con nibble 6/7/10 tra i ~90 siti che toccano `0x276C`. Se sono i producer di
Manipola Mente e delle Ammaliatrici, il record è il legame di controllo, e la conversione a classe 5 va
confrontata col ritorno del controllo in End Phase.
