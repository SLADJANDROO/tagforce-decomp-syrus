-- LV4 Wildheart: preserve its native Trap immunity. Special always;
-- Standby needs opponent monster; End needs both low LP and opponent monster.
return effect {
    on = {EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE},
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
            or (event.native_code == EVENT.STANDBY_PHASE
                and #ctx:monsters("opponent") > 0)
            or (event.native_code == EVENT.END_PHASE
                and ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(500) end
}
