-- Trap immunity remains vanilla; battle producers are experimental.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE,
          EVENT.ATTACK_DECLARED, EVENT.BATTLE_DESTROYED},
    observe = {normal="other", special="any"},
    condition = function(ctx, event)
        return (event.native_code == EVENT.NORMAL_SUMMON
                and event.card ~= nil and event.card ~= ctx.self)
            or event.native_code == EVENT.SPECIAL_SUMMON
            or event.native_code == EVENT.ATTACK_DECLARED
            or event.native_code == EVENT.BATTLE_DESTROYED
            or (event.native_code == EVENT.STANDBY_PHASE and #ctx:monsters("opponent") > 0)
            or (event.native_code == EVENT.END_PHASE
                and ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(500) end
}
