-- SECONDARY EXPERIMENT ONLY: native discard cost and native draw action.
-- Requires at least one eligible card in controller hand.
return effect {
    card_id = 4348,
    cost = { discard(1) },
    resolve = function(ctx)
        ctx:draw(1)
    end
}
