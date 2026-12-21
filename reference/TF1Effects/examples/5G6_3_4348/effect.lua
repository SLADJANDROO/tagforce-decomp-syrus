-- 5G.6.3 compatibility example (updated for 5G.6.4): generic helpers + native monster snapshots (no monster-specific aliases).
-- Enemy face-up effective ATK >= 2500: draw 2.
-- Enemy face-up effective ATK >= 2000: draw 1.
-- Otherwise (including covered or unknown monsters): gain 1200 LP.
return effect {
    card_id = 4348,
    resolve = function(ctx)
        local opponent = ctx:monsters("opponent")
        local strongest = max_by(opponent, function(m)
            return m.face_up and m.atk or nil
        end)

        if strongest and strongest.atk >= 2500 then
            ctx:draw(2)
        elseif any(opponent, function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end) then
            ctx:draw(1)
        else
            ctx:gain_lp(1200)
        end
    end
}
