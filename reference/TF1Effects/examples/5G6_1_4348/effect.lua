-- 5G.6.1: Lua collection helpers over a live, native-built field snapshot.
-- 4348 = Dian Keto (existing-card original group0 override).
return effect {
    card_id = 4348,
    resolve = function(ctx)
        local monsters = ctx:monsters("opponent")
        local dangerous = any(monsters, function(card)
            return card.face_up and card.atk ~= nil and card.atk >= 2000
        end)
        if dangerous then
            ctx:draw(1)
        else
            ctx:gain_lp(1200)
        end
    end
}
