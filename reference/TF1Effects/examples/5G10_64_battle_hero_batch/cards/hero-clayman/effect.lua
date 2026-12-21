-- Flip, Standby, End; plus experimental battle destruction event.
return effect {
    on = {EVENT.FLIP_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE, EVENT.BATTLE_DESTROYED},
    condition = function(ctx, event)
        return (event.native_code == EVENT.FLIP_SUMMON and summon_type(event, "flip"))
            or event.native_code == EVENT.BATTLE_DESTROYED
            or (event.native_code == EVENT.STANDBY_PHASE
                and ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
            or (event.native_code == EVENT.END_PHASE
                and #ctx:monsters("opponent") == 0)
    end,
    resolve = function(ctx) ctx:gain_lp(300) end
}
