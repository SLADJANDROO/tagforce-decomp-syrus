#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "tf1_multi_trigger_probe.h"
#include "tf1_registry.h"
#include "tf1_fusion_trigger_probe.h"
#include "tf1_normal_trigger_probe.h"
#include "tf1_lua_native.h"
#include "tf1_dynamic_cards.h"

static Tf1NewCard card;
static Tf1LuaNativeProgram plan;
static unsigned check_calls,resolve_calls,normal_resolves,special_resolves;
static int condition_result=1;
void tf1_ftp_bridge(void) {}
void tf1_ntp_bridge(void) {}
unsigned tf1_lua_native_program_count(void) {return 1u;}
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned i) {return i?NULL:&plan;}
const Tf1LuaNativeProgram *tf1_lua_native_program_find(uint16_t id) {
    return id==plan.card_id?&plan:NULL;
}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {return id==card.card_id?&card:NULL;}
int tf1_lua_native_check_cost(Tf1EffectContext *ctx,int parameter) { (void)ctx;(void)parameter;return 0; }
int tf1_lua_native_prepare_cost(Tf1EffectContext *ctx,Tf1EffectContext *previous) {
    (void)ctx;(void)previous;return 0;
}
int tf1_lua_native_check_trigger(Tf1EffectContext *ctx) {
    assert(ctx && ctx->card_id==6834u);
    ++check_calls;
    return condition_result;
}
int tf1_lua_native_resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous) {
    unsigned code;
    (void)previous;
    assert(ctx && ctx->card_id==6834u);
    ++resolve_calls;
    code=(ctx->source_event>>6)&63u;
    if(code==6u) ++normal_resolves;
    else if(code==8u) ++special_resolves;
    else assert(0);
    return 0; /* exactly as native resolve can return zero on success */
}
int main(void) {
    Tf1EffectContext ctx={0};
    card.card_id=plan.card_id=6834u;
    card.properties.kind=1u;
    plan.group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
    plan.on_kind=TF1_LUA_ON_MONSTER_SUMMONED;
    plan.runtime_mode=1u;
    tf1_mtp_prepare();
    tf1_ftp_prepare();
    tf1_ntp_prepare();
    assert(tf1_mtp_count()==1u && tf1_mtp_card()==6834u);
    assert(tf1_ftp_count()==1u && tf1_ftp_card(0)==6834u);
    assert(tf1_ntp_count()==1u && tf1_ntp_card(0)==6834u);
    /* One register entry despite 2 native candidates = 1 + (1 - 1). */
    assert(tf1_ftp_count()+tf1_ntp_count()-tf1_mtp_count()==1u);
    /* Actual registry build, not a mocked count. Original code enforces unique G1. */
    assert(tf1_registry_bind(0x10000u)==TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[TF1_EFFECT_GROUP_FIELD_REVEAL]==1u);
    assert(g_tf1_custom_group_table[TF1_EFFECT_GROUP_FIELD_REVEAL][0].card_id==6834u);
    assert(g_tf1_custom_group_table[TF1_EFFECT_GROUP_FIELD_REVEAL][0].slot0==
           (uint32_t)(uintptr_t)&tf1_mtp_resolve);
    assert(g_tf1_custom_group_table[TF1_EFFECT_GROUP_FIELD_REVEAL][0].slot2==
           (uint32_t)(uintptr_t)&tf1_mtp_check);
    assert(g_tf1_custom_group_count[TF1_EFFECT_GROUP_FACEUP_MANUAL]==0u);
    assert(!tf1_mtp_is_eligible(6639u) && !tf1_ntp_is_eligible(5655u));
    ctx.card_id=6834u;
    ctx.source_event=(uint16_t)((6u<<6)|(1u<<12));
    assert(tf1_mtp_check(&ctx,0)==0); /* disabled until both hooks installed */
    tf1_mtp_set_ready(1);
    assert(tf1_mtp_check(&ctx,0)==1);
    assert(tf1_mtp_resolve(&ctx,NULL)==0);
    assert(normal_resolves==1u && special_resolves==0u);
    ctx.source_event=(uint16_t)((8u<<6)|(1u<<12));
    assert(tf1_mtp_check(&ctx,0)==1);
    assert(tf1_mtp_resolve(&ctx,NULL)==0);
    assert(normal_resolves==1u && special_resolves==1u);
    assert(check_calls==2u && resolve_calls==2u);
    condition_result=0;
    assert(tf1_mtp_check(&ctx,0)==0); /* condition rejection */
    assert(resolve_calls==2u);        /* no resolution occurs in slot2 */
    condition_result=1;
    ctx.source_event=(uint16_t)((7u<<6)|(1u<<12));
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.source_event=(uint16_t)((8u<<6)|(3u<<12));
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.source_event=(uint16_t)((8u<<6)|(1u<<12));
    ctx.cardref_count=1;
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.cardref_count=0;ctx.card_id=6639;
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.card_id=6834u;
    tf1_mtp_set_ready(0); /* one hook failed to install */
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    tf1_mtp_forget();
    tf1_mtp_prepare();
    plan.dynamic_target=1;tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();
    assert(tf1_mtp_count()==0u && tf1_ntp_count()==0u && tf1_ftp_count()==0u);
    plan.dynamic_target=0;plan.dynamic_cost=1;
    tf1_mtp_prepare();assert(tf1_mtp_count()==0u);
    plan.dynamic_cost=0;plan.on_kind=TF1_LUA_ON_NONE;
    tf1_mtp_prepare();assert(tf1_mtp_count()==0u);
    plan.on_kind=TF1_LUA_ON_MONSTER_SUMMONED;card.properties.kind=3u;
    tf1_mtp_prepare();assert(tf1_mtp_count()==0u);
    puts("PASS 5G10.50 broker host: same card normal+special, fail-closed, one G1 count");
    return 0;
}
