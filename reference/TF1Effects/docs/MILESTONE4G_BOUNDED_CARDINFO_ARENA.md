# Milestone 4G — bounded CardInfo arena (PSPModBase, no ISO changes)

## Source-level root cause

Captured PPSSPP memory map (`res.txt`) at the Deck Editor loading loop:

- `ELF/TF1Effects`: `0x08E3C400..0x0926C500` = `0x00430100` bytes (4.19 MiB).
- `heap_block`: `0x09F5D000..0x0DC2FC00` = `0x03CD2C00` bytes (60.82 MiB).
- Largest adjacent free interval: `0x0932CA00..0x09F5D000` = `0x00C30600` bytes (12.19 MiB).
- Next game module requests `0x00DCF200` bytes (13.81 MiB), returns `800200D9`.

The 4F CardInfo runtime implementation used eight `malloc()` calls. In PSPDEV's
`pspsdk/src/libcglue/glue.c`, the first newlib `_sbrk` invocation defaults to
`sceKernelMaxFreeMemSize()` minus 512 KiB unless `sce_newlib_heap_kb_size`
is provided. It allocates this whole amount with the name `heap_block`,
regardless of the much smaller immediate `malloc` request. This matches the
observed 60.82 MiB block and explains why removing PRX padding was ineffective:
the default heap can grow into the newly freed space. The presence of the
block in a failing run does not prove causation by itself; the PSPDEV behavior
and the plugin's only explicit malloc path strongly support this diagnosis.

Source: https://github.com/pspdev/pspsdk/blob/master/src/libcglue/glue.c

## Changes

- The PSP runtime overlay now uses **one** exact-sized kernel memory block:
  `sceKernelAllocPartitionMemory(PSP_MEMORY_PARTITION_USER, "TF1CardInfo",
  PSP_SMEM_Low, required_bytes, NULL)`, and `sceKernelGetBlockHeadAddr`.
- All eight copies use a four-byte-aligned slice of the same block. The old
  `CARD_Name`, `CARD_Desc`, `CARD_IntID`, etc. remain untouched in memory and
  on disk. New map entry `4661 -> 2480` is published last as before.
- `tf1_db_overlay_free` releases the **single PSP block** via its UID if a
  build step fails. The host-test implementation still uses ordinary malloc,
  but the native object has **no reference to malloc, free, or _sbrk**.
- The 4 MiB padding is intentionally left at its previous default and the
  fake ownership guard from 4F is preserved. All six original locales remain
  recognized. The log prints PSP arena byte count and UID after success.
- No live PPSSPP test or full PSPDEV link is claimed for this package.

## Test commands

```
make clean && make PADDING_SIZE=0x400000 ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the packaged `TF1Effects.prx`, **restart the game without save states**,
then verify:

1. `[TF1M] card DB RAM overlay result=0 id=4661 pwd=22222222`.
2. `[TF1M] card DB PSP arena bytes=<around 1 MiB> uid=<positive UID>`.
3. The PPSSPP kernel block `heap_block` of ~60 MiB **does not appear** during
   database installation. A **small** `TF1CardInfo` allocation should appear.
4. Deck Editor opens without `SCE_KERNEL_ERROR_MEMBLOCK_ALLOC_FAILED`.

The last two requirements can only be confirmed in PPSSPP. If the loader still
fails, inspect its memory map and verify the **exact installed PRX**, including
an explicit fresh install path, because the previous reduced-padding run still
showed a 4.19 MiB PRX.

## Known missing features

A new CardInfo entry and password recognition are **not** the same as ownership,
Deck Editor miniatures or card rental. Custom rental and save support remain
separate unverified tasks. Keep a backup of the save.
