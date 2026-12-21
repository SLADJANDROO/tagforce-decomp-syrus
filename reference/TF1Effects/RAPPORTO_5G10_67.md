# Rapporto tecnico — TF1Effects 5G10.67

**Base:** 5G10.66 FixNormalOther, 14 novembre 2026. **Obiettivo:** osservazione fisica `self`, `other`, `any` anche per Flip e Special senza alterare i trigger legacy.

## Evidenze del PRX originale

- SHA256 del PRX EU di riferimento: `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
- Firme effettivamente controllate: {'0x1e45c': '0xc02e5fd', '0x1e460': '0x22f02', '0x1ed68': '0xc02e5fd', '0x1ed6c': '0x22f02', '0x200a0': '0xc012790', '0x200a4': '0x304501ff', '0x49db0': '0xae120014', '0xb98d4': '0xc012790'}.
- Le callsite Normal `0x1E45C` e Flip `0x1ED68` puntano alla stessa funzione osservatrice nativa `0xB97F4`; Special `0x200A0` punta a `0x49E40` con delay slot che prepara il seriale. Queste prove statiche NON garantiscono da sole l'ammissione della coda in PPSSPP.
- I code-8 native queue producers non sono ancora una copertura dimostrata di tutti i metodi di Special Summon. Nessuna classificazione inventata per Fusion o Ritual.

## Modifiche implementate

- `observe` per-evento in `src/tf1_lua_engine.c` e `Tf1LuaNativeProgram`; forma stringa legacy Normal-only mantenuta.
- `src/tf1_normal_observe.c` riusa i tre hook con validazione JAL PSP rilocata e delay slot originali, inoltra sempre il percorso nativo e accoda un messaggio G1 per ciascun osservatore fisicamente distinto, face-up e iscritto.
- L'identità fisica è trasportata nel payload della **singola richiesta** insieme al codice-evento (6/7/8), senza singleton globale e senza esporsi a Lua come numero.
- `src/tf1_multi_trigger_probe.c` e `src/tf1_lua_native.c` filtrano per evento e rendono `event.card` distinto da `ctx.self` per osservazioni other.
- `src/main.c` prepara e installa Normal/Flip/Special osservatori con log compatibili PPSSPP; tutti e tre sono **opzionali** per la readiness globale.
- `make all` include per default i cinque Eroi vanilla nel nuovo profilo `examples/5G10_67_scoped_observers/cards/` tramite `tools/stage_cards.py`; nessun ID hardcoded nei Lua, soltanto TOML.

## Test eseguiti

1. **PASS**: real Lua5.4 + native-style C callback; 80 scenari storici e casi Flip/Special other + any, stesso ID e serial diverso, queue nativa simulata con payload legato alla richiesta.
2. **PASS**: installer di tutti e tre gli hook in immagine memoria sintetica, JAL rilocati, rejection firme alterate, delay slot preservati.
3. **PASS**: 12 casi di `observe` non valido respinti, più 10 vecchi casi legacy respinti.
4. **PASS**: suite di regressione 5G10.60, 5G10.61, 5G10.63, 5G10.64, 5G10.65, 5G10.66 eseguite sequenzialmente.
5. **PASS**: sorgente nuovo producer compilato per target Clang MIPS32r2 reale, anche con codice logging PSP compilato (header PSP di test esclusivamente per verifica della sintassi).
6. **PASS**: `make stage-cards` reale e `make -n all` con cinque Eroi + due custom storiche.

**NON ESEGUITI**: build completa PSPDEV / `make all` in Docker; installazione PRX nel gioco; duello reale PPSSPP con i nuovi hook. L'abilitazione di Special other è sperimentale, e potrebbe richiedere l'analisi di ulteriori percorsi nativi. I test host non sono prova di gameplay.
