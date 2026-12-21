-- 5G8.5: combined activation condition, dynamic LP cost and native selection.
-- Start with an opposing face-up monster with ATK >= 2000.
return effect {
    card_id = 4348,
    condition = function(ctx)
        return ctx.player.lp > 4000
    end,
    cost = function(ctx)
        if ctx.player.lp >= 4700 then
            ctx:pay_lp(200)
        else
            ctx:pay_lp(100)
        end
    end,
    target = function(ctx)
        local eligible = filter(ctx:monsters("opponent"), function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end)
        ctx:select_target(eligible, 1)
    end,
    resolve = function(ctx)
        if ctx.targets[1] then
            ctx:destroy(ctx.targets[1])
        end
    end
}
