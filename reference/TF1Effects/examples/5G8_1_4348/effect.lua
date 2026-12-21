return effect {
    card_id = 4348,
    condition = function(ctx)
        return any(ctx:monsters('opponent'), function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end)
    end,
    target = function(ctx)
        local eligible = filter(ctx:monsters('opponent'), function(m)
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
