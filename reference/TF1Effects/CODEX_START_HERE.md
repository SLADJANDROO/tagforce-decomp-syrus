# Avvio TF1Effects

Leggi [AGENTS.md](AGENTS.md) e la [roadmap](docs/CODEX_HANDOFF/STATUS_AND_ROADMAP.md). L’[indice](docs/README.md) porta alle API, alla mappa nativa e ai rapporti. La [5G10.254](docs/CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md) è l’ultimo checkpoint di reverse documentato.

## Build e verifica

Dalla radice, con Docker e PSPDEV disponibili:

```sh
bash scripts/codex/run_checks.sh --full
make all
```

La build produce `build/TF1Effects.prx` e prepara `release/PSP/PLUGINS/TF1Effects/`. Le prove host sul MIPS usano i PRX EU locali. Il perimetro corrente della ricerca comprende REA locale, prove host e build. I risultati in PPSSPP appartengono alla cronologia delle prove di gioco nel [registro](docs/CODEX_HANDOFF/CODEX_PROGRESS.md).

Il riferimento `originals/gmodule/libduel_eng.prx` ha SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`. Conserva PRX originali, immagini del gioco e salvataggi in locale. I comandi di riproduzione e le dipendenze controllate sono nei singoli rapporti.
