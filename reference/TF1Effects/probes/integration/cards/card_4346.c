#include "tf1_card_program.h"
#include "tf1_position.h"
static int reveal_gate(Tf1EffectContext *ctx,int player,int position)
{ return condition_is_targetable_monster(ctx,player,position)
    ; }
TF1_CARD_TARGETS_FIELD_STATE(spell_targets, reveal_gate, NULL, NULL, TF1_FIELD_FACE_DOWN);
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
    (void)effect_reveal_monster(ctx, &identity);
    return 0;
}
TF1_CARD_PROGRAM(4346, reveal_monster, TF1_CARD_ORIGINAL_GROUP_4346,
    spell_targets, spell_conditions, NULL, spell_select, spell_resolve);
static const Tf1Effect programs[] = { reveal_monster };
TF1_CARD_REGISTER_PROGRAMS(4346, "Goblin Secret Remedy: reveal selected face-down monster", programs);
