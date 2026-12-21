#ifndef TF1_ENGINE_H
#define TF1_ENGINE_H

#include <stdint.h>

#include "tf1_effect.h"

extern volatile uint32_t g_tf1_duel_text_addr;

static inline uintptr_t tf1_engine_address(uint32_t duel_offset)
{
    return (uintptr_t)g_tf1_duel_text_addr + (uintptr_t)duel_offset;
}

#endif
