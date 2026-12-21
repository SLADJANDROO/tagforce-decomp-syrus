# Nuova carta: esempio di collegamento Lua/TOML

Questo non è un nuovo Card ID libero garantito: usa una cartella `cards/<ID>/`
che **hai già creato e validato** con `card.toml`, poi aggiungi `effect.lua`
con lo stesso `card_id` dichiarato nel TOML.

La 5G.9 riconosce `kind="spell"` / `kind="trap"` nel gruppo primario
(0). I `kind="effect"`, `kind="fusion_effect"`, `kind="ritual_effect"`
sono registrati nel gruppo manuale sul terreno (3), **solo per effetti
manuali**; questo assegnamento è ancora da verificare in PPSSPP.

Le tipologie normali e quelle con timing speciali non hanno un gruppo
inferibile con sicurezza: il bridge respinge il loro script gameplay
anziché registrarlo nel gruppo sbagliato.

Per provare l'effetto usa lo stesso corpo di `examples/5G9_4349/effect.lua`,
modificando **solo** `card_id` affinché coincida con il TOML esistente.
