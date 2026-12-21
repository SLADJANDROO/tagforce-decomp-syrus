/* 5G10.52: production G1 registry + all THREE native self windows.
 * No PSP runtime inferred from this host test. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "tf1_multi_trigger_probe.h"
#include "tf1_normal_trigger_probe.h"
#include "tf1_fusion_trigger_probe.h"
#include "tf1_flip_trigger_probe.h"
#include "tf1_lua_native.h"
#include "tf1_dynamic_cards.h"
#include "tf1_registry.h"
static Tf1NewCard cards[5];
static Tf1LuaNativeProgram programs[5];
static unsigned checks,resolves;
static int allowed=1;
void tf1_ftp_bridge(void) {}
void tf1_ntp_bridge(void) {}
void tf1_flp_bridge(void) {}
unsigned tf1_lua_native_program_count(void) {return 5;}
const Tf1LuaNativeProgram *tf1_lua_native_program_at(unsigned i) {return i<5?&programs[i]:NULL;}
const Tf1LuaNativeProgram *tf1_lua_native_program_find(uint16_t id) {
    unsigned i;for(i=0;i<5;++i) if(programs[i].card_id==id)return &programs[i];return NULL;
}
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    unsigned i;for(i=0;i<5;++i)if(cards[i].card_id==id)return &cards[i];return NULL;
}
int tf1_lua_native_check_cost(Tf1EffectContext *c,int p) {(void)c;(void)p;return 0;}
int tf1_lua_native_prepare_cost(Tf1EffectContext *c,Tf1EffectContext *p) {(void)c;(void)p;return 0;}
int tf1_lua_native_check_trigger(Tf1EffectContext *c) {assert(c);++checks;return allowed;}
int tf1_lua_native_resolve(Tf1EffectContext *c,Tf1EffectContext *p) {(void)p;assert(c);++resolves;return 0;}
static const Tf1CardEffectEntry *lookup(unsigned group,uint16_t id) {
    unsigned i;for(i=0;i<g_tf1_custom_group_count[group];++i)
        if(g_tf1_custom_group_table[group][i].card_id==id)
            return &g_tf1_custom_group_table[group][i];
    return NULL;
}
int main(void) {
    unsigned i;
    Tf1EffectContext ctx={0};
    const Tf1CardEffectEntry *e;
    const uint16_t ids[]={6834,6836,6839,6837,6838};
    for(i=0;i<5;++i) {
        cards[i].card_id=programs[i].card_id=ids[i];
        cards[i].properties.kind=(i==4?3u:1u);
        programs[i].group=TF1_EFFECT_GROUP_FACEUP_MANUAL;
        programs[i].on_kind=TF1_LUA_ON_MONSTER_SUMMONED;
        programs[i].runtime_mode=1;
    }
    programs[3].dynamic_target=1;
    tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();tf1_flp_prepare();
    assert(tf1_mtp_count()==3 && tf1_ntp_count()==3 && tf1_flp_count()==3 && tf1_ftp_count()==4);
    assert(tf1_mtp_card_at(0)==6834 && tf1_mtp_card_at(1)==6836 && tf1_mtp_card_at(2)==6839);
    assert(!tf1_mtp_is_eligible(6837) && !tf1_mtp_is_eligible(6838));
    assert(tf1_registry_bind(0x10000u)==TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[1]==4);
    for (i=0;i<3;++i) {
        e=lookup(1,ids[i]);
        assert(e && e->slot0==(uint32_t)(uintptr_t)&tf1_mtp_resolve);
        assert(e->slot2==(uint32_t)(uintptr_t)&tf1_mtp_check);
        assert(!e->slot1 && !e->slot3 && !e->slot4 && !lookup(3,ids[i]));
    }
    e=lookup(1,6838);
    assert(e && e->slot0==(uint32_t)(uintptr_t)&tf1_ftp_lua_resolve);
    assert(!lookup(1,6837));
    assert(tf1_flp_match(6839)==0); /* blocked until bridge is live */
    tf1_flp_test_set_installed(1);
    assert(tf1_flp_match(6834)==1 && tf1_flp_match(6836)==1 && tf1_flp_match(6839)==1);
    assert(tf1_flp_match(4101)==0 && tf1_flp_match(6838)==0);
    ctx.card_id=6839;ctx.source_event=(uint16_t)((1u<<12)|(7u<<6));
    assert(tf1_mtp_check(&ctx,0)==0); /* blocked while any hook unready */
    tf1_mtp_set_ready(1);
    for(i=6;i<=8;++i) {
        unsigned b=checks,r=resolves;
        ctx.source_event=(uint16_t)((1u<<12)|(i<<6));
        assert(tf1_mtp_check(&ctx,0)==1 && checks==b+1);
        assert(tf1_mtp_resolve(&ctx,NULL)==0 && resolves==r+1);
        ctx.cardref_count=1;
        assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0 && resolves==r+1);
        ctx.cardref_count=0;
        ctx.source_event=(uint16_t)((3u<<12)|(i<<6));
        assert(tf1_mtp_check(&ctx,0)==0);
    }
    ctx.source_event=(uint16_t)((1u<<12)|(7u<<6));
    allowed=0;assert(tf1_mtp_check(&ctx,0)==0);allowed=1;
    ctx.source_event=(uint16_t)((1u<<12)|(9u<<6));
    assert(tf1_mtp_check(&ctx,0)==0 && tf1_mtp_resolve(&ctx,NULL)==0);
    tf1_flp_forget();assert(tf1_flp_match(6839)==0);
    tf1_mtp_forget();tf1_registry_clear();
    for(i=0;i<5;++i)programs[i].on_kind=TF1_LUA_ON_NONE;
    tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();tf1_flp_prepare();
    assert(tf1_mtp_count()==0 && tf1_ntp_count()==0 && tf1_flp_count()==0);
    puts("PASS 5G10.52 G1: 3 effect monsters + fusion, unique records, event6/7/8, negative controls");
    return 0;
}
