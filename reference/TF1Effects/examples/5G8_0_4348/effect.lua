-- 5G8.0: activation condition, native dynamic cost, then dynamic resolve.
-- Condition is checked in slot2, before any payment.
return effect {
    card_id = 4348,

    condition = function(ctx)
        return ctx.player.lp > 4000
    end,

    cost = function(ctx)
        ctx:pay_lp(200)
    end,

    resolve = function(ctx)
        ctx:draw(1)
    end
}
