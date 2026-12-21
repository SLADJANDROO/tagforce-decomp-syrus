-- Level 4 vanilla: four exact native event codes, no condition needed.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.FLIP_SUMMON,
          EVENT.SPECIAL_SUMMON, EVENT.STANDBY_PHASE},
    resolve = function(ctx) ctx:gain_lp(400) end
}
