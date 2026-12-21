return effect {
    target = {zone="deck", player="self", count=1, kind="nonfield_spell"},
    resolve = {native="set_deck_spell_and_shuffle"},
}
