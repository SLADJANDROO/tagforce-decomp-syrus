-- Wildheart (original level-4 Effect Monster): no original G1 entry.
-- Special Summon diagnostic +500; Standby requires an opponent monster.
return effect {
    on = {"monster_summoned", "standby_phase"},
    condition = function(ctx, event)
        return (event.type == "monster_summoned" and event.native_code == EVENT.SPECIAL_SUMMON)
            or (event.type == "standby_phase"
                and event.native_code == EVENT.STANDBY_PHASE
                and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(500) end
}
