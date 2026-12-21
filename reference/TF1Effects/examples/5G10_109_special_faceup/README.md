# 5G10.109 — Selected face-up Special Summon request

Opt-in alternative for the existing reserved demo ID in card.toml. Do not
combine same-ID variants. Default make all retains five HERO and existing
metadata demos. No new GIM/artwork or native card-name donor is supplied.

Own GY/count1/Monster selector; standard permissions and physical revalidation.
Wrapper21BE4 requests face-up with original position policy2. No Lua position
menu, ignore-conditions argument, proper Fusion/Ritual label, automatic shuffle
or success receipt. Native UI/arrival and current Special observers remain
unproved. Duplicate face-up/facedown requests in one reply are rejected.

```
python3 tools/validate_cards.py examples/5G10_109_special_faceup/cards
python3 tools/stage_cards.py --project examples/5G10_109_special_faceup \
 --output build/special-faceup-demo-stage --include-heroes 0 --lua-engine 1
python3 tests/test_lua_selected_special_faceup.py
python3 tests/test_selected_special_faceup_sdk.py
python3 tests/test_selected_special_faceup_mips.py
```

Schema/staging and equivalent Lua/API contracts are tested separately from
actual custom card/UI. Contract:
../../docs/CODEX_HANDOFF/LUA_SELECTED_SPECIAL_FACEUP.md.
