-- Diagnostic effect for a pre-existing Elemental HERO Normal Monster.
-- The original card metadata and artwork are retained.
return effect {
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
    end,
    resolve = function(ctx)
        ctx:gain_lp(200)
    end
}
