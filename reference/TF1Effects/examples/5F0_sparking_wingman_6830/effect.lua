-- TF1Effects 5F.0: LOADING/VALIDATION sample only.
-- This function is deliberately NOT called until 5F.2/5F.3 add the
-- native event bridge and effect primitives. It will NOT bounce cards yet.
tf1.log("Sparking Wingman script loaded")
return {
    card_id = tf1.card_id,
    on_fusion_summoned = function(event)
        -- Future API: optional targeting and return-to-owner's-hand.
        -- Do not implement using raw memory addresses.
        return false
    end,
}
