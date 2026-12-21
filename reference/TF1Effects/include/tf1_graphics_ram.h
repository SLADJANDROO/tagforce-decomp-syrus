#ifndef TF1_GRAPHICS_RAM_H
#define TF1_GRAPHICS_RAM_H
#include <stdint.h>

/* EU original EBOOT: native CIP index base getter. The first 8 bytes
 * are replaced ONLY if the original signature matches byte-for-byte.
 * All addresses are relative to the modehsys text base.
 */
#define TF1_RAM_INDEX_GETTER_OFFSET 0x0004E2E0u
#define TF1_RAM_INDEX_GETTER_WORD0 0x8C8200C8u
#define TF1_RAM_INDEX_GETTER_WORD1 0x00441021u
#define TF1_RAM_INDEX_GETTER_WORD2 0x03E00008u
#define TF1_RAM_INDEX_GETTER_WORD3 0x244200ACu

/* Caller guarantees a valid game archive context (the native getter itself
 * dereferences context+0xC8). Returns: 1 aliased, 0 absent/not-ready/already,
 * <0 unexpected archive metadata. Runs in place; no allocation or PSP IO.
 */
int tf1_graphics_alias_context(void *context, uint16_t custom_id,
                               uint16_t donor_id);

/* Direct RAM source record for the native inline-image path (experimental).
 * Only updates ID 4661, never the 4007 donor record. The caller must supply
 * a ready, validated Tf1ExternalArt; returns 1 published, 0 unchanged, <0
 * incompatible metadata. */
struct Tf1ExternalArt;
int tf1_graphics_publish_direct_context(void *context, uint16_t custom_id,
                                         uint16_t donor_id,
                                         const struct Tf1ExternalArt *art);

/* C entry point from the MIPS hook, opt-in graphics experiment only. */
void tf1_graphics_ram_on_lookup(void *context);
#endif
