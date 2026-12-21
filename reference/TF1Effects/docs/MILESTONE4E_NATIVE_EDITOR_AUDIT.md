# TF1Effects — Milestone 4E: native-audited CardInfo consistency

Date: 2026-10-28. Target: original **EU** EBOOT + PSPModBase, custom card **4661**, password **22222222**.

## Evidence from original game binaries (not a PPSSPP runtime trace)

* `EBOOT.elf` function `0x4743C` maps an external Card ID to the internal record by reading `CardDatabaseRoot + 0x38`. The corrected global root-pointer offset from `modehsys` is `0xE9718`.
* `EBOOT.elf` `0x47528` tests the validity property via `CARD_Prop`. `0x475E8` performs a native password search by scanning Card IDs 4007..6957.
* `libdeck.prx` function `+0x168..+0x29C` scans Card IDs 4007..6957 and calls `libehsys` NIDs `0x31B68FCB` (`EBOOT+0x3ACB4`, ownership count) and `0xD53E9DC3` (`EBOOT+0x47528`, valid-card flag). Thus `4661` is visible to the editor, even when it has no rental/ownership integration.
* Other loops at `libdeck+0x87D8`, `+0x8928`, `+0x89E0` use the same card range. `libselect_card.prx` also enumerates cards and references rental resources. `libdeck` and `libselect_card` both reference `cis_all.gim` (thumbnail atlas) separately from EBOOT H/M image accessors. The existing donor H/M hook does NOT make a thumbnail for 4661.
* Original ENG and ITA CardInfo archives contain 2480 internal records, fixed-length property/sort/genre/password tables, and a sentinel at `CARD_Indx[2480]`; the external ID 4661 is empty in both original maps. The 2480 `CARD_Sort` entries each contain one unique rank 0..2479. Appending 2480 requires consumers of such tables to tolerate the extra record; this remains unverified.

**Important:** The statically observed modules and branches do NOT establish which instruction causes the user's Deck Editor to hang or fail to open. Rental ownership/save handling is also not established. Do not claim that database expansion alone creates a rentable card or that `cis_all.gim` is conclusively the crash cause.

## Changes compared with Milestone 4C

1. The `tf1_db_overlay_is_attached` predicate now checks **all eight** CardInfo root pointers. The previous check only inspected `CARD_IntID` and `CARD_Pass`, missing partially reloaded text/genre/sort/index/props tables. A pure helper provides an eight-bit pointer match mask (`FF` = attached). Each one-bit mismatch is covered by a dedicated host regression test.
2. The eight related pointer writes now use the same `sceKernelCpuSuspendIntr`/`sceKernelCpuResumeIntr` critical-section pattern already used by other TF1Effects native hooks. Every pointer is checked; on failure the previous set is restored before interrupts resume. The data cache is flushed within the critical section.
3. One-time diagnostic log on a changed pointer match mask: `[TF1M] card DB root diverged mask=.. (expected FF)`. Success logs the actual root address and mask. This does not create excessive logs on the 1-microsecond worker path.
4. No EBOOT/ISO/EHP/GIM/CIP file is modified. The 4C language support and corrected offset are retained.

## Build / verification

From project root, Fedora with Docker + PSPDEV:

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the newly built `TF1Effects.prx` from `release/PSP/PLUGINS/TF1Effects/`, **not a PRX from a previous milestone**. Fully restart PPSSPP; do not load a save state. Back up savedata first, do not save through this experimental build.

If you choose to runtime-test, use English (previously proven password-working), open the Deck Editor once, and capture only lines `[TF1M]` plus any PPSSPP **CPU exceptions** or memory-access errors around the attempted transition. In particular, a mask other than `FF` proves a partial root replacement; a stable `FF` does not rule out an out-of-range atlas or save-table consumer.

The host tests for the normal and hidden-ID configurations, and native C source compilation with mock PSP headers, pass. The full project host suite was attempted but was interrupted by execution time limit; do not call it fully passed. **PSPDEV linker/PPSSPP runtime testing not available in the assistant environment.**

## Explicitly not resolved yet

* The editor may still fail because of another subsystem reading a missing 2,481st thumbnail, save/ownership table, or hardcoded record bound. This revision changes database consistency, not those missing integrations.
* Password recognition does not automatically prove rental acquisition. `labo/rental.ehp` and `libselect_card` must be analyzed and integrated without modifying original files.
* The user-authored three GIM assets are not yet injected into the actual native H/M/thumbnail consumption paths.
