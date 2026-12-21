# 5G10.110 — Selected Deck Summon / shuffle

Opt-in variant of the existing reserved demo ID in card.toml. Do not combine
same-ID demo variants. Default make all retains five HERO and existing demos.
No new artwork/GIM or original-card donor is supplied.

Requests standard face-up/native-position Special Summon, then shuffle on a
later callback, then one final completion callback. To request facedown Defense,
use native="special_summon_deck_facedown_and_shuffle" instead. This is a typed
sequence, not a Lua coroutine: no costs/conditions/on/observe or extra keys.
Native permissions and physical identity are rechecked. One request/one shuffle
attempt, per-context state; no global last-summoned card. Request acceptance
is not successful placement. It does not clone a named card's activation rules,
filters, mode1 permissions, immunity or timing. Pool type filtering does not
prove full Special eligibility. Current UI/arrival/queue-drain remain unproved.

```
python3 tools/validate_cards.py examples/5G10_110_deck_summon_shuffle/cards
python3 tools/stage_cards.py --project examples/5G10_110_deck_summon_shuffle \
 --output build/deck-summon-shuffle-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_special_deck_shuffle.py
python3 tests/test_native_deck_summon_shuffle_phases.py
```

Schema/staging and equivalent Lua/native tests are separate from real game UI.
Contract:../../docs/CODEX_HANDOFF/LUA_DECK_SUMMON_AND_SHUFFLE.md.
