#include "tf1_monster_tools.h"
#include "tf1_counters.h"
#include "tf1_deck_tools.h"
#include "tf1_engine.h"
#include "tf1_field_set.h"
static int ready(void)
{return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x111D20u;}
int condition_can_pay_field_counter_cost(const Tf1FieldIdentity *s,int actor,unsigned n,int release)
{
 if(!s||!n||n>32767||(release!=0&&release!=1)||!ready()||actor<0||actor>1||s->player!=actor||
    s->position>=5||tf1_revalidate_field_identity(s)!=TF1_STATUS_OK||
    get_field_face_state(s->player,s->position)!=TF1_FACE_STATE_UP||
    get_native_counter_count(s->player,s->position)<(int)n)return 0;
 if(release){
#ifdef TF1_HOST_TEST
  extern int tf1_host_source_release_gate(int,int,int);
  return tf1_host_source_release_gate(actor,s->player,s->position)!=0;
#else
  return ((int (*)(int,int,int))tf1_engine_address(0xE2F08u))(actor,s->player,s->position)!=0;
#endif
 }
 return 1;
}
static int source_cost(Tf1EffectContext *c,unsigned n,int release,Tf1FieldIdentity *s)
{
 return c&&ready()&&tf1_capture_effect_source_identity(c,s)==TF1_STATUS_OK&&
  condition_can_pay_field_counter_cost(s,get_effect_controller(c),n,release);
}
int condition_can_pay_source_counters(Tf1EffectContext *c,unsigned n,int release)
{Tf1FieldIdentity source;return source_cost(c,n,release,&source);}
int cost_pay_field_counters(Tf1EffectContext *c,const Tf1FieldIdentity *s,unsigned n,int release)
{
 if(!c||!condition_can_pay_field_counter_cost(s,get_effect_controller(c),n,release)||tf1_revalidate_field_identity(s)!=TF1_STATUS_OK)return -1;
#ifdef TF1_HOST_TEST
 extern void tf1_host_source_counter_cost(int,int,int);
 extern void tf1_host_source_release_cost(int,int);
 tf1_host_source_counter_cost(s->player,s->position,-(int)n);
 if(release)tf1_host_source_release_cost(s->player,s->position);
#else
 ((void (*)(int,int,int))tf1_engine_address(0xC4F70u))(s->player,s->position,-(int)n);
 if(release)((void (*)(int,int))tf1_engine_address(0xCA7A4u))(s->player,s->position);
#endif
 return 1;
}
int cost_pay_source_counters(Tf1EffectContext *c,unsigned n,int release)
{
 Tf1FieldIdentity source;
 return source_cost(c,n,release,&source)?cost_pay_field_counters(c,&source,n,release):-1;
}
Tf1Status effect_negate_defense_monsters_until_end_turn(Tf1EffectContext *c)
{
 if(!c)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern void tf1_host_defense_negation(int,unsigned,unsigned,unsigned);
 tf1_host_defense_negation(0,4799u,1u,0);
#else
 ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0xC04ECu))(0,4799u,1u,0);
#endif
 return TF1_STATUS_OK;
}
int tf1_resolve_inspect_opponent_deck_top(Tf1EffectContext *c)
{
 int p;
 if(!c||!ready())return 0;
 p=get_effect_controller(c);if(p<0||p>1||get_off_field_zone_count(1-p,TF1_ZONE_DECK)<=0)return 0;
 /* Original Eye of Senri only opens this information UI for a human. */
 if(*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10C088u+4u*p)!=0)return 0;
#ifdef TF1_HOST_TEST
 extern void tf1_host_inspect_deck(int,int,unsigned,unsigned);
 tf1_host_inspect_deck(p,5,5672u,0);
#else
 ((void (*)(int,int,unsigned,unsigned))tf1_engine_address(0x470F0u))(p,5,5672u,0);
#endif
 return 0;
}

int tf1_resolve_facedown_deck_recruit(Tf1EffectContext *c,unsigned operand)
{
 Tf1OffFieldCard card;unsigned phase,p;
 if(!c||!ready()||c->operand_count>4||c->cardref_count>4)return 0;
 phase=*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 if(phase==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)!=TF1_STATUS_OK||card.player>1)return 0;
  if(effect_special_summon_selected_facedown(c,operand,TF1_ZONE_DECK)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0x5D00u|card.player);return 0x7F;
 }
 if(phase==0x7F&&(c->operand[4]&0xFFFEu)==0x5D00u){
  p=c->operand[4]&1u;c->operand[4]=0;(void)effect_shuffle_deck_for_player((int)p);
 }
 return 0;
}

int tf1_prepare_native_recruiter_activation(Tf1EffectContext *c,Tf1EffectContext *previous)
{
 if(!c||!ready())return -1;
#ifdef TF1_HOST_TEST
 extern int tf1_host_recruiter_activation(Tf1EffectContext *,Tf1EffectContext *);
 return tf1_host_recruiter_activation(c,previous);
#else
 return ((int (*)(Tf1EffectContext *,Tf1EffectContext *))tf1_engine_address(0x5DB3Cu))(c,previous);
#endif
}
