#include "tf1_card_program.h"
#include "tf1_counters.h"
static int counter_gate(Tf1EffectContext *ctx,int p,int pos)
{return condition_is_targetable_monster(ctx,p,pos)&&get_native_counter_capacity(get_field_card_id(p,pos))>0;}
TF1_CARD_TARGETS_FIELD_STATE(spell_targets, counter_gate, NULL, NULL, TF1_FIELD_FACE_UP);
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
    int n=get_native_counter_count(identity.player,identity.position);
    if(n>=0)(void)effect_change_native_counters(ctx,&identity,n>=2?-2:2);
    return 0;
}
TF1_CARD_PROGRAM(4344, cover_monster, TF1_CARD_ORIGINAL_GROUP_4344,
    spell_targets, spell_conditions, NULL, spell_select, spell_resolve);
static const Tf1Effect programs[] = { cover_monster };
TF1_CARD_REGISTER_PROGRAMS(4344, "Mooyan Curry: toggle two native counters", programs);
