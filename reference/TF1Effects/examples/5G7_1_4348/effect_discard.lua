-- Run ONLY after the LP experiment works on PSP.
return effect {
    card_id = 4348,
    cost = function(ctx)
        ctx:discard(1)
    end,
    resolve = function(ctx)
        ctx:draw(1)
    end
}
