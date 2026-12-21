# TF1Effects — Milestone 4H: rental eligibility state, verified native path

**Scope**: new card 4661 / password `22222222` on the original EU PSP title. Source derives from runtime-proven 4G (the deck editor opens). No original ISO, EBOOT, PRX, CIP, EHP or GIM files are modified.

## Root cause of no rental card

Original EBOOT native function `0x39E3C` returns a pointer to a **four-byte** card-state record in save RAM. For internal ID `2480` this indexes beyond the vanilla per-card records, so the original Milestone 4F guard returned `NULL` for external Card ID `4661`.

Original PRX/EBOOT instructions (verified against the EU binary sources, not guessed):

- `libpassword.prx+0x2BB4`: `jal 0x51A0` -> NID `ACE47DFD` -> `EBOOT+0x3A1F8`. At `0x3A21C..0x3A224` the EBOOT sets `state[0] |= 1` after the successful password animation.
- `libselect_card.prx+0x5FEC`: `jal 0x147FC` -> NID `50DC296B` -> `EBOOT+0x3A234`. At `0x3A24C..0x3A250` the EBOOT returns `state[0] & 1`, used in a Card-ID enumeration of 4007..6957.
- Both use the native record resolver `EBOOT+0x39E3C`. Therefore a NULL pointer blocks both flag mutation and flag lookup for 4661 despite successful password recognition.

## Fix

`src/tf1_ownership_guard_bridge.S` changes **only the special 4661 path** from `return NULL` to `return &g_tf1_4661_card_state`. `g_tf1_4661_card_state` is an aligned, zero-initialized, four-byte record in the plugin's data segment. No extra heap allocation is required, and the 4G PSP CardInfo bounded arena remains untouched. Every other Card ID replays the original EBOOT prologue and returns to its original function. Hook installation is still signature-checked and must succeed before publishing new Card ID 4661.

The existing original functions now update/read the new record exactly like vanilla. `main.c` logs changes as:

```
[TF1M] card 4661 rental state=00000000 unlocked=0 (session-only)
[TF1M] card 4661 rental state=00000001 unlocked=1 (session-only)
```

The exact value can contain other state bits; **bit 0** is what matters for the original unlocked-card enumeration. After entering the password, complete the success dialog before approaching the rental counter.

## Reproduce

From the package root on Fedora with Docker/PSPDEV:

```
make clean && make PADDING_SIZE=0x400000 ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx`, fully restart PPSSPP **in English**, and *do not load an old savestate*. Keep a separate backup copy of SAVEDATA.

1. Confirm `card DB RAM overlay result=0`, the `mode=plugin-state` ownership hook log and the `unlocked=0` diagnostic.
2. Enter password `22222222` **again**, complete its success animation, then confirm `unlocked=1` in the log.
3. Speak to the Lab Rental Counter and check whether **Custom Dragon** appears among available rentals, and whether it can be moved into the Rental tab (normally maximum three rentals).
4. If it appears, check whether Deck Editor lists the rental card. Avoid starting a duel or overwriting the main save until rendering and rental lifecycle have been verified.
5. If not visible despite `unlocked=1`, inspect the additional rental filters: `libselect_card` has other separate native checks and image resources. This change deliberately does not fabricate a successful rental.

## Known boundaries

- The native flag resides **only in the plugin's RAM**, not in the game's original save records; it resets on a full game restart. The actual rental/return flow and persistence are **not yet runtime confirmed**.
- The game may perform additional validity, amount, restriction or image checks before completing the rental, requiring follow-up static/runtime analysis.
- No custom thumbnail is installed in `cis_all.gim`; the image loader currently uses an existing-card fallback for high/medium images.
- The default `PADDING_SIZE=0x400000` (4 MiB) remains mandatory for scalability testing; no extra PSP heap is allocated by this fix.

## Checks

```
TF1_ORIGINAL_EBOOT=/path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf TF1_NATIVE_BIN_DIR=/path/to/original-PRXs python3 tests/test_rental_state_native_path.py
TF1_ORIGINAL_EBOOT=/path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf python3 tests/test_ownership_guard_static.py
clang --target=mipsel-unknown-linux-gnu -c -Iinclude -o /tmp/tf1_ownership_bridge.o src/tf1_ownership_guard_bridge.S
make host-test
```

The full game binaries are intentionally **not bundled** with the source archive.
