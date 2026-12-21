# Milestone 4I — original selection-table eligibility (experimental)

**Runtime baseline:** 4G Deck Editor confirmed opening in PPSSPP by user.
**Latest runtime result:** 4H password `22222222` recognized, but card 4661 missing from available rentals.
**Scope:** plugin-only, EU TF1, card ID 4661; original ISO/PRX/EBOOT/EHP/GIM untouched.

## Evidence and logic

Original `libselect_card.prx` (PSP module name `modselect_card`) enumerates Card IDs in `[4007,6957]` in `+0x5FBC`. It validates a CardInfo property with imported function `+0x14DC4`, then checks bit 0 of the card's unlocked state using imported `+0x147FC` (mapped to EBOOT `+0x3A234`). Next it loads a **separate sorted lookup** by calling local `+0x990` with resource selector `0x8031`, and calls local binary search `+0xB98` at `+0x6008`. If lookup returns zero it branches around the list append at `+0x6028`. The exact same binary-search helper is used from four other card-list builders, also with resource selector `0x8031`. Thus the 4H unlock state alone does not ensure listing: 4661 also has to pass this additional lookup.

This patch makes the lookup treat only custom ID 4661 as present **if the table pointer exists**, preserving the original binary-search body at `+0xBA8` for all other card IDs. It does not change the native password flag or give cards unconditionally to the player. Actual rental-list behavior must still be confirmed in PPSSPP.

## Changes

- Native MIPS bridge `src/tf1_rental_index_bridge.S`. It replaces the 2-instruction entry at `modselect_card+0xB98` with a jump, with signature and same-MIPS-segment validation. All vanilla Card IDs re-enter the original binary search at `modselect_card+0xBA8` with the original `v0=0` prologue behavior.
- Three table-capacity immediates in the same module are adjusted from `0x993` to `0x994` (`+0x5A94`, `+0x5B04`, `+0x5B5C`), preventing a one-card overrun in these list-building paths. Additional custom cards will require proportional capacity handling, not repeated hardcoding.
- Worker scans for `modselect_card` once every 32 iterations after CardInfo is attached; it re-verifies signature and reinstalls on module reload. Failure does not modify the original binary. One-time status log: `rental index hook install=0 base=... capacity=2452 id=4661`.
- **Unchanged:** 4G bounded kernel arena, default 4 MiB padding, 4H RAM-only unlock state, original save, all vanilla card metadata.

## Test on Fedora

```sh
make clean && make PADDING_SIZE=0x400000 ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the new PRX, start PPSSPP in English without an old savestate, enter `22222222`, wait for the full success dialog and reopen the rental list. **Confirm in PPSSPP log:** `rental state=00000001 unlocked=1` AND `rental index hook install=0`. If the second line does not appear, the selection module name, load timing, or loader is different from this static trace, and no conclusion about the lookup can be made. If the hook succeeds but the card still does not appear, investigate UI mode-specific lists and `labo/rental.ehp` rather than attempting an unconditional fake rental.

**Safety boundary:** Don't overwrite your main game save or begin a duel with the experimental card until the rental, thumbnail, deck-save, and duel paths have been validated. This version does **not** solve persistent saving and contains no native real rental transaction implementation.

## Static checks

```sh
TF1_SELECT_CARD_PRX=/path/to/original/libselect_card.prx python3 tests/test_rental_select_index_native.py
clang --target=mipsel-unknown-linux-gnu -c -o /tmp/tf1_rental_index_bridge.o src/tf1_rental_index_bridge.S
```

Tests verify binary signatures/call sites/source and bridge syntax; they are not proof of PPSSPP behavior.
