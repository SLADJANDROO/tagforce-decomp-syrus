-- LV4 Clayman: Flip always; Standby requires low LP and an opposing
-- monster; End only if the opponent controls no monsters.
return effect {
    on = {EVENT.FLIP_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE},
    condition = function(ctx, event)
        return event.native_code == EVENT.FLIP_SUMMON
            or (event.native_code == EVENT.STANDBY_PHASE
                and ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
            or (event.native_code == EVENT.END_PHASE
                and #ctx:monsters("opponent") == 0)
    end,
    resolve = function(ctx) ctx:gain_lp(300) end
}
