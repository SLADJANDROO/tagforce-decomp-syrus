#ifndef TF1_CUSTOM_CARD_STATE_H
#define TF1_CUSTOM_CARD_STATE_H
#include <stdint.h>

/* Native 4-byte per-card status records, plugin RAM only. NOT saved by TF1.
 * Slot layout must be exactly 8 bytes for the MIPS resolver bridge. */
typedef struct Tf1CustomCardState {
    uint32_t card_id;
    volatile uint32_t status;
} Tf1CustomCardState;

typedef char Tf1CustomCardState_8_bytes[(sizeof(Tf1CustomCardState) == 8) ? 1 : -1];

extern Tf1CustomCardState g_tf1_custom_card_states[];
extern uint32_t g_tf1_custom_card_state_count;

/* Call before installing the EBOOT inventory resolver hook. Idempotent. */
int tf1_custom_states_initialize(void);
volatile uint32_t *tf1_custom_state_for_id(uint16_t card_id);
uint32_t tf1_custom_state_limit(uint32_t status);
#endif
