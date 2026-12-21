-- Special, Standby, End and experimental damage-step started.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE, EVENT.DAMAGE_STEP_STARTED},
    observe = {normal="other", special="any"},
    condition = function(ctx, event)
        return (event.native_code == EVENT.NORMAL_SUMMON
                and event.card ~= nil and event.card ~= ctx.self)
            or (event.native_code == EVENT.SPECIAL_SUMMON
                and summon_type(event, "special")
                and not summon_type(event, "fusion")
                and not summon_type(event, "ritual"))
            or event.native_code == EVENT.DAMAGE_STEP_STARTED
            or (event.native_code == EVENT.STANDBY_PHASE and ctx.player.lp < 4000)
            or (event.native_code == EVENT.END_PHASE and ctx.player.lp >= 4000)
    end,
    resolve = function(ctx) ctx:gain_lp(200) end
}
