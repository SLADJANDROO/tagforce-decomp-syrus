-- Same native subscription as 6834, but only accept Special Summon (0x08).
-- 0x08 does NOT by itself imply a Fusion Summon or Ritual Summon.
return effect {
    card_id = 6836,
    on = "monster_summoned",
    condition = function(ctx, event)
        return event.native_code == EVENT.SPECIAL_SUMMON
    end,
    resolve = function(ctx)
        ctx:gain_lp(300)
    end
}
