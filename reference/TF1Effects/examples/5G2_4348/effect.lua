-- Dian Keto (existing Spell ID 4348). Minimal Lua-native effect.
-- This script is compiled once by the worker, before the duel begins.
-- No Lua VM call is made from the native duel thread.
return effect {
    card_id = 4348,
    resolve = {
        gain_lp(1500)
    }
}
