# Resolution release example — 5G10.101

This is an opt-in **custom Normal Spell** variant of the project's already
reserved metadata-only demo slot (see `cards/release-demo/card.toml`). It replaces
that demo's metadata if installed; it is not an additional new/free ID claim.
The default build still stages the five HERO scripts and original demo metadata.
No default card is changed to this example automatically.

The script targets one monster you control, requests a native release during
resolution, then requests100LP. This is a resolution effect, not a paid
activation cost or destruction. The native release gate remains authoritative.
If the native operation rejects, the callback stops before the following LP
operation. Dispatch acceptance is not proof of final destination/completion.

```lua
return effect {
    target = function(ctx)
        ctx:select_target(ctx:monsters("self"), 1)
    end,
    resolve = function(ctx)
        if ctx.targets[1] then
            ctx:release(ctx.targets[1])
            ctx:gain_lp(100)
        end
    end,
}
```

ID exists only in card.toml. No authored Lua ID, new GIM or proprietary asset.
Use this folder's manifest/effect together in an isolated authoring variant,
replacing the existing same-ID demo entry rather than staging duplicate IDs.
Do not copy only the script onto a vanilla-effect Spell manifest: those legacy
vanilla overrides use the HERO/manual contract, not this G0 custom Spell path.

Non-installing validation/staging:

```
python3 tools/validate_cards.py examples/5G10_101_release/cards
python3 tools/stage_cards.py --project examples/5G10_101_release \
  --output build/release-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_release.py
```

The host test loads this exact Lua file via the real manifest scanner, registers
G0 and resolves it through the real SDK with controlled native endpoints. The
custom kind fixture matches the validated Spell manifest. This does not prove
actual game metadata/UI, activation, animations, LP or destinations in PPSSPP.
