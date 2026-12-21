/* Multi-card G1 subscription test using the production registry and adapters.
 * No PPSSPP runtime or synthetic native outcome is claimed. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "tf1_multi_trigger_probe.h"
#include "tf1_normal_trigger_probe.h"
#include "tf1_fusion_trigger_probe.h"
#include "tf1_lua_native.h"
#include "tf1_dynamic_cards.h"
#include "tf1_registry.h"

static Tf1NewCard cards[4];
static Tf1LuaNativeProgram programs[4];
static unsigned checks, resolves;
static uint32_t last_check_id, last_resolve_id;
static int allow=1;
void tf1_ftp_bridge(void) {}
void tf1_ntp_bridge(void) {}
unsigned tf1_lua_native_program_count(void) {return 4;}
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned index) {
    return index<4?&programs[index]:NULL;
}
const Tf1LuaNativeProgram *tf1_lua_native_program_find(uint16_t id) {
    unsigned i;
    for(i=0;i<4;++i)if(programs[i].card_id==id) return &programs[i];
    return NULL;
}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    unsigned i;
    for(i=0;i<4;++i)if(cards[i].card_id==id)return &cards[i];
    return NULL;
}
int tf1_lua_native_check_cost(Tf1EffectContext *ctx,int p) {(void)ctx;(void)p;return 0;}
int tf1_lua_native_prepare_cost(Tf1EffectContext *ctx,Tf1EffectContext *prev) {(void)ctx;(void)prev;return 0;}
int tf1_lua_native_check_trigger(Tf1EffectContext *ctx) {
    assert(ctx);
    ++checks;last_check_id=ctx->card_id;
    return allow;
}
int tf1_lua_native_resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev) {
    (void)prev;assert(ctx);
    ++resolves;last_resolve_id=ctx->card_id;
    return 0;
}
static const Tf1CardEffectEntry *lookup(unsigned group,uint16_t id) {
    unsigned i;
    for(i=0;i<g_tf1_custom_group_count[group];++i)
        if(g_tf1_custom_group_table[group][i].card_id==id)
            return &g_tf1_custom_group_table[group][i];
    return NULL;
}
static void simulate(uint16_t id,unsigned code) {
    Tf1EffectContext ctx={0};
    unsigned before=checks,old_resolves=resolves;
    ctx.card_id=id;
    ctx.source_event=(uint16_t)((1u<<12)|(code<<6));
    assert(tf1_mtp_check(&ctx,0)==1);
    assert(checks==before+1 && last_check_id==id);
    assert(tf1_mtp_resolve(&ctx,NULL)==0);
    assert(resolves==old_resolves+1 && last_resolve_id==id);
    ctx.cardref_count=1;
    before=resolves;
    assert(tf1_mtp_resolve(&ctx,NULL)==0 && resolves==before);
    ctx.cardref_count=0;
    ctx.source_event=(uint16_t)((3u<<12)|(code<<6));
    assert(tf1_mtp_check(&ctx,0)==0);
}
int main(void) {
    Tf1EffectContext ctx={0};
    const Tf1CardEffectEntry *entry;
    unsigned i;
    const uint16_t ids[]={6834,6836,6837,6838};
    for(i=0;i<4;++i) {
        cards[i].card_id=programs[i].card_id=ids[i];
        cards[i].properties.kind=(i==3?3u:1u);
        programs[i].group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
        programs[i].on_kind=TF1_LUA_ON_MONSTER_SUMMONED;
        programs[i].runtime_mode=1;
    }
    programs[2].dynamic_target=1; /* invalid candidate must stay OUT */
    tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();
    assert(tf1_mtp_count()==2 && tf1_mtp_card_at(0)==6834 && tf1_mtp_card_at(1)==6836);
    assert(tf1_mtp_card_at(2)==0);
    assert(tf1_ntp_count()==2 && tf1_ftp_count()==3); /* +fusion 6838 */
    assert(!tf1_mtp_is_eligible(6837) && !tf1_mtp_is_eligible(6838));
    assert(tf1_registry_bind(0x10000u)==TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[1]==3); /* 6834 + 6836 + fusion 6838 */
    for (i=0;i<2;++i) {
        entry=lookup(1,ids[i]);
        assert(entry && entry->slot0==(uint32_t)(uintptr_t)&tf1_mtp_resolve);
        assert(entry->slot2==(uint32_t)(uintptr_t)&tf1_mtp_check);
        assert(!entry->slot1 && !entry->slot3 && !entry->slot4);
        assert(!lookup(3,ids[i]));
    }
    entry=lookup(1,6838);
    assert(entry && entry->slot0==(uint32_t)(uintptr_t)&tf1_ftp_lua_resolve);
    assert(!lookup(1,6837));
    ctx.card_id=6834;ctx.source_event=(uint16_t)((1u<<12)|(6u<<6));
    assert(tf1_mtp_check(&ctx,0)==0); /* before hook installation */
    tf1_mtp_set_ready(1);
    simulate(6834,6);simulate(6834,8);
    simulate(6836,6);simulate(6836,8);
    ctx.card_id=6837;
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.card_id=6834;ctx.source_event=(uint16_t)((1u<<12)|(7u<<6));
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    ctx.source_event=(uint16_t)((1u<<12)|(8u<<6));
    allow=0;
    i=resolves;
    assert(tf1_mtp_check(&ctx,0)==0 && resolves==i);
    tf1_mtp_set_ready(0);
    assert(tf1_mtp_check(&ctx,0)==0);
    tf1_mtp_forget();tf1_registry_clear();
    assert(g_tf1_custom_group_count[1]==0);
    /* No loaded candidates is safe (one can duel without any new cards). */
    for(i=0;i<4;++i)programs[i].on_kind=TF1_LUA_ON_NONE;
    tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();
    assert(tf1_mtp_count()==0 && tf1_ntp_count()==0);
    puts("PASS 5G10.51: 2 independent ordinary cards + fusion, unique G1, event6/8, rejects, reset");
    return 0;
}
