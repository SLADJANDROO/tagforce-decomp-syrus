-- LV3 Burstinatrix: Special always, Standby below 4000 LP,
-- End only with LP at least 4000 (opposite phase thresholds).
return effect {
    on = {EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE},
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
            or (event.native_code == EVENT.STANDBY_PHASE and ctx.player.lp < 4000)
            or (event.native_code == EVENT.END_PHASE and event.type == "end_phase" and ctx.player.lp >= 4000)
    end,
    resolve = function(ctx) ctx:gain_lp(200) end
}
