-- Level 4 vanilla: Flip Summon unconditionally; Standby only if low LP
-- and the opponent has at least one monster. No other Summon is subscribed.
return effect {
    on = {EVENT.FLIP_SUMMON, EVENT.STANDBY_PHASE},
    condition = function(ctx, event)
        return event.native_code == EVENT.FLIP_SUMMON
            or (ctx.player.lp < 4000 and #ctx:monsters("opponent") > 0)
    end,
    resolve = function(ctx) ctx:gain_lp(300) end
}
