-- LV4 Sparkman: all five known native event windows, unconditional.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.FLIP_SUMMON, EVENT.SPECIAL_SUMMON,
          EVENT.STANDBY_PHASE, EVENT.END_PHASE},
    resolve = function(ctx) ctx:gain_lp(400) end
}
