#include <assert.h>
#include "tf1_card_program.h"
#include "tf1_stats.h"
extern const Tf1Card tf1_card_4348;
static int feasible = 1, select_stage = 17;
static Tf1Status target_status = TF1_STATUS_OK, identity_status = TF1_STATUS_OK;
static unsigned captures, modified;
static void verify_selection(const Tf1SpellSelection *selection)
{
    assert(selection->kind == TF1_SPELL_FIELD_SELECTION);
    assert(selection->face_filter == TF1_FIELD_FACE_UP);
    assert(selection->field_gate == condition_is_targetable_monster);
}
int condition_is_targetable_monster(Tf1EffectContext *ctx, int player, int position)
{ (void)ctx; (void)player; (void)position; return 1; }
int tf1_spell_check_selection(const Tf1SpellSelection *selection, Tf1EffectContext *ctx,
    int query, const Tf1SpellCost *cost)
{ assert(ctx && query == 7 && !cost); verify_selection(selection); return feasible; }
int tf1_spell_select_cards(const Tf1SpellSelection *selection, Tf1EffectContext *ctx,
    Tf1EffectContext *previous)
{ assert(ctx && !previous); verify_selection(selection); return select_stage; }
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *selection,
    Tf1EffectContext *ctx, int player, int position)
{ (void)ctx; (void)player; (void)position; verify_selection(selection); return 1; }
int tf1_spell_candidate_matches(const Tf1SpellSelection *selection, uint16_t id)
{ (void)id; verify_selection(selection); return 1; }
Tf1Status get_revalidated_target(Tf1EffectContext *ctx, unsigned index, Tf1Target *out)
{
    assert(ctx && index == 0 && out);
    if (target_status == TF1_STATUS_OK) { out->player = 1; out->position = 2; }
    return target_status;
}
Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out)
{
    assert(player == 1 && position == 2 && out); ++captures;
    if (identity_status == TF1_STATUS_OK) *out = (Tf1FieldIdentity){4008, 511, 1, 2};
    return identity_status;
}
Tf1Status effect_modify_stats_while_face_up(Tf1EffectContext *ctx,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta)
{
    assert(ctx && target->card_id == 4008 && target->serial == 511);
    assert(target->player == 1 && target->position == 2 && stat == TF1_STAT_BOTH && delta == 500);
    ++modified; return TF1_STATUS_OK;
}
int main(void)
{
    Tf1EffectContext ctx = {.card_id = 4348};
    const Tf1Effect *effect = &tf1_card_4348.effects[0];
    assert(tf1_card_4348.effect_count == 1 && effect->group == 0);
    assert(effect->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(effect->select_operands.kind == TF1_CALLBACK_LOCAL);
    assert(effect->check_feasibility.target.check_feasibility(&ctx, 7) == 1);
    feasible = 0;
    assert(effect->check_feasibility.target.check_feasibility(&ctx, 7) == 0);
    assert(effect->select_operands.target.select_operands(&ctx, NULL) == 17);
    select_stage = 0;
    assert(effect->select_operands.target.select_operands(&ctx, NULL) == 0);
    target_status = TF1_STATUS_TARGET_UNAVAILABLE;
    assert(effect->resolve.target.resolve(&ctx, NULL) == 0 && captures == 0 && modified == 0);
    target_status = TF1_STATUS_OK; identity_status = TF1_STATUS_TARGET_UNAVAILABLE;
    assert(effect->resolve.target.resolve(&ctx, NULL) == 0 && captures == 1 && modified == 0);
    identity_status = TF1_STATUS_OK;
    assert(effect->resolve.target.resolve(&ctx, NULL) == 0 && captures == 2 && modified == 1);
    return 0;
}
