# Lotto C · Richiesta G1 raw 8 a `0xBACCC`

**Revisione**: 5G10.814. **PRX**: `originals/gmodule/libduel_eng.prx`, SHA-256 `6867fb17…bcf91` verificato.
**Strumenti**: Capstone 6.0.0 sui byte originali, replay Unicorn 2.1.2 sulla fixture esistente.
**Stato prove**: RE statica + replay MIPS host. PPSSPP non eseguito.

## Conclusione

**`0xBACCC` non è un producer di Evocazione Speciale di un mostro.** È la richiesta di una scansione
di manutenzione, e il suo **soggetto è la carta Magia/Trappola `0x1403` stessa**
(5123, «Carta del Ritorno Sicuro», `kind` 13), non un mostro evocato. Usa il codice raw 8 solo come
intestazione G1. Il metodo di Evocazione non va dedotto da questo sito.

Conseguenze per il contratto Lua:

- Oggi **non c'è doppia consegna** con il percorso `0x200A0`: l'hook `special` di Lua è installato solo su
  `0x200A0` (`src/main.c:849`), e `src/tf1_fusion_observer.c:199` elenca `0xBACCC` fra i siti `49E40` osservati
  solo a scopo diagnostico (`[TF1SUM]`).
- **Rischio futuro**: se qualcuno estendesse la copertura Special a «ogni richiesta raw 8 su `0x49E40`»,
  `0xBACCC` consegnerebbe a un osservatore `special="any"` una Magia/Trappola come soggetto evocato. Proposta:
  togliere `SPECIAL_SUMMON` dalla riga di matrice di questo sito (vedi sotto) e vietare la classificazione per
  solo raw code.

## Catena

`0xBCCF4` → `0xBCE50` JAL `0xBAB84` (scansione) → per ciascun lato e slot 5..9: se l'ID è `0x1403` e il valore
salvato `+0x3C` è ≠ 0 → CMD `0x3A` via `0xC4E64(lato, slot, 0)` (azzera il valore) → se la condizione di flag
vale → `0x49E40` a `0xBACCC`. La stessa funzione `0xBCCF4` ospita altre scansioni di manutenzione
(`0xBB708`, `0xBAE84`, `0xB9F98`, la scansione CMD `0x38` del lotto A a `0xBD0F4`).

L'«helper `0xBABF0`» dell'incarico non è una funzione: è l'istruzione `lui v0,0x1020` a `0xBABF0`
dentro `0xBAB84`, che costruisce l'intestazione `0x10200000`. Il raw code è `(intestazione >> 25) & 0x3F` = 8.

## Tabella per sito

| Campo | Valore |
|---|---|
| Sito / opcode | `0xBACCC` JAL `0x49E40`, delay slot `andi a1,v0,0xffff` |
| `a0` (intestazione) | `0x10200000` ∣ `(lato&1)<<31` ∣ `slot<<16` (maschera `0x1F0000`) ∣ ID carta (`0x1403`) |
| `a1` (seriale) | chiave fisica del **soggetto** ricavata dal descrittore a `slot+0x30`: `((hword@0x32 >> 6) & 0xFF) << 1 ∣ bit5(byte@0x31)` |
| `a2` (payload) | `lw sp+0x3C`: bit 0–8 = `+0x3C & 0x1FF`, bit 9 = lato; **gli altri bit sono stack non inizializzato** |
| Guardie | ID = `0x1403`; `+0x3C` ≠ 0; `(+0x38 & ~b5(+0x40) & ~b1(+0x40)) ≠ 0` (bit-a-bit) |
| Commit di zona | nessuno: la scansione non sposta carte, azzera solo il valore salvato |
| Lettori | G1 `0x49E40` → `0x65AE0` (ammissione) → `0x49BB0` (inserimento); non seguiti oltre in questo lotto |

Lo slot 4 (zona mostri) e gli slot 5..9 si distinguono: la scansione parte da `s3 = 5` e termina a 9 (zone S/T).

## Payload verificato

Lato, slot, ID, seriale fisico e valore salvato (9 bit) sono leggibili dal replay. **Non è presente** né il
titolare dell'effetto distinto dal lato, né una causa, né un metodo di Evocazione. Il campo `payload` ha 22 bit
indeterminati: qualunque consumer deve mascherarlo a 10 bit.

## Positivo e negativo (replay)

`python3 docs/CODEX_HANDOFF/PARALLEL_RE/claude/replay_C_special_baccc.py` → `PASS C: 88 casi`.

- **Positivi (80)**: due lati × slot 5..9 × chiavi fisiche 0/1/258/511 × turno 0/1 → una sola richiesta con
  raw 8, ID `0x1403`, lato e slot dell'S/T, seriale = chiave fisica scelta, valore 0x57 e lato nel payload,
  preceduta da una richiesta `0xC4E64(slot, 0)`.
- **Due copie dello stesso ID** (lato 0 slot 6 chiave 10; lato 1 slot 8 chiave 300): due richieste distinte,
  ciascuna col proprio lato, slot, seriale e valore.
- **Negativi (6)**: altra carta; valore salvato 0; carta nello slot 4; `+0x38` = 0; `+0x40` bit 1; `+0x40` bit 5.
- **Contrasto** (+1): con `+0x38` = 2 il bit 5 non blocca la pubblicazione, quindi la guardia è bit-a-bit e non
  un semplice test di `+0x40`.

## Limiti e helper sostituiti

- `0x49E40` e `0xC4E64` sono intercettati: l'ammissione, l'accodamento e la risoluzione G1 non sono verificati
  qui. Il valore `+0x3C` è assegnato dal test: **chi lo scrive e quando non è stato tracciato**.
- Non so cosa faccia l'effetto di `0x1403` alla risoluzione, né il significato del valore salvato.
- Il confronto con `0x200A0` è fatto sul **soggetto** (carta S/T contro mostro) e sul codice di chiamata, non con un
  replay a due percorsi, perché `0xBACCC` non evoca nulla e l'altro sì.

## Righe di matrice proposte

| Sito | Prima | Dopo | Motivazione |
|---|---|---|---|
| `0xBACCC` | partial · `SPECIAL_SUMMON` | partial · **etichetta Lua vuota** | soggetto = Magia/Trappola `0x1403`; raw 8 è solo l'intestazione. Non va esposto come Special Summon |

Conteggio: 1 sito univoco su 1 (1 partial, invariato). Eventi Lua coinvolti: 0 dopo la correzione
(prima 1: `SPECIAL_SUMMON`). Per lo stato in `scripts/codex/inventory_event_coverage.py` va rimossa la riga 486
(`0xBACCC: ("SPECIAL_SUMMON", ...)`) o sostituita con una nota senza evento; questo file è canonico, non lo tocco.

## Prossimo dubbio discriminante

Chi scrive `+0x3C` degli slot S/T con ID `0x1403` e cosa fa l'effetto quando la richiesta raw 8 viene ammessa.
Se l'effetto evoca un mostro, la transizione Speciale vera sarà la sua risoluzione (e passerà per
`0x200A0`/`0x49E40` col mostro come soggetto), e questa richiesta ne è solo il trigger della carta.
Per attribuire un metodo di Evocazione alla famiglia serve il percorso di risoluzione, non questo sito.
