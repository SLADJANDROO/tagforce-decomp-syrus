#include <assert.h>
#include <stdint.h>
#include "tf1_normal_trigger_probe.h"
#include "tf1_dynamic_cards.h"
#include "tf1_lua_native.h"
static Tf1NewCard card;
static Tf1LuaNativeProgram program;
static unsigned dispatches, conditions;
void tf1_ntp_bridge(void) {}
unsigned tf1_lua_native_program_count(void) {return 1u;}
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned i) {return i==0u?&program:0;}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {return id==card.card_id?&card:0;}
int tf1_lua_native_resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous){
    (void)previous;assert(ctx && ctx->card_id==6834u);++dispatches;return 0;
}
#ifdef TF1_LUA_COST_V1
int tf1_lua_native_check_trigger(Tf1EffectContext *ctx){assert(ctx);++conditions;return 1;}
#endif
void tf1_ntp_test_set_installed(unsigned value);
int main(void) {
    Tf1EffectContext ctx={0};
    card.card_id=program.card_id=6834u;
    card.properties.kind=1u;
    program.group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
    program.runtime_mode=1u;
    program.on_kind=TF1_LUA_ON_MONSTER_SUMMONED;
    tf1_ntp_prepare();
    assert(tf1_ntp_count()==1u && tf1_ntp_card(0)==6834u);
    assert(tf1_ntp_card(1)==0u && tf1_ntp_is_eligible(6834u));
    assert(!tf1_ntp_is_eligible(5655u));
    assert(tf1_ntp_match(6834u)==0); /* disabled until installed */
    tf1_ntp_test_set_installed(1);
    assert(tf1_ntp_match(6834u)==1 && tf1_ntp_match(5655u)==0);
    ctx.card_id=6834u;ctx.source_event=(6u<<6)|(1u<<12);
    assert(tf1_ntp_check(&ctx,0)==1);
    assert(tf1_ntp_resolve(&ctx,0)==0 && dispatches==1);
    ctx.source_event=(8u<<6)|(1u<<12);
    assert(tf1_ntp_check(&ctx,0)==0);
    assert(tf1_ntp_resolve(&ctx,0)==0 && dispatches==1);
    ctx.source_event=(6u<<6)|(1u<<12);ctx.cardref_count=1;
    assert(tf1_ntp_resolve(&ctx,0)==0 && dispatches==1);
    ctx.cardref_count=0;ctx.card_id=5655;
    assert(tf1_ntp_check(&ctx,0)==0);
    assert(tf1_ntp_resolve(&ctx,0)==0 && dispatches==1);
    tf1_ntp_forget();
    assert(!tf1_ntp_match(6834u));
    card.properties.kind=3u;tf1_ntp_prepare();assert(tf1_ntp_count()==0);
    card.properties.kind=1u;program.dynamic_target=1u;
    tf1_ntp_prepare();assert(tf1_ntp_count()==0);
    program.dynamic_target=0u;program.on_kind=TF1_LUA_ON_NONE;
    tf1_ntp_prepare();assert(tf1_ntp_count()==0);
    program.on_kind=TF1_LUA_ON_MONSTER_SUMMONED;program.dynamic_cost=1u;
    tf1_ntp_prepare();assert(tf1_ntp_count()==0);
    program.dynamic_cost=0u;program.cost.kind=TF1_SPELL_COST_LIFEPOINTS;
    tf1_ntp_prepare();assert(tf1_ntp_count()==0);
    assert(dispatches==1);
#ifdef TF1_LUA_COST_V1
    assert(conditions==1u);
#endif
    return 0;
}
