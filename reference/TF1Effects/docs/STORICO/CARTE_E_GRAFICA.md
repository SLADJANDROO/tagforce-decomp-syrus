# Carte e grafica

## milestone2-status

# TF1Effects New Cards — Milestone 2A (2026-10-28)

**Delivered:** real, guarded EBOOT image-routing *proof source* plus host test.
**Not delivered:** custom-image replacement, new-card activation, PPSSPP-proven
runtime behavior, or native PRX build (PSPDEV/Docker unavailable here).

## Changes

- `include/tf1_image_probe.h`: exact EU EBOOT positions, gate and hook plan.
- `src/tf1_image_probe.c`: donor-ID resolver and bounded debug sampling.
- `src/tf1_image_probe_bridge.S`: MIPS ABI-preserving assembly trampolines.
- `src/main.c`: separate optional image hooks; dual guard and rollback.
- `Makefile`, `Makefile.psp`: opt-in `IMAGE_PROBE`, `IMAGE_SWAP_TEST` flags.
- `tests/test_image_probe.c`: host tests of IDs, fallbacks, guards and jumps.
- `tools/audit_image_probe.py`: EU-original SHA/byte and CIP donor validator.
- `vendor/pspmodbase`: recovered four original required vendor sources that
  were unintentionally missing from Milestone 1 distribution.

## Static verification performed

- Original EU EBOOT SHA verified; exact first 8 bytes at both patch sites match.
- Vanilla Italian `cardh_i.cip` and `cardm_i.cip`: 4348 and 4349 both have
  existing index entries (not invented).
- MIPS `.S` assembled successfully with `clang -target mipsel-unknown-linux-gnu`
  (checks assembly syntax only; it is not a PSP SDK build).
- `make host-test`: PASS, existing suite plus image probe tests.

## How to use

See `docs/IMAGE_PROBE_MILESTONE2.md` for build commands, two-stage PPSSPP test
(compatible no-op observation first, donor swap second), and limitations.

By default `IMAGE_PROBE=0`; no new EBOOT hook is installed. Card ID 4661 is
still an authoring fixture and cannot yet be used in the game.

---

## milestone3-status

# TF1Effects New Cards — Milestone 3A (2026-10-28)

Password machine custom-first lookup is now implemented as a guarded, opt-in PSPModBase EBOOT hook. The actual card 4661 descriptor uses `.password = 22222222u`.

**Native verified:** `libpassword.prx:0x27C4` calls EBOOT NID `0x184577B1` -> `modehsys:0x475E8` for decimal password to Card ID; vanilla iterates 4007..6957 against `CARD_Pass` using `0x475B4`.

**Safe live test:** `PASSWORD_PROBE=1 PASSWORD_DONOR_TEST=1 ACTIVE_NEW_CARD_IDS=4661` maps custom password `22222222` to the **existing** ID 4348; all other passwords use vanilla lookup. With `PASSWORD_DONOR_TEST=0`, all inputs use vanilla, and recognized custom password is logged. Feature off by default.

**Not complete:** ID 4661 remains unavailable in the game's native card database, inventory, saved decks, Deck Editor and artwork paths. DO NOT interpret the donor test as insertion of a new card. The direct custom response is deliberately compile-time gated until those adapters are ready.

Checks: original EBOOT/libpassword static audit PASS; `make host-test` PASS; MIPS assembler PASS; no PSPDEV/PPSSPP executable/live verification performed; no vanilla archive mutation.

See `docs/PASSWORD_LAB_MILESTONE3.md` for commands and test interpretation.

---

## milestone4c-status

# Milestone 4C status

- Fixes verified `cardinfo_eng.ehp` length mismatch against 4B Italian-only check.
- Accepts six exact original EU text length pairs; no unbounded read sizes from game RAM.
- Fixes root pointer offset `0xE9718` shown in PPSSPP original disassembly.
- Makes locale mismatch on rebind fail closed; game restart needed after language change.
- Password 22222222, ID 4661, Normal Monster, effect logic unchanged.
- Host six-language test PASS; native overlay C compiled with warning-as-error PASS.
- Complete host suite incomplete due execution timeout; native PSPDEV/PPSSPP not run.

---

## milestone4l-graphics-runtime

# Milestone 4L — Native graphics RAM index alias (opt-in test)

## Goal

Make native **cardh/cardm CIP/CPM** index record for custom card 4661 mirror the donor card 4007 **in RAM**, leaving `CARD_IntID`, card metadata and the original game resources untouched. The original EBOOT's `0x4E2E0` function computes the native index base (`ctx + 0xAC + *(ctx+0xC8)`), making it a concrete interception point prior to a normal index lookup. This is a *new runtime behavior*, unlike the previous pure graphics-IO foundation.

## Guardrails

- `PADDING_SIZE=0x400000` unchanged.
- No on-disk EBOOT/PRX/CIP/GIM/ISO modifications.
- No newlib malloc; no PSP IO in render hooks.
- Original MIPS getter semantics preserved, including the delay slot.
- Checks original EBOOT's 4-instruction signature (installer checks the first 2).
- Checks native CIP/CPM magic, readiness flag, exact EU bounds, source validity and empty target; idempotent on repeated calls.
- Only `4661` -> `4007`, and only graphics index records; generalization will follow proof in PPSSPP.
- Image `thumbnail.gim` remains a separate renderer integration; outside this test.
- The `cardh.gim/cardm.gim/thumbnail.gim` external reader remains available with `GRAPHICS_IO=1`; it is **not yet connected to the native renderer**.

## How to build a behavioral test

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 PADDING_SIZE=0x400000 package
```

This build is *not* proven to work in PPSSPP yet: run it only on a disposable copy of your existing setup. It is an opt-in experimental hook, not the stable default. Look for `[TF1M] graphics RAM index alias install=0`, then for `RAM cardh donor record ...` and `RAM cardm donor record ...` when the corresponding graphical resources are used. An install error means no RAM alias; do not infer success merely from compilation. Capture the logs and screenshot in Deck Editor, rental, and duel scenes.

## Static testing

```sh
make graphics-test EBOOT_ORIGINAL=/path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf CIP_ORIGINAL_ZIP=/path/to/psp_resources.zip
make host-test
```

The link and runtime behavior cannot be asserted without PSPDEV and PPSSPP. In particular, whether every sidebar uses the `0x4E2E0` getter or a direct cache remains a runtime question. A missing name/description is not automatically explained by the image record and must be addressed separately.

## Tested here (29 October 2026)

- `make graphics-test EBOOT_ORIGINAL=... CIP_ORIGINAL_ZIP=...`: PASS, using verified source assets and ten original card archives.
- `bash tests/run_host_tests.sh`: PASS including all existing new-card overlay tests.
- `clang -target mipsel-unknown-linux-gnu` assembly verification: PASS (cross-assembler only, **not** PSP linking).
- Full `make host-test` wrapper: blocked by pre-existing missing `release/common_api_live_probe/BUILD.json`; the actual test script passes.
- PSPDEV PRX link and PPSSPP runtime: **not available in this environment**.

Only screenshot and PPSSPP logs can tell us whether this getter is in the sidebar path. If `graphics RAM index alias install=0` appears without a `RAM cardh` / `RAM cardm` message after visiting menus, the index getter may not be exercised for those views. Do not attribute empty sidebar text to graphic index failure without an additional trace.

---

## milestone4m-thumbnail-donor

# Milestone 4M — Thumbnail donor hook (EU ULES00600)

## Scope and baseline

This is an **experimental source build**, derived from Milestone 4L (user-confirmed functional in PPSSPP). Only thumbnail coordinate resolution is modified by the new flag `THUMBNAIL_DONOR=1`. The verified 4L `cardh`/`cardm` RAM index alias, CardInfo overlay, rental, password, six European languages, vanilla effects, and **PADDING_SIZE=0x400000** are preserved.

The current fallback uses Custom Dragon external ID 4661 and visual donor 4007 (native internal/atlas slot 1). No GIM files are required for this test. The external GIM reader remains groundwork only: it is **not** wired to the game's texture renderer.

## What changed

- New `src/tf1_thumbnail_alias.c` and `src/tf1_thumbnail_alias_bridge.S`, with a small header.
- Three opt-in `JAL` hooks, one each in EU `moddeck`, `modselect_card`, and `moddeck_swap`, placed at the unique call to each module's thumbnail atlas coordinate helper. Rather than replacing the card ID in CardInfo, the bridge substitutes a read-only, two-`uint16_t` descriptor `{4007, 1}` **only when descriptor[0] == 4661**. The native coordinate routine executes unchanged and returns to the original call site.
- Hook installation checks PRX-specific instruction signatures, module text bounds, same MIPS jump region, and the native original target. The loader applies an `R_MIPS_26` relocation to these JALs, so runtime signatures are based on `module_text_base + helper_offset`, **not the unrelocated file bytes**. Failed patch verification restores the correctly relocated native call.
- Loader polling is gated by CardInfo readiness and original ownership guard, and has bounded logging. Other cards do not receive a substituted descriptor.

Native original SHA-256 fingerprints:
- libdeck.prx: `ce86d254681028383e8f63f492f735cc84b74a9fb71d4b0436f317fc051aa7d6`
- libselect_card.prx: `677a7ef62dcf1b5805036e7a8ddeddc5feafa710be87240837e0c2a1fb07f64a`
- libdeck_swap.prx: `a1acb6c3ee3d8e683d96d54000e215970403c39820ce107433751ea8183cdb14`

## Build for PPSSPP

From this project's root, with Docker/PSPDEV set up:

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 PADDING_SIZE=0x400000 package
```

Artifact: `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx`. Back up the previously confirmed 4L PRX before replacing it. **Do not place the original EBOOT or PRXs in the game's plugin directory.** Do not modify ISO/CIP/GIM/EHP or original PRXs.

## PPSSPP verification checklist

1. Start the game; verify card 4661 is present and all large/medium artwork, CardInfo text and rental behavior from 4L still work.
2. In the Deck Editor, select 4661. Check whether the **small thumbnail** changes from the card back to the donor's thumbnail. Verify nearby vanilla thumbnails are unchanged.
3. In the rental screen, select 4661. Check whether the **small thumbnail** changes from Final Insect LV3 to the donor's. Confirm ability to rent.
4. Check deck editing, switching, full card Details, and duel remain stable. Do not assume every scene uses one of these three calls.
5. In the PPSSPP log, look for lines such as:
   `[TF1M] thumb atlas donor hook module=moddeck install=0 target=4661 donor=4007`
   and the equivalent `modselect_card` / `moddeck_swap` lines **when that module is loaded**. `install=0` confirms installation, **not** that the thumbnail render was reached.
6. If an installer logs a negative status, or thumbnails are unchanged, save the log and screenshot and return to the known-good 4L PRX. Negative statuses must not be treated as successful patches.

## Tests / limits

- `make thumbnail-test EBOOT_ORIGINAL=/path/to/TF1_EBOOT_ORIGINAL_VERIFIED.elf CIP_ORIGINAL_ZIP=/path/to/original_assets.zip` — passing original binary checksums, R_MIPS_26 relocations, helper/atlas site signatures, donor index and host installer tests.
- `make graphics-test EBOOT_ORIGINAL=... CIP_ORIGINAL_ZIP=...` — passing Milestone 4L RAM alias tests, unchanged in this release.
- Assembly of the two MIPS thunks checked with `clang --target=mipsel-unknown-linux-gnu` and inspected with `llvm-objdump -dr` (HI16/LO16 relocations present).
- Complete host regression shell script was attempted but exceeded available execution time; this release is **not** a runtime-validated PRX. PSPDEV and PPSSPP were unavailable here.

## Next step if this experiment works

Keep the proven descriptor mapping and replace the temporary donor sprite with the user's external `cards/<id>/thumbnail.gim`. That will require a separate path into the atlas renderer/cache, not merely a file reader.

---

## milestone4n-external-art-staging

# Milestone 4N — External artwork staging (NOT renderer injection)

## Confirmed stable base

This source is derived from Milestone 4M, confirmed in PPSSPP by the user: **the three visual appearances of card 4661 correctly use donor 4007**. The original 4L cardh/cardm RAM alias and 4M thumbnail hooks are intentionally unchanged. CardInfo, passwords, rental, all vanilla effects and the mandatory 4 MiB padding remain unchanged.

## What was newly implemented

- `tf1_graphics_native.c` converts a user-provided standard DXT1 `cardh.gim` (128x64) into the original 4096-byte game archive slot; it handles the original TF1 truncated GIM slot explicitly, not by assuming that all GIM files are 4096 bytes.
- The same module extracts 2048-byte raw DXT1 pixels from a 64x64 `cardm.gim`. **The game's cardm payload is not a GIM**; passing a complete GIM to the native read path would be wrong.
- The optional `EXTERNAL_GIM_PREFLIGHT=1` PSP worker loads `cards/4661/{cardh,cardm,thumbnail}.gim` through the existing bounded `sceIo` adapter, converts/stages large and medium assets in immutable static storage, and stores the thumbnail unmodified for a future atlas adapter. Missing or invalid assets cause no modification of the proven native donor mapping.
- All I/O is performed once from the existing worker, never from a render callback. No newlib malloc or extra PRX modules. The source organization is ready for additional custom IDs when the renderer adapter is implemented; this phase intentionally uses only verified card 4661.

**Important: The native renderer is NOT connected to the staged buffers in this version. 4N is NOT a playable custom-graphics replacement.** The 4M donor remains visible even if external GIM files are present. The requested full integration still needs proof of native buffer lifecycle and a separate atlas-thumbnail adapter. Do not test 4N for visible changes: none are expected.

## Paths

`ms0:/PSP/PLUGINS/TF1Effects/cards/4661/cardh.gim`
`ms0:/PSP/PLUGINS/TF1Effects/cards/4661/cardm.gim`
`ms0:/PSP/PLUGINS/TF1Effects/cards/4661/thumbnail.gim`

## PSP compile (optional only for validating GIM file I/O, not graphics display)

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 EXTERNAL_GIM_PREFLIGHT=1 PADDING_SIZE=0x400000 package
```

Staged records will appear in logs as `[TF1M] external art preflight card=4661 kind=0/1/2 status=...` and `staged mask=...`. These lines report successful data read/staging only and must not be confused with a texture actually displayed.

If no preflight is desired, omit `EXTERNAL_GIM_PREFLIGHT=1`, in which case the exact 4M rendering path is preserved.

## Evidence and limitations

- `make graphics-test EBOOT_ORIGINAL=... CIP_ORIGINAL_ZIP=...`: PASS, 10 original CIP/CPM indexes.
- `make thumbnail-test EBOOT_ORIGINAL=... CIP_ORIGINAL_ZIP=...`: PASS, three exact PRX callsites and donor descriptor.
- `make external-gim-test CIP_ORIGINAL_ZIP=...`: PASS, exact 4096/2048-byte native payload results against the user's original EU CIP/CPM.
- `cc -fsyntax-only` PSP preflight adapter with API declaration stub: PASS; this is **not** PSPDEV PRX compilation.
- Full host regression suite was attempted but did not complete within tool timeout; do not claim a complete pass.
- PSPDEV linking and PPSSPP runtime of 4N: NOT executed.

The 4M version remains the recommended playing/testing build until an external artwork integration can be validated in PPSSPP.

---

## milestone4o1-log-findings

# Analysis of received PPSSPP trace (29 October 2026)

- `graphics RAM index alias install=0`: original donor alias installed.
- `decode trace install=0 site=4DE58`: diagnostic call site installed.
- `modselect_card` and `moddeck` reported `install=0`, and after ~75–105 ms `install=-2` (signature check mismatch on later polling). Since the user confirmed visuals work, preserve code and investigate module lifecycle if needed.
- `native decode trace` occurred at 03:42:580 with ID=0xFA7 (4007), type=0x4D ('M', medium/CPM). The third native argument appeared as `0x0A3DA290`; not enough evidence to classify it as subindex.
- `UNIMPL fmt` is caused by using `%c`, which PPSSPP's sceKernelPrintf does not support. The 7 diagnostic specifiers also exceed its limited argument handling.
- This is proof that at least one 4007 medium-resource request reached the 4O hook, not proof the H path or the intended Custom Dragon request was uniquely identified. The donor 4007 and vanilla 4007 remain indistinguishable downstream.

The corrected logging code remains observe-only and does not display external GIM files.

---

## milestone4o2-recipes-thumbnail

# Milestone 4O.2 — Recipes thumbnail donor

## Why

User confirmed Custom Dragon 4661 visuals were correct in deck editor, rental and elsewhere on 4M/4O.1, except the Recipes viewer shows the blank card back. The 4M implementation covered only `moddeck`, `modselect_card` and `moddeck_swap`.

## Verification against original PRX

- Module: `gmodule/librecipe_viewer.prx` (runtime `modrecipe_viewer`)
- SHA-256: `cf3831ee9002dc6d5a56075fc5485af63747a8e5f9c1d8b8abe71ca9dead63d2`
- Unique card descriptor-to-atlas coordinate call: `+0x109C` to helper `+0x0ED8`; exact same five-word preamble and delay-slot signature as the previously verified three hooks.
- `R_MIPS_26` relocation exists at `+0x109C`.
- Wrapper `tf1_thumb_wrapper_deck_select` already tail-jumps to the helper computed as `$ra-0x1CC`, which also matches `+0x109C -> +0x0ED8` (RA `+0x10A4`).
- No new wrapper, no CardInfo changes and no texture buffer mutation.

## Changes

- Add one entry to `tf1_thumb_sites` and increase `TF1_THUMB_MODULE_COUNT` from 3 to 4.
- Keep `moddeck_swap` using its distinct wrapper and all other modules using the existing wrapper.
- Extend host and original-PRX validations to cover the fourth module.
- Preserve all existing 4M/4O.1 runtime functionality and `PADDING_SIZE=0x400000`.

## Test in PPSSPP

Compile with the same 4O.1 flags, including `THUMBNAIL_DONOR=1`. In Recipes, open an entry that previews Custom Dragon (4661). Its thumbnail should show the 4007 donor instead of the blank card back. Verify the deck editor and rental remain correct. Expected log: `[TF1M] thumb atlas donor hook module=modrecipe_viewer install=0 target=4661 donor=4007`.

This is a source-only update; it has not been tested in PPSSPP or PSPDEV here. The external GIM file-to-renderer binding remains unimplemented.

---

## milestone4o-native-decode-trace

# Milestone 4O — native decode call-site verification (instrumentation only)

## State

**No custom GIM is injected by 4O.** The baseline 4M picture/thumbnail donor hooks and 4N external GIM reader remain unchanged. 4O adds a disabled-by-default, bounded trace at the verified original **EBOOT+0x4DE58** call to **EBOOT+0x4E4FC**. The call is reached by the native resource reader `EBOOT+0x4DD24` when preparing some kinds of indexed resources. If this branch is not used for the custom card, the trace will not fire; this is a useful negative result, *not* proof that the hook failed.

Reason: a naive post-read `memcpy(out, staged_cardh, 4096)` is UNSAFE: `out` here is a native output object, not proven to be a 4096-byte byte array, and CIP/CPM may be processed in 2 KiB blocks. Rewriting the donor's backing archive would also affect vanilla ID 4007. We must identify the destination/ownership lifetime before substitution.

## Static findings grounded in exact EU EBOOT

- SHA-256: `3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5`.
- `+0x4DD50` moves requested resource ID from `a2` to `s4`; `+0x4DE54` places output object in `a0`; `+0x4DE58` invokes `+0x4E4FC`, with `a1=context` in its *unchanged* delay slot and `a2=resource subindex`.
- `+0x4DE58` uses ELF `R_MIPS_26` relocation. Runtime validation checks the relocated JAL, not its on-disk bytes, and checks surrounding instructions. The patched call, if enabled, is installed only once on a verified signature, with restoration on post-write failure.
- The wrapper preserves the caller return address, arguments, caller-saved registers (except that `v0` is used to tail-jump; native callee overwrites `v0`), and HI/LO. It calls an observation-only C helper then tail-jumps to the original EBOOT helper. No archive, output object, file, or CardInfo data are written by it.
- Output logs limited to eight events each for IDs 4007 and 4661: `native decode trace id=... type=H/M/? sub=... dest=... ctx=... ready=... index=...`. The 4L donor ID rewrite may mean only **4007** is observed.

## Build

Use the 4M flags **plus** `GRAPHICS_DECODE_TRACE=1`. Keep `EXTERNAL_GIM_PREFLIGHT=1` only if you also want to check on-disk GIM file reads. `PADDING_SIZE=0x400000` remains mandatory.

```
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DECODE_TRACE=1 PADDING_SIZE=0x400000 package
```

When tracing is disabled, the new hook is not even linked into the PRX. The updated package target copies any supplied `cards/<numeric-id>/{cardh,cardm,thumbnail}.gim` files alongside the PRX; it does not attempt to render them yet.

## PPSSPP diagnostics (optional: only when ready)

1. Back up the currently verified 4M PRX before swapping it.
2. Open Deck Editor, select 4661, open Details; visit rental and select 4661. Verify donor pictures remain intact.
3. Look for `[TF1M] decode trace install=0 site=4DE58 mode=observe-only` and `native decode trace` messages (type/subindex/dest), together with external-art preflight status.
4. Report whether `native decode trace` shows 4661 or 4007, and H/M; absence is also informative. If installation fails, report the negative error code. No replacement of the donor by external GIM is expected.

## Tests performed in this environment

- Original EBOOT SHA-256, exact seven surrounding opcode checks and native R_MIPS_26 relocation: PASS.
- `tf1_decode_trace_validate` host C guards: PASS.
- MIPS assembler and relocation checks for the wrapper: PASS using Clang/LLVM mipsel target (`-fno-pic -mno-abicalls -G0`), **not a PSPDEV full PRX link**.
- 4M thumbnail checks: PASS.
- 4L graphics/CIP checks: PASS (10 original indices).
- 4N native high/medium payload conversion: PASS.
- PSPDEV full PRX build / PPSSPP test: NOT executed.

## Next engineering gate

Prove the lifetime and layout of the native output object for the high/medium path, and how the caller identifies the original card ID after donor aliasing. Only then substitute external buffers safely, ideally by providing a per-card source independently of donor 4007. A separate solution will be required for `cis_all.gim` thumbnail atlas coordinates.

## 4O.1 — PPSSPP logging compatibility

The 4O PPSSPP log (2026-10-29) confirmed native decoder interception for donor ID 4007 and CPM (M), but `sceKernelPrintf` reported `UNIMPL fmt`: the single diagnostic used unsupported `%c` and too many arguments. 4O.1 changes **only** its logging into two calls using supported `%s` and `%08X`. The previous `sub` field was mislabeled: the observed raw value `0x0A3DA290` is a native `a2` argument, not proven to be a numeric subindex. The logging name is now `arg6`. There are no new texture writes, no GIM injection and no changes to the 4M donor hooks.

To extract the new traces:

```sh
grep -E '\[TF1M\].*(decode trace|thumb atlas donor hook)' ppsspp-debug.log > tf1m_decode_trace.txt
```

The earlier `install=-2` thumbnail messages after successful `install=0` are not explained by the existing filtered log. They indicate a subsequent signature mismatch; do not interpret them as a successful reinstall or as proof of an actual crash. Inspect module lifecycle separately before changing the working thumbnail hooks.

---

## milestone4q-external-gim-native-ram

# TF1Effects Milestone 4Q — Native in-memory GIM records (experimental)

## What changed relative to the confirmed-working 4O.2

4P/4P.1 attempted to swap the argument at `EBOOT+0x4DE58` but no custom art
was seen during testing. The majority of the donor's on-disc resource path can
be scheduled through `EBOOT+0x4E14C` and will not necessarily visit that JAL.
The 4P argument-swapping hook is deliberately **not included** in this 4Q
source. It is based on the user's confirmed working 4O.2.

4Q instead reuses the existing original 4L interception of the archive index
getter `EBOOT+0x4E2E0` and the existing 4O2 image-request ID hook. For the
verified EU ULES00600 EBOOT, original instructions show that a nonzero
archive record first word (without bit 31) and second word >=17 select the
**already-resident payload** branch: no asynchronous disk read is scheduled.

When a complete external GIM has been validated and staged, 4Q places an
in-memory record only at ID 4661 in the corresponding RAM archive index:

- `record[0] = 1` (nonzero, no disk-sector high bit)
- `record[1] = (uint32_t) staged_payload_ptr` (32-bit aligned memory pointer)

The original 4007 record is NEVER changed. The existing donor fallback is
preserved when a GIM is absent/invalid or an unknown original record exists.
Before the real archive lookup, the image ID hook keeps 4661 (instead of
rewriting to 4007) only when its matching asset is ready.

The source data passed through the native game's existing decoder:
- **High:** the whole 4224-byte validated PSP GIM. The original on-disc cardh
  slot was truncated to 4096 bytes, but the complete external 128-byte trailer
  is retained for in-memory native decoding.
- **Medium:** 2048-byte raw DXT1 payload extracted from the validated 2176-byte
  one-frame PSP GIM, matching the original medium slot.
- **Thumbnail:** **unchanged**. The proven 4O.2 donor thumbnail hook continues
  to operate in Deck Editor, Rental, Deck Swap, and Recipes.

## Build

Start from an extracted source ZIP, within the project directory:

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 \
  IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 \
  EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 GRAPHICS_DECODE_TRACE=1 \
  PADDING_SIZE=0x400000 package
```

The project ZIP includes the *two GIMs supplied by the user* in
`cards/4661/`. The `make package` target copies them, separately from the PRX,
into `release/PSP/PLUGINS/TF1Effects/cards/4661/`.

In PPSSPP, install under:

```
ms0:/PSP/PLUGINS/TF1Effects/TF1Effects.prx
ms0:/PSP/PLUGINS/TF1Effects/cards/4661/cardh.gim
ms0:/PSP/PLUGINS/TF1Effects/cards/4661/cardm.gim
```

## Logs / testing

Expected once-per-archive records, if the new source path is reached:

```
[TF1M] external art preflight card=4661 kind=0 status=0 bytes=4224
[TF1M] external art preflight card=4661 kind=1 status=0 bytes=2176
[TF1M] external art staged mask=3 ...
[TF1M] direct cardh RAM 4661 source installed
[TF1M] direct cardm RAM 4661 source installed
```

If a direct-record line appears, the game's index has been modified; this
**does not alone prove the final texture rendered correctly**. Check visually.
For runtime issues, restore the confirmed-working 4O.2 PRX immediately.

## Verification and limitations

PASS: original EBOOT SHA-256 and 12 precise instructions on both relevant
branches, RAM record tests including 4007 immutability, custom ID selection
with per-kind fallback, 4 thumbnail callsite signatures, 10 original archive
index checks, original native GIM conversion tests, PSP-facing C syntax checks.

This is still an **experimental** integration. PSPDEV compilation and actual
PPSSPP display have not been performed in this execution environment.
No ISO, EBOOT, original PRX/CIP/GIM or game save is modified. The required
`PADDING_SIZE=0x400000` remains enabled. Vanilla card effects are unaffected.

---

## milestone4r-thumbnail-atlas

# Milestone 4R — thumbnail atlas research and asset authoring

**Status: generator and validation COMPLETE; native runtime atlas replacement NOT YET CONNECTED.**
The confirmed 4Q renderer and 4O.2 thumbnail donor hooks remain unchanged in this source. Do not treat a staged `thumbnail.gim` as proof that its pixels are on screen.

## Verified format and dimensions (ULES00600)

The original `cis_all.gim` (SHA-256 `fe4876a2313270573f22de9573f837cb2b28a37f8c1e5c428af00ee322db5eef`) is 1,842,416 bytes, INDEX8 with PSP 16x8 swizzle, seven 512x512 frames and an independent RGBA8888 256-color palette per frame. `libdeck.prx` uses a 23 x 17 grid of 22 x 30 pixel thumbnails. Frames contain 391 slots each.

A verified unused position is frame index 6, slot index 390; global atlas index **2736**, coordinate `(484,480)`. This slot's 660 pixels are all palette index 0. Custom Dragon can be redirected to this slot only **after** the renderer has received the modified atlas; otherwise it would display a blank thumbnail.

The standalone on-disk resource contract is **22 x 30 RGBA8888 unswizzled GIM**, not 512 x 512, and the optional preflight rejects incorrectly sized files.

## Generate from PNG

Install Pillow (`python3 -m pip install Pillow`) if needed, then:

```sh
python3 tools/thumbnail_atlas.py --png /path/to/thumbnail.png --out-gim cards/4661/thumbnail.gim
```

The PNG must be exactly **22 x 30** pixels, with no extra card border. The generated standalone GIM is 2,784 bytes, matching the GIM Studio 1.3 parser.

## Surgical atlas test, without modifying game files

Given the original atlas provided by the user:

```sh
python3 tools/thumbnail_atlas.py --gim cards/4661/thumbnail.gim --atlas /path/to/original/cis_all.gim --out-atlas /tmp/cis_all_custom_4661.gim
```

This edits at most 660 bytes of the entire atlas, in the reserved unused tile on frame 6. Colors are mapped onto the original palette for frame 6 **without changing that palette**, so unrelated thumbnails are byte-identical. The original input is never overwritten. This output is a tool/test artifact only; simply putting it in `cards/4661/` does not cause the game to load it.

The demo `thumbnail.gim` in this source was generated by downscaling the user's `cardm.gim` for testing. You may replace it with a better 22x30 image.

## Native integration next

To complete runtime display, intercept the native loading of `cis_all.gim`, apply the same 660-pixel transformation **in a private RAM atlas copy** before upload to GU, and redirect the verified thumbnail coordinate hook for **only** custom card 4661 to index 2736. We must establish the original atlas's allocated texture address and lifecycle in all four scene modules before enabling this path. Do not modify any ISO, EBOOT, original PRX or GIM files. Do not compromise the 4Q cardh/cardm path. Padding must stay 0x400000.

The original atlas file is deliberately NOT distributed in this ZIP.

---

## milestone4s1-compile-fix

# TF1Effects 4S.1 — compilation fix for safe 4Q-compatible fallback

This repairs a missing unconditional `if (status==0)` in
`src/tf1_thumbnail_alias.c` that made `THUMB_DIRECT_GIM=0` fail with
`else without a previous if` and undeclared variables. The change does
not claim to repair the experimental direct thumbnail rendering.

## Recommended safe build

From this project directory, **clean first** to avoid reusing object
files compiled with `THUMB_DIRECT_GIM=1`:

```sh
make clean && make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=0 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

- This keeps the **4Q-confirmed `cardh.gim` and `cardm.gim`** path and
  the **4007 donor thumbnail** path.
- `thumbnail.gim` is optional and not used for rendering in this build.
- Do NOT enable `THUMB_DIRECT_GIM=1` to fix the compilation issue: the
  user observed graphic corruption of both `cardh` and `cardm` with 4S.
- Retain the known-good 4Q PRX as rollback.

## Verification

- The changed `tf1_thumbnail_alias.c` passes host syntax checking under
  both `-DTF1_THUMBNAIL_DONOR` and
  `-DTF1_THUMBNAIL_DONOR -DTF1_THUMB_DIRECT_GIM`.
- Host regression tests of the donor hook and thumbnail format passed.
- A full PSPDEV package build and actual PPSSPP rendering have not
  been run in this environment. The direct thumbnail hook remains unsafe.

---

## milestone4s-direct-thumbnail-gim

# Milestone 4S — Direct external thumbnail GIM (EXPERIMENTAL)

**This version bypasses atlas lookup for custom thumbnails. It does not patch, synthesize, or distribute cis_all.gim.** The 4Q runtime-direct cardh/cardm path is intentionally retained without logic changes.

## Native ABI confirmed against original ULES00600

All four relevant scene PRXs call the same libehsys export, NID `0x1673F2B1`, at EBOOT text+`0x30D34`. That native function takes a command/context argument, **a pointer to the complete in-memory GIM**, and a frame index. It parses the GIM and binds native texture data. This is the missing hook that permits an **independent texture** instead of atlas surgery.

| Native scene | Coordinate JAL | Texture-binding JAL | Original imported stub |
|---|---:|---:|---:|
| moddeck | `0x123D8` | `0x123FC` | `0x1BC7C` |
| modselect_card | `0x01BE0` | `0x01C04` | `0x141D4` |
| moddeck_swap | `0x0F4EC` | `0x0F510` | `0x12D94` |
| modrecipe_viewer | `0x0109C` | `0x010C0` | `0x07CDC` |

Only **custom card ID 4661** is routed differently. In the custom path:

1. The existing preflight reads `ms0:/PSP/PLUGINS/TF1Effects/cards/4661/thumbnail.gim` once from the worker.
2. Strict GIM validation accepts **22×30 RGBA8888, one-frame, unswizzled**.
3. The image is padded to **32×32** inside the PRX's own static memory (transparent right/bottom), ensuring power-of-two texture dimensions. Its visible sprite rectangle remains 22×30. Nothing is inserted into cis_all.
4. The original coordinate helper is bypassed for this ID, and frame/U/V are set to zero.
5. The texture binding call is redirected so native libehsys reads the **private padded GIM**, not the scene atlas. The scene's existing draw commands, alpha/color, positioning and clipping continue to be used.
6. Missing/invalid GIM or failed hook validation leaves the proven donor 4007 fallback intact.

**No file I/O in drawing hooks; no modifications to card DB identity, original GIM/CIP/PRX/EBOOT or ISO.** The patch validates **both** call sites before changing either and restores both if post-patch verification fails. Runtime addresses come from the scene module loader; no hardcoded scene bases. Each dynamically loaded module receives its own matched pair of hooks.

## Build

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

`GRAPHICS_DECODE_TRACE=1` can be added if further debugging of high/medium art is needed; not required for thumbnails.

## Install and test

Keep the 4Q working PRX as backup. Install the new 4S PRX and copy the separate `cards/4661/thumbnail.gim` to the **same memory stick directory** containing `cardh.gim` and `cardm.gim`:

`ms0:/PSP/PLUGINS/TF1Effects/cards/4661/thumbnail.gim`

The provided demo thumbnail is produced from the user's `cardm.gim` and can be replaced with any properly generated 22×30 image using:

```sh
python3 tools/thumbnail_gim.py --png /path/to/22x30.png --out-gim cards/4661/thumbnail.gim
```

The script's old `--atlas` option is not needed or used by 4S. The renderer expects only `thumbnail.gim`.

Close/restart PPSSPP after copying. Test Deck Editor, selection/rental, Deck Swap, and Recipes; the large and medium custom art must still work. Look for:

- `external art preflight card=4661 kind=2 status=0 bytes=2784`
- `external art staged mask=7`
- `thumb direct GIM module=moddeck install=0 target=4661`, and equivalent logs for the other scene modules when loaded

On error or missing thumbnails, fallback to 4007 is expected; the high/medium artwork must continue to work.

## Verification status

- **PASS**: original EBOOT export table maps libehsys NID `0x1673F2B1` to EBOOT+`0x30D34`.
- **PASS**: four original scene PRXs, relocated-JAL targets, adjacent instructions and NID import mappings.
- **PASS**: pure C GIM conversion 22×30→32×32 and padded-row integrity, malformed-input rejection.
- **PASS**: guarded coordinate and native texture-call patch-planning tests.
- **PASS**: MIPS wrapper assembled for `mipsel-none-elf`, both direct and original donor modes.
- **PASS**: existing 4Q/direct-GIM, thumbnail, and external cardh/cardm tests on original EU binaries.
- **NOT RUN**: full PSPDEV build and PPSSPP visual runtime, unavailable in this environment. This is a **playable experiment, not yet a user-verified milestone**. If it fails, revert only the PRX to 4Q and keep the external GIMs on disk.

Padding **`PADDING_SIZE=0x400000` is mandatory**.

---

## milestone4t-dxt1-thumbnail

# TF1Effects — Milestone 4T: independent DXT1 thumbnail (EXPERIMENTAL)

## User-observed regression and change

4Q is the confirmed-good runtime base. 4S changed the source of textures via
scene-local native libehsys bind hooks; the user observed severe GPU corruption
of both cardh/cardm when direct thumbnails were enabled. 4S.1 disabled those
hooks and restored normal graphics. This 4T experiment retains the hook sites
but removes the **RGBA8888 -> 32x32** runtime conversion. Instead it loads a
**single-frame canonical 32x32 DXT1 GIM (640 bytes)**, matching the proven
cardh/cardm native texture compression. The source image remains **22x30** and
is padded to 32x32 by the offline PNG converter, not the plugin or an atlas.

The PRX retains the game's native 4Q high/medium artwork path, uses independent
GIM memory, and aligns all external artwork buffers explicitly to 16 bytes.
The original seven-frame cis_all.gim and its RAM image are never modified.
On a missing/invalid thumbnail, the existing 4007 fallback applies.

## Install

**Required:** use the thumbnail.gim bundled in this archive (640 bytes); the
old 4S 22x30 RGBA8888 thumbnail.gim (2784 bytes) is deliberately rejected.
Copy thumbnail.gim to the same `PSP/PLUGINS/TF1Effects/cards/4661/` folder as
cardh.gim and cardm.gim. The other GIMs are unchanged.

Build from this directory (run one full clean build; keep PADDING_SIZE):

```sh
make clean && make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

For another thumbnail, use a 22x30 PNG (Pillow required):

```sh
python3 tools/thumbnail_gim.py --png /path/to/thumbnail.png --out-gim cards/4661/thumbnail.gim
```

## PPSSPP validation

- Close PPSSPP fully before installing the rebuilt PRX and replacing the GIM.
- Check the 4661 high and medium cards first, then the thumbnail in Deck,
  Rent, Deck Swap and Recipes.
- Expected log: `external art preflight card=4661 kind=2 status=0 bytes=640`
  and `external art staged mask=7`.
- If any corruption returns, restore the **4Q** PRX or compile the included
  project with `THUMB_DIRECT_GIM=0`; do **not** overwrite the original assets.

## Verification status

- PASS: native GIM validation, 640-byte copy/strict error handling, call-site
  signatures on all 4 original scene modules, original EBOOT NID mapping.
- PASS: donor fallback test and safe-format metadata consistency.
- NOT VERIFIED: full PSPDEV linking and live PPSSPP rendering. This is a new
  hypothesis-based graphics fix, not a confirmed working milestone. If direct
  substitution itself causes GPU state corruption, we must isolate/restore
  the native renderer state instead of further changing the picture data.

---

## milestone4u-hook-persistence

# TF1Effects 4U — Persisted thumbnail hook pair + diagnostics (EXPERIMENTAL)

4T logs: cardh, cardm, thumbnail all staged (mask=7), modselect_card hook
reports install=0 and then install=-2. The 4T periodic module scan clears
its `g_tf1_thumb_bind_mask` on that -2, leaving the custom coordinate and
GIM bind wrappers in donor mode even though the GIM was loaded.

4U first checks the **two exact patched JAL instructions** (coordinate
helper + GIM binder). If both still match our wrappers and module base,
maintain the enabled mask; if either differs, fail closed to donor. Never
write a partial pair. For new modules both original signature checks remain
mandatory. The build also counts custom-ID entries into both wrappers
without printing from the rendering callback. The background worker reports
`[TF1M] thumb direct hits coord=... bind=... mask=... gim=...` up to 12 times,
and when failing prints actual/expected JAL words (`thumb pair ...`).

Build clean with the same 4T flags, including THUMB_DIRECT_GIM=1 and
PADDING_SIZE=0x400000:

```sh
make clean && make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```
 Use the 640-byte 32x32 DXT1 thumbnail.gim. No atlas
modification, no GIM changes, no regression to cardh/cardm.

The hook-status diagnosis is grounded in PPSSPP logs; appearance of a custom
thumbnail remains UNVERIFIED until the user tests live. If cardh/cardm break,
restore the confirmed 4S.1 build with THUMB_DIRECT_GIM=0.

Log filter for one test after full reboot (tail 100):
```sh
grep -E '\[TF1M\].*(external art preflight|thumb direct|thumb pair)' "$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log" | tail -n 100 > ./tf1m_thumb_4u.txt
```

---

## milestone4v-thumbnail-request-context

# Milestone 4V — per-request thumbnail texture handoff (experimental)

## Root cause grounded in 4U logs and original libselect_card.prx

`coord=12 bind=0 mask=2 gim=092808F0` shows coordinate wrapper received ID 4661.
`bind=0` did NOT show that the texture binder had never run: the old
binder counted hits only if `lhu 0(s2)==4661`. In the original
`modselect_card` at 0x1BD4, **a3 is set from t1**, and the caller preserved
**s2 from the outer function's a3** at 0x1BC8. The original card descriptor
is not guaranteed at 0(s2), so the custom branch could never fire.

## Change

Coordinate hook resets a per-module one-shot marker on every invocation and
sets it only when it receives 4661, module mask is enabled and the native GIM
pointer is ready. Binder at call_off + 0x24 consumes that marker, substitutes
only a1 (GIM) and a2 (frame 0), then tail-calls the original relocated import.
The request marker is cleared BEFORE the binder returns and is module-scoped;
ordinary cards always use the original atlas. No GIM/CIP/CPM changes.

The previous 4U DXT1 32x32 thumbnail native GIM and 4Q cardh/cardm routines
remain unchanged. `PADDING_SIZE=0x400000` remains mandatory.

## Diagnostics

`thumb direct hits coord=N bind=M bindall=T mask=X gim=...`:
- coord: 4661 coordinate requests;
- bind: times custom GIM was actually selected;
- bindall: all visits to patched texture-binding calls;
- mask: installed module bitmask;
- gim: pointer to validated thumbnail GIM.

The only runtime confirmation is a full PPSSPP test. The source and assembly
are not a substitute. Keep the user's confirmed 4S.1 `THUMB_DIRECT_GIM=0`
PRX as fallback if the 4V produces a graphical regression.

Build:

```sh
make clean && make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_NEW_CARD_DONOR=1 IMAGE_PROBE=1 GRAPHICS_RAM_ALIAS=1 GRAPHICS_IO=1 THUMBNAIL_DONOR=1 THUMB_DIRECT_GIM=1 EXTERNAL_GIM_PREFLIGHT=1 GRAPHICS_DIRECT_GIM=1 PADDING_SIZE=0x400000 package
```

---

## new-cards-implementation-status

# TF1Effects — New Cards: milestone 1 (2026-10-28)

## Baseline

Derived from user's `TF1Effects_v0.4` recovered from the file library.  This
is intentionally separate from any later changes the user may have made. No
original Tag Force files, EHP, CIP, or GIM files were modified.

## What was added

- `include/tf1_new_card.h`: one authoring descriptor (`Tf1NewCard`): Card ID,
  properties, name/description, all 34 persistent Genre tags, optional
  `Tf1Effect` callbacks, Fusion and Ritual recipe arrays, and 3 embedded GIMs.
- `src/tf1_new_card.c`: validated custom lookup, image / Fusion / Ritual
  resolvers, `CARD_Prop`/Ritual binary packers; missing IDs return NULL.
- Integration with pre-existing effect registration: `TF1_CARD_FLAG_NEW_CARD`
  permits a normal monster with zero effect callbacks. Existing vanilla
  overrides continue to require effects. Legacy card builds are unchanged.
- `tools/prepare_new_card_list.py` and `ACTIVE_NEW_CARD_IDS`: strict opt-in.
- `tools/embed_new_card_gim.py`: generator to embed 3 GIMs into the PRX at
  compilation, with no runtime dependency on sidecar files or modification of
  game content. Header-only GIM validation is NOT render validation.
- `src/new_cards/card_4661.c`: a complete authoring *example*. The generated
  image header currently contains three copies of one user-provided 4,224-byte
  GIM strictly as a placeholder to test compilation. This is not correct
  per-size original artwork and needs user images before PSP testing.
- `tests/test_new_card.c` and fixture: packer, lookup, flags, invalid input,
  Fusion/Ritual validation and effectless registration.

## Verified

- `make prepare-metadata ACTIVE_NEW_CARD_IDS=4661`: PASS.
- Host C syntax with `TF1_ENABLE_NEW_CARDS` for registry, candidate registry,
  new registry and sample card: PASS.
- `make host-test`: PASS, including new-card tests and preexisting test suite.
- 34 persistent Genre categories defined as bits 1..34: confirmed.

## NOT implemented or proven

- No native EBOOT database hook, deck enumeration/save hook, three image hook,
  or Fusion/Ritual native recipe hook. Therefore new ID 4661 is NOT yet
  discoverable or playable inside the game.
- No PSPDEV Docker environment was available, so no newly built PRX was
  generated or tested on PPSSPP. Native image compatibility also unproven.
- Do not install the example card as a playable-card release; it is a source
  and registry validation milestone.

## Next bounded implementation

1. Guarded hooks on ORIGINAL EU EBOOT image resolution (high+medium), and on
   atlas/tile selection in `libdeck`/`libselect_card`, with strict vanilla
   fallback; no disk file mutations.
2. Guarded EBOOT data lookup and deck/card enumeration to expose ID 4661.
3. Verify save/reload, duel, fallback on PPSSPP (separate verified statuses).
4. Hook native Fusion/Ritual recipe resolution while preserving vanilla.

See `docs/NEW_CARDS_RUNTIME_ROADMAP.md` for offsets and research references.

---

