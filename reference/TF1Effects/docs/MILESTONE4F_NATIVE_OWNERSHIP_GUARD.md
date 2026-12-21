# Milestone 4F — native ownership lookup guard

**Purpose:** mitigate the Deck Editor infinite loading observed with CARD_DB_ENABLE=1. This is an **unverified runtime fix**, not a completed card/rental/save implementation.

## Proven from original EU ELF and libdeck.prx

- `libdeck.prx+0x168..+0x29C` iterates external card IDs 4007..6957 and calls EBOOT `0x3ACB4` / `0x39EAC` to inspect copies/owned card status.
- EBOOT `0x39EAC` calls `0x39E3C` to obtain an ownership record pointer. `0x39E3C` calls the external-to-internal-ID mapper (`0x47434` -> `0x4743C`) and uses the internal index to select save-state data: `state_base + 0x155C + internal*4` (if classified as a supported card). Therefore new internal index `2480` selects `0x3C1C` where vanilla final index `2479` selects `0x3C18`. The native ownership state was not expanded or audited to support the new record, unlike the RAM CardInfo tables.
- `CARD_Pass`/`CARD_Prop` overlay can successfully register ID 4661 without making ownership storage safe, which is consistent with the observed correct password and stuck editor.

## Intervention

Only when `CARD_DB_ENABLE=1`, before publishing any custom card ID:

1. Verify EBOOT `0x39E3C` starts with `addiu sp,-16 ; sw ra,12(sp)` (`0x27BDFFF0`, `0xAFBF000C`), and that the hook and EBOOT share the same MIPS J region.
2. Install an EBOOT hook via the existing PSPModBase-style checked trampoline. In `tf1_ownership_guard_hook`, for **external Card ID 4661 only**, return NULL as the ownership record pointer. For all other IDs, reproduce the original 8-byte prologue and continue at EBOOT `0x39E44`, preserving `$ra`, `$sp` and `$v1`.
3. If installation fails, **do not start CardInfo overlay**. The original game state remains untouched by the overlay.
4. The existing vanilla external IDs are never modified by the guard. No ISO/EBOOT/PRX resource is modified on disk.

The guard prevents the known unsafe ownership-record lookup for ID 4661. It does **not** add a persistent owned-card record: rental, save, ownership and card-list thumbnails need separate reverse engineering. The guard can stop the editor from reading garbage as an owned count, but PPSSPP runtime confirmation is still required.

## Build and verification

```
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the newly compiled `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx` (not the old 4E PRX), fully restart PPSSPP, choose English, back up the save and try opening the Deck Editor. Expected in log:

```
[TF1M] ownership lookup guard install=0 id=4661
[TF1M] card DB RAM overlay result=0 id=4661 pwd=22222222
```

If the editor still hangs, the next focused step is a runtime PC/call stack snapshot of its loading thread or a concise PPSSPP log around the module load; do not try random flag combinations. Do not save over the original game save. No claim of support for leasing/owning/saving card 4661 is made.

Host-side checks:

```
TF1_ORIGINAL_EBOOT=/path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf python3 tests/test_ownership_guard_static.py
clang --target=mipsel-unknown-linux-gnu -c -Iinclude -o /tmp/tf1_ownership_guard.o src/tf1_ownership_guard_bridge.S
```

The provided source archive does not include any copyrighted game ELF or PRX files.
