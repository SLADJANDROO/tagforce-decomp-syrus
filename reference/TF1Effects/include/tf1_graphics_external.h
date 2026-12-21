#ifndef TF1_GRAPHICS_EXTERNAL_H
#define TF1_GRAPHICS_EXTERNAL_H
#include <stdint.h>
#include "tf1_graphics_native.h"

/* External assets are staged once in the existing worker. With the optional
 * TF1_GRAPHICS_DIRECT_GIM build flag, the native archive lookup can map
 * custom ID 4661 to an in-memory payload instead of a donor disk sector.
 * The original 4007 record is NEVER modified. */
#define TF1_ASSET_READY_HIGH  (1u << 0)
#define TF1_ASSET_READY_MED   (1u << 1)
#define TF1_ASSET_READY_THUMB (1u << 2)

typedef struct Tf1ExternalArt {
    uint16_t id;
    uint16_t flags;
    uint32_t thumbnail_len;
    /* Full 0x1080-byte GIM, not just the truncated 0x1000-byte disc slot:
     * native inline decoding may consume all declared GIM bytes. */
    uint8_t high[TF1_NATIVE_CARDH_BYTES + 128u] __attribute__((aligned(16)));
    uint8_t medium[TF1_NATIVE_CARDM_BYTES] __attribute__((aligned(16)));
    uint8_t thumbnail[TF1_EXTERNAL_GIM_CAP] __attribute__((aligned(16)));
} Tf1ExternalArt;

const Tf1ExternalArt *tf1_external_graphics_get(void); /* legacy first card */
const Tf1ExternalArt *tf1_external_graphics_find(uint16_t id);
unsigned tf1_external_graphics_count(void);
/* Direct GIM lookup, populated once by the preload worker, never filesystem IO
 * in an image/texture callback. Index = external_id - 4000. */
#define TF1_THUMB_ID_BASE 4000u
#define TF1_THUMB_ID_SPAN 2958u
extern volatile uint32_t g_tf1_thumb_texture_by_id[TF1_THUMB_ID_SPAN];
extern uint8_t g_tf1_thumb_registered_by_id[TF1_THUMB_ID_SPAN];
void tf1_external_graphics_preflight_once(void);
/* Return nonzero only once the external GIM has been validated and staged. */
int tf1_external_graphics_ready_for_site(uint32_t id, uint32_t site);
#endif
