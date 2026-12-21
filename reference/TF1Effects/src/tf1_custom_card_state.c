#include "tf1_custom_card_state.h"
#include "tf1_new_card.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif

/* X-macro roster exactly matches the cards included in the PSP build.
 * A separate status slot is provided for each, without modifying vanilla
 * save data or the EBOOT's original limitlist. No heap allocation. */
#ifdef TF1_DYNAMIC_CARDS
Tf1CustomCardState g_tf1_custom_card_states[TF1_DYNAMIC_MAX_CARDS];
uint32_t g_tf1_custom_card_state_count;
#elif defined(TF1_ENABLE_NEW_CARDS)
Tf1CustomCardState g_tf1_custom_card_states[] = {
#define TF1_NEW_CARD_ID(id) { (id), 0x00030000u },
#include "tf1_new_cards.inc"
#undef TF1_NEW_CARD_ID
};
uint32_t g_tf1_custom_card_state_count =
    (uint32_t)(sizeof(g_tf1_custom_card_states) / sizeof(g_tf1_custom_card_states[0]));
#else
Tf1CustomCardState g_tf1_custom_card_states[1] = {{0,0}};
uint32_t g_tf1_custom_card_state_count = 0u;
#endif

static int s_initialized;

uint32_t tf1_custom_state_limit(uint32_t status)
{
    return (status >> 16u) & 3u;
}

int tf1_custom_states_initialize(void)
{
    uint32_t i;
    if (s_initialized) return 0;
#ifdef TF1_DYNAMIC_CARDS
    g_tf1_custom_card_state_count=tf1_dynamic_count();
    for(i=0;i<g_tf1_custom_card_state_count;++i) {
        const Tf1NewCard *card=tf1_dynamic_at(i);
        if(!card)return -1;
        g_tf1_custom_card_states[i].card_id=card->card_id;
        g_tf1_custom_card_states[i].status=0x00030000u;
    }
#endif
    /* No state records may be exposed until all definitions validate. */
    for (i = 0; i < g_tf1_custom_card_state_count; ++i) {
        const Tf1NewCard *card = tf1_new_card_find((uint16_t)g_tf1_custom_card_states[i].card_id);
        if (!card || tf1_new_card_allowed_copies(card) < 0) return -1;
    }
    for (i = 0; i < g_tf1_custom_card_state_count; ++i) {
        const Tf1NewCard *card = tf1_new_card_find((uint16_t)g_tf1_custom_card_states[i].card_id);
        unsigned copies = (unsigned)tf1_new_card_allowed_copies(card);
        /* Bits 0..15 belong to password unlock and other vanilla flags.
         * Set ONLY the 2 restriction bits, preserving any existing flags. */
        uint32_t before = g_tf1_custom_card_states[i].status;
        g_tf1_custom_card_states[i].status =
            (before & ~0x00030000u) | (copies << 16u);
    }
    s_initialized = 1;
    return 0;
}

volatile uint32_t *tf1_custom_state_for_id(uint16_t card_id)
{
    uint32_t i;
    if (!s_initialized) return 0;
    for (i = 0; i < g_tf1_custom_card_state_count; ++i)
        if (g_tf1_custom_card_states[i].card_id == card_id)
            return &g_tf1_custom_card_states[i].status;
    return 0;
}
