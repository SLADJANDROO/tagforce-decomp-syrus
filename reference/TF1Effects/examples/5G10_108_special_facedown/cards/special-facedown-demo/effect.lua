return effect {
    target = {zone="graveyard", player="self", count=1, kind="monster"},
    resolve = function(ctx)
        ctx:special_summon_selected_facedown()
    end,
}
