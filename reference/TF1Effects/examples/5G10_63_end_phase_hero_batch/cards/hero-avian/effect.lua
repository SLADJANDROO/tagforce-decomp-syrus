-- LV3 Avian: Normal, Standby, End; one G1 entry for all three.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE, EVENT.END_PHASE},
    resolve = function(ctx) ctx:gain_lp(100) end
}
