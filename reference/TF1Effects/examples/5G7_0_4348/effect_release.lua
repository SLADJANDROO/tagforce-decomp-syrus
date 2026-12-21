-- SECONDARY EXPERIMENT ONLY: native release cost and native LP gain.
-- Requires one eligible tributable monster controlled by effect controller.
return effect {
    card_id = 4348,
    cost = { release(1) },
    resolve = function(ctx)
        ctx:gain_lp(1200)
    end
}
