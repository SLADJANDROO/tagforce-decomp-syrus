#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include "tf1_fusion_trigger_probe.h"
#include "tf1_dynamic_cards.h"
#include "tf1_lua_native.h"
#ifndef TF1_FTP_AB_VARIANT
#define TF1_FTP_AB_VARIANT 0
#endif

/* Host fixture: no PSP runtime. Tests wiring only, not real LP changes. */
static Tf1NewCard cards[9];
static Tf1LuaNativeProgram plans[9];
static unsigned lua_calls;
static uint16_t lua_card;
void tf1_ftp_bridge(void) {} /* Production build provides MIPS assembler. */
unsigned tf1_lua_native_program_count(void) { return 9u; }
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned i) {
    return i < 9u ? &plans[i] : NULL;
}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    unsigned i;
    for (i=0; i<9u; ++i) if (cards[i].card_id==id) return &cards[i];
    return NULL;
}
int tf1_lua_native_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    (void)previous;
    ++lua_calls;
    lua_card=ctx->card_id;
    return 0;
}
int main(void) {
    Tf1EffectContext ctx={0};
    /* 6830 is the sole safe plan. Every other plan tests one exclusion. */
    unsigned i;
    const uint16_t ids[9]={6830u,6831u,6832u,6833u,6834u,6835u,6836u,6837u,6639u};
    for (i=0; i<9u; ++i) {
        cards[i].card_id=plans[i].card_id=ids[i];
        cards[i].properties.kind=3u;
        plans[i].group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
        plans[i].runtime_mode=1u;
    }
    plans[1].dynamic_target=1u;
    plans[2].dynamic_cost=1u;
    plans[3].dynamic_condition=1u;
    plans[4].cost.kind=TF1_SPELL_COST_LIFEPOINTS;
    plans[4].cost.amount=100u;
    plans[5].runtime_mode=0u;
    plans[6].group=TF1_EFFECT_GROUP_FIELD_REVEAL;
    cards[7].properties.kind=5u; /* Ritual effect not a fusion effect. */
    cards[8].properties.kind=1u; /* Vanilla remains untouched. */
    assert(tf1_ftp_ab_variant() == (unsigned)TF1_FTP_AB_VARIANT);
    assert(tf1_ftp_ab_target_offset() == (TF1_FTP_AB_VARIANT ? 0x1FE9Cu : 0x1FEFCu));
    tf1_ftp_prepare();
    assert(tf1_ftp_count()==1u); /* Legacy 5G10.5 implicit eligibility preserved. */
    assert(tf1_ftp_card(0u)==6830u);
    assert(tf1_ftp_card(1u)==0u);
    assert(tf1_ftp_is_eligible(6830u));
    for (i=1; i<9u; ++i) assert(!tf1_ftp_is_eligible(ids[i]));
    assert(tf1_ftp_match(6830u)==0); /* Not installed yet. */
    ctx.card_id=6830u;
    ctx.source_event=(uint16_t)((8u << 6) | (1u << 12));
    assert(tf1_ftp_check(&ctx,0)==1);
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(lua_calls==1u && lua_card==6830u);
    ctx.cardref_count=1u; /* Never resolve a target in this milestone. */
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(lua_calls==1u);
    ctx.cardref_count=0u;
    ctx.source_event=(uint16_t)((6u << 6) | (1u << 12));
    assert(tf1_ftp_check(&ctx,0)==0);
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(lua_calls==1u);
    ctx.card_id=6831u; /* Excluded plan. */
    ctx.source_event=(uint16_t)((8u << 6) | (1u << 12));
    assert(tf1_ftp_check(&ctx,0)==0);
    assert(tf1_ftp_lua_resolve(&ctx,NULL)==0);
    assert(lua_calls==1u);
    assert(tf1_ftp_lua_resolve(NULL,NULL)==0);
    assert(lua_calls==1u);
    return 0;
}
