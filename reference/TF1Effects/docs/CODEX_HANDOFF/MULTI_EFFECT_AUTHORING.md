# Multiple effect files per card

Evidence/status: packaging, staging and C/Lua worker dispatch are **host-tested**.
The loader publishes all files atomically into one card plan; none of this
establishes native timing in the game. No new event
label or native producer is implied by putting an existing event in another file.

## Authoring layout

Keep the existing `card.toml`, including its sole numeric card ID. Choose exactly
one layout:

```text
hero-avian/
  card.toml
  effect.lua                  # historical one-file layout
```

or:

```text
hero-avian/
  card.toml
  effects/
    normal.lua
    flip.lua
```

For example, `effects/normal.lua`:

```lua
return effect {
    on = {EVENT.NORMAL_SUMMON},
    observe = {normal = "self"},
    resolve = function(ctx) ctx:gain_lp(100) end,
}
```

And `effects/flip.lua`:

```lua
return effect {
    on = {EVENT.FLIP_SUMMON},
    observe = {flip = "other"},
    condition = function(ctx, event)
        return event.card ~= nil and event.card ~= ctx.self
    end,
    resolve = function(ctx) ctx:gain_lp(300) end,
}
```

Each file returns its own `effect` and does not repeat the card ID. Trigger lists
remain OR within a single file; per-event observation scopes and the historical
Normal-only meaning of string `observe` remain unchanged.

## First dispatch contract

The first bundle implementation is for supported native Group-1 triggers with
**disjoint exact event subscriptions**. Two separate files subscribing to the
same native code are rejected, including overlap caused by broad legacy event
families. This avoids inventing independent native activations or silently
choosing an order where the engine has supplied only one request. It does not
provide multiple independently chainable effects for one shared timing.

A card with native G1 subscriptions retains one G1 registration; native request data selects the
matching effect. Native G1 cost/target topology remains restricted as before.
Manual effects, continuous effects, and new native timing require their own
verified callback contracts; a bundle is not a substitute event dispatcher.

## Duel lifecycle callbacks

A file may declare `on_duel_start(event)`, `on_duel_result(event)` or
`on_duel_end(event)` alongside a native trigger or in a dedicated file
with only lifecycle callbacks. The worker visits files in filename order
and gives each callback its own event table. A failing file is disabled
for the rest of the duel. A bundle with only lifecycle callbacks
requires zero G1 registrations. See the [result payload](../TF1_API.md#esito-finale-del-duello).

## File and release boundaries

- One to eight files in `effects/`, sorted deterministically for loading/staging.
- Every entry is a regular file with an ASCII name matching
  `[A-Za-z0-9_-]+.lua`, no more than 63 bytes including `.lua`.
- Every script contains 1 through 16384 bytes, matching the runtime script cap.
- Empty bundles, unknown extensions, hidden files, nested directories and
  symlinks fail staging. `effect.lua` together with `effects/` also fails.
- The 24-card Lua limit counts cards, not individual effect files. No new card
  database record is created for a `mode="vanilla_effect"` manifest.
- Validation completes before the previous release cards directory is replaced.
- The ZIP packager includes validated nested effect files and refuses malformed
  staged bundles. All original-game images, PRXs and unverified artwork remain
  excluded by the existing privacy allowlist.

The default five HERO examples retain their historical root `effect.lua` layout.
Authors can migrate individual cards without rewriting the other cards.

## Reproduction

```bash
python3 tests/test_multi_effect_staging.py
python3 tests/test_package_release.py
python3 tests/test_5g10_68_manifest_bounds.py
```

These tests use disposable host fixtures. They cover legacy/bundle forms,
1/8/9-script and 16384/16385-byte boundaries, invalid names, nesting, symlinks,
24 versus 25 Lua cards, preservation of a previous release after rejection,
and nested bundle presence in the resulting ZIP. They do not validate native
G1 admission, callback execution or gameplay.

## Error and state boundaries

Each file has a private Lua environment. Callback exceptions discard the entire
worker command reply and disable the failing native event for this card until
the next duel; other event files remain available. An OR-subscribed file may
therefore remain available on its other codes. This is event-level isolation.
Lua closure state remains per authored file/card type as in the legacy VM, not
per physical monster instance; this is not an implicit once-per-instance or
once-per-turn implementation. Physical owner/subject references remain in each
native request and must not be replaced by such closure state.

The bundle loader protects construction as well as script execution with Lua
protected calls; an allocation failure publishes no partial card/program.
Native costs/targets on G1 and overlapping event codes remain rejected. Bundles
require the native runtime configuration; unsupported configurations reject them.
The default five HERO scripts retain their historical single-file form.
An alternate complete authoring example is under `examples/multi_effects/cards`.

```sh
python3 tests/test_multi_effect_staging.py
python3 tests/test_multi_effect_runtime.py
```
