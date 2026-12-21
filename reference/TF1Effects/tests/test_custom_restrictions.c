#include <assert.h>
#include <stdint.h>
#include "tf1_new_card.h"
#include "tf1_custom_card_state.h"

/* Second definition exists ONLY in this host test, not in the PSP build. */
static const uint8_t gim[32] = {'M','I','G','.','0','0','.','1','P','S','P',0};
TF1_NEW_CARD(4662, "Restricted Test", NULL, 0,
    .description = "Another valid custom monster",
    .properties = {
        .kind = 0, .attribute = 2, .type = 1, .level = 4,
        .atk = 1700, .def = 1300, .password = 22222223u
    },
    .restriction = TF1_RESTRICTION_LIMITED,
    .images = {
        .high = {gim, sizeof(gim)},
        .medium = {gim, sizeof(gim)},
        .thumbnail = {gim, sizeof(gim)}
    }
);

/* More compiled custom cards verify the two other native limit encodings. */
TF1_NEW_CARD(4663, "Semi Test", NULL, 0,
    .description = "Two copies",
    .properties = { .kind = 0, .attribute = 2, .type = 1, .level = 4,
                    .atk = 1600, .def = 1100, .password = 22222224u },
    .restriction = TF1_RESTRICTION_SEMI_LIMITED,
    .images = { .high = {gim, sizeof(gim)}, .medium = {gim, sizeof(gim)},
                .thumbnail = {gim, sizeof(gim)} }
);
TF1_NEW_CARD(4664, "Forbidden Test", NULL, 0,
    .description = "No copies",
    .properties = { .kind = 0, .attribute = 2, .type = 1, .level = 4,
                    .atk = 1500, .def = 1000, .password = 22222225u },
    .restriction = TF1_RESTRICTION_FORBIDDEN,
    .images = { .high = {gim, sizeof(gim)}, .medium = {gim, sizeof(gim)},
                .thumbnail = {gim, sizeof(gim)} }
);

int main(void) {
    Tf1NewCard copy;
    volatile uint32_t *a, *b, *c, *d;
    const Tf1NewCard *original = tf1_new_card_find(4661);
    assert(original);
    assert(tf1_new_cards_validate_all() == TF1_NEW_CARD_OK);
    assert(tf1_custom_states_initialize() == 0);
    assert(g_tf1_custom_card_state_count == 4);
    a = tf1_custom_state_for_id(4661);
    b = tf1_custom_state_for_id(4662);
    c = tf1_custom_state_for_id(4663);
    d = tf1_custom_state_for_id(4664);
    assert(a && b && c && d && a != b && b != c && c != d);
    assert(tf1_custom_state_limit(*a) == 3);
    assert(tf1_custom_state_limit(*b) == 1);
    assert(tf1_custom_state_limit(*c) == 2);
    assert(tf1_custom_state_limit(*d) == 0);
    *a |= 1u;  /* password unlock */
    *b |= 1u;  /* independent unlock */
    assert(tf1_custom_states_initialize() == 0); /* idempotent */
    assert((*a & 1u) && (*b & 1u));
    assert(tf1_custom_state_limit(*a) == 3);
    assert(tf1_custom_state_limit(*b) == 1);
    assert(tf1_custom_state_limit(*c) == 2);
    assert(tf1_custom_state_limit(*d) == 0);
    assert(tf1_custom_state_for_id(4007) == 0); /* vanilla remains external */
    copy = *original;
    copy.restriction = TF1_RESTRICTION_SEMI_LIMITED;
    assert(tf1_new_card_validate(&copy) == TF1_NEW_CARD_OK);
    assert(tf1_new_card_allowed_copies(&copy) == 2);
    copy.restriction = TF1_RESTRICTION_FORBIDDEN;
    assert(tf1_new_card_allowed_copies(&copy) == 0);
    copy.restriction = (Tf1CardRestriction)4;
    assert(tf1_new_card_validate(&copy) == TF1_NEW_CARD_ERROR_RESTRICTION);
    assert(tf1_new_card_allowed_copies(&copy) == -1);
    return 0;
}
