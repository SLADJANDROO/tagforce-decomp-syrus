# First static off-field Lua selection — 2026-11-15

Status: **host C/Lua integration and static binary contract**, no PPSSPP proof.
Original selector/identity reverse: `research/native_offfield_selection_review.md`.

## Authoring

For a supported manual Group0/Group3 card, choose one card from its controller's
own Hand, Graveyard or Deck using the original off-field candidate/selection backend:

```lua
return effect {
    target = {zone="graveyard", player="self", count=1},
    resolve = function(ctx)
        ctx:selected_to_hand()
    end,
}
```

Or select a Hand card and discard it as an effect:

```lua
return effect {
    target = {zone="hand", player="self", count=1},
    resolve = function(ctx)
        ctx:discard_selected_hand()
    end,
}
```

Card ID stays in `card.toml` for manifest-based cards. These are separate from
field `target=function(ctx)...` selection. No off-field card/secret metadata is
exported as `ctx.targets`; that table has no field target in these plans.
The no-argument methods consume the single selected native operand.

## Native contract preserved

- Lua plan supplies a card-owned enumerator to the existing scoped candidate
  registry. It enumerates the requested own zone through the existing SDK.
  It never falls through to a carrier card's original native candidate rules.
- Slot1 remains zero. Feasibility checks condition and native candidate count,
  then returns2; returning1 would invoke the unrelated ordinary field scan.
- Slot4 uses original A45F8 through the existing scoped backend. Pending statuses
  are propagated, and a positive native completion is accepted only with exactly
  one valid CardRef and operand. Native empty-pool success is not a fake choice.
- Before resolution, the native physical serial is resolved again. List reindex
  of the same copy is permitted; different copy, player or zone is rejected.
- Temporary native JAL redirections restore after each scope. An unavailable or
  altered backend fails this plan without enabling a fallback dispatcher.

## Explicit first-version limits

Only own Hand/GY/Deck, count1, no Lua filter and no cost, Group0/Group3 only. Optional
condition is read-only through the existing worker contract. Opponent zones,
Fusion Deck, multiple choices, callback filters, G1 targets/costs and static operation
arrays are rejected rather than silently reinterpreted. A general typed
OffFieldRef API and richer selectors remain future work. These two methods do
not import original card costs, summoning rules or activation conditions.

SDK `get_selected_off_field_card` is also fixed: native A3118 itself does not
validate the requested index. Both context counts and inline/overflow capacity
are checked before calling it; valid native overflow references are retained.
No arbitrary five-operand limit was invented.

## Reproduction

```sh
python3 tests/test_lua_offfield_selection.py
python3 tests/test_offfield_operand_bounds.py --original originals/gmodule/libduel_eng.prx
```

Tests cover G0/G3, both players, actual scoped candidate backend, lifecycle,
empty pool, corrupt/missing reference, reindex/same-ID other copy, source-zone and
owner mismatch, no off-field-as-field metadata, optional backend failure,
condition false, malformed descriptors, wrong operation and worker rollback.
The game commands themselves remain simulated in host tests.


## 5G10.74: own Deck enabled

The same static descriptor now accepts `zone="deck"`. Example:

```lua
return effect {
    target = {zone="deck", player="self", count=1},
    resolve = function(ctx)
        ctx:selected_to_hand()
        ctx:shuffle_deck()
    end,
}
```

This permits selecting any eligible entry exposed by the existing own-Deck
candidate enumerator; it is not a monster-only/name/archetype filter. Filters,
opponent Deck access, multiple choices and activation costs remain unsupported.
Selected card details are not exported through fake field ctx.targets.
`selected_to_hand` now accepts either selected own Deck or own GY, never Hand.
No new operation number or additional registry row was introduced.
Shuffle is explicit. Existing native command routing is retained; dispatch
failure stops later commands, including shuffle. Already dispatched mutations
cannot be rolled back. No implicit shuffle or yielding guarantee is inferred.

Native evidence and positive/negative transfer behavior:
NATIVE_TO_HAND_PATHS.md and root RAPPORTO_5G10_74.md. Existing71/72 limits on
Deck were historical and are superseded only by this narrow74 contract.

## 5G10.78–79 filter extension

Static own-zone count1 descriptors may now include kind="monster" or
kind="spell". Earlier no-filter limit is superseded only for these two
native predicates. Arbitrary callback filters, opponent/cost/G1 targets
remain unsupported. Details and native evidence:OFFFIELD_KIND_FILTERS.md.

## 5G10.83–84 Banished extension

zone="banished" now allowed without kind, self/count1/G0/G3. Existing
selected_to_hand and shuffle_selected_into_deck dispatch native recovery/
return+shuffle. See BANISHED_SELECTION_LUA.md for covered-card UI limits
and original phased timing not established by batch dispatch.
