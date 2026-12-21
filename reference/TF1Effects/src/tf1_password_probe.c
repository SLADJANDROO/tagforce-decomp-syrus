#include "tf1_password_probe.h"
#include "tf1_new_card.h"
#ifdef TF1_PASSWORD_PROBE
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#endif
#endif

/* Deliberately returns NO_OVERRIDE by default. Returning a custom Card ID
 * before CARD_IntID, properties, ownership and artwork are installed would
 * make the lab proceed with missing native records. */
int32_t tf1_password_probe_route(uint32_t password)
{
    const Tf1NewCard *card = tf1_new_card_find_password(password);
    (void)card;
#ifdef TF1_PASSWORD_PROBE
#ifndef TF1_HOST_TEST
    if (card) sceKernelPrintf("[TF1M] lab password recognized for custom=%u mode=%s\n",
        (unsigned)card->card_id,
#ifdef TF1_PASSWORD_DONOR_TEST
        "donor-4348"
#elif defined(TF1_PASSWORD_CUSTOM_TEST)
        "native-custom"
#else
        "observation"
#endif
    );
#endif
#endif
#ifndef TF1_PASSWORD_PROBE
    (void)card;
#endif
#if defined(TF1_PASSWORD_DONOR_TEST)
    return card ? (int32_t)TF1_PASSWORD_TEST_DONOR : TF1_PASSWORD_NO_OVERRIDE;
#elif defined(TF1_PASSWORD_CUSTOM_TEST)
    return card ? (int32_t)card->card_id : TF1_PASSWORD_NO_OVERRIDE;
#else
    return TF1_PASSWORD_NO_OVERRIDE;
#endif
}

int tf1_password_probe_plan(const uint32_t words[2], uintptr_t text_base,
    uintptr_t hook, uint32_t *jump)
{
    uintptr_t site;
    if (!words || !jump || !text_base || (text_base & 3u) || (hook & 3u))
        return -1;
    if (words[0] != TF1_PASSWORD_ORIGINAL_0
        || words[1] != TF1_PASSWORD_ORIGINAL_1) return -2;
    site = text_base + TF1_PASSWORD_SEARCH_OFFSET;
    if (((site + 4u) & 0xf0000000u) != (hook & 0xf0000000u))
        return -3;
    *jump = 0x08000000u | ((uint32_t)(hook >> 2) & 0x03ffffffu);
    return 0;
}
