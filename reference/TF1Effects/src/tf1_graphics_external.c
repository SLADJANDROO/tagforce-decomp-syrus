#include "tf1_graphics_external.h"
#include "tf1_graphics.h"
#include <pspkernel.h>
#include <string.h>

#define CARDS_ROOT "ms0:/PSP/PLUGINS/TF1Effects/cards"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#else
#define TEST_CUSTOM_ID 4661u
#define TF1_DYNAMIC_MAX_CARDS 1u
#endif

static Tf1ExternalArt s_arts[TF1_DYNAMIC_MAX_CARDS];
static unsigned s_art_count;
static uint8_t s_staging[TF1_EXTERNAL_GIM_CAP];
static int s_attempted;

/* Direct-mode scene hooks perform an O(1), bounded lookup by external ID.
 * No arbitrary pointer or ID from a TOML file is ever used as an offset. */
volatile uint32_t g_tf1_thumb_texture_by_id[TF1_THUMB_ID_SPAN];
uint8_t g_tf1_thumb_registered_by_id[TF1_THUMB_ID_SPAN];
#ifdef TF1_THUMB_DIRECT_GIM
static uint8_t s_native_thumbs[TF1_DYNAMIC_MAX_CARDS][TF1_THUMB_NATIVE_GIM_LEN]
    __attribute__((aligned(16)));
volatile uint32_t g_tf1_thumb_gim_ptr; /* diagnostic/legacy compatibility */
#endif

const Tf1ExternalArt *tf1_external_graphics_get(void)
{
    return s_attempted == 2 && s_art_count ? &s_arts[0] : 0;
}

unsigned tf1_external_graphics_count(void)
{
    return s_attempted == 2 ? s_art_count : 0;
}

const Tf1ExternalArt *tf1_external_graphics_find(uint16_t id)
{
    unsigned i;
    if (s_attempted != 2) return 0;
    for (i = 0; i < s_art_count; ++i)
        if (s_arts[i].id == id) return &s_arts[i];
    return 0;
}

int tf1_external_graphics_ready_for_site(uint32_t id, uint32_t site)
{
    const Tf1ExternalArt *art = tf1_external_graphics_find((uint16_t)id);
    if (!art || id != art->id) return 0;
    return site == 1u ? !!(art->flags & TF1_ASSET_READY_HIGH) :
           site == 2u ? !!(art->flags & TF1_ASSET_READY_MED) : 0;
}

/* All files are read once in the startup worker, never on the render thread.
 * Absence/corruption is isolated to the individual card + image variant. */
void tf1_external_graphics_preflight_once(void)
{
    unsigned i, count;
    if (s_attempted) return;
    s_attempted = 1;
#ifdef TF1_DYNAMIC_CARDS
    count = tf1_dynamic_count();
#else
    count = 1u;
#endif
    if (count > TF1_DYNAMIC_MAX_CARDS) return;
    for (i = 0; i < count; ++i) {
        int kind, result;
        uint32_t size;
        uint16_t id;
        Tf1ExternalArt *art = &s_arts[i];
#ifdef TF1_DYNAMIC_CARDS
        const Tf1NewCard *card = tf1_dynamic_at(i);
        if (!card) return;
        id = card->card_id;
#else
        id = TEST_CUSTOM_ID;
#endif
        art->id = id;
        if (id >= TF1_THUMB_ID_BASE && id - TF1_THUMB_ID_BASE < TF1_THUMB_ID_SPAN)
            g_tf1_thumb_registered_by_id[id - TF1_THUMB_ID_BASE] = 1u;
        for (kind = TF1_GRAPHIC_HIGH; kind <= TF1_GRAPHIC_THUMB; ++kind) {
            size = 0;
            result = tf1_graphic_read(tf1_graphic_psp_read, 0, CARDS_ROOT,
                id, kind, s_staging, sizeof(s_staging), &size);
            if (result == TF1_GRAPHIC_OK && kind == TF1_GRAPHIC_HIGH) {
                result = tf1_graphic_native_cardh(s_staging, size, art->high);
                if (result == TF1_GRAPHIC_OK) {
                    memcpy(art->high + TF1_NATIVE_CARDH_BYTES,
                           s_staging + TF1_NATIVE_CARDH_BYTES, 128u);
                    art->flags |= TF1_ASSET_READY_HIGH;
                }
            } else if (result == TF1_GRAPHIC_OK && kind == TF1_GRAPHIC_MEDIUM) {
                result = tf1_graphic_native_cardm(s_staging, size, art->medium);
                if (result == TF1_GRAPHIC_OK) art->flags |= TF1_ASSET_READY_MED;
            } else if (result == TF1_GRAPHIC_OK) {
                result = tf1_graphic_validate_thumbnail(s_staging, size);
                if (result == TF1_GRAPHIC_OK) {
                    memcpy(art->thumbnail, s_staging, size);
                    art->thumbnail_len = size;
#ifdef TF1_THUMB_DIRECT_GIM
                    if (tf1_graphic_thumbnail_native(s_staging, size,
                            s_native_thumbs[i]) == TF1_GRAPHIC_OK) {
                        if (id >= TF1_THUMB_ID_BASE &&
                            id - TF1_THUMB_ID_BASE < TF1_THUMB_ID_SPAN) {
                            g_tf1_thumb_texture_by_id[id - TF1_THUMB_ID_BASE] =
                                (uint32_t)(uintptr_t)s_native_thumbs[i];
                        }
                        if (i == 0u)
                            g_tf1_thumb_gim_ptr = (uint32_t)(uintptr_t)s_native_thumbs[i];
                    } else result = TF1_GRAPHIC_CORRUPT;
#endif
                    if (result == TF1_GRAPHIC_OK) art->flags |= TF1_ASSET_READY_THUMB;
                }
            }
            sceKernelPrintf("[TF1M] 5A2 art id=%u kind=%d result=%d bytes=%u\n",
                (unsigned)id, kind, result, (unsigned)size);
        }
        ++s_art_count;
    }
    sceKernelDcacheWritebackInvalidateAll();
    s_attempted = 2;
    sceKernelPrintf("[TF1M] 5A2 art ready count=%u\n", s_art_count);
}
