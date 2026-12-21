-- 5G10.6: explicit native summon event, Group 1 only (no manual Group 3).
-- Method-specific classification (Fusion vs another summon) is NOT proven yet.
return effect {
    card_id = 6830,
    on = "monster_summoned",

    condition = function(ctx, event)
        return event.type == "monster_summoned"
            and event.native_code == EVENT.SPECIAL_SUMMON
            and event.card_id == ctx.card.id
    end,

    resolve = function(ctx)
        ctx:gain_lp(1000)
    end
}
