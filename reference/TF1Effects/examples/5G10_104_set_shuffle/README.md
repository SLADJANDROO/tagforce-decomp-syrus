# 5G10.104 — Deck Spell Set / deferred shuffle

Opt-in variant of the existing reserved demo ID stated only in card.toml.
Do not combine same-ID variants101/102/104. Default make all keeps the five
HERO and existing metadata demo. No new GIM or original artwork is supplied.

The authored effect uses the existing native own Deck selector and a specific
C continuation: first Set, return7F, then native shuffle on callback reentry.
This supplies no Ancient Gear Drill activation lock or cost. No Lua callback is
replayed. Game admission, command completion and animation remain unproved.
See ../../docs/CODEX_HANDOFF/LUA_SET_DECK_SPELL_AND_SHUFFLE.md.

Validate without installing:

```
python3 tools/validate_cards.py examples/5G10_104_set_shuffle/cards
python3 tools/stage_cards.py --project examples/5G10_104_set_shuffle \
  --output build/set-shuffle-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_set_shuffle.py
python3 tests/test_native_set_shuffle_phases_mips.py
```

The host fixture exercises equivalent native descriptors with G0/G3 and both
players. Manifest schema/staging is verified separately; actual custom card
metadata/UI, activation and native queue consumers are not proven in-game.
