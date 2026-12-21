-- 5G.4.0 test: pay 300 LP before resolution, then draw one and gain 1200 LP.
-- Net LP +900, hand +1 from the effect, provided activation is legal.
return effect {
    card_id = 4348,
    cost = { pay_lp(300) },
    resolve = {
        draw(1, "self"),
        gain_lp(1200, "self")
    }
}
