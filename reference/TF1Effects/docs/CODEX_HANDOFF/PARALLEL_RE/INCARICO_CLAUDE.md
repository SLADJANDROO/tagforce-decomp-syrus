# Incarico per Claude

Analizza il binario EU di TF1Effects con REA locale, in ordine A, B, C.
Leggi `AGENTS.md`, il [censimento](../NATIVE_EVENT_CENSUS.md) e le righe
interessate della [matrice](../NATIVE_EVENT_COVERAGE.csv). Verifica con
`sha256sum originals/gmodule/libduel_eng.prx` il digest atteso
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Usa il provider REA locale disponibile e registra versione, provider,
coordinate e riferimenti di evidenza. Mantieni PRX, ISO e risorse originali
sulla macchina locale. Le prove sono statiche o replay host del codice
MIPS originale.

| Lotto | Siti della matrice | Domanda da chiudere |
|---|---|---|
| A · Relazioni, CMD `0x38` | `0xC182C`, `0xC1874` → `0xCD700`. `0xCDC7C` → `0xD15FC` | Ricostruisci classe e indici dei record riscritti, identità dei due estremi, lettori e branch di invalidazione. Verifica se scrittura, rinnovo e rimozione producono transizioni distinte, con un caso di riscrittura idempotente. |
| B · Record `0x4400`, CMD `0x47` | `0x36CCC`, `0x36E78`, `0x3DE24` → `0xCD700`. `0xCDD6C` → `0xCCC68` | Collega writer, lettore del minimo e decremento End Phase. Identifica cosa viene limitato, chi ne subisce gli effetti e quale transizione è osservabile. Confronta lato opposto, record concorrente e scadenza. Distingui questa variante dagli altri usi del comando. |
| C · Evocazione Speciale alternativa | `0xBACCC` → `0x49E40`. Helper `0xBABF0`, payload `sp+60` | Risali ai caller e al commit di zona, quindi verifica identità fisica e provenienza della richiesta. Confronta con il percorso `0x200A0` e verifica il rischio di doppia consegna. Per attribuire un metodo servono chiamante, payload e transizione di stato coerenti. |

Per ogni lotto ricostruisci la catena dal producer al commit, indicando
dove sono controllati ammissione, soggetto fisico e titolare dell'effetto.
Segui i riferimenti ai lettori e ai punti di reset. Quando il percorso
passa per G1, distingui richiesta, ammissione, accodamento e risoluzione.
Considera un evento Lua mancante solo dopo aver verificato una transizione
distinta e l'assenza di una sottoscrizione equivalente. Un raw code, un
packet ID o un tipo di carta da soli lasciano la semantica aperta.

Consegna una scheda in `claude/` appena chiudi un lotto, con almeno un
positivo e un negativo per ogni conclusione operativa. Indica eventuali
helper sostituiti nel replay e gli effetti che queste sostituzioni
impediscono di verificare. Se un ramo resta ambiguo, annota il blocco
preciso e continua col lotto seguente. Proponi aggiornamenti alla matrice
e patch in `claude/`. Codex si occupa dei file canonici e della loro
integrazione. Lascia in chiaro i risultati anche se REA non fornisce un
riferimento persistente, riportando istruzioni e condizioni verificabili.
