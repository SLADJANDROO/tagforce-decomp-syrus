-- 5G7.0 PRIMARY PPSSPP PROBE: native pay-LP cost + 5G.6.4 dynamic resolver.
-- LP >300: 300 LP is paid by native slot3; then the Lua resolver executes.
-- Enemy face-up monster ATK >= 2000: draw 1; otherwise gain 1200 LP.
return effect {
    card_id = 4348,
    cost = { pay_lp(300) },
    resolve = function(ctx)
        local monsters = ctx:monsters("opponent")
        if any(monsters, function(m)
            return m.face_up and m.atk ~= nil and m.atk >= 2000
        end) then
            ctx:draw(1)
        else
            ctx:gain_lp(1200)
        end
    end
}
