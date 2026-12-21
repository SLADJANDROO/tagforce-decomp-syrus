return effect {
    resolve = function(ctx)
        ctx:destroy_all_spells_traps()
    end,
}
