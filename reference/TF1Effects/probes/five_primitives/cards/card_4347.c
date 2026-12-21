#include "tf1_card_program.h"
#include "tf1_attack.h"
TF1_CARD_TARGETS_FIELD_STATE(spell_targets, condition_is_targetable_monster, NULL, NULL, TF1_FIELD_FACE_UP);
static int spell_conditions(Tf1EffectContext *ctx, int query)
{ return tf1_card_check_selection(&spell_targets, ctx, query, NULL); }
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ return tf1_card_select_cards(&spell_targets, ctx, prev); }
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    Tf1Target target;
    Tf1FieldIdentity identity;
    (void)prev;
    if (get_revalidated_target(ctx, 0u, &target) != TF1_STATUS_OK) return 0;
    if (tf1_capture_field_identity(target.player, target.position, &identity) != TF1_STATUS_OK) return 0;
    (void)effect_prevent_attack_until_end_turn(ctx,&identity);
    return 0;
}
TF1_CARD_PROGRAM(4347, cover_monster, TF1_CARD_ORIGINAL_GROUP_4347,
    spell_targets, spell_conditions, NULL, spell_select, spell_resolve);
static const Tf1Effect programs[] = { cover_monster };
TF1_CARD_REGISTER_PROGRAMS(4347, "Soul of the Pure: prevent attack until End Turn", programs);
