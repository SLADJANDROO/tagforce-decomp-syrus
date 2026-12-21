# Milestone 4J: native status limit and graphics audit

## Runtime report

4I: card 4661 appears at rental and can be rented, but Deck Editor marks it banned/0 copies. Thumbnail resolves to Ultimate Insect LV3; donor graphic may show Blue-Eyes White Dragon, and large artwork/details fail in side panels. No PPSSPP execution is possible in this environment.

## Deterministic diagnosis and fix: deck limit

Verified against original EU `TF1_EBOOT_ORIGINAL_VERIFIED.elf`:

* `+0x39E3C`: lookup pointer to per-card 4-byte status record.
* `+0x3A43C`: `jal +0x39E3C`, `lbu v0,2(v0)` then `andi v0,3`; returns 3 only if status pointer is NULL.
* `+0x3A3DC`: setter preserves all but lower two bits of record byte +2; writes 0..3.
* `+0x3A468`: loops through IDs 4007..6957, applies 3 using the setter, then applies 83 entries from EBOOT+0x6F080.
* The 83 entries at EBOOT+0x6F080 do not contain ID 4661.

4H/4I hook returns a custom 4-byte record for 4661, initially all zero. The original initializer can run before the hook and therefore never touches this record. Initializing the record to `0x00030000` makes byte +2 equal 3, preserving the password-unlock bit in byte +0. No patching of limitlist resources, EBOOT instructions, or other cards.

## Graphics: not implemented in 4J

1. `TF1_IMAGE_NEW_CARD_DONOR_ID 4007` maps 4661 to Blue-Eyes in the EBOOT probe. It is a fallback, not the new card's art.
2. `libdeck.prx` and `libselect_card.prx` reference a separately decoded `cis_all.gim` seven-frame atlas. No atlas extension or substitution exists in TF1Effects.
3. The embedded `src/new_cards/generated/card_4661_images.h` defines high/medium/thumbnail, but the three arrays are identical 4,224-byte GIM placeholders and are not consumed by the renderer.
4. The native EBOOT references `card/cardm_e.cip` and `card/cardh_e.cip`. TF1 `cardm` is raw 64x64 DXT1, `cardh` is 128x64 DXT1 GIM; an arbitrary 4,224-byte PSP GIM buffer is not a drop-in replacement for both.
5. This build does not attempt to hook unsupported graphics ABI or alter loaded graphics memory. Need a resource-specific in-RAM loader bridge that preserves format, pointers, allocation ownership, and module reload lifecycle, with capacity checks. No ISO mutation.

## Validation

Run `python3 tests/test_4j_card_limit_static.py` to check the source and optionally `python3 tests/test_4j_card_limit_static.py /path/to/original/EBOOT.elf` to verify the exact MIPS instruction signature and embedded ban list. In-game test is required for the Deck Editor limit.
