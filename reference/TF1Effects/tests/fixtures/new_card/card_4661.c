#include <stdint.h>
#include "tf1_new_card.h"

/* Minimal fixture: GIM magic only. Not a renderable texture. */
static const uint8_t test_gim[32] = {
    'M','I','G','.','0','0','.','1','P','S','P',0,
    0,0,0,0,2,0,0,0,32,0,0,0,16,0,0,0,16,0,0,0
};

TF1_NEW_CARD(4661, "Fixture Dragon", NULL, 0,
    .description = "Normal monster: no native effects",
    .properties = {
        .kind = 0, .attribute = 2, .type = 1, .level = 4,
        .icon = 0, .rarity = 0, .atk = 1800, .def = 1200,
        .password = 12345678u
    },
    .tags = TF1_GENRE_FUSION_MATERIAL,
    .images = {
        .high = { test_gim, sizeof(test_gim) },
        .medium = { test_gim, sizeof(test_gim) },
        .thumbnail = { test_gim, sizeof(test_gim) }
    }
);

static Tf1Effect effects[] = {
    {.group = TF1_EFFECT_GROUP_PRIMARY, .resolve = TF1_DUEL_CALLBACK(0x100u)}
};
const Tf1Card tf1_card_7000 = {7000, 1, TF1_CARD_FLAG_NONE, "fixture callback", effects, NULL};
