-- 5G10.50 diagnostic only. Native G1 callback handles codes 6 (Normal)
-- and 8 (Special). This does NOT classify "proper Fusion" or "Ritual".
return effect {
    card_id = 6834,
    on = "monster_summoned",
    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
