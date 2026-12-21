# Exact Lua descriptor strings — 5G10.82

Evidence: source analysis and actual Lua/parser host regression, not a native
binary discovery. No PPSSPP/game crash is asserted.

## Demonstrated filter loss

A malformed target key ["kind\0extra"] passed the old C strcmp whitelist as
"kind". Lua stores binary-length strings, so lua_getfield("kind") did not find
that actual key. The loader accepted the descriptor; optional kind defaults to
ANY. It could therefore silently remove an intended selection restriction.
New rejection test failed before fix (host assertion SIGABRT), retained in
build/evidence/5g10_82/nul-key-before.log. After fix it passes.

Shared only_keys4 (and the3/2 wrappers) now compares Lua byte length with the
C-visible length before matching allowed names. Numeric/table/non-string keys
remain invalid. Native filter implementation, CardRef and registry are unchanged.

## Target values

An extended negative test also demonstrated zone="deck\0extra" acceptance;
nul-value-before.log retains the failure. Zone and player now use actual Lua
string lengths before exact matching. Kind already used length plus memcmp.
Canonical strings remain unchanged. Extra bytes after NUL cannot become a valid
prefix; a nil/omitted kind still deliberately means ANY. Unknown keys and values
are rejected before publishing a native program, retaining the existing vanilla
fallback/error behavior. No trimming/case folding or new aliases are introduced.

```
python3 tests/test_lua_offfield_selection.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all
```

Before/after host logs distinguish expected regression failures from final
passing tests. This hardening covers strict key helpers and static off-field
target zone/player/kind values, not a claim that every string in all Lua APIs,
TOML or game data has been audited. Worker allocation/error isolation and
unexecuted-command rollback retain their existing contracts.
