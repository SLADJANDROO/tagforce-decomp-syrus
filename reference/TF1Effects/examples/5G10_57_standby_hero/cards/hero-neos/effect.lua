-- Diagnostic-only original Elemental HERO Neos.
-- Native producer decides whose Standby and the original timing/chain.
return effect {
    on = "standby_phase",
    condition = function(ctx, event)
        return event.native_code == EVENT.STANDBY_PHASE
    end,
    resolve = function(ctx)
        ctx:gain_lp(500)
    end
}
