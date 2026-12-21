#define _GNU_SOURCE
#define TF1_HOST_TEST_COUNTED_OFFFIELD_KIND
#define TF1_HOST_TEST_COUNTED_DECK_ACTIONS
#define TF1_HOST_TEST_COUNTED_OFFFIELD_SELECTION
#define get_selected_target legacy_field_getter
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#undef get_selected_target
#include <sys/mman.h>
#include "tf1_candidate_registry.h"
#include "tf1_dynamic_cards.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned char *image;
static unsigned phase,list_calls,selector_calls,enumerations,field_reads,moves,discards;
static unsigned live_card_id=6312,kind_checks;
int condition_card_is_monster(uint16_t id) {++kind_checks;return id==6312;}
int condition_card_is_spell(uint16_t id) {++kind_checks;return id==4348 || id==4340;}
int condition_card_is_trap(uint16_t id) {++kind_checks;return id==5183;}
int condition_card_is_nonfield_spell(uint16_t id) {++kind_checks;return id==4348;}
int condition_card_is_field_spell(uint16_t id) {++kind_checks;return id==4340;}
static unsigned hand_banishes;
static unsigned selected_returns;
static unsigned banishes;
static unsigned shuffles,last_shuffle_player;
static int reject_move;
Tf1Status effect_mill_top_deck(Tf1EffectContext *c,int p,unsigned n) {(void)c;(void)p;(void)n;return TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1Status effect_shuffle_deck_for_player(int player) {++shuffles;last_shuffle_player=(unsigned)player;return TF1_STATUS_OK;}
static unsigned chosen,selected_serial,live_zone,live_player,live_index,live_serial,available;
static int missing_reference,corrupt_count;
static Tf1NewCard manual_card={.card_id=6831,.properties={.kind=1}};
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {return id==6831?&manual_card:NULL;}
static uint32_t *word(unsigned offset) {return (uint32_t *)(image+offset);}
static uint32_t jal(unsigned target) {return 0x0C000000u|(((g_tf1_duel_text_addr+target)>>2)&0x03FFFFFFu);}
static void pristine(void) {
    *word(0xB8BC8)=0x27BDFFF0u;*word(0xB8BCC)=0x00A04821u;
    *word(0xB8C28)=0x27BDFFF0u;*word(0xB8C2C)=0xAFBF000Cu;
    *word(0x67A70)=*word(0xA466C)=jal(0xB8C28);
    *word(0xA46CC)=jal(0x470F0);
    *word(0x47158)=*word(0x5A34)=jal(0xB8BC8);
}
static void restored(void) {
    assert(*word(0x67A70)==jal(0xB8C28) && *word(0xA466C)==jal(0xB8C28));
    assert(*word(0xA46CC)==jal(0x470F0));
    assert(*word(0x47158)==jal(0xB8BC8) && *word(0x5A34)==jal(0xB8BC8));
    assert(tf1_candidate_current_context(ctx.card_id)==NULL);
}
void sceKernelDcacheWritebackInvalidateAll(void) {}
void sceKernelIcacheInvalidateAll(void) {}
unsigned candidates_add_from_zone(int player,Tf1OffFieldZone zone,Tf1CardPredicate predicate) {
    const Tf1EffectContext *current=tf1_candidate_current_context(ctx.card_id);
    assert(current==&ctx && player==get_effect_controller(&ctx));
    assert(!predicate || predicate==condition_card_is_monster || predicate==condition_card_is_spell || predicate==condition_card_is_trap ||
           predicate==condition_card_is_nonfield_spell || predicate==condition_card_is_field_spell);
    assert(zone==TF1_ZONE_HAND || zone==TF1_ZONE_GRAVEYARD || zone==TF1_ZONE_DECK || zone==TF1_ZONE_BANISHED);
    {unsigned count=available;
     if(predicate) {
         static const uint16_t ids[]={6312,4348,5183,4340};unsigned i;count=0;
         for(i=0;i<available && i<4;++i)count+=(predicate(ids[i])!=0);
     }
     ++enumerations;*word(0x10D8E8)+=count;return count;}
}
int condition_has_off_field_candidates(const Tf1EffectContext *current,unsigned minimum) {
    int count;
    assert(minimum==1 && current==&ctx);
    assert(tf1_candidate_has_custom(current->card_id));
    count=tf1_candidate_dispatch_context_count(current,get_effect_controller(current),0);
    return count>=(int)minimum;
}
int tf1_host_test_native_list_build(int player,int mode,uint32_t id,uint32_t parameter) {
    assert(mode==6 && id==ctx.card_id && player==get_effect_controller(&ctx));
    assert(*word(0x47158)!=jal(0xB8BC8) && *word(0x5A34)!=jal(0xB8BC8));
    ++list_calls;
    return tf1_candidate_dispatch_reset_custom(player,id,parameter)>=0?0:-1;
}
int tf1_host_test_native_selector(Tf1EffectContext *current,Tf1EffectContext *previous) {
    (void)previous;assert(current==&ctx);++selector_calls;
    assert(*word(0xA466C)!=jal(0xB8C28) && *word(0xA46CC)!=jal(0x470F0));
    if(phase==0) {
        int count;
        current->cardref_count=current->operand_count=0;
        count=tf1_candidate_dispatch_delta_custom(get_effect_controller(current),current->card_id,0);
        if(!count)return 1; /* exact native empty-pool positive completion */
        phase=1;return 0;
    }
    if(phase==1) {
        assert(tf1_candidate_dispatch_effect_list_custom(get_effect_controller(current),6,current->card_id,0)==0);
        phase=2;return 0;
    }
    if(phase==2) {
        phase=3;
        if(missing_reference)return 1;
        selected_serial=(chosen?30u:18u)+(unsigned)get_effect_controller(current);
        current->cardref_count=1;current->operand_count=corrupt_count?0:1;
        current->operand[0]=(uint16_t)((selected_serial<<5)|((live_zone&15u)<<1)|live_player);
        return 1;
    }
    return 1;
}
int tf1_host_exact2_selector(Tf1EffectContext *c,Tf1EffectContext *p) {(void)c;(void)p;return -1;}
int tf1_host_up_to2_selector(Tf1EffectContext *c,Tf1EffectContext *p) {(void)c;(void)p;return -1;}
int tf1_host_append1_selector(Tf1EffectContext *c,Tf1EffectContext *p) {(void)c;(void)p;return -1;}
int select_off_field_cards(Tf1EffectContext *current,Tf1EffectContext *previous) {
    return tf1_candidate_dispatch_selector_custom(current,previous);
}
Tf1Status get_selected_target(Tf1EffectContext *current,unsigned index,Tf1Target *out) {
    ++field_reads;return legacy_field_getter(current,index,out);
}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *current,unsigned index,Tf1OffFieldZone zone,Tf1OffFieldCard *out) {
    unsigned identity;
    assert(current==&ctx && index==0 && out);
    if(current->cardref_count!=1 || current->operand_count!=1)return TF1_STATUS_TARGET_UNAVAILABLE;
    identity=(current->operand[0]>>5)&511u;
    if(identity!=live_serial || live_zone!=(unsigned)zone)return TF1_STATUS_TARGET_UNAVAILABLE;
    *out=(Tf1OffFieldCard){.card_id=(uint16_t)live_card_id,.player=(uint8_t)live_player,.zone=(uint8_t)live_zone,
                          .index=(uint16_t)live_index,.identity=identity};
    return TF1_STATUS_OK;
}
Tf1Status effect_move_selected_to_hand(Tf1EffectContext *current,unsigned index,Tf1OffFieldZone zone) {
    Tf1OffFieldCard card;
    assert(zone==TF1_ZONE_GRAVEYARD || zone==TF1_ZONE_DECK || zone==TF1_ZONE_BANISHED);
    assert(get_selected_off_field_card_in_zone(current,index,zone,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++moves;live_zone=TF1_ZONE_HAND;return TF1_STATUS_OK;
}
Tf1Status effect_discard_selected_hand(Tf1EffectContext *current,unsigned index) {
    Tf1OffFieldCard card;
    assert(get_selected_off_field_card_in_zone(current,index,TF1_ZONE_HAND,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    ++discards;live_zone=TF1_ZONE_GRAVEYARD;return TF1_STATUS_OK;
}
Tf1Status effect_banish_selected_graveyard(Tf1EffectContext *current,unsigned index) {
    Tf1OffFieldCard card;
    assert(get_selected_off_field_card_in_zone(current,index,TF1_ZONE_GRAVEYARD,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++banishes;live_zone=TF1_ZONE_BANISHED;return TF1_STATUS_OK;
}
static Tf1Status selected_shuffle(Tf1EffectContext *current,unsigned index,Tf1OffFieldZone zone) {
    Tf1OffFieldCard card;
    assert(get_selected_off_field_card_in_zone(current,index,zone,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++selected_returns;live_zone=TF1_ZONE_DECK;
    return effect_shuffle_deck_for_player(card.player);
}
Tf1Status effect_shuffle_selected_banished_into_deck(Tf1EffectContext *c,unsigned i) {return selected_shuffle(c,i,TF1_ZONE_BANISHED);}
Tf1Status effect_shuffle_selected_hand_into_deck(Tf1EffectContext *c,unsigned i) {return selected_shuffle(c,i,TF1_ZONE_HAND);}
Tf1Status effect_shuffle_selected_graveyard_into_deck(Tf1EffectContext *c,unsigned i) {return selected_shuffle(c,i,TF1_ZONE_GRAVEYARD);}
Tf1Status effect_banish_selected_hand_facedown(Tf1EffectContext *current,unsigned index) {
    Tf1OffFieldCard card;
    assert(get_selected_off_field_card_in_zone(current,index,TF1_ZONE_HAND,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++hand_banishes;live_zone=TF1_ZONE_BANISHED;return TF1_STATUS_OK;
}
static void begin_kind(unsigned id,unsigned zone,unsigned player,const char *resolve,const char *condition,const char *kind) {
    char script[1600],kind_spec[64]={0};const Tf1LuaNativeProgram *plan;
    const Tf1CardEffectEntry *entry;
    if(kind)snprintf(kind_spec,sizeof(kind_spec),",kind='%s'",kind);
    snprintf(script,sizeof(script),"return effect{card_id=%u,target={zone='%s',player='self',count=1%s},%sresolve=function(ctx)%s end}",
             id,zone==TF1_ZONE_HAND?"hand":zone==TF1_ZONE_DECK?"deck":zone==TF1_ZONE_BANISHED?"banished":"graveyard",kind_spec,condition?condition:"",resolve);
    assert(tf1_lua_start()==0);save(script);
    assert(tf1_lua_load_card((uint16_t)id,"build/5g81_script.lua")==1);
    plan=tf1_lua_native_program_find((uint16_t)id);
    assert(plan && tf1_lua_native_offfield_zone(plan)==zone && !plan->dynamic_target);
    assert(plan->off_field_kind==(kind?(!strcmp(kind,"monster")?1u:!strcmp(kind,"spell")?2u:!strcmp(kind,"trap")?3u:
           !strcmp(kind,"nonfield_spell")?4u:5u):0u));
    assert(tf1_registry_bind(g_tf1_duel_text_addr)==TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[plan->group]==1);
    entry=&g_tf1_custom_group_table[plan->group][0];
    assert(entry->card_id==id && !entry->slot1 && !entry->slot3);
    assert(entry->slot2==(uint32_t)(uintptr_t)&tf1_lua_native_offfield_check);
    assert(entry->slot4==(uint32_t)(uintptr_t)&tf1_lua_native_offfield_select);
    assert(tf1_candidate_registry_count()==1 && tf1_candidate_has_custom(id));
    assert(!tf1_candidate_has_custom(4842)); /* no plan: no carrier/native fallback */
    pristine();assert(tf1_candidate_registry_bind(g_tf1_duel_text_addr)==TF1_CANDIDATE_REGISTRY_OK);
    memset(&ctx,0,sizeof(ctx));ctx.card_id=(uint16_t)id;ctx.source_event=(uint16_t)(player|(plan->group<<12));
    live_card_id=6312;reject_move=0;phase=0;available=2;chosen=1;live_serial=30u+player;
    live_player=player;live_zone=zone;live_index=1;missing_reference=corrupt_count=0;
    tf1_lua_duel_begin(g_tf1_duel_text_addr);active=1;
    assert(!pthread_create(&worker_thread,NULL,worker,NULL));
}
static void begin(unsigned id,unsigned zone,unsigned player,const char *resolve,const char *condition) {
    begin_kind(id,zone,player,resolve,condition,NULL);
}
static void finish(void) {end();tf1_candidate_registry_restore(g_tf1_duel_text_addr);restored();}
static void select_one(void) {
    assert(tf1_lua_native_offfield_check(&ctx,0)==2);restored();
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);restored();
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);restored();
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==1);restored();
    assert(ctx.cardref_count==1 && ctx.operand_count==1 && selected_serial==live_serial);
}
static void reject(const char *target,const char *tail) {
    char script[1024];snprintf(script,sizeof(script),"return effect{card_id=4348,target=%s,%s}",target,tail);
    assert(tf1_lua_start()==0);save(script);
    assert(tf1_lua_load_card(4348,"build/5g81_script.lua")==-7);
    assert(!tf1_lua_native_program_count());tf1_lua_stop();
}

#ifndef TF1_HOST_OFFFIELD_LIBRARY
int main(void) {
    unsigned before,old_enumerations,player;
    const char *resolve="assert(ctx.targets[1]==nil);ctx:selected_to_hand()";
    image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    assert(image!=MAP_FAILED && (uintptr_t)image<=UINT32_MAX-0x120000);
    g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
    for(player=0;player<2;++player) {
        begin(4348,TF1_ZONE_GRAVEYARD,player,resolve,"condition=function(ctx)return ctx.player.lp>0 end,");
        select_one();live_index=0; /* compaction: same physical copy, new index */
        before=moves;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
        begin(4348,TF1_ZONE_DECK,player,"ctx:selected_to_hand();ctx:shuffle_deck()",NULL);
        select_one();live_index=0;
        before=moves;old_enumerations=shuffles;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);
        assert(shuffles==old_enumerations+1 && last_shuffle_player==player);finish();
        begin(4348,TF1_ZONE_DECK,player,"ctx:selected_to_hand();ctx:shuffle_deck()",NULL);
        select_one();reject_move=1;before=moves;old_enumerations=shuffles;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before && shuffles==old_enumerations);finish();
        begin(4348,TF1_ZONE_GRAVEYARD,player,"ctx:banish_selected_graveyard()",NULL);
        select_one();live_index=0;before=banishes;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && banishes==before+1);finish();
        begin(6831,TF1_ZONE_HAND,player,"assert(ctx.targets[1]==nil);ctx:discard_selected_hand()",NULL);
        select_one();before=discards;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discards==before+1);finish();
    }
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL);select_one();
    before=moves;live_serial=18; /* same printed ID, another physical copy */
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_serial=30;live_player=1;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_player=0;live_zone=TF1_ZONE_HAND;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_zone=TF1_ZONE_GRAVEYARD;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL);available=0;
    assert(tf1_lua_native_offfield_check(&ctx,0)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==-1);restored();finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL);missing_reference=1;
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==-1);restored();finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL);corrupt_count=1;
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==-1);restored();finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,"condition=function(ctx)return false end,");
    old_enumerations=enumerations;
    assert(tf1_lua_native_offfield_check(&ctx,0)==0 && enumerations==old_enumerations);finish();
    /* A bad native patch is isolated; no selection or wrong fallback occurs. */
    begin(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL);*word(0xA466C)^=1;
    assert(tf1_lua_native_offfield_select(&ctx,NULL)<0);pristine();finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:gain_lp(77);ctx:discard_selected_hand()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx.targets[1]={index=1};ctx:destroy(ctx.targets[1])",NULL);select_one();
    before=destroyed;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && destroyed==before);finish();
    begin(4348,TF1_ZONE_DECK,0,resolve,NULL);select_one();
    before=moves;live_serial=18;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_serial=30;live_zone=TF1_ZONE_GRAVEYARD;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_zone=TF1_ZONE_DECK;live_player=1;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
    begin(4348,TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:discard_selected_hand()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(6831,TF1_ZONE_HAND,0,"ctx:gain_lp(77);ctx:selected_to_hand()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:banish_selected_graveyard()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:banish_selected_graveyard();ctx:gain_lp(77)",NULL);select_one();
    reject_move=1;before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:gain_lp(77);ctx:banish_selected_graveyard(1)",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    for(player=0;player<2;++player) {
        unsigned z;
        for(z=0;z<2;++z) {
            unsigned zone=z?TF1_ZONE_HAND:TF1_ZONE_GRAVEYARD;
            begin(4348,zone,player,"ctx:shuffle_selected_into_deck()",NULL);select_one();
            live_index=0;before=selected_returns;old_enumerations=shuffles;
            assert(tf1_lua_native_resolve(&ctx,NULL)==0 && selected_returns==before+1);
            assert(shuffles==old_enumerations+1 && last_shuffle_player==player);finish();
            begin(4348,zone,player,"ctx:shuffle_selected_into_deck();ctx:gain_lp(77)",NULL);select_one();
            reject_move=1;before=(unsigned)lp[player];old_enumerations=shuffles;
            assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[player]==before && shuffles==old_enumerations);finish();
        }
    }
    begin(4348,TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:shuffle_selected_into_deck()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:gain_lp(77);ctx:shuffle_selected_into_deck(1)",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    for(player=0;player<2;++player) {
        begin(4348,TF1_ZONE_HAND,player,"ctx:banish_selected_hand_facedown()",NULL);select_one();
        live_index=0;before=hand_banishes;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && hand_banishes==before+1);finish();
        begin(4348,TF1_ZONE_HAND,player,"ctx:banish_selected_hand_facedown();ctx:gain_lp(77)",NULL);select_one();
        reject_move=1;before=(unsigned)lp[player];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[player]==before);finish();
    }
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:gain_lp(77);ctx:banish_selected_hand_facedown()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    begin(4348,TF1_ZONE_HAND,0,"ctx:gain_lp(77);ctx:banish_selected_hand_facedown(1)",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    for(player=0;player<2;++player) {
        begin_kind(4348,TF1_ZONE_DECK,player,resolve,NULL,"monster");
        select_one();before=moves;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
    }
    begin_kind(4348,TF1_ZONE_GRAVEYARD,0,resolve,NULL,"monster");select_one();
    before=moves;live_card_id=4348;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
    begin_kind(4348,TF1_ZONE_HAND,0,"ctx:banish_selected_hand_facedown()",NULL,"monster");
    live_card_id=4348;assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==-1);finish();
    for(player=0;player<2;++player) {
        begin_kind(4348,TF1_ZONE_GRAVEYARD,player,resolve,NULL,"spell");live_card_id=4348;
        select_one();before=moves;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
    }
    begin_kind(4348,TF1_ZONE_DECK,0,resolve,NULL,"spell");live_card_id=4348;select_one();
    before=moves;live_card_id=6312;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
    begin_kind(4348,TF1_ZONE_DECK,0,resolve,NULL,"spell");available=1;
    assert(tf1_lua_native_offfield_check(&ctx,0)==0);
    assert(tf1_lua_native_offfield_select(&ctx,NULL)==-1);finish();
    for(player=0;player<2;++player) {
        begin_kind(4348,TF1_ZONE_HAND,player,"ctx:banish_selected_hand_facedown()",NULL,"trap");
        available=3;live_card_id=5183;select_one();before=hand_banishes;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && hand_banishes==before+1);finish();
    }
    begin_kind(4348,TF1_ZONE_DECK,0,resolve,NULL,"trap");available=3;live_card_id=5183;select_one();
    before=moves;live_card_id=4348;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
    for(player=0;player<2;++player) {
        unsigned k;
        for(k=0;k<2;++k) {
            const char *kind=k?"field_spell":"nonfield_spell";
            begin_kind(4348,TF1_ZONE_DECK,player,resolve,NULL,kind);available=4;
            live_card_id=k?4340:4348;select_one();before=moves;
            assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
            begin_kind(4348,TF1_ZONE_GRAVEYARD,player,resolve,NULL,kind);available=4;
            live_card_id=k?4340:4348;select_one();before=moves;live_card_id=k?4348:4340;
            assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
        }
    }
    reject("{zone='deck',player='self',count=1,['kind\\0extra']='trap'}","resolve=function(ctx)end");
    reject("{zone='deck\\0extra',player='self',count=1}","resolve=function(ctx)end");
    reject("{zone='deck',player='self\\0extra',count=1}","resolve=function(ctx)end");
    old_enumerations=kind_checks;
    for(player=0;player<2;++player) {
        begin(4348,TF1_ZONE_BANISHED,player,resolve,NULL);select_one();
        live_index=0;before=moves;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before+1);finish();
        begin(4348,TF1_ZONE_BANISHED,player,"ctx:shuffle_selected_into_deck()",NULL);select_one();
        before=selected_returns;{unsigned old_shuffle=shuffles;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && selected_returns==before+1);
        assert(shuffles==old_shuffle+1 && last_shuffle_player==player);}finish();
        begin(4348,TF1_ZONE_BANISHED,player,"ctx:shuffle_selected_into_deck();ctx:gain_lp(77)",NULL);select_one();
        reject_move=1;before=(unsigned)lp[player];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[player]==before);finish();
        begin(4348,TF1_ZONE_BANISHED,player,"ctx:selected_to_hand();ctx:gain_lp(77)",NULL);select_one();
        reject_move=1;before=(unsigned)lp[player];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[player]==before);finish();
    }
    assert(kind_checks==old_enumerations);
    begin(4348,TF1_ZONE_BANISHED,0,resolve,NULL);select_one();before=moves;
    live_serial=18;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_serial=30;live_zone=TF1_ZONE_GRAVEYARD;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);
    live_zone=TF1_ZONE_BANISHED;live_player=1;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && moves==before);finish();
    begin(4348,TF1_ZONE_BANISHED,0,"ctx:gain_lp(77);ctx:banish_selected_graveyard()",NULL);select_one();
    before=(unsigned)lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0 && (unsigned)lp[0]==before);finish();
    reject("{zone='banished',player='self',count=1,kind='monster'}","resolve=function(ctx)end");
    reject("{zone='banished',player='self',count=1,kind='spell'}","resolve=function(ctx)end");
    reject("{zone='banished',player='opponent',count=1}","resolve=function(ctx)end");
    assert(kind_checks);
    reject("{zone='deck',player='self',count=1,kind=7}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind={}}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind='spell\\0extra'}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind='invalid'}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind=true}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind=function()return true end}","resolve=function(ctx)end");
    reject("{zone='deck',player='self',count=1,kind='monster\\0extra'}","resolve=function(ctx)end");
    assert(field_reads==0); /* zero off-field-as-field reads in all scenarios */
    reject("{zone='graveyard',player='opponent',count=1}","resolve=function(ctx)end");
    reject("{zone='fusion_deck',player='self',count=1}","resolve=function(ctx)end");
    reject("{zone='deck',player='opponent',count=1}","resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=2}","resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=1,filter=function()return true end}","resolve=function(ctx)end");
    reject("{zone='graveyard',count=1}","resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=1}","cost=function(ctx)ctx:pay_lp(1)end,resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=1}","cost={pay_lp(1)},resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=1}","on={EVENT.NORMAL_SUMMON},resolve=function(ctx)end");
    reject("{zone='graveyard',player='self',count=1}","resolve={gain_lp(1)}");
    assert(list_calls && selector_calls && enumerations);
    munmap(image,0x120000);
    puts("PASS Lua static off-field: G0/G3, own Hand/GY/Deck, scoped native lifecycle, physical copies/reindex, no phantom refs/field metadata, negative DSL and failure isolation");
    return 0;
}

#endif /* TF1_HOST_OFFFIELD_LIBRARY */
