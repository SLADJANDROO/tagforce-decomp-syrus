#include "tf1_image_probe.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif
#ifdef TF1_GRAPHICS_DIRECT_GIM
#include "tf1_graphics_external.h"
#endif
#ifdef TF1_IMAGE_PROBE
#include <pspkernel.h>
static volatile unsigned s_image_request_calls;
static volatile unsigned s_image_result_calls;
static volatile unsigned s_image_target_calls;
#endif

/* Native image fallback prototype: donor swapping tests the unmodified native
 * image decoder; unlike returning a foreign GIM pointer it preserves its ABI.
 */
uint32_t tf1_image_probe_id(uint32_t requested, uint32_t site)
{
#ifdef TF1_IMAGE_PROBE
    /* Diagnostic logging is strictly bounded, even in image-heavy menus. */
    unsigned call_number = 0;
    if (site == 1u) call_number = ++s_image_request_calls;
    else if (site == 2u) call_number = ++s_image_result_calls;
    if ((call_number > 0 && call_number <= 4)
        || (requested == TF1_IMAGE_TEST_TARGET && ++s_image_target_calls <= 6))
        sceKernelPrintf("[TF1M] image entry=%u id=%u hit=%u\n",
                        (unsigned)site, (unsigned)requested, call_number);
#else
    (void)site;
#endif
#if defined(TF1_IMAGE_NEW_CARD_DONOR)
    if (
#ifdef TF1_DYNAMIC_CARDS
        requested <= UINT16_MAX && tf1_dynamic_find((uint16_t)requested)
#else
        requested == TF1_IMAGE_NEW_CARD_TARGET
#endif
    ) {
#ifdef TF1_GRAPHICS_DIRECT_GIM
        /* Do not rewrite the card ID if the matching archive index points to
         * a validated in-memory resource. Keep missing-file donor fallback. */
        if (tf1_external_graphics_ready_for_site(requested, site))
            return requested;
#endif
        return TF1_IMAGE_NEW_CARD_DONOR_ID;
    }
#endif
#if defined(TF1_IMAGE_SWAP_TEST)
    if (requested == TF1_IMAGE_TEST_TARGET)
        return TF1_IMAGE_TEST_DONOR;
#endif
    return requested;
}

int tf1_image_probe_plan(const uint32_t *request_words,
                         const uint32_t *result_words,
                         uintptr_t base, uintptr_t request_hook,
                         uintptr_t result_hook, uint32_t out_jumps[2])
{
    uintptr_t a, b;
    if (!request_words || !result_words || !out_jumps || !base
        || (base & 3u) || (request_hook & 3u) || (result_hook & 3u))
        return -1;
    if (request_words[0] != TF1_IMAGE_REQUEST_WORD0
        || request_words[1] != TF1_IMAGE_REQUEST_WORD1
        || result_words[0] != TF1_IMAGE_RESULT_WORD0
        || result_words[1] != TF1_IMAGE_RESULT_WORD1)
        return -2;
    a = base + TF1_IMAGE_REQUEST_OFFSET;
    b = base + TF1_IMAGE_RESULT_OFFSET;
    /* MIPS J encodes a target in the same 256-MiB region as the caller PC+4. */
    if (((a + 4u) & 0xf0000000u) != (request_hook & 0xf0000000u)
        || ((b + 4u) & 0xf0000000u) != (result_hook & 0xf0000000u))
        return -3;
    out_jumps[0] = 0x08000000u | ((uint32_t)(request_hook >> 2) & 0x03ffffffu);
    out_jumps[1] = 0x08000000u | ((uint32_t)(result_hook >> 2) & 0x03ffffffu);
    return 0;
}
