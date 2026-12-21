-- 5G10.9: optional self-event contract test; DO NOT replace the proven
-- effect.lua unless explicitly testing the new runtime on PPSSPP.
-- 'fusion' is not yet a verified event.summon.method; do NOT use
-- summon_type(event, "fusion") for the working 1000-LP test.
return effect {
    card_id = 6830,
    on = "monster_summoned",

    condition = function(ctx, event)
        return event.card ~= nil
            and event.card == ctx.self
    end,

    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
