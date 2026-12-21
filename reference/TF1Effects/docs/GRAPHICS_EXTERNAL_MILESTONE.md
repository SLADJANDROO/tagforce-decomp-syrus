# External artwork groundwork — static milestone (not a PPSSPP graphics fix)

## User-approved architecture

- Single executable `TF1Effects.prx`; graphical assets are external in
  `ms0:/PSP/PLUGINS/TF1Effects/cards/<card_id>/`.
- Three independent GIM files: `cardh.gim`, `cardm.gim`, `thumbnail.gim`.
- Native card ID, names, descriptions, ownership, effects and restrictions
  remain independent from any donor texture.
- Runtime fallback: 4661 -> 4007 for artwork **only** until the external
  texture-loading hooks are operational; no original game files are edited.
- `PADDING_SIZE=0x400000` remains in place, independently of asset size.

## What is implemented

- Pure, isolated, host-testable PSP file-path and GIM header validation
  `src/tf1_graphics.c`; a PSP IO adapter in `src/tf1_graphics_psp.c`.
- File reads use a caller-owned bounded buffer. Never allocate by newlib
  malloc in game image/DB paths. Avoid disk I/O in per-frame callbacks.
- Pure archive-index alias helper works on a provided **writable copy** of
  an original-format CIP/CPM index. Uses `0x30 + (id-4007)*8` with source
  and destination signature checks; repeated/already-patched entries fail.
- `tests/test_tf1_graphics.c` checks path validation, GIM validation and
  CIP/CPM donor alias with the original-record layout.
- `tests/test_original_cip_alias.py` independently audits ten genuine
  image-pack headers (5 locales x H/M) from the supplied source ZIP.

## What is NOT implemented or proven

- Identifying precisely where the asynchronous native loaders keep their
  CIP/CPM indices **in writable RAM**, their lifetime and owning thread.
- A safe runtime hook that makes all three quick sidebars use the donor or
  external image without affecting the original CardInfo ID.
- Feeding a standalone GIM byte buffer into a native renderer, its required
  pixel format/surface memory and reference ownership.
- The `cis_all.gim` thumbnail path (different from high/medium archives).
- Testing the graphical result in PPSSPP and six-locale runtime behavior.

Do not mark the quick-sidebar issue resolved until it is demonstrated in
Deck Editor, rental and duel in PPSSPP. The fallback must preserve name,
text and effects for card 4661.

## Check commands

```sh
make graphics-test
make graphics-test CIP_ORIGINAL_ZIP=/path/to/My-PSP-Project.zip
```

Optional PSP compilation of the file reader (unused until hooked):
`make GRAPHICS_IO=1 ...`; note that this also needs a working PSPDEV toolchain.
