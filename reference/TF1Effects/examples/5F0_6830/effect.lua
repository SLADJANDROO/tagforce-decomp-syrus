-- TF1Effects 5F.0 demonstration (retained for reference only).
local duels = 0
tf1.log("Sparking Wingman Lua manifest parsed")
return {card_id=6830,
 on_duel_start=function(e) duels=duels+1; tf1.log("observed duel "..tostring(duels)) end,
 on_duel_end=function(e) tf1.log("observed duel end") end,
 on_fusion_summoned=function(e) return false end}
