#ifndef TF1_REGISTRY_H
#define TF1_REGISTRY_H

#include <stdint.h>

#include "tf1_effect.h"

enum {
    TF1_REGISTRY_OK = 0,
    TF1_REGISTRY_ERROR_CARD = -1,
    TF1_REGISTRY_ERROR_GROUP = -2,
    TF1_REGISTRY_ERROR_DUPLICATE = -3,
    TF1_REGISTRY_ERROR_BINDING = -4,
    TF1_REGISTRY_ERROR_CAPACITY = -5
};

/* Requires a nonzero instruction-aligned module base. Native callback offsets
 * must be nonzero/aligned and must not overflow the 32-bit relocated address.
 * Any failure leaves every custom group unpublished, preserving fallback. */
int tf1_registry_bind(uint32_t duel_text_addr);
void tf1_registry_clear(void);

/* Read directly by the ABI-preserving assembly lookup. */
extern Tf1CardEffectEntry *volatile g_tf1_custom_group_table[4];
extern volatile uint32_t g_tf1_custom_group_count[4];

#endif
