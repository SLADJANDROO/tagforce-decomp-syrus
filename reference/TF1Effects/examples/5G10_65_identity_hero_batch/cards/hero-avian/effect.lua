-- Normal, Standby, End and experimental attack-declared self-candidate.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE, EVENT.ATTACK_DECLARED},
    resolve = function(ctx) ctx:gain_lp(100) end
}
