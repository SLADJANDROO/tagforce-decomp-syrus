-- The selected Deck identity stays in the native context, not ctx.targets.
return effect {
    target = {zone="deck", player="self", count=1},
    resolve = function(ctx)
        ctx:banish_selected_deck_facedown()
        ctx:shuffle_deck()
    end,
}
