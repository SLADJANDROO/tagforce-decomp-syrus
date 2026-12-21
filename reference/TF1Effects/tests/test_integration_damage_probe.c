#include <assert.h>
#include "tf1_card_program.h"
#include "tf1_damage.h"
extern const Tf1Card tf1_card_4348;
static unsigned dispatched, healed;
static Tf1Status damage_status = TF1_STATUS_OK;
int tf1_spell_check_selection(const Tf1SpellSelection *s, Tf1EffectContext *ctx,
 int query, const Tf1SpellCost *cost)
{ assert(s->kind==TF1_SPELL_NO_SELECTION && ctx && query==7 && !cost); return 1; }
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s, Tf1EffectContext *c, int p, int n)
{ (void)s; (void)c; (void)p; (void)n; return 0; }
int tf1_spell_candidate_matches(const Tf1SpellSelection *s, uint16_t id)
{ (void)s; (void)id; return 0; }
int get_effect_opponent(const Tf1EffectContext *ctx) {return (ctx->source_event & 1u)^1u;}
Tf1Status effect_deal_damage(Tf1EffectContext *ctx, int player, unsigned amount)
{ assert(ctx && amount==700 && player==get_effect_opponent(ctx)); ++dispatched; return damage_status; }
Tf1Status effect_gain_lifepoints(Tf1EffectContext *ctx, unsigned amount)
{ assert(ctx && amount==300 && dispatched==healed+1); ++healed; return TF1_STATUS_OK; }
int main(void)
{
 Tf1EffectContext ctx={.card_id=4348};
 const Tf1Effect *fx=&tf1_card_4348.effects[0];
 assert(tf1_card_4348.effect_count==1 && fx->group==0);
 assert(!tf1_card_4348.enumerate_candidates);
 assert(fx->prepare_cost.kind==TF1_CALLBACK_NONE && fx->select_operands.kind==TF1_CALLBACK_NONE);
 assert(fx->check_feasibility.target.check_feasibility(&ctx,7)==1);
 assert(fx->resolve.target.resolve(&ctx,0)==0 && dispatched==1 && healed==1);
 ctx.source_event=1;
 assert(fx->resolve.target.resolve(&ctx,0)==0 && dispatched==2 && healed==2);
 damage_status=TF1_STATUS_ENGINE_UNAVAILABLE;
 assert(fx->resolve.target.resolve(&ctx,0)==0 && dispatched==3 && healed==2);
 return 0;
}
