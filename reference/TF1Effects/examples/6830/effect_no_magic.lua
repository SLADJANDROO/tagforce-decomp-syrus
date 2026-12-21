-- Optional minimal equivalent of the 5G10.6 Group-1-only example.
-- native_code == 8 is checked by the proven C callback, not by this Lua.
-- IMPORTANT: this DOES NOT yet mean 'Fusion Summoned'.
return effect {
    card_id = 6830,
    on = "monster_summoned",
    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
