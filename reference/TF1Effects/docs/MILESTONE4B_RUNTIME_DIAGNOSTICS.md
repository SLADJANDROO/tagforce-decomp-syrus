# TF1Effects — Milestone 4B: CardInfo runtime lifecycle diagnostic

## Why M4A may fail despite a successful PSPDEV build

The pasted terminal output from 28 October ends successfully with
`psp-prxgen`, and the plugin PRX is copied to `release/PSP/PLUGINS/TF1Effects/`.
This **only establishes compilation**; no PPSSPP execution log accompanied it.
The 4661 Lab rejection therefore cannot be assigned a confirmed runtime cause.

The original EBOOT password search at `0x475E8` enumerates card IDs
4007 through 6957, so 4661 is inside its loop. It resolves `CARD_IntID`, then
uses `CARD_Pass`. The `22222222u` decimal password is valid.

In M4A, the EBOOT CardInfo overlay was attempted once and the attempt could
stop permanently after a premature failure. It was also checked only on the
outer `modduel_eng` polling loop. Any subsequent resource-table reload could
revert the EBOOT root back to vanilla arrays without restoring the plugin map.

## Changes in 4B

- Repeat nonfatal/partial-loader validation instead of permanently disabling
  the overlay, while retaining a fail-closed guard for memory exhaustion.
- Check the CardInfo pointer root during the duel module's own active loops,
  not just on initial module discovery.
- If the original CardInfo pointer root is replaced with freshly loaded vanilla
  tables, rebind the **existing** plugin-owned clone (no second 1.1MB clone).
- Require root pointers within PSP user memory and the original table sentinels
  before attaching/re-attaching. No on-disk files are changed.
- Log first waiting-state transitions without a poll-driven log flood.
- Stabilize incremental Makefile flag-change test against timestamp ties.

## Build

From the project directory on Fedora with Docker/PSPDEV:

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the newly generated PRX and **restart the game entirely**, rather than
resuming a savestate from before the plugin was installed. Keep a backup save.
Then enter **22222222** in the Lab.

## What to check in PPSSPP's actual runtime log

- `[TF1M] module_start`: the current PRX is running.
- `card DB overlay armed base=... image_size=...`: the plugin found EBOOT.
- `card DB waiting reason=1`: the EBOOT image span could not be validated.
- `reason=2`: the CardInfo root pointer is not initialized / outside PSP memory.
- `reason=3`: CardInfo tables have not all acquired pointers.
- `reason=7`: pointers are populated but original record sentinels are not ready.
- `card DB overlay install failed=-1`: source does not match the audited
  Italian vanilla layout, or the custom ID is already allocated.
- `card DB overlay install failed=-2`: failed to allocate RAM for clones.
- `card DB RAM overlay result=0 id=4661 pwd=22222222`: initial overlay attach
  succeeded (but Lab behavior still needs direct PPSSPP validation).
- `card DB overlay REATTACHED`: game reloaded CardInfo and the plugin restored it.

If `result=0` appears but Lab still rejects the password, next step is a
runtime inspection of the native `CARD_Pass` accessor/search and Lab's
post-lookup conditions—not more blind changes to password or tables.
If the log has no `[TF1M]` lines, first verify the newly built PRX is the one
PPSSPP loads and that the plugin is enabled.

## Verification scope

Host tests, Makefile regression and host-native section compilation are
performed here. **No PSPDEV toolchain or PPSSPP instance is available in this
execution environment**, so there is no claim of runtime success. This is an
instrumented source release only, not a proven custom-card milestone.
