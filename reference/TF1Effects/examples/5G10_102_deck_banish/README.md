# Selected Deck face-down banish — 5G10.102

Opt-in custom Normal Spell variant of the existing reserved demo slot in
card.toml. It replaces that same-ID demo metadata, not an additional free-ID
claim. Do not stage this and the101 release demo together. Default five HERO
and normal demo metadata remain unchanged by make all.

```lua
return effect {
    target = {zone="deck", player="self", count=1},
    resolve = function(ctx)
        ctx:banish_selected_deck_facedown()
        ctx:shuffle_deck()
    end,
}
```

The native selector retains the physical identity. No raw Deck index or hidden
card descriptor is passed to Lua. Optional kind filters use the existing static
selector contract. This is only banish face-down: no Capsule delayed return,
countdown, End Phase effect or new summon-history tag is installed.

Shuffle is explicit; the new method does not shuffle automatically. The callback
requests native commands in script order. Exact game frame/animation/RNG timing
and final destination are not confirmed by host dispatch tests.

ID is only in card.toml; no new GIM/proprietary art. Validate without installing:

```
python3 tools/validate_cards.py examples/5G10_102_deck_banish/cards
python3 tools/stage_cards.py --project examples/5G10_102_deck_banish \
  --output build/deck-banish-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_deck_facedown_banish.py
```

Schema/staging tested. Host Lua tests exercise equivalent static descriptors and
banish/shuffle commands; this exact custom manifest's game metadata/UI and actual
activation/face-down state remain untested in PPSSPP.
