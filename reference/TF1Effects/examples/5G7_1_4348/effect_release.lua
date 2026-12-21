-- Run ONLY after LP + discard experiments work on PSP.
return effect {
    card_id = 4348,
    cost = function(ctx)
        ctx:release(1)
    end,
    resolve = function(ctx)
        ctx:gain_lp(1200)
    end
}
