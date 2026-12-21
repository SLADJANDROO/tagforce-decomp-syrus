# Analisi parallela Codex e Claude

Base comune 5G10.814. La [matrice canonica](../NATIVE_EVENT_COVERAGE.csv)
censisce 622 siti, di cui 100 completi, 464 parziali, 0 mancanti,
16 sconosciuti e 42 esclusi. Il [censimento](../NATIVE_EVENT_CENSUS.md)
definisce il perimetro di scansione. Una famiglia può comprendere più siti
e un sito può riguardare più eventi Lua.

Passare a Claude il file [INCARICO_CLAUDE.md](INCARICO_CLAUDE.md).
Claude salva i risultati in `claude/` usando il [modello](MODELLO.md).
Codex tiene il proprio fronte in [codex/README.md](codex/README.md) e
integra le evidenze validate nella matrice, nei test e nel registro di
avanzamento. Se emerge un sito assegnato all'altro agente, riportare il
riferimento incrociato nella propria scheda.

Prima di prendere un lotto, registrare in [STATO.md](STATO.md) agente,
lotto e stato. Stati di lavoro: assegnato, in corso, pronto per verifica,
bloccato, integrato. Sono distinti dagli stati della matrice.
