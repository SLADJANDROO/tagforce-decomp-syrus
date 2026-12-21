#include "tf1_graphics_ram.h"
#include "tf1_graphics.h"
#include "tf1_graphics_external.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif
#include <string.h>
#ifdef TF1_GRAPHICS_RAM_ALIAS
#include <pspkernel.h>
#endif

#define INDEX_START 4007u
#define INDEX_END   6957u
#define INDEX_BYTES 0x5F18u /* verified EU card archive size, includes padding */
#define HEADER_BYTES 0x30u
#define FRAME_OFFSET 0xACu

static uint32_t read_u32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

int tf1_graphics_alias_context(void *context, uint16_t custom_id,
                               uint16_t donor_id)
{
    uint8_t *const ctx = (uint8_t *)context;
    uint8_t *hdr;
    size_t target, donor;
    if (!ctx || custom_id < INDEX_START || custom_id > INDEX_END ||
        donor_id < INDEX_START || donor_id > INDEX_END || custom_id == donor_id)
        return -1;
    /* Native get-index callers can reach us before the async resource has
     * finished loading. Bit 0: ready; bit 4: invalid/busy. Never preempt IO.
     */
    if (!(ctx[0x88] & 1u) || (ctx[0x88] & 0x10u)) return 0;
    hdr = ctx + FRAME_OFFSET;
    if (memcmp(hdr, "CIP\x1a", 4) && memcmp(hdr, "CPM\x1a", 4)) return 0;
    /* Exact geometry and ID range of the verified European cardh/cardm.
     * Other CIP archives remain untouched, including unrelated game assets.
     */
    if (read_u32(hdr + 0x10) != INDEX_BYTES ||
        read_u32(hdr + 0x14) != INDEX_START ||
        read_u32(hdr + 0x18) != INDEX_END ||
        read_u32(hdr + 0x1c) != HEADER_BYTES ||
        read_u32(ctx + 0xc8) != HEADER_BYTES) return -2;
    target = HEADER_BYTES + (size_t)(custom_id - INDEX_START) * 8u;
    donor = HEADER_BYTES + (size_t)(donor_id - INDEX_START) * 8u;
    /* Idempotent across repeated lookups. Never clobber a real custom image. */
    if (!memcmp(hdr + target, hdr + donor, 8u)) return 0;
    if (read_u32(hdr + target) != 0 || read_u32(hdr + target + 4) != 0)
        return 0;
    return tf1_cip_donor_alias(hdr, HEADER_BYTES + INDEX_BYTES,
                               custom_id, donor_id) == TF1_GRAPHIC_OK ? 1 : -3;
}

/* Native EBOOT+4DB7C / +4DD24 archive-record contract:
 *   word0 == 0           -> unavailable
 *   word0 & 0x80000000  -> on-disc sector indirection, async IO
 *   word0 != 0, !highbit and word1 > 16 -> already-resident data pointer
 * For the last variant, +4DD24 calls +4E4FC with a2=word1 and does NOT
 * schedule the async sector IO path. This replaces only the custom entry.
 * It deliberately leaves the genuine 4007 archive record untouched.
 */
int tf1_graphics_publish_direct_context(void *context, uint16_t custom_id,
                                        uint16_t donor_id,
                                        const struct Tf1ExternalArt *art)
{
    uint8_t *ctx = (uint8_t *)context;
    uint8_t *hdr, *target_record, *donor_record;
    uintptr_t source;
    uint32_t source32;
    unsigned need;
    size_t target, donor;
    if (!ctx || !art || custom_id != art->id || custom_id < INDEX_START ||
        custom_id > INDEX_END || donor_id < INDEX_START || donor_id > INDEX_END ||
        custom_id == donor_id) return -1;
    if (!(ctx[0x88] & 1u) || (ctx[0x88] & 0x10u)) return 0;
    hdr = ctx + FRAME_OFFSET;
    if (memcmp(hdr,"CIP\x1a",4)==0) {
        need = TF1_ASSET_READY_HIGH;
        source = (uintptr_t)art->high;
    } else if (memcmp(hdr,"CPM\x1a",4)==0) {
        need = TF1_ASSET_READY_MED;
        source = (uintptr_t)art->medium;
    } else return 0;
    if (!(art->flags & need)) return 0;
    if (read_u32(hdr + 0x10) != INDEX_BYTES ||
        read_u32(hdr + 0x14) != INDEX_START ||
        read_u32(hdr + 0x18) != INDEX_END ||
        read_u32(hdr + 0x1c) != HEADER_BYTES ||
        read_u32(ctx + 0xc8) != HEADER_BYTES) return -2;
    if (source <= 16u || (source & 3u) || source > UINT32_MAX) return -3;
    source32 = (uint32_t)source;
    target = HEADER_BYTES + (size_t)(custom_id - INDEX_START) * 8u;
    donor = HEADER_BYTES + (size_t)(donor_id - INDEX_START) * 8u;
    target_record = hdr + target;
    donor_record = hdr + donor;
    /* Ensure the fallback record really exists and is a sector pointer. */
    if (!(read_u32(donor_record) & 0x80000000u) ||
        read_u32(donor_record + 4u) != 0u) return -4;
    if (read_u32(target_record) == 1u &&
        read_u32(target_record + 4u) == source32) return 0;
    /* Replace only a blank or our exact 4007 donor alias. Never overwrite
     * an unknown first-party record, or an entry installed by another mod. */
    if ((read_u32(target_record) != 0u || read_u32(target_record + 4u) != 0u) &&
        memcmp(target_record,donor_record,8u) != 0) return 0;
    target_record[0] = 1u;
    target_record[1] = target_record[2] = target_record[3] = 0;
    target_record[4] = (uint8_t)source32;
    target_record[5] = (uint8_t)(source32 >> 8);
    target_record[6] = (uint8_t)(source32 >> 16);
    target_record[7] = (uint8_t)(source32 >> 24);
    return 1;
}

void tf1_graphics_ram_on_lookup(void *context)
{
#ifdef TF1_GRAPHICS_RAM_ALIAS
    static unsigned logged_alias, logged_err;
#ifdef TF1_GRAPHICS_DIRECT_GIM
    static unsigned logged_direct_high, logged_direct_med;
    uint8_t *hdr;
#endif
    unsigned i, n;
    if (!context) return;
#ifdef TF1_GRAPHICS_DIRECT_GIM
    hdr = (uint8_t *)context + FRAME_OFFSET;
#endif
#ifdef TF1_DYNAMIC_CARDS
    n = tf1_dynamic_count();
#else
    n = 1u;
#endif
    for (i = 0; i < n; ++i) {
        uint16_t id;
        int fallback;
#ifdef TF1_GRAPHICS_DIRECT_GIM
        int direct;
#endif
#ifdef TF1_DYNAMIC_CARDS
        const Tf1NewCard *card = tf1_dynamic_at(i);
        if (!card) continue;
        id = card->card_id;
#else
        id = 4661u;
#endif
#ifdef TF1_GRAPHICS_DIRECT_GIM
        direct = tf1_graphics_publish_direct_context(context, id, 4007u,
                                                     tf1_external_graphics_find(id));
        if (direct == 1 && hdr[0]=='C' && hdr[1]=='I' && !logged_direct_high++)
            sceKernelPrintf("[TF1M] 5A2 direct cardh RAM id=%u installed\n", id);
        if (direct == 1 && hdr[0]=='C' && hdr[1]=='P' && !logged_direct_med++)
            sceKernelPrintf("[TF1M] 5A2 direct cardm RAM id=%u installed\n", id);
        if (direct < 0 && !logged_err++)
            sceKernelPrintf("[TF1M] 5A2 direct art skipped id=%u status=%d\n", id, direct);
#endif
        fallback = tf1_graphics_alias_context(context, id, 4007u);
        if (fallback == 1 && !logged_alias++)
            sceKernelPrintf("[TF1M] 5A2 RAM donor alias id=%u -> 4007\n", id);
        if (fallback < 0 && !logged_err++)
            sceKernelPrintf("[TF1M] 5A2 RAM alias error id=%u status=%d\n", id, fallback);
    }
#else
    (void)context;
#endif
}
