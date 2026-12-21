return effect {
    target = {zone="graveyard", player="self", count=1, kind="trap"},
    resolve = function(ctx)
        ctx:set_selected_spell_trap()
    end,
}
