#ifndef TF1_NEW_CARD_H
#define TF1_NEW_CARD_H

#include <stdint.h>
#include <stddef.h>
#include "tf1_effect.h"

/* Authoring representation, NOT an EBOOT/PRX ABI struct. All fields are
 * validated before any native hook is allowed to consume them. */
typedef struct Tf1ImageAsset {
    const uint8_t *gim;
    uint32_t length;
} Tf1ImageAsset;

typedef struct Tf1CardImages {
    Tf1ImageAsset high;
    Tf1ImageAsset medium;
    Tf1ImageAsset thumbnail;
} Tf1CardImages;

typedef struct Tf1CardProperties {
    uint8_t kind;       /* 0..9, 13 Spell, 14 Trap */
    uint8_t attribute;  /* 0..9, see Phase 1 enum */
    uint8_t type;       /* 0..24, see Phase 1 enum */
    uint8_t level;      /* 0..15 */
    uint8_t icon;       /* 0..6 */
    uint8_t rarity;     /* raw 0..7 */
    int16_t atk;        /* 0..5100, divisible by 10; -1 denotes ? */
    int16_t def;        /* same */
    uint32_t password;  /* CARD_Pass */
} Tf1CardProperties;

/* Per-custom-card restriction only. Never patches the original limitlist.
 * Value zero intentionally means UNLIMITED for backward-compatible cards. */
typedef enum Tf1CardRestriction {
    TF1_RESTRICTION_UNLIMITED = 0,     /* 3 copies */
    TF1_RESTRICTION_LIMITED = 1,       /* 1 copy */
    TF1_RESTRICTION_SEMI_LIMITED = 2,  /* 2 copies */
    TF1_RESTRICTION_FORBIDDEN = 3      /* 0 copies */
} Tf1CardRestriction;

/* Native layout, for conventional two/three-material Fusion recipes. */
typedef struct Tf1FusionRecipe {
    uint16_t fusion_monster_id;
    uint16_t material_1;
    uint16_t material_2;
    uint16_t material_3;
} Tf1FusionRecipe;

typedef struct Tf1RitualRecipe {
    uint16_t ritual_monster_id;
    uint16_t ritual_spell_id;
    uint8_t required_level;
} Tf1RitualRecipe;

typedef struct Tf1NewCard {
    uint16_t card_id;
    const char *name;         /* UTF-8 authoring text; native adaptation TODO */
    const char *description;
    Tf1CardProperties properties;
    Tf1CardRestriction restriction; /* default = unlimited */
    uint64_t tags;           /* CARD_Genre positions 1..34 only */
    Tf1CardImages images;    /* Three embedded PSP GIM payloads */
    const Tf1Effect *effects; /* Existing TF1Effects callbacks, may be NULL */
    uint16_t effect_count;
    const Tf1FusionRecipe *fusion_recipes;
    uint16_t fusion_count;
    const Tf1RitualRecipe *ritual_recipes;
    uint16_t ritual_count;
    /* Declarative, optional; owned by the immutable dynamic TOML entry. */
    const uint64_t *archetypes;
    const char (*archetype_names)[64];
    uint8_t archetype_count;
} Tf1NewCard;

/* The 13-bit native Card ID is a stronger limit than Tf1Effect's uint16 ID. */
#define TF1_NEW_CARD_ID_MIN 4007u
#define TF1_NEW_CARD_ID_MAX 6957u /* first milestone: original image range */
#define TF1_STAT_UNKNOWN (-1)
#define TF1_GENRE_BIT(bit) (UINT64_C(1) << (bit))
#define TF1_GENRE_PERSISTENT_MASK ((UINT64_C(1) << 35) - 2u)
#define TF1_GENRE_REMOVE_FROM_PLAY TF1_GENRE_BIT(1)
#define TF1_GENRE_DESTROY_SPELL_TRAP TF1_GENRE_BIT(2)
#define TF1_GENRE_DESTROY_MONSTER TF1_GENRE_BIT(3)
#define TF1_GENRE_DECK_DESTRUCTION TF1_GENRE_BIT(4)
#define TF1_GENRE_HAND_DESTRUCTION TF1_GENRE_BIT(5)
#define TF1_GENRE_LV_MONSTER TF1_GENRE_BIT(6)
#define TF1_GENRE_TOON TF1_GENRE_BIT(7)
#define TF1_GENRE_SPIRIT TF1_GENRE_BIT(8)
#define TF1_GENRE_UNION TF1_GENRE_BIT(9)
#define TF1_GENRE_FUSION_MATERIAL TF1_GENRE_BIT(10)
#define TF1_GENRE_TOKEN TF1_GENRE_BIT(11)
#define TF1_GENRE_FLIP TF1_GENRE_BIT(12)
#define TF1_GENRE_CHANGE_POSITION TF1_GENRE_BIT(13)
#define TF1_GENRE_TAKE_CONTROL TF1_GENRE_BIT(14)
#define TF1_GENRE_NEGATE_EFFECT TF1_GENRE_BIT(15)
#define TF1_GENRE_ATTRIBUTE TF1_GENRE_BIT(16)
#define TF1_GENRE_TYPE TF1_GENRE_BIT(17)
#define TF1_GENRE_RETURN_CARD TF1_GENRE_BIT(18)
#define TF1_GENRE_DRAW TF1_GENRE_BIT(19)
#define TF1_GENRE_SEARCH_DECK TF1_GENRE_BIT(20)
#define TF1_GENRE_RECOVER_FROM_GRAVEYARD TF1_GENRE_BIT(21)
#define TF1_GENRE_CHANGE_ATK_DEF TF1_GENRE_BIT(22)
#define TF1_GENRE_PIERCE TF1_GENRE_BIT(23)
#define TF1_GENRE_INDESTRUCTIBLE TF1_GENRE_BIT(24)
#define TF1_GENRE_RESTRICT_ATTACK TF1_GENRE_BIT(25)
#define TF1_GENRE_DIRECT_ATTACK TF1_GENRE_BIT(26)
#define TF1_GENRE_MULTIPLE_ATTACK TF1_GENRE_BIT(27)
#define TF1_GENRE_DAMAGE_LP TF1_GENRE_BIT(28)
#define TF1_GENRE_LP_RECOVERY TF1_GENRE_BIT(29)
#define TF1_GENRE_SPELL_COUNTER TF1_GENRE_BIT(30)
#define TF1_GENRE_GAMBLE TF1_GENRE_BIT(31)
#define TF1_GENRE_SPECIAL_SUMMON TF1_GENRE_BIT(32)
#define TF1_GENRE_NO_NORMAL_SUMMON TF1_GENRE_BIT(33)
#define TF1_GENRE_GAME_ORIGINAL TF1_GENRE_BIT(34)

/* Note: tags classify cards for UI/search; they do not enforce duel rules. */
#define TF1_NEW_CARD(ID, NAME, EFX, EFX_COUNT, ...) \
    typedef char tf1_new_card_id_##ID##_in_vanilla_range[(ID >= TF1_NEW_CARD_ID_MIN && ID <= TF1_NEW_CARD_ID_MAX) ? 1 : -1]; \
    const Tf1Card tf1_card_##ID = { (ID), (EFX_COUNT), TF1_CARD_FLAG_NEW_CARD, (NAME), (EFX), NULL }; \
    const Tf1NewCard tf1_new_card_##ID = { .card_id = (ID), .name = (NAME), .effects = (EFX), .effect_count = (EFX_COUNT), __VA_ARGS__ }

/* No hidden allocation: a pointer returned by lookup is PRX-owned and stable. */
enum Tf1NewCardStatus {
    TF1_NEW_CARD_OK = 0,
    TF1_NEW_CARD_ERROR_ARGUMENT = -1,
    TF1_NEW_CARD_ERROR_PROPERTIES = -2,
    TF1_NEW_CARD_ERROR_TAGS = -3,
    TF1_NEW_CARD_ERROR_IMAGES = -4,
    TF1_NEW_CARD_ERROR_EFFECTS = -5,
    TF1_NEW_CARD_ERROR_FUSION = -6,
    TF1_NEW_CARD_ERROR_RITUAL = -7,
    TF1_NEW_CARD_ERROR_DUPLICATE = -8,
    TF1_NEW_CARD_ERROR_RESTRICTION = -9
};

int tf1_new_card_validate(const Tf1NewCard *card);
/* No in-PRX images required for dynamically loaded GIM assets. */
int tf1_new_card_validate_metadata(const Tf1NewCard *card);
/* Returns 0..3 copies; -1 if invalid enum or missing card. */
int tf1_new_card_allowed_copies(const Tf1NewCard *card);
int tf1_new_cards_validate_all(void);
/* Passwords are decimal uint32 values, not BCD or 8-character strings. */
const Tf1NewCard *tf1_new_card_find_password(uint32_t password);
const Tf1NewCard *tf1_new_card_find(uint16_t card_id);
const Tf1FusionRecipe *tf1_new_fusion_find(uint16_t fusion_id, uint16_t *count);
const Tf1RitualRecipe *tf1_new_ritual_find(uint16_t ritual_id, uint16_t *count);
const Tf1ImageAsset *tf1_new_image_find(uint16_t card_id, int image_kind);
/* Writes the original two little-endian 32-bit CARD_Prop words. */
int tf1_new_card_pack_prop(const Tf1NewCard *card, uint32_t words[2]);
/* Writes one packed native Ritual recipe. */
int tf1_new_card_pack_ritual(const Tf1RitualRecipe *recipe, uint32_t *word);

enum { TF1_IMAGE_HIGH = 0, TF1_IMAGE_MEDIUM = 1, TF1_IMAGE_THUMBNAIL = 2 };
typedef char Tf1FusionRecipe_must_be_8_bytes[sizeof(Tf1FusionRecipe) == 8 ? 1 : -1];

#endif
