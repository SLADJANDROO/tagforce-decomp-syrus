#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "tf1_new_card.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif

#ifdef TF1_ENABLE_NEW_CARDS
#define TF1_NEW_CARD_ID(id) extern const Tf1NewCard tf1_new_card_##id;
#include "tf1_new_cards.inc"
#undef TF1_NEW_CARD_ID
static const Tf1NewCard *const s_cards[] = {
#define TF1_NEW_CARD_ID(id) &tf1_new_card_##id,
#include "tf1_new_cards.inc"
#undef TF1_NEW_CARD_ID
};
#define TF1_NEW_CARD_COUNT (sizeof(s_cards) / sizeof(s_cards[0]))
#else
static const Tf1NewCard *const s_cards[] = { NULL };
#define TF1_NEW_CARD_COUNT 0u
#endif

static int stat_valid(int stat)
{
    return stat == TF1_STAT_UNKNOWN || (stat >= 0 && stat <= 5100 && stat % 10 == 0);
}

static int image_valid(const Tf1ImageAsset *image)
{
    /* Structural preflight only. This does NOT certify a GIM texture's PSP
     * pixel format, frame count, swizzling or runtime render compatibility. */
    static const uint8_t magic[12] = {'M','I','G','.','0','0','.','1','P','S','P','\0'};
    return image->gim != NULL && image->length >= 32
        && memcmp(image->gim, magic, 11) == 0;
}

int tf1_new_card_allowed_copies(const Tf1NewCard *card)
{
    if (!card) return -1;
    switch (card->restriction) {
    case TF1_RESTRICTION_UNLIMITED: return 3;
    case TF1_RESTRICTION_LIMITED: return 1;
    case TF1_RESTRICTION_SEMI_LIMITED: return 2;
    case TF1_RESTRICTION_FORBIDDEN: return 0;
    default: return -1;
    }
}

int tf1_new_card_validate_metadata(const Tf1NewCard *card)
{
    unsigned i;
    const Tf1CardProperties *p;
    if (!card || card->card_id < TF1_NEW_CARD_ID_MIN || card->card_id > TF1_NEW_CARD_ID_MAX
        || !card->name || !card->name[0] || !card->description) return TF1_NEW_CARD_ERROR_ARGUMENT;
    p = &card->properties;
    if (p->kind > 14 || (p->kind >= 10 && p->kind <= 12)
        || p->attribute > 9 || p->type > 24 || p->level > 15 || p->icon > 6
        || p->rarity > 7 || p->password > 99999999u
        || !stat_valid(p->atk) || !stat_valid(p->def))
        return TF1_NEW_CARD_ERROR_PROPERTIES;
    if (tf1_new_card_allowed_copies(card) < 0) return TF1_NEW_CARD_ERROR_RESTRICTION;
    if (card->tags & ~TF1_GENRE_PERSISTENT_MASK) return TF1_NEW_CARD_ERROR_TAGS;
    if ((card->effect_count && !card->effects) || (!card->effect_count && card->effects))
        return TF1_NEW_CARD_ERROR_EFFECTS;
    if ((card->fusion_count && !card->fusion_recipes)
        || (!card->fusion_count && card->fusion_recipes)) return TF1_NEW_CARD_ERROR_FUSION;
    for (i = 0; i < card->fusion_count; ++i) {
        const Tf1FusionRecipe *r = &card->fusion_recipes[i];
        /* Standard recipe: two mandatory material selectors, third optional.
         * Selectors 1..20 are Monster Types; >=21 denotes Card IDs. */
        if (p->kind != 2 && p->kind != 3) return TF1_NEW_CARD_ERROR_FUSION;
        if (r->fusion_monster_id != card->card_id
            || r->material_1 == 0 || r->material_2 == 0
            || r->material_1 > 8191 || r->material_2 > 8191
            || r->material_3 > 8191) return TF1_NEW_CARD_ERROR_FUSION;
    }
    if ((card->ritual_count && !card->ritual_recipes)
        || (!card->ritual_count && card->ritual_recipes)) return TF1_NEW_CARD_ERROR_RITUAL;
    for (i = 0; i < card->ritual_count; ++i) {
        const Tf1RitualRecipe *r = &card->ritual_recipes[i];
        if (p->kind != 4 && p->kind != 5) return TF1_NEW_CARD_ERROR_RITUAL;
        if (r->ritual_monster_id != card->card_id || r->ritual_spell_id > 8191
            || r->ritual_spell_id == 0 || r->required_level > 63
            || r->required_level != p->level) return TF1_NEW_CARD_ERROR_RITUAL;
    }
    return TF1_NEW_CARD_OK;
}

int tf1_new_card_validate(const Tf1NewCard *card)
{
    int rc=tf1_new_card_validate_metadata(card);
    if (rc != TF1_NEW_CARD_OK) return rc;
    return image_valid(&card->images.high) && image_valid(&card->images.medium)
        && image_valid(&card->images.thumbnail) ? TF1_NEW_CARD_OK : TF1_NEW_CARD_ERROR_IMAGES;
}

int tf1_new_cards_validate_all(void)
{
    unsigned i, j;
    for (i = 0; i < TF1_NEW_CARD_COUNT; ++i) {
        int status = tf1_new_card_validate(s_cards[i]);
        if (status != TF1_NEW_CARD_OK) return status;
        for (j = 0; j < i; ++j) {
            if (s_cards[i]->card_id == s_cards[j]->card_id
                || (s_cards[i]->properties.password != 0u
                    && s_cards[i]->properties.password == s_cards[j]->properties.password))
                return TF1_NEW_CARD_ERROR_DUPLICATE;
        }
    }
    return TF1_NEW_CARD_OK;
}

const Tf1NewCard *tf1_new_card_find(uint16_t card_id)
{
#ifdef TF1_DYNAMIC_CARDS
    const Tf1NewCard *dynamic=tf1_dynamic_find(card_id);
    if (dynamic) return dynamic;
#endif
    unsigned i;
    for (i = 0; i < TF1_NEW_CARD_COUNT; ++i)
        if (s_cards[i]->card_id == card_id && tf1_new_card_validate(s_cards[i]) == TF1_NEW_CARD_OK)
            return s_cards[i];
    return NULL; /* Hook must delegate to the untouched vanilla accessor. */
}

const Tf1NewCard *tf1_new_card_find_password(uint32_t password)
{
    unsigned i;
    if (password == 0u || password > 99999999u) return NULL;
#ifdef TF1_DYNAMIC_CARDS
    for (i=0;i<tf1_dynamic_count();++i) {
        const Tf1NewCard *c=tf1_dynamic_at(i);
        if(c && c->properties.password==password) return c;
    }
#endif
    for (i = 0; i < TF1_NEW_CARD_COUNT; ++i)
        if (s_cards[i]->properties.password == password
            && tf1_new_card_validate(s_cards[i]) == TF1_NEW_CARD_OK)
            return s_cards[i];
    return NULL;
}

const Tf1ImageAsset *tf1_new_image_find(uint16_t card_id, int image_kind)
{
    const Tf1NewCard *card = tf1_new_card_find(card_id);
    if (!card) return NULL;
    if (image_kind == TF1_IMAGE_HIGH) return &card->images.high;
    if (image_kind == TF1_IMAGE_MEDIUM) return &card->images.medium;
    if (image_kind == TF1_IMAGE_THUMBNAIL) return &card->images.thumbnail;
    return NULL;
}

const Tf1FusionRecipe *tf1_new_fusion_find(uint16_t id, uint16_t *count)
{
    const Tf1NewCard *card = tf1_new_card_find(id);
    if (count) *count = 0;
    if (!card || !card->fusion_count) return NULL;
    if (count) *count = card->fusion_count;
    return card->fusion_recipes;
}

const Tf1RitualRecipe *tf1_new_ritual_find(uint16_t id, uint16_t *count)
{
    const Tf1NewCard *card = tf1_new_card_find(id);
    if (count) *count = 0;
    if (!card || !card->ritual_count) return NULL;
    if (count) *count = card->ritual_count;
    return card->ritual_recipes;
}

int tf1_new_card_pack_prop(const Tf1NewCard *card, uint32_t words[2])
{
    const Tf1CardProperties *p;
    uint32_t a, d;
    if (!words || tf1_new_card_validate_metadata(card) != TF1_NEW_CARD_OK)
        return TF1_NEW_CARD_ERROR_ARGUMENT;
    p = &card->properties;
    a = p->atk == TF1_STAT_UNKNOWN ? 0x1ffu : (uint32_t)p->atk / 10u;
    d = p->def == TF1_STAT_UNKNOWN ? 0x1ffu : (uint32_t)p->def / 10u;
    words[0] = 0x80000000u | (uint32_t)card->card_id | (a << 13) | (d << 22);
    words[1] = (uint32_t)p->kind | ((uint32_t)p->attribute << 4)
        | ((uint32_t)p->level << 8) | ((uint32_t)p->icon << 12)
        | ((uint32_t)p->type << 15) | ((uint32_t)p->rarity << 20);
    return TF1_NEW_CARD_OK;
}

int tf1_new_card_pack_ritual(const Tf1RitualRecipe *recipe, uint32_t *word)
{
    if (!recipe || !word || !recipe->ritual_monster_id
        || recipe->ritual_monster_id > 8191 || !recipe->ritual_spell_id
        || recipe->ritual_spell_id > 8191 || recipe->required_level > 63)
        return TF1_NEW_CARD_ERROR_RITUAL;
    *word = (uint32_t)recipe->ritual_monster_id
        | ((uint32_t)recipe->ritual_spell_id << 13)
        | ((uint32_t)recipe->required_level << 26);
    return TF1_NEW_CARD_OK;
}
