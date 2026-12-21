# TF1Effects Milestone 3A — fix compilazione incrementale

## Problema osservato

Dopo una build con `IMAGE_PROBE=1`, una build con `IMAGE_PROBE=0 PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=1` poteva riutilizzare un `src/main.o` compilato con le opzioni precedenti. Il linker segnalava:

```text
undefined reference to `tf1_image_result_hook`
undefined reference to `tf1_image_request_hook`
undefined reference to `tf1_image_probe_plan`
undefined reference to `g_tf1_eboot_password_base`
```

La causa era il riutilizzo degli oggetti quando cambiavano le macro `-D`: Make controllava le date dei sorgenti, ma non ricordava i flag usati per gli oggetti preesistenti.

## Correzione

`Makefile.psp` conserva la configurazione corrente in `build/.tf1-psp-build-config` e aggiunge il file come dipendenza di tutti gli oggetti selezionati. La configurazione include le opzioni del profilo, le carte attive, il padding, le modalità immagini/password, le macro specifiche e l'elenco dei moduli collegati. Cambiando opzioni, la build ricompila gli oggetti interessati; ripetendo la stessa configurazione, non ricompila inutilmente.

Il test `tests/test_psp_build_config.py` usa Make e un SDK fittizio (non un compilatore PSP) per provare la sequenza modalità immagini → modalità password → entrambe → password. È richiamato anche da `make host-test`.

## Compilazione in Fedora

Nella cartella estratta:

```bash
make ACTIVE_NEW_CARD_IDS=4661 PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=1 package
```

**Soluzione immediata con il vecchio ZIP**, senza scaricare la correzione:

```bash
make clean
make ACTIVE_NEW_CARD_IDS=4661 PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=1 package
```

La build con donor deve fare apparire la carta vanilla 4348 quando inserisci `22222222`: la carta 4661 non è ancora integrata nel database runtime e non può essere ottenuta direttamente.

## Verifiche

- Test regressione flag con Make e stub SDK: superato.
- `make host-test`: superato.
- Compilazione nativa PSPDEV/link PRX: **non eseguiti qui** (toolchain non disponibile nell'ambiente di preparazione).
- Test PPSSPP: **non eseguito**.

Nessun file CIP, GIM, EHP o dell'ISO è stato alterato.
