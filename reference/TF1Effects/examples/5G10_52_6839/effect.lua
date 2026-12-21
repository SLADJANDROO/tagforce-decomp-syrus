-- Same native G1 subscription, condition accepts only Flip Summon (0x07).
-- This does NOT mean flipping a Set monster face-up by attack/effect.
return effect {
    card_id = 6839,
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.native_code == EVENT.FLIP_SUMMON
    end,
    resolve = function(ctx)
        ctx:gain_lp(700)
    end
}
