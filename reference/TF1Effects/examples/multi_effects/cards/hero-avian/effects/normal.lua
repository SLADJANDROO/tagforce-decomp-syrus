-- Separate native Normal-self effect. Identity comes only from card.toml.
return effect {
    on = {EVENT.NORMAL_SUMMON},
    observe = {normal = "self"},
    resolve = function(ctx) ctx:gain_lp(100) end,
}
