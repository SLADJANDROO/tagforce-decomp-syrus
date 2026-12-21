-- HOST TEST ONLY: multiple synchronous native operations, PSP unverified.
return effect {
    card_id = 4348,
    resolve = {
        gain_lp(1900),
        draw(1)
    }
}
