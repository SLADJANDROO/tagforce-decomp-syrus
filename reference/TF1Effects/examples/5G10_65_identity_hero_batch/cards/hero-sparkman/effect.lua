-- Eight subscribed native codes: exact OR, one G1 entry.
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.FLIP_SUMMON, EVENT.SPECIAL_SUMMON,
          EVENT.STANDBY_PHASE, EVENT.END_PHASE, EVENT.ATTACK_DECLARED,
          EVENT.DAMAGE_STEP_STARTED, EVENT.BATTLE_DESTROYED},
    observe = "any", -- both own summon and another monster's summon
    resolve = function(ctx) ctx:gain_lp(400) end
}
