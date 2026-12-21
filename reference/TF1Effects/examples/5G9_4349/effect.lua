-- 5G.9 opt-in override of the original Spell 4349 (Scintille).
-- Use alongside examples/5G8_5_4348/effect.lua to test two native entries.
return effect {
    card_id = 4349,

    condition = function(ctx)
        return ctx.player.lp > 1000
    end,

    cost = function(ctx)
        ctx:pay_lp(100)
    end,

    target = function(ctx)
        local candidates = filter(ctx:monsters("opponent"), function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end)
        ctx:select_target(candidates, 1)
    end,

    resolve = function(ctx)
        if ctx.targets[1] then
            ctx:destroy(ctx.targets[1])
        end
    end
}
