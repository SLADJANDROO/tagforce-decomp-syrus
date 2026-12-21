#include <assert.h>
#include "tf1_card_program.h"
#include "tf1_chain.h"
extern const Tf1Card tf1_card_4863;
static int payable=1, native_stage;
static unsigned paid, negated, gained;
int condition_native_counter_response(const Tf1EffectContext *ctx, int query, Tf1ResponseSource source)
{ assert(ctx && source == TF1_RESPONSE_SOURCE_TRAP); return query == 7; }
int tf1_spell_check_selection(const Tf1SpellSelection *sel, Tf1EffectContext *ctx, int query, const Tf1SpellCost *cost)
{ (void)query; assert(ctx && sel->kind == TF1_SPELL_NO_SELECTION && cost->kind == TF1_SPELL_COST_LIFEPOINTS && cost->amount == 1000); return payable; }
int tf1_spell_prepare_cost(Tf1EffectContext *ctx, const Tf1SpellCost *cost)
{ assert(ctx && cost->amount == 1000); ++paid; return 1; }
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *sel, Tf1EffectContext *ctx, int player, int position)
{ (void)sel; (void)ctx; (void)player; (void)position; return 0; }
int tf1_spell_candidate_matches(const Tf1SpellSelection *sel, uint16_t id)
{ (void)sel; (void)id; return 0; }
int condition_effect_is_negated(const Tf1EffectContext *ctx) { return ctx && (ctx->runtime_flags & 2u); }
int condition_effect_is_terminal(const Tf1EffectContext *ctx) { return ctx && (ctx->runtime_flags & 8u); }
int tf1_resolve_negate_and_destroy_previous(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ assert(ctx && previous); ++negated; if (!native_stage) previous->runtime_flags |= 0x0E; return native_stage; }
Tf1Status effect_gain_lifepoints(Tf1EffectContext *ctx, unsigned amount)
{ assert(ctx && amount == 500); ++gained; return TF1_STATUS_OK; }
int main(void)
{
    Tf1EffectContext ctx={.card_id=4863}, previous={.card_id=4335};
    const Tf1Effect *fx=&tf1_card_4863.effects[0];
    assert(tf1_card_4863.effect_count==1 && fx->group==0 && !tf1_card_4863.enumerate_candidates);
    assert(fx->accept_candidate.kind==TF1_CALLBACK_NONE && fx->select_operands.kind==TF1_CALLBACK_NONE);
    assert(fx->prepare_cost.kind==TF1_CALLBACK_LOCAL);
    assert(!fx->check_feasibility.target.check_feasibility(&ctx,0));
    assert(fx->check_feasibility.target.check_feasibility(&ctx,7)==1);
    payable=0; assert(!fx->check_feasibility.target.check_feasibility(&ctx,7)); payable=1;
    assert(fx->prepare_cost.target.prepare_cost(&ctx,NULL)==1 && paid==1);
    native_stage=17;
    assert(fx->resolve.target.resolve(&ctx,&previous)==17 && negated==1 && gained==0);
    native_stage=0;
    assert(fx->resolve.target.resolve(&ctx,&previous)==0 && negated==2 && gained==1);
    assert(fx->resolve.target.resolve(&ctx,&previous)==0 && negated==2 && gained==1);
    assert(fx->resolve.target.resolve(&ctx,NULL)==0 && gained==1);
    return 0;
}
