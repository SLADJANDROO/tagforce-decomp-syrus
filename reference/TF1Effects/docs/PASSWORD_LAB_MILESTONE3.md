# TF1Effects — Password Laboratory (Milestone 3A)

**Target:** Yu-Gi-Oh! GX Tag Force 1 EU, `ULES00600`, original verified decrypted `EBOOT.elf`.

**Status:** implemented, statically audited and host-tested; **not built with PSPDEV and not yet validated in PPSSPP**. This is a guarded diagnostic integration, not a complete card insertion.

## Native chain found in the original binaries

- `libpassword.prx:0x2700..0x27C0` folds eight numeric digits into a decimal `uint32_t`.
- `libpassword.prx:0x27C4` calls import stub `0x5908`, NID `0x184577B1`.
- That NID resolves to exported `modehsys/EBOOT:0x475E8` (password => Card ID, `-1` absent).
- Original lookup scans external IDs `4007..6957` and compares via `EBOOT:0x475B4`, which gets `CARD_Pass[internal_id]` using `CARD_IntID`.
- `22222222` in the authoring struct is correct numeric decimal (`.password = 22222222u`), not BCD or a character string.

The EBOOT export mapping was verified against the actual libehsys resident NID/function arrays. Static checks are available:

```bash
python3 tools/audit_password_hook.py --eboot /path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf --password-prx /path/to/libpassword.prx
```

Neither input file is distributed with this project. The script does not modify them.

## Code added

- `src/new_cards/card_4661.c`: password is now `22222222u`.
- `tf1_new_card_find_password(uint32_t)`: custom lookup, with zero/invalid rejection; validation rejects duplicate custom nonzero passwords.
- `src/tf1_password_probe.c`: optional router, native fallback sentinel `-1`.
- `src/tf1_password_probe_bridge.S`: MIPS wrapper, preserves incoming arguments, temporary registers and HI/LO, with exact replay of original overwritten prologue for the vanilla path.
- `src/main.c`: guarded `modehsys` EBOOT patch at `0x475E8`. Invalid instructions/address leave vanilla untouched.
- `tests/test_password_probe.c`: validates both a fixture card and actual card 4661; tests routing, donor mode, fallback, bounds and patch plan.

## Build / PPSSPP test procedure

**Observation mode**: do not change the result of *any* password:

```bash
make ACTIVE_NEW_CARD_IDS=4661 PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=0 package
```

Enter `22222222` in the password machine and inspect the PPSSPP log for a `lab password recognized for custom=4661 mode=observation` line. The machine will still respond as vanilla; **this is expected**.

**Donor compatibility mode** (first functional test of the password hook):

```bash
make ACTIVE_NEW_CARD_IDS=4661 PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=1 package
```

Enter `22222222`: the custom registry should direct the password lookup to **original card ID 4348**. This is intentional: the deck/cardinfo/save path still knows ID 4348, unlike ID 4661. The UI may handle an already-obtained card differently; test with a suitable save/backup and report what appears. Try a known vanilla card's password to verify the fallback is not altered.

**Off (default):** `PASSWORD_PROBE=0`, `PASSWORD_DONOR_TEST=0`. No password hook installed. `PASSWORD_DONOR_TEST=1` without `PASSWORD_PROBE=1` is a build error.

For live PPSSPP reports retain game region, plugin load log, result of entering `22222222`, result of an existing vanilla password and any crash log. Do not infer proof from successful host tests.

## Why NOT return 4661 yet?

Card 4661 is only an authoring definition in the plugin. The original game still has no native internal record, catalog enumeration, text, thumbnail/artwork or ownership/save integration for that ID. Returning 4661 from the password lookup alone would cause a downstream access to absent/default data, or an unverified UI outcome. Exposing 4661 is therefore blocked in this milestone.

The future direct custom-ID switch is compile-time guarded by `TF1_NEW_CARD_RUNTIME_READY`; enabling it without completing the native database/save integration fails compilation. We deliberately do not define that macro here.

**Next engineering step:** plugin-owned `CARD_IntID`/property/text resolver and ownership/save path, verified first in Deck Editor and then password Laboratory. Then test images high/medium/thumbnail and replace donor probe with direct custom ID 4661. No CIP, GIM, EHP or ISO editing is permitted.

## Test results in this archive

- `make coverage-check`: PASS after restoring the 47 referenced evidence manifests/tests from the original user-supplied `TF1Effects_v0.4.zip` that were missing in the slim Milestone 2A package; no historic binary PRX artifacts restored.
- `make host-test`: PASS, including original suite, three password test variants, and the actual 4661 password.
- `clang --target=mipsel-unknown-linux-gnu -fno-pic -c src/tf1_password_probe_bridge.S -Iinclude`: PASS syntax/assembly (not PSPDEV link).
- Native EBOOT and `libpassword.prx` static audit: PASS.
- **PPSSPP runtime:** NOT RUN. **PSP PRX build:** NOT RUN (toolchain not available here).
