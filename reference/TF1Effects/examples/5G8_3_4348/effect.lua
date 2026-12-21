-- 5G8.3: only registers the card as dynamic target; the diagnostic
-- C callback topology ignores this Lua filter and resolver on purpose.
return effect {
    card_id = 4348,
    target = function(ctx)
        ctx:select_target(ctx:monsters("opponent"), 1)
    end,
    resolve = function(ctx)
        -- NOT executed in the legacy native probe.
        ctx:draw(1)
    end
}
