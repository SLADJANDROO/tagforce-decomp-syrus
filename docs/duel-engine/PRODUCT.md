# Product definition · TF1 duel module

## Outcome

A player can inspect every supported card, change a card, create a new one and play against the CPU without rebuilding the game. A designer uses the same files as a future editor. An unmodified installation preserves the supported US TF1 rules and behavior. Browser and desktop consume the same catalog. The desktop targets Windows, Linux and macOS.

This is a target specification. No new in-game functionality ships with these documents. The base is the C port compiled to WASM32. Lua is a proposed authoring layer. The project does not require migrating all original effects. Modern rules, story scripting, multiplayer, a public marketplace and a graphical editor are outside this release.

## ADR-03 · One editable catalog

The player sees one folder per card. The game recognizes imported identities internally. The editor must show inherited behavior, authored effects and any reason a field is read-only. Preserving an original effect requires zero author configuration. Prefer existing C operations where they provide the required semantics. Add a new abstraction only after demonstrating a missing capability with a failing example.

## What a player must be able to do

| Journey | Observable acceptance | Evidence |
|---|---|---|
| P01 · Start | Import local data, inspect all supported definitions and see a count and reason for every unsupported item. Restart without duplicating folders | W04, W13, T07 |
| P02 · Edit | Change a supported base stat and art in place. Inspect the same value in catalog, deck and duel. Reset just that card without losing unrelated changes | W04, W12, M2, M7 |
| P03 · Create | Add a folder, validate and see the new card. Open a configured pack, obtain the card, save a legal deck and reopen it. Empty pools never charge currency | W04, W13, T07, T08 |
| P04 · Summon | Offer legal Normal, Special, Fusion and contact routes. Check material combinations, destinations and summon history independently | W08, T09, T10 |
| P05 · Resolve | Run a trigger alongside an unrelated original ability. Pay once, select a legal target and resolve through the existing chain. Test negation and target departure | W09, M3–M6 |
| P06 · Track status | Recompute a continuous bonus when its dependencies change. Copy an effect temporarily. End it at the specified boundary even if suppressed | W07, S1–S3 |
| P07 · Face the CPU | Play solo and Tag with generic legal decisions. An optional hint changes ranking within its permitted view. Invalid hints fall back safely | W10, W12, T19, T21, T25 |
| P08 · Present | Play supported images, animation and independent summon and attack clips. Skip or fail decoding without changing decisions or RNG | W11, T23, T24 |
| P09 · Recover | Display file, reason, consequence and remedy for bad input. Keep valid neighbors, previous saves and active duels intact. Reject incompatible replay dependencies | W05, W14, S5, S6 |
| P10 · Share | Export an authored card, import on a second platform and compare logical manifests. Exclude original game assets, saves, private logs and absolute paths | W14, T24 |

## Worked acceptance example

Use the bundled synthetic Sky Dragon. With zero, one and two qualifying Dragons in its owner's Graveyard, the expected ATK values are 1800, 2100 and 2400. Repeated reads at two must return 2400. Removing one returns 2100. A Dragon in the opponent's Graveyard has no effect. Removing the aura removes its contribution exactly once. A missing lab.sky pack only suppresses that distribution entry.

## Release evidence

For every journey record build SHA, OS, host, fixture, expected result, actual result and replay or log reference. Mark untested, blocked, failed and passed separately. Include unchanged original controls, solo and Tag results, interrupted import and save recovery, malformed content and cross-host replay. Publish supported formats, measured limits and known gaps. A contributor may demonstrate an individual journey without claiming product completion.

The first useful increment is read-only evidence, followed by one editable stat on an existing card. Defer new IDs until all relevant lookup, ownership and save consumers are proven safe. Defer write-capable scripting until one verified transition and rollback boundary exist.
