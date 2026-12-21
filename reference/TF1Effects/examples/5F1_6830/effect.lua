-- TF1Effects 5F.1: worker-only, read-only bridge.
-- Native Fusion Summon dispatch and game mutations are NOT connected yet.
local duels = 0
assert(tf1.bridge_version == 1)
tf1.log("6830 script loaded; bridge v" .. tostring(tf1.bridge_version))
return {
    card_id = 6830,
    on_duel_start = function(e)
        assert(e.kind == "on_duel_start" and e.card_id == 6830)
        assert(tf1.duel_active() and tf1.duel_generation() == e.generation)
        duels = duels + 1
        tf1.log("6830 duel start #" .. tostring(duels))
    end,
    on_duel_end = function(e)
        assert(e.kind == "on_duel_end" and e.card_id == 6830)
        assert(not tf1.duel_active() and tf1.duel_generation() == e.generation)
        tf1.log("6830 duel end #" .. tostring(duels))
    end,
    on_fusion_summoned = function(e)
        -- Called only by the host bridge test in 5F.1, NOT by the PSP game.
        assert(e.kind == "fusion_summoned" and e.card_id == 6830)
        assert(e.controller == 0 or e.controller == 1)
        return true -- Intent only, no target selection or native return-to-hand.
    end
}
