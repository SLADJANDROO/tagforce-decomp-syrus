-- 5G7.1 first PSP experiment: live LP-priced cost + live Lua resolution.
-- Cost is evaluated by the worker at native slot2, never at card load.
return effect {
    card_id = 4348,

    cost = function(ctx)
        if ctx.player.lp > 4000 then
            ctx:pay_lp(300)
        else
            ctx:pay_lp(100)
        end
    end,

    resolve = function(ctx)
        if ctx.player.lp <= 4000 then
            ctx:gain_lp(1200)
        else
            ctx:draw(1)
        end
    end
}
