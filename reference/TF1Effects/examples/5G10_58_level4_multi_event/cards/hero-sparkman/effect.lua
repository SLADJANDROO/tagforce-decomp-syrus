-- Sparkman: +400 for all four native event codes, one G1 registration.
return effect {
    on = {"monster_summoned", "standby_phase"},
    condition = function(ctx, event)
        return (event.type == "standby_phase" and event.native_code == EVENT.STANDBY_PHASE)
            or (event.type == "monster_summoned" and (
                event.native_code == EVENT.NORMAL_SUMMON
                or event.native_code == EVENT.FLIP_SUMMON
                or event.native_code == EVENT.SPECIAL_SUMMON))
    end,
    resolve = function(ctx) ctx:gain_lp(400) end
}
