-- The 5G10.27 opt-in native code-6 bridge restricts this effect to Normal Summon.
-- on="monster_summoned" remains a generic event name; this test's restriction
-- is NOT yet a generic user-facing Lua event API.
return effect {
    card_id = 6834,
    on = "monster_summoned",
    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
