# 5G10.67 — Tre test PPSSPP (non 55)

Precondizioni: `make all` completato, installare l'**intera** `release/PSP/PLUGINS/TF1Effects/` con PRX nuovo + `cards/`, riavviare PPSSPP. Per evitare incrementi di LP sovrapposti, tieni UN solo HERO osservatore scoperto quando possibile.

| Test | Procedura | Atteso |
|---|---|---|
| 1 — controllo baseline | Evoca Normalmente Avian, senza altri Eroi | **+100 LP** dalla propria Normal Summon |
| 2 — nuovo Flip other | Clayman già scoperto sul tuo terreno; Posiziona un altro mostro e nel turno successivo Evocalo PER SCOPERTA manualmente | **+300 LP** a causa del Flip Summon dell'**altro** mostro |
| 3 — nuovo Special other | Burstinatrix già scoperta sul terreno; Evoca Specialmente un altro mostro dal Cimitero con Premature Burial (o dal Deck se possibile) | **+200 LP** se la specifica Evocazione attraversa il producer Special `+0x200A0` |

Controllo facoltativo: due Sparkman fisicamente distinti. Quando viene Evocato per Scoperta o Specialmente il secondo, il primo può guadagnare +400 da `other` e il secondo +400 da `self` (**totale 800**, prima di altri effetti); è una verifica avanzata, non obbligatoria.

Se il test 3 fallisce, **non concludere che Lua sia errato**. Il percorso code8 scelto è sperimentale e potrebbe non coprire quel metodo di Evocazione. Confronta `seen`, `request` e `queued` di `[TF1OBS] code=8` e il log `[TF1SUM]`.

Estrarre il log con una sola riga su Fedora:

```bash
L="$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log"; grep -aE '\[TF1(OBS|OTHER|MULTI|FLIP|NORMAL|SUM|HERO)\]' "$L" | tail -150
```

Attesi all'avvio per i profili del batch: `[TF1OTHER] normal=4 flip=2`, `[TF1OTHER] special=3`, `flip_install=0 site=1ED68`, `special_install=0 site=200A0`, `[TF1MULTI] native_hooks_ready=1`. Se un nuovo observer install fallisce, il broker dei trigger self rimane utilizzabile; controlla gli avvisi separati. `queued` da solo non dimostra il resolve Lua.
