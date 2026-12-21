-- Clayman: Flip Summon baseline; Standby only if LP < 4000 AND opponent has monsters.
return effect {
    on = {"monster_summoned", "standby_phase"},
    condition = function(ctx, event)
        return (event.type == "monster_summoned" and event.native_code == EVENT.FLIP_SUMMON)
            or (event.type == "standby_phase"
                and event.native_code == EVENT.STANDBY_PHASE
                and ctx.player.lp < 4000
                and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(300) end
}
