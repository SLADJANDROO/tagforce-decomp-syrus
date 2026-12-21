return effect {
    target = {zone="hand", player="self", count=1},
    resolve = function(ctx)
        ctx:reveal_selected()
    end,
}
