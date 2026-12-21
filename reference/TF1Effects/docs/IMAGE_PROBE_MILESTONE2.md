# New Cards / Milestone 2A — guarded native image-routing probe

Status: **source implementation + host validation; NO PPSSPP proof and NO built PRX**.

All modifications reside in TF1Effects. No ISO, EBOOT, EHP, CIP or GIM file
is edited. The existing duel-effect hook retains its behavior.

## What is actually implemented

* Optional two-site native hook for **EU EBOOT (`modehsys`)** at virtual
  `0x4DB7C` (image request, ID in `a1`) and `0x4DD24` (image retrieval,
  ID in `a2`). Both entry points have been checked against the original
  decrypted EU EBOOT with SHA-256
  `3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5`.
* MIPS bridge saves and restores `a0..a3`, `t0..t9`, `v0/v1`, `ra` and `HI/LO`,
  then replays the two overwritten prologue instructions before resuming
  vanilla. The resume stub overwrites `v0/v1` for its branch, which is safe at
  these **specific** validated prologues, not a universal trampolining rule.
* Hook plan refuses unknown original instructions, short modules, invalid
  jump regions and unaligned targets. Both sites are validated before either
  is changed; on failed post-write verification their original words are
  restored. Cache flushes are issued.
* `IMAGE_PROBE=1 IMAGE_SWAP_TEST=0` only records a bounded number of image
  lookup IDs in the PPSSPP debug log. Identical IDs flow to vanilla.
* `IMAGE_PROBE=1 IMAGE_SWAP_TEST=1` replaces **image requests only** for the
  existing vanilla Card ID **4348** with Card ID **4349**. This is a donor
  redirection, NOT a custom-GIM override. It avoids making assumptions about
  `CIP` and `CPM` native decoded buffer layout. The two donor entries were
  confirmed present in both original Italian archives.
* Build-time generation / embedded custom-card assets from Milestone 1
  remain available but are NOT connected to these hooks yet.

## Build and test (machine with Docker/PSPDEV)

The restored `vendor/pspmodbase` source files are present in this package.

```sh
make host-test
python3 tools/audit_image_probe.py --eboot /path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf --cardh /path/to/cardh_i.cip --cardm /path/to/cardm_i.cip
make IMAGE_PROBE=1 IMAGE_SWAP_TEST=0 ACTIVE_CARD_IDS=4348 package
```

**First emulator test:** Install `release/PSP/PLUGINS/TF1Effects` in the
PPSSPP memstick plugin folder, enable the plugin and load the European game.
Verify game boot, open the Deck Editor, view a card and enter/exit a duel.
Check debug log for `[TF1M] image probe install=0 mode=observe-only` and
`[TF1M] image entry=...`. Negative install statuses must NOT be ignored.

Only if all of that succeeds, rebuild:

```sh
make clean
make IMAGE_PROBE=1 IMAGE_SWAP_TEST=1 ACTIVE_CARD_IDS=4348 package
```

Inspect the image of Card ID 4348 in any high/medium artwork presentation;
it should use Card ID 4349 artwork **only where the instrumented EBOOT image
functions are the controlling path**. If not, note the page/screen and the
`image entry` lines. In all cases, Deck Editor thumbnail sprites are a
**separate path** (the seven-frame `cis_all.gim` atlas) and are NOT yet
intercepted by this probe. Disable the plugin to confirm vanilla recovery.

## Current blockers for a fully playable new card

1. Confirm the two EBOOT image contracts at runtime with the donor probe;
   implement a format-correct **custom image payload** adapter for H/M.
2. Locate the atlas tile-to-card-ID resolution inside `libdeck` / `libselect_card`
   and intercept the texture selector. No on-disk atlas modification.
3. Hook card metadata, enumeration, deck saves and reloads for Card ID 4661;
   validate native text codec and effectless normal-monster behavior.
4. Attach existing effect callbacks and Fusion/Ritual recipe lookups without
   modifying vanilla entries.

Do not advertise this source branch as a working new-card installation. It is
an instrumented native probe intended for controlled runtime diagnostics.
