-- Level 4 vanilla Effect Monster: preserve original trap immunity;
-- Special Summon unconditional, Standby only with opponent monster.
return effect {
    on = {EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE},
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
            or #ctx:monsters("opponent") > 0
    end,
    resolve = function(ctx) ctx:gain_lp(500) end
}
