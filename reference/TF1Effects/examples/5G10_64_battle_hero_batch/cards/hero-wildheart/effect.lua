-- Trap immunity remains vanilla; battle producers are experimental.
return effect {
    on = {EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE,
          EVENT.ATTACK_DECLARED, EVENT.BATTLE_DESTROYED},
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
            or event.native_code == EVENT.ATTACK_DECLARED
            or event.native_code == EVENT.BATTLE_DESTROYED
            or (event.native_code == EVENT.STANDBY_PHASE and #ctx:monsters("opponent") > 0)
            or (event.native_code == EVENT.END_PHASE
                and ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(500) end
}
