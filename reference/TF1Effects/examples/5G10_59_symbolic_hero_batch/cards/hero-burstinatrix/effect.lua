-- Level 3 vanilla: Special Summon or own Standby only below 4000 LP.
return effect {
    on = {EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE},
    condition = function(ctx, event)
        return event.native_code ~= EVENT.STANDBY_PHASE or ctx.player.lp < 4000
    end,
    resolve = function(ctx) ctx:gain_lp(200) end
}
