#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include "tf1_new_card.h"
#include "tf1_registry.h"

extern const Tf1NewCard tf1_new_card_4661;

int main(void)
{
    Tf1NewCard bad;
    uint32_t words[2];
    uint32_t packed_ritual;
    uint16_t count = 123;
    Tf1RitualRecipe ritual = {4661, 4331, 4};
    const Tf1NewCard *found;
    assert(tf1_new_cards_validate_all() == TF1_NEW_CARD_OK);
    assert(tf1_new_card_find(0) == NULL);
    assert(tf1_new_image_find(0, TF1_IMAGE_HIGH) == NULL);
    found = tf1_new_card_find(4661);
    assert(found == &tf1_new_card_4661);
    assert(tf1_new_image_find(4661, TF1_IMAGE_HIGH) == &found->images.high);
    assert(tf1_new_image_find(4661, 8) == NULL);
    assert(tf1_new_fusion_find(4661, &count) == NULL && count == 0);
    assert(tf1_new_ritual_find(4661, &count) == NULL && count == 0);
    assert(tf1_new_card_pack_prop(found, words) == TF1_NEW_CARD_OK);
    assert((words[0] & 0x1FFF) == 4661);
    assert(((words[0] >> 13) & 0x1FF) == 180);
    assert(((words[0] >> 22) & 0x1FF) == 120);
    assert(words[0] & 0x80000000u);
    assert((words[1] & 15u) == 0 && ((words[1] >> 8) & 15u) == 4);
    assert(tf1_new_card_pack_ritual(&ritual, &packed_ritual) == TF1_NEW_CARD_OK);
    assert((packed_ritual & 0x1FFFu) == 4661);
    assert(((packed_ritual >> 13) & 0x1FFFu) == 4331);
    assert((packed_ritual >> 26) == 4);

    bad = *found;
    bad.card_id = 8192;
    assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_ARGUMENT);
    bad = *found;
    bad.tags |= TF1_GENRE_BIT(35);
    assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_TAGS);
    bad = *found;
    bad.images.thumbnail.gim = NULL;
    assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_IMAGES);
    bad = *found;
    bad.properties.atk = 5110;
    assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_PROPERTIES);
    bad = *found;
    bad.effect_count = 1;
    assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_EFFECTS);
    bad = *found;
    {
        Tf1FusionRecipe recipe = {4661, 4344, 15, 0};
        bad.properties.kind = 2;
        bad.fusion_count = 1;
        bad.fusion_recipes = &recipe;
        assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_OK);
        assert(recipe.material_2 == 15);
        bad.fusion_recipes = NULL;
        assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_FUSION);
    }
    bad = *found;
    {
        Tf1RitualRecipe recipe = {4661, 4331, 4};
        bad.properties.kind = 4;
        bad.ritual_count = 1;
        bad.ritual_recipes = &recipe;
        assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_OK);
        recipe.required_level = 8;
        assert(tf1_new_card_validate(&bad) == TF1_NEW_CARD_ERROR_RITUAL);
    }
    /* No effects is permitted for a real new Normal Monster. */
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[0] == 1);
    assert(g_tf1_custom_group_table[0][0].card_id == 7000);
    tf1_registry_clear();
    return 0;
}
