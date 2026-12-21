/* First opt-in new Normal Monster: authoring demonstration, NOT playable until
 * the database, deck enumeration, save and 3 graphics runtime hooks are proven.
 * Replace placeholder GIMs with the real 3 images using tools/embed_new_card_gim.py. */
#include "tf1_new_card.h"
#include "generated/card_4661_images.h"

TF1_NEW_CARD(4661, "Custom Dragon", NULL, 0,
    .description = "A dragon added through TF1Effects (example).",
    .properties = {
        .kind = 0, .attribute = 2, .type = 1, .level = 4,
        .icon = 0, .rarity = 0, .atk = 1800, .def = 1200,
        .password = 22222222u
    },
    .restriction = TF1_RESTRICTION_UNLIMITED, /* 3 copies; custom banlist */
    .tags = TF1_GENRE_FUSION_MATERIAL,
    .images = {
        .high = {tf1_4661_high, sizeof(tf1_4661_high)},
        .medium = {tf1_4661_medium, sizeof(tf1_4661_medium)},
        .thumbnail = {tf1_4661_thumbnail, sizeof(tf1_4661_thumbnail)}
    }
);
