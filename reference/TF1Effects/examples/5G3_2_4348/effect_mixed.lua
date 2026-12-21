-- Illustration: the first argument is the amount; the second is the player.
return effect {
    card_id = 4348,
    resolve = {
        draw(1),                     -- self: implicit default
        gain_lp(1900, "self"),       -- self: explicit
        draw(1, "opponent"),
        gain_lp(300, "opponent")
    }
}
