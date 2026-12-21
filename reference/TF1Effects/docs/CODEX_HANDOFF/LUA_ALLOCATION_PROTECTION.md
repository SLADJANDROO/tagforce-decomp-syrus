# Protected Lua construction and duel recovery — 2026-11-15

Evidence: deterministic **host failures before fix**, final C/Lua integration.
No game/emulator execution. Test-only fault controls are excluded from production.

## Allocation boundary regression

Author callbacks already ran under `lua_pcall`, but context/environment tables,
private target objects and registry publication were constructed outside it.
Allocator failure there could invoke Lua panic and abort the process instead of
returning a denied/empty effect response. Injecting failure at the first growing
allocation of a resolve request reproduced SIGABRT; `allocation-before.log`
records the test failure.

Loading, runtime evaluation and legacy worker observers now have protected C
boundaries covering construction as well as author code. They restore stack and
instruction hooks, clear unpublished card/program slots on failed load, discard
runtime replies and clear invocation authentication/snapshot pointers on outer
failure. Dynamic condition→cost recursion stays inside protected boundaries.
Existing effect/card isolation policy is preserved. No native action is performed
while building a reply; no rollback of already executed native effects is claimed.

The host allocator fault control fails growing allocations persistently after N
attempts, including retries. The test tries forty boundaries each for loading,
runtime context construction and observer construction (120 cases). Failed loads
must publish neither card nor native program, then successfully reload with the
fault disabled. Runtime failure must not apply a partial LP command or wedge the
mailbox. Healthy calls remain allowed when the selected failure point is not hit.
This samples these boundaries; it is not proof about every OS allocation failure.

```sh
python3 tests/test_lua_allocation_boundaries.py
```

## Error lifetime regression

The legacy callback flag was described as duel-scoped but was never reset at
`tf1_lua_duel_begin`; only bundle event flags were reset. A reproduced test showed
a one-time callback exception remained disabled in the next duel. Duel begin now
resets both flags. Within the failing duel, retries remain disabled; at the next
duel a fresh callback can run. Lua closure state remains per file/card type and is
not silently erased or turned into once-per-turn/physical-instance state.

```sh
python3 tests/test_lua_duel_error_recovery.py
```

Before/after logs are retained locally in `build/evidence/5g10_71/`.
