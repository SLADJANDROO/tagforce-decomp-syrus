#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_monster_tools.h"
#include "tf1_counters.h"
#include "tf1_deck_tools.h"
#include "../probes/mixed_monsters/provider.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned field_id=5649;
static int source_valid=1,identity_valid=1,count=2,release_allowed=1,deck=3;
static int activation_result;
static unsigned counters_paid,releases,negations,inspections,shuffles,summons;
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *s)
{if(!source_valid)return TF1_STATUS_TARGET_UNAVAILABLE;*s=(Tf1FieldIdentity){c->card_id,9,0,2};return TF1_STATUS_OK;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *s)
{if(!source_valid)return TF1_STATUS_TARGET_UNAVAILABLE;assert(p==0&&pos==2);*s=(Tf1FieldIdentity){(uint16_t)field_id,9,0,2};return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *s){assert(s);return identity_valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p==0&&pos==2);return TF1_FACE_STATE_UP;}
int get_native_counter_count(int p,int pos){assert(p==0&&pos==2);return count;}
int tf1_host_source_release_gate(int actor,int p,int pos){assert(!actor&&!p&&pos==2);return release_allowed;}
void tf1_host_source_counter_cost(int p,int pos,int delta){assert(!p&&pos==2&&delta<0);count+=delta;++counters_paid;}
void tf1_host_source_release_cost(int p,int pos){assert(!p&&pos==2&&counters_paid);++releases;}
void tf1_host_defense_negation(int p,unsigned key,unsigned cls,unsigned val){assert(!p&&key==4799&&cls==1&&!val);++negations;}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(p==1&&z==TF1_ZONE_DECK);return deck;}
void tf1_host_inspect_deck(int p,int mode,unsigned policy,unsigned parameter){assert(!p&&mode==5&&policy==5672&&!parameter);++inspections;}
int tf1_secondary_get_source(const Tf1SecondaryContext *c,Tf1SecondarySource *s)
{if(!c||!s)return -1;*s=*(const Tf1SecondarySource *)(const void *)c;return 0;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out)
{assert(c&&i==0&&z==TF1_ZONE_DECK);*out=(Tf1OffFieldCard){.player=1,.zone=TF1_ZONE_DECK};return TF1_STATUS_OK;}
Tf1Status effect_special_summon_selected_facedown(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z)
{assert(c&&i==0&&z==TF1_ZONE_DECK);++summons;return TF1_STATUS_OK;}
Tf1Status effect_shuffle_deck_for_player(int p){assert(p==1);++shuffles;return TF1_STATUS_OK;}
int tf1_host_recruiter_activation(Tf1EffectContext *c,Tf1EffectContext *previous)
{assert(c&&!previous);return activation_result;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=5649};Tf1SecondarySource policy={5649,9,0,2};
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 assert(condition_can_pay_source_counters(&c,2,0)&&cost_pay_source_counters(&c,2,0)==1&&!count&&counters_paid==1&&!releases);
 assert(!condition_can_pay_source_counters(&c,2,0)&&cost_pay_source_counters(&c,2,0)==-1&&counters_paid==1);
 count=2;release_allowed=0;assert(cost_pay_source_counters(&c,1,1)==-1&&count==2&&counters_paid==1&&!releases);
 release_allowed=1;assert(cost_pay_source_counters(&c,1,1)==1&&count==1&&releases==1);
 identity_valid=0;assert(cost_pay_source_counters(&c,1,0)==-1&&count==1);identity_valid=1;
 assert(cost_pay_source_counters(&c,0,0)==-1&&cost_pay_source_counters(&c,32768,0)==-1);
 count=2;assert(mixed_monster_policies[0].card_id==5648&&mixed_monster_policies[1].card_id==5649);
 assert(mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
 policy.serial=8;assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));policy.serial=9;
 policy.location=11;assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));policy.location=2;
 count=1;
#ifdef TF1_EXTENDED_PROVIDER_TEST
 assert(mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
 count=0;assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));count=1;
#else
 assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
#endif
 policy.card_id=5648;field_id=5648;count=1;
 assert(mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&policy,0));
 release_allowed=0;
#ifdef TF1_EXTENDED_PROVIDER_TEST
 assert(mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&policy,0));
#else
 assert(!mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&policy,0));
#endif
 release_allowed=1;
 assert(effect_negate_defense_monsters_until_end_turn(&c)==TF1_STATUS_OK&&negations==1);
 assert(tf1_resolve_inspect_opponent_deck_top(&c)==0&&inspections==1);
 deck=0;assert(!tf1_resolve_inspect_opponent_deck_top(&c)&&inspections==1);
 deck=3;*(unsigned *)((char *)mem+0x10C088)=1;assert(!tf1_resolve_inspect_opponent_deck_top(&c)&&inspections==1);
 *(unsigned *)((char *)mem+0x10CF88)=0x80;
 assert(tf1_resolve_facedown_deck_recruit(&c,0)==0x7F&&summons==1&&!shuffles);
 *(unsigned *)((char *)mem+0x10CF88)=0x7F;
 assert(!tf1_resolve_facedown_deck_recruit(&c,0)&&shuffles==1&&!c.operand[4]);
 assert(!tf1_resolve_facedown_deck_recruit(&c,0)&&shuffles==1);
 activation_result=0;assert(tf1_prepare_native_recruiter_activation(&c,NULL)==0);
 activation_result=-1;assert(tf1_prepare_native_recruiter_activation(&c,NULL)==-1);
 activation_result=1;assert(tf1_prepare_native_recruiter_activation(&c,NULL)==1);
 source_valid=0;assert(!condition_can_pay_source_counters(&c,1,0));
 g_tf1_duel_text_addr=0;assert(effect_negate_defense_monsters_until_end_turn(&c)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
