-- Diagnostic effect for a pre-existing Elemental HERO Normal Monster.
-- The original card metadata and artwork are retained.
return effect {
    on = "monster_summoned",
    condition = function(ctx, event)
        return true
    end,
    resolve = function(ctx)
        ctx:gain_lp(400)
    end
}
