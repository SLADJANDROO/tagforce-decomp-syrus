-- 5G.10.0: 6830 Lua/native bounce proof (MONSTER target only).
-- This is not yet an on-Fusion-Summon trigger: group 3 is the currently
-- available native effect path for a custom Fusion Effect monster.
-- Keep the working Fusion TOML and all three GIMs unchanged.
return effect {
    card_id = 6830,

    target = function(ctx)
        ctx:select_target(ctx:monsters("both"), 1)
    end,

    resolve = function(ctx)
        if ctx.targets[1] then
            ctx:return_to_hand(ctx.targets[1])
        end
    end
}
