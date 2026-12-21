# TF1Effects — Milestone 4A: RAM CardInfo overlay (EXPERIMENTAL)

Target: **Yu-Gi-Oh! GX Tag Force 1 EU, original EBOOT**.
No EBOOT, CIP, EHP, GIM, ISO, or save-file mutations are made on disk.

## Change from M3A

M3A's password donor probe returned **4348**, which is a Spell. This milestone
introduces a **real CardInfo record** for the new **Normal Monster 4661**:

- 4661 (`Custom Dragon`), DARK/Dragon, level 4, ATK 1800, DEF 1200.
- Decimal password: **22222222**.
- `CARD_IntID[4661-4000] = 2480` only in a *new plugin-owned RAM array*.
- New record 2480 appended to plugin-owned clones of `CARD_Prop`, `CARD_Pass`,
  `CARD_Genre`, `CARD_Sort`, plus a new 8-byte `CARD_Indx` record/sentinel.
- Name/description converted from UTF-8 into native UTF-16LE and appended to
  plugin-owned `CARD_Name` and `CARD_Desc` buffers.
- The original EBOOT password-search function at `0x475E8` can now find
  `22222222` naturally via the native `CARD_Pass` accessor. **No password hook
  is needed for this build.**

The loader's shared database root pointer resides at `modehsys+0xE9718`; its
individual table fields were reconstructed from original EBOOT `0x471A0`.
The plugin monitors initialization and publishes the `CARD_IntID` pointer
**last**, once every other cloned table is ready.

## Safe test build (from project root, Docker / PSPDEV)

```
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

The H/M image loaders temporarily remap **4661 -> existing monster 4007**.
That is a *plugin-only provisional H/M artwork alias*, not the final custom
image support, and no image archive is edited. The 3 authored GIMs remain
embedded in the plugin but the native renderer does not yet consume them.
The seven-frame `cis_all.gim` thumbnail atlas is NOT yet intercepted.

The database change is gated by `CARD_DB_ENABLE=1`, off by default.
The build rejects enabling the database without image fallback. The original
M3A donor-password mode (`PASSWORD_DONOR_TEST=1`) is incompatible with this
mode; use it separately when diagnosing the old test.

## PPSSPP procedure (BACK UP YOUR SAVE FIRST)

1. Install the new PRX. Load the original EU game, leaving original ISO untouched.
2. In the PPSSPP log look for
   `[TF1M] card DB RAM overlay result=0 id=4661 pwd=22222222`.
   If absent, **do not** assume 4661 exists. A nonzero result is failure.
3. Visit the Password Machine, enter **22222222**.
4. Report whether the UI recognizes **Custom Dragon / 4661**, and whether it
   displays Normal Monster / DARK / Dragon / level 4 / 1800 / 1200.
5. If acquired, inspect the deck list carefully. **Do not save over your main
   save**: ownership/save behavior and atlas miniatures are still unverified.
6. Verify an unrelated vanilla password still finds the correct vanilla card.
7. On crash/black-screen, stop the test and provide the first PPSSPP error and
   the last `[TF1M]` log lines. Disable `CARD_DB_ENABLE` to restore normal behavior.

### Technical limitations / not-yet-proven

- This is an untested PSP runtime change, not a verified playable custom card.
- No successful PRX link or PPSSPP run was possible in the working environment.
- Loader replacement and cache/sort/enumeration/save behavior still require
  PPSSPP tests. Hardcoded 2480 bounds elsewhere in the game may exist.
- The `cis_all.gim` thumbnail / custom high / custom medium images, in-game
  card availability, original artwork preservation, duel behavior, saves,
  native Fusion/Ritual integration have NOT been implemented/tested.
- Runtime RAM overhead is approximately 1.1 MB for one appended card due to
  cloning the vanilla text arrays. Future versions should optimize/shared-data
  staging after the first successful native experiment.
- This is a **one-card controlled probe** and is intentionally not a generic
  dynamic allocator for arbitrary Card IDs yet.

## Host checks executed

- `make host-test`: PASS, including M3A regressions, new database test, and
  build flag transitions.
- `tools/audit_db_overlay_source.py` against the original Italian EHP: PASS.
- The same EHP was identified by SHA-256
  `92c8febd33f1f410d0be358ebf6f6d3c5ba1d8d6f5de3a51897bd03867bddbfa`.
- No PSPDEV/Docker here, so a device-ready PRX was not created.
