-- EXPERIMENTAL 5G.5.0: ctx is a snapshot captured at actual resolve time.
-- Do NOT combine this with 5G4 effect.lua until separately tested in PPSSPP.
return effect {
    card_id = 4348,
    resolve = function(ctx)
        -- LP are read by C inside the duel callback, never at script loading.
        if ctx.player.lp <= 4000 then
            ctx:gain_lp(1200, "self")
        else
            ctx:draw(1, "self")
        end
    end
}
