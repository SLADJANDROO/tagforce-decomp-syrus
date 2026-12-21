#define _GNU_SOURCE
#include <assert.h>
#include <limits.h>
#include <sys/mman.h>
#include <string.h>
#include "tf1_field_algorithms.h"
#include "tf1_deck_tools.h"
#include "tf1_field_set.h"
#include "tf1_card_program.h"
#include "tf1_stats.h"
volatile uint32_t g_tf1_duel_text_addr;
#define PHASE (*(unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u))
static Tf1FieldIdentity field[2][5];
static int face[2][5],battle[2][5],hand=2,unknown,draw_count,discard_count,moves,postures;
static unsigned faceup_count=2,paid=2,area_mask,counter_changes;
static int attack_delta[2][5];
extern const Tf1Card tf1_card_4349,tf1_card_4507,tf1_card_5648,tf1_card_5649,tf1_card_6599;
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s,Tf1EffectContext *c,int p,int pos){(void)s;(void)c;(void)p;(void)pos;assert(0);return 0;}
int condition_effect_is_negated(const Tf1EffectContext *c){(void)c;return 0;}
int condition_can_pay_source_counters(Tf1EffectContext *c,unsigned n,int release){assert(c&&n&&!release);return 1;}
int cost_pay_source_counters(Tf1EffectContext *c,unsigned n,int release){assert(c&&n&&!release);return 1;}
unsigned tf1_monster_count_counter_price(Tf1EffectContext *c,unsigned n){assert(c&&n==3);return paid;}
int tf1_prepare_monster_count_counter_cost(Tf1EffectContext *c,unsigned n){assert(c&&n==3);return 1;}
unsigned tf1_get_paid_count_counter_cost(const Tf1EffectContext *c){assert(c);return paid;}
void tf1_clear_count_counter_cost(Tf1EffectContext *c){assert(c);paid=0;}
Tf1Status effect_move_monster_set(Tf1EffectContext *c,const Tf1FieldIdentity *in,unsigned n,Tf1MonsterSetAction a,uint32_t *mask)
{unsigned i;assert(c&&a==TF1_SET_RETURN_TO_OWNER_HAND);*mask=0;for(i=0;i<n;++i)*mask|=1u<<(in[i].player*16+in[i].position);area_mask=*mask;return TF1_STATUS_OK;}
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1Stat stat,int delta)
{assert(c&&stat==TF1_STAT_ATTACK);attack_delta[t->player][t->position]=delta;return TF1_STATUS_OK;}
int get_native_counter_capacity(uint16_t id){return id==5000?3:0;}
Tf1Status effect_change_native_counters(Tf1EffectContext *c,const Tf1FieldIdentity *t,int delta){assert(c&&t->serial==43&&delta==2);++counter_changes;return TF1_STATUS_OK;}

static Tf1OffFieldCard selected={.card_id=4008,.player=0,.zone=TF1_ZONE_HAND,.identity=42};
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out){if(!field[p][pos].card_id)return TF1_STATUS_TARGET_UNAVAILABLE;*out=field[p][pos];return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){return t->card_id==field[t->player][t->position].card_id&&t->serial==field[t->player][t->position].serial?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *out){if(c->card_id!=field[0][0].card_id)return TF1_STATUS_TARGET_UNAVAILABLE;*out=field[0][0];return TF1_STATUS_OK;}
Tf1FaceState get_field_face_state(int p,int pos){return (Tf1FaceState)face[p][pos];}
int get_monster_battle_state(int p,int pos){return battle[p][pos];}
int get_card_base_level(uint16_t id){return unknown?-1:id==4008?4:6;}
int get_card_base_atk(uint16_t id){return unknown?-1:id==4008?1500:2000;}
int get_card_base_def(uint16_t id){(void)id;return unknown?-1:INT_MAX;}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(!p&&z==TF1_ZONE_HAND);return hand;}
Tf1Status effect_draw(Tf1EffectContext *c,unsigned n){assert(c&&n>=1&&n<=3);draw_count+=(int)n;return TF1_STATUS_OK;}
Tf1Status effect_discard_random_hand_card(Tf1EffectContext *c,int p){assert(c&&!p);++discard_count;return TF1_STATUS_OK;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out){assert(c&&!i);if(z!=selected.zone)return TF1_STATUS_TARGET_UNAVAILABLE;*out=selected;return TF1_STATUS_OK;}
Tf1Status effect_shuffle_selected_hand_into_deck(Tf1EffectContext *c,unsigned i){assert(c&&!i);++moves;return TF1_STATUS_OK;}
unsigned tf1_count_faceup_monsters(int p){assert(!p);return faceup_count;}
Tf1Status get_effect_source_off_field(Tf1EffectContext *c,Tf1OffFieldZone z,Tf1OffFieldCard *out){return get_selected_off_field_card_in_zone(c,0,z,out);}
Tf1Status effect_return_source_from_graveyard_to_hand(Tf1EffectContext *c){assert(c);++moves;return TF1_STATUS_OK;}
Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *c,const Tf1FieldIdentity *t,int attack){assert(c&&tf1_revalidate_field_identity(t)==TF1_STATUS_OK&&(attack==0||attack==1));++postures;return TF1_STATUS_OK;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=4008};Tf1FieldIdentity list[10],ext[10],copy[10];unsigned n,k;int sum=777;
 Tf1MonsterQuery q={3,1,-1,0};
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 field[0][0]=(Tf1FieldIdentity){4008,42,0,0};face[0][0]=1;
 field[0][1]=(Tf1FieldIdentity){5000,43,0,1};face[0][1]=1;
 field[1][0]=(Tf1FieldIdentity){5000,44,1,0};face[1][0]=1;battle[1][0]=1;
 field[1][1]=(Tf1FieldIdentity){5000,45,1,1};face[1][1]=0;
 assert(tf1_collect_monsters(&c,&q,list,&n)==TF1_STATUS_OK&&n==3);
 assert(tf1_sum_monster_metric(list,n,TF1_METRIC_BASE_LEVEL,&sum)==TF1_STATUS_OK&&sum==16);
 assert(tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,1,ext,&k)==TF1_STATUS_OK&&k==2&&ext[0].serial==43&&ext[1].serial==44);
 assert(tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,0,ext,&k)==TF1_STATUS_OK&&k==1&&ext[0].serial==42);
 memcpy(copy,list,sizeof list);copy[1]=copy[0];sum=777;
 assert(tf1_sum_monster_metric(copy,n,TF1_METRIC_BASE_LEVEL,&sum)==TF1_STATUS_INVALID_ARGUMENT&&sum==777);
 unknown=1;assert(tf1_sum_monster_metric(list,n,TF1_METRIC_BASE_LEVEL,&sum)==TF1_STATUS_TARGET_UNAVAILABLE&&sum==777);unknown=0;
 assert(tf1_sum_monster_metric(list,n,TF1_METRIC_BASE_DEF,&sum)==TF1_STATUS_INVALID_ARGUMENT&&sum==777);
 ++field[0][0].serial;assert(tf1_sum_monster_metric(list,n,TF1_METRIC_COUNT,&sum)==TF1_STATUS_TARGET_UNAVAILABLE);--field[0][0].serial;
 q.exclude_source=1;q.battle=1;assert(tf1_collect_monsters(&c,&q,list,&n)==TF1_STATUS_OK&&n==1&&list[0].serial==44);
 q.sides=0;n=99;assert(tf1_collect_monsters(&c,&q,list,&n)==TF1_STATUS_INVALID_ARGUMENT&&n==99);
 n=0;assert(tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,1,ext,&k)==TF1_STATUS_OK&&!k);
 PHASE=0x80;assert(tf1_resolve_balance_hand(&c,4)==0x7F&&draw_count==1);
 PHASE=0x7F;hand=3;assert(tf1_resolve_balance_hand(&c,0)==0x7F&&draw_count==2); /* target4 snapshot */
 hand=4;assert(!tf1_resolve_balance_hand(&c,0)&&!c.operand[4]);assert(!tf1_resolve_balance_hand(&c,0));
 PHASE=0x80;hand=5;assert(tf1_resolve_balance_hand(&c,2)==0x7F&&discard_count==1);PHASE=0x7F;
 assert(!tf1_resolve_balance_hand(&c,2)&&discard_count==1); /* prevention/no progress stops */
 PHASE=0x80;hand=2;assert(tf1_resolve_balance_hand(&c,0)==0x7F);PHASE=0x7F;hand=1;assert(tf1_resolve_balance_hand(&c,0)==0x7F);hand=0;assert(!tf1_resolve_balance_hand(&c,0));
 c.operand_count=c.cardref_count=1;PHASE=0x80;assert(tf1_resolve_shuffle_hand_then_field_draw(&c,0)==0x7F&&moves==1);
 PHASE=0x7F;assert(!tf1_resolve_shuffle_hand_then_field_draw(&c,0)&&draw_count==2);
 PHASE=0x80;assert(tf1_resolve_shuffle_hand_then_field_draw(&c,0)==0x7F);selected.zone=TF1_ZONE_DECK;PHASE=0x7F;
 assert(!tf1_resolve_shuffle_hand_then_field_draw(&c,0)&&draw_count==4);assert(!tf1_resolve_shuffle_hand_then_field_draw(&c,0)&&draw_count==4);
 PHASE=0x80;selected.zone=TF1_ZONE_HAND;assert(tf1_resolve_shuffle_hand_then_field_draw(&c,0)==0x7F);selected.zone=TF1_ZONE_DECK;++selected.identity;PHASE=0x7F;assert(!tf1_resolve_shuffle_hand_then_field_draw(&c,0)&&draw_count==4);--selected.identity;
 c.operand_count=c.cardref_count=0;PHASE=0x80;selected.zone=TF1_ZONE_GRAVEYARD;assert(tf1_resolve_source_recover_then_defense(&c)==0x7F);PHASE=0x7F;
 assert(!tf1_resolve_source_recover_then_defense(&c)&&!postures);
 PHASE=0x80;assert(tf1_resolve_source_recover_then_defense(&c)==0x7F);selected.zone=TF1_ZONE_HAND;PHASE=0x7F;assert(!tf1_resolve_source_recover_then_defense(&c)&&postures==2);assert(!tf1_resolve_source_recover_then_defense(&c)&&postures==2);
 /* Invoke actual new card programs against actual collection/reduction code. */
 assert(!tf1_card_4349.effects[0].resolve.target.resolve(&c,NULL)&&area_mask==((1u<<1)|(1u<<16)));
 assert(!tf1_card_4507.effects[0].resolve.target.resolve(&c,NULL)&&attack_delta[1][0]==-600&&!attack_delta[1][1]);
 assert(!tf1_card_5648.effects[0].resolve.target.resolve(&c,NULL)&&attack_delta[0][0]==400&&attack_delta[1][0]==-300&&!paid);
 assert(!tf1_card_5649.effects[0].resolve.target.resolve(&c,NULL)&&counter_changes==1);
 postures=0;assert(!tf1_card_6599.effects[0].resolve.target.resolve(&c,NULL)&&postures==2);
 g_tf1_duel_text_addr=0;assert(tf1_collect_monsters(&c,&q,list,&n)==TF1_STATUS_INVALID_ARGUMENT);q.sides=1;assert(tf1_collect_monsters(&c,&q,list,&n)==TF1_STATUS_ENGINE_UNAVAILABLE);munmap(mem,0x120000);return 0;
}
