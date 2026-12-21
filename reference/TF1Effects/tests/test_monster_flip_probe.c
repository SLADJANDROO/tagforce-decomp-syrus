#include <assert.h>
#include "tf1_card_program.h"
extern const Tf1Card tf1_card_4434;
static unsigned gains;
static int feasible = 1;
int tf1_spell_check_selection(const Tf1SpellSelection *selection, Tf1EffectContext *ctx,
    int query, const Tf1SpellCost *cost)
{ assert(ctx && query == 7 && !cost && selection->kind == TF1_SPELL_NO_SELECTION); return feasible; }
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s, Tf1EffectContext *c, int p, int n)
{ (void)s; (void)c; (void)p; (void)n; return 0; }
int tf1_spell_candidate_matches(const Tf1SpellSelection *s, uint16_t id)
{ (void)s; (void)id; return 0; }
Tf1Status effect_gain_lifepoints(Tf1EffectContext *ctx, unsigned amount)
{ assert(ctx && ctx->card_id == 4434 && amount == 1000u); ++gains; return TF1_STATUS_OK; }
int main(void)
{
    Tf1EffectContext ctx = {.card_id = 4434};
    const Tf1Effect *effect = &tf1_card_4434.effects[0];
    assert(tf1_card_4434.effect_count == 1 && effect->group == 1);
    assert(!tf1_card_4434.enumerate_candidates && effect->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(effect->select_operands.kind == TF1_CALLBACK_NONE && effect->accept_candidate.kind == TF1_CALLBACK_NONE);
    assert(effect->check_feasibility.target.check_feasibility(&ctx, 7) == 1);
    feasible = 0;
    assert(effect->check_feasibility.target.check_feasibility(&ctx, 7) == 0);
    assert(effect->resolve.target.resolve(&ctx, NULL) == 0 && gains == 1);
    return 0;
}
