-- Independent native Flip-other effect; subject is carried by the request.
return effect {
    on = {EVENT.FLIP_SUMMON},
    observe = {flip = "other"},
    condition = function(ctx, event)
        return event.card ~= nil and event.card ~= ctx.self
    end,
    resolve = function(ctx) ctx:gain_lp(300) end,
}
