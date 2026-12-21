-- TF1Effects 5G.6.0: collection helpers inside a confirmed runtime callback.
-- Does not require any field/card enumeration APIs (not implemented yet).
return effect {
    card_id = 4348,
    resolve = function(ctx)
        local life_points = {ctx.player.lp, ctx.opponent.lp}
        if any(life_points, function(lp) return lp <= 4000 end) then
            ctx:gain_lp(1200)
        else
            ctx:draw(1)
        end
    end
}
