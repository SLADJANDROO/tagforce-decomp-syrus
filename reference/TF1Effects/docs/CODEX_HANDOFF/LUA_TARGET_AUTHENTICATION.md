# Native selected-target authentication fix — 2026-11-15

Status: **host-reproduced regression and host-tested fix**, no game execution.

## Fault reproduced before the fix

The previous worker helper authenticated a target table by comparing it with
`ctx.targets[index]`. Both tables are authored-script data: an effect could
replace `ctx.targets[1]` with `{index=1}` and have that replacement compare equal.
Alternatively it could retain the old ctx and target between callbacks; a later
call still compared those old tables with each other, while the game thread
interpreted index1 against the **new request's** selected operand.

The final native index/serial checks still prevented arbitrary coordinates or
unselected cards. However, the worker contract that the particular table was a
fresh authenticated selection was false; stale Lua objects could be reinterpreted
as another invocation's selected operand. That is an identity/lifetime bug even
when coordinates happen to match.

`tests/test_lua_target_authentication.py` was run before editing the helper:
the forged-target case failed its assertion because destruction/LP commands were
accepted. The original failing log is retained locally as
`build/evidence/5g10_70/target-auth-before.log`.

## Fix

When building the actual invocation's target tables, retain their Lua object
identities in a worker-private bounded array. Require a method's target table to
match the entry for its authenticated native index, in addition to the existing
ctx-table and snapshot validity checks. Clear identities at evaluation entry and
immediately after the protected callback. Lua's GC is non-moving, and no object
identity/native pointer is exposed to scripts.

This is an invocation-local authentication cache, not an event-owner singleton,
not retained state for a monster, and not a substitute for native serial checking.
The game thread still resolves the original selected CardRef and checks snapshot
coordinates plus native targetability before calling any adapter.

## Verification

```sh
python3 tests/test_lua_target_authentication.py
```

PASS after fix: replaced ctx.targets entry rejected; retained old ctx/target
rejected on the next invocation; previously recorded LP command discarded with
the invalid worker reply; a fresh authentic target still resolves normally.
`target-auth-after.log` records the passing run. No rollback of already executed
native mutations is claimed.
