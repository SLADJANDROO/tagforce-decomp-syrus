-- Target one of your monsters; release it during resolution, then recover LP.
-- Card identity is provided only by card.toml.
return effect {
    target = function(ctx)
        ctx:select_target(ctx:monsters("self"), 1)
    end,
    resolve = function(ctx)
        if ctx.targets[1] then
            ctx:release(ctx.targets[1])
            ctx:gain_lp(100)
        end
    end,
}
