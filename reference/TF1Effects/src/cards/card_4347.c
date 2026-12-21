/* Existing Spell 4347: Deck monster to field STANDARD_EFFECT. Four-phase authoring API. */
#include "tf1_spell_program.h"

static const Tf1CardFilter spell_filter = { .flags = TF1_CARD_FILTER_MONSTER | TF1_CARD_FILTER_ATK_MIN | TF1_CARD_FILTER_ATK_MAX | TF1_CARD_FILTER_LEVEL_MAX, .min_atk = 0, .max_atk = 1700, .max_level = 4 };
TF1_SPELL_TARGETS_OFFFIELD(spell_targets, TF1_ZONE_DECK, &spell_filter, NULL, 0u, 1, TF1_SPECIAL_SUMMON_STANDARD_EFFECT);

/* 1. CONDITIONS: viability + native off-field candidate bypass. */
static int spell_conditions(Tf1EffectContext *ctx, int query)
{
    return tf1_spell_check_selection(&spell_targets, ctx, query, NULL);
}

/* 2. COST: none; native slot3 remains zero. */

/* 3. SELECTION: delegates native list UI and identity persistence. */
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    return tf1_spell_select_cards(&spell_targets, ctx, prev);
}

/* 4. RESOLUTION: delegates operation to the proven native API. */
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    (void)effect_special_summon_selected(ctx, 0u, TF1_ZONE_DECK, TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
    return 0;
}

TF1_SPELL_REGISTER(4347, "Spell coverage B: Deck monster to field STANDARD_EFFECT", spell_targets, spell_conditions, NULL, spell_select, spell_resolve);
