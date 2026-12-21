# 5G10.106 — Reveal selected own hand card

Opt-in variant of the existing reserved demo ID, stated only in card.toml.
Do not combine same-ID variants101/102/104/105/106. Default make all keeps the
five HERO and existing metadata demo. No new artwork/GIM is supplied.

The existing native selector stores physical identity. reveal_selected requests
native command2B, handled as UI notification36; no raw card/index crosses Lua.
It does not discard/move the card or install a permanent public-hand policy.
New Lua bridge/current build are not game-proven. Manifest/staging and equivalent
Lua/API/handler contracts are tested separately from actual game metadata/UI.

```
python3 tools/validate_cards.py examples/5G10_106_reveal_selected/cards
python3 tools/stage_cards.py --project examples/5G10_106_reveal_selected \
 --output build/reveal-selected-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_reveal_selected.py
python3 tests/test_selected_reveal_sdk.py
python3 tests/test_selected_reveal_handler_mips.py
```

Contract:../../docs/CODEX_HANDOFF/LUA_REVEAL_SELECTED_OFFFIELD.md.
