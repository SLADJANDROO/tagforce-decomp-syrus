#include <assert.h>
#include <stdint.h>
#include <string.h>
#include "tf1_fusion_trigger_probe.h"
#include "tf1_dynamic_cards.h"
#include "tf1_lua_native.h"

/* This tests observation and fail-closed behavior; it is not a PSP duel. */
static Tf1NewCard card;
static Tf1LuaNativeProgram plan;
static unsigned resolve_calls, condition_calls;
void tf1_ftp_bridge(void) {}
unsigned tf1_lua_native_program_count(void) { return 1u; }
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned i) {
    return i==0u ? &plan : NULL;
}
const Tf1LuaNativeProgram *tf1_lua_native_program_find(uint16_t card_id) {
    return card_id==plan.card_id ? &plan : NULL;
}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    return id==card.card_id ? &card : NULL;
}
int tf1_lua_native_check_trigger(Tf1EffectContext *ctx) {
    ++condition_calls;
    return ctx->source_event!=0xffffu;
}
int tf1_lua_native_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    (void)ctx; (void)previous;
    ++resolve_calls;
    return 0;
}
static Tf1FtpTraceSample get(unsigned n) {
    Tf1FtpTraceSample s;
    memset(&s,0,sizeof(s));
    assert(tf1_ftp_trace_at(n,&s));
    return s;
}
int main(void) {
    Tf1EffectContext ctx={0};
    Tf1FtpTraceSample first, second, third;
    unsigned i;
    memset(&card,0,sizeof(card));
    memset(&plan,0,sizeof(plan));
    card.card_id=plan.card_id=6830u;
    card.properties.kind=3u; /* validated fusion_effect TOML */
    plan.group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
    plan.on_kind=TF1_LUA_ON_MONSTER_SUMMONED;
    plan.runtime_mode=1u;
    plan.dynamic_condition=1u;
    tf1_ftp_prepare();
    assert(tf1_ftp_count()==1u);
    assert(tf1_ftp_trace_count()==0u);
    ctx.card_id=6830u;
    ctx.source_event=(uint16_t)((8u<<6)|1u|(3u<<12));
    ctx.runtime_flags=0xa35cu;
    ctx.event_payload=0x12345678u;
    ctx.operand_count=1u;
    ctx.operand[0]=0x9abcu;
    assert(tf1_ftp_check(&ctx,7)==1);
    assert(tf1_ftp_check(&ctx,7)==1); /* coalesced as identical */
    assert(tf1_ftp_trace_count()==1u);
    first=get(0u);
    assert(first.seq==1u && first.stage==1u && first.card_id==6830u);
    assert(first.source_event==ctx.source_event && first.runtime_flags==ctx.runtime_flags);
    assert(first.event_payload==ctx.event_payload && first.first_operand==0x9abcu);
    assert(first.parameter==7 && first.outcome==1);
    assert(first.operand_count==1u && first.cardref_count==0u);
    assert(condition_calls==2u); /* trace never skips a native callback */
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(resolve_calls==1u);
    assert(tf1_ftp_trace_count()==2u);
    second=get(1u);
    assert(second.stage==2u && second.outcome==0 && second.source_event==ctx.source_event);
    ctx.source_event=(uint16_t)(6u<<6);
    assert(tf1_ftp_check(&ctx,9)==0);
    assert(condition_calls==2u); /* irrelevant event rejected before Lua */
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(resolve_calls==1u);
    assert(tf1_ftp_trace_count()==4u);
    third=get(2u);
    assert(third.stage==1u && third.outcome==0 && ((third.source_event>>6)&63u)==6u);
    assert(get(3u).stage==3u); /* rejected slot0 */
    ctx.source_event=(uint16_t)(8u<<6);
    ctx.cardref_count=1u;
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(resolve_calls==1u && get(4u).stage==3u);
    ctx.cardref_count=0u;
    ctx.card_id=6831u;
    assert(tf1_ftp_check(&ctx,0)==0);
    assert(tf1_ftp_trace_count()==5u); /* other cards not recorded */

    /* The callback must remain safe when its bounded queue is saturated. */
    ctx.card_id=6830u;
    for (i=0u;i<200u;++i) {
        ctx.event_payload=0x90000000u+i;
        assert(tf1_ftp_check(&ctx,(int)i)==1);
    }
    assert(tf1_ftp_trace_count()<=64u);
    assert(tf1_ftp_trace_dropped()>0u);
    /* The worker is the only place that drains observations. */
    for (i=0u;i<75u*10u;++i) tf1_ftp_worker_tick();
    assert(tf1_ftp_trace_count()==0u);
    assert(tf1_ftp_check(&ctx,777)==1);
    assert(tf1_ftp_trace_count()==1u);
    tf1_ftp_forget();
    assert(tf1_ftp_trace_count()==0u && tf1_ftp_trace_dropped()==0u);
    assert(tf1_ftp_trace_at(0u,&first)==0);
    /* 5G10.8: observe the existing native candidate-ID branch before
     * Group 1. This must not run Lua or mutate native callback behavior. */
    tf1_ftp_prepare();
    tf1_ftp_test_set_installed(1u);
    assert(tf1_ftp_match(6831u)==0); /* not a registered custom Fusion */
    assert(tf1_ftp_trace_count()==0u);
    assert(tf1_ftp_match(6830u)==1);
    assert(tf1_ftp_match(6830u)==1); /* consecutive lookup deduplicated */
    assert(tf1_ftp_trace_count()==1u);
    first=get(0u);
    assert(first.stage==0u && first.card_id==6830u && first.outcome==1);
    assert(first.source_event==0u && first.runtime_flags==0u);
    assert(first.event_payload==0u && first.operand_count==0u);
    assert(resolve_calls==1u); /* no extra Lua resolution from stage 0 */
    ctx.card_id=6830u;
    ctx.cardref_count=0u;
    ctx.source_event=(uint16_t)(8u<<6);
    assert(tf1_ftp_check(&ctx,0)==1);
    assert(tf1_ftp_trace_count()==2u);
    assert(get(1u).stage==1u && get(1u).seq>first.seq);
    tf1_ftp_forget();
    assert(tf1_ftp_trace_count()==0u);
    return 0;
}
