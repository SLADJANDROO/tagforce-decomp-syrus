# 5G10.108 — Selected standard Special Summon request

Opt-in variant of the existing reserved demo slot, ID only in card.toml.
Do not combine same-ID demo variants. Default make all keeps the five HERO and
existing metadata demos; no new artwork/GIM is supplied.

Own GY/count1/Monster native selector, standard effect authorization, request
face-down Defense. Native rules may force face-up; this does not bypass native
revival/Summon restrictions, perform a proper Fusion/Ritual or install new event
method tags. No success receipt or automatic Deck shuffle. SDK status reflects
constructor invocation after preflight, not observed placement. Example schema
and equivalent Lua/native/API contracts are tested separately from game UI.

```
python3 tools/validate_cards.py examples/5G10_108_special_facedown/cards
python3 tools/stage_cards.py --project examples/5G10_108_special_facedown \
 --output build/special-facedown-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_selected_special_facedown.py
python3 tests/test_selected_special_facedown_sdk.py
python3 tests/test_selected_special_facedown_mips.py
```

Contract:../../docs/CODEX_HANDOFF/LUA_SELECTED_SPECIAL_FACEDOWN.md.
