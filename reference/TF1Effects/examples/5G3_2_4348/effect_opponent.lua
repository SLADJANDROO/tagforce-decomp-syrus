-- 5G3.2 player-recipient gameplay smoke test. Copy this to cards/4348/effect.lua.
-- When Dian Keto resolves, the opponent should draw one and gain 300 LP;
-- the effect controller should NOT draw or gain any LP from this spell.
return effect {
    card_id = 4348,
    resolve = {
        draw(1, "opponent"),
        gain_lp(300, "opponent")
    }
}
