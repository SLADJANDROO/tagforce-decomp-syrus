#ifndef TF1_THUMBNAIL_ALIAS_H
#define TF1_THUMBNAIL_ALIAS_H
#include <stdint.h>
#include <stddef.h>
/* Verified original ULES00600 sprite atlas coordinate helpers:
 *   moddeck:        0x123D8 calls 0x12214
 *   modselect_card: 0x01BE0 calls 0x01A1C
 *   moddeck_swap:   0x0F4EC calls 0x0F36C
 *   modrecipe_viewer: 0x0109C calls 0x00ED8
 * Each helper reads a two-u16 card descriptor by a3: external ID and
 * thumbnail atlas slot. Patch ONLY this call; don't mutate CardInfo.
 */
#define TF1_THUMB_CUSTOM_ID 4661u
#define TF1_THUMB_DONOR_ID 4007u
#define TF1_THUMB_DONOR_SLOT 1u
#define TF1_THUMB_MODULE_COUNT 4

typedef struct Tf1ThumbSite {
    const char *module_name;
    uint32_t call_off;
    uint32_t original_call;
    uint32_t original_delay;
    uint32_t helper_off;
    uint32_t bind_stub_off; /* libehsys NID 0x1673f2b1 */
} Tf1ThumbSite;
extern const Tf1ThumbSite tf1_thumb_sites[TF1_THUMB_MODULE_COUNT];
extern const uint16_t tf1_thumb_donor_descriptor[2];
extern volatile uint32_t g_tf1_thumb_bind_mask;

/* Only substitute the descriptor for the target card. Host-testable pure
 * function. Caller passes exactly the original 4-byte descriptor; it is
 * read-only and never modified, as is the actual CardInfo overlay. */
const uint16_t *tf1_thumb_select_descriptor(const uint16_t *descriptor);

/* Returns: 0 original site, 1 already hooked, negative when unsupported. */
int tf1_thumb_validate_patch(const uint32_t *text, size_t text_size,
    uintptr_t text_base, const Tf1ThumbSite *site, uintptr_t wrapper,
    uint32_t *new_call);
#ifdef TF1_THUMB_DIRECT_GIM
int tf1_thumb_validate_bind(const uint32_t *text, size_t text_size,
    uintptr_t text_base, const Tf1ThumbSite *site, uintptr_t wrapper,
    uint32_t *new_call);
int tf1_thumb_pair_is_patched(const uint32_t *text, size_t text_size,
    uintptr_t text_base, const Tf1ThumbSite *site,
    uintptr_t coord_wrapper, uintptr_t bind_wrapper);
#endif
void tf1_thumb_try_install_modules(void);
#endif
