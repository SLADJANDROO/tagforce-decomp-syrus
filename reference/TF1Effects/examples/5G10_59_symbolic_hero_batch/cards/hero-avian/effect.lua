-- Level 3 vanilla: both Normal Summon and own Standby, OR subscription.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.STANDBY_PHASE},
    resolve = function(ctx) ctx:gain_lp(100) end
}
