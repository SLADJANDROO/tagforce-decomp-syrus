#include "tf1_expansion_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_field_set.h"
#include "tf1_engine.h"
static int ready(void)
{return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x112910u;}
static unsigned phase(void)
{return *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);}
static Tf1Status record(Tf1EffectContext *c,int player,unsigned key,unsigned value)
{
 if(!c||player<0||player>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern void tf1_host_expansion_record(int,unsigned,unsigned,unsigned);
 tf1_host_expansion_record(player,key,5,value);
#else
 ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0xC04ECu))(player,key,5,value);
#endif
 return TF1_STATUS_OK;
}
Tf1Status effect_forbid_named_spell_for_duel(Tf1EffectContext *c,int player,uint16_t id)
{
 if(!c||!id||id>8191||player<0||player>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 if(!condition_card_is_spell(id))return TF1_STATUS_INVALID_ARGUMENT;
 return record(c,player,5853,id);
}
Tf1Status effect_set_hand_limit_seven_for_duel(Tf1EffectContext *c,int player)
{return record(c,player,5535,0);}
static int monster_record(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned policy,unsigned lifetime)
{
 if(tf1_revalidate_field_identity(t)!=TF1_STATUS_OK)return 0;
#ifdef TF1_HOST_TEST
 extern int tf1_host_expansion_monster_record(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);
 return tf1_host_expansion_monster_record(c,t->player,t->position,policy,lifetime,0);
#else
 return ((int (*)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned))tf1_engine_address(0xC14E4u))(
 c,t->player,t->position,policy,lifetime,0);
#endif
}
Tf1Status effect_return_all_monsters_to_owners(Tf1EffectContext *c)
{
 Tf1FieldIdentity t;int player,pos,queued=0;
 if(!c)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 for(player=0;player<2;++player)for(pos=0;pos<5;++pos)
  if(tf1_capture_field_identity(player,pos,&t)==TF1_STATUS_OK)
   queued|=monster_record(c,&t,6231,5)!=0;
 return queued?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_grant_direct_attack_400_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{
 if(!c||!t||t->player>1||t->position>=5)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 if(t->player!=get_effect_controller(c)||get_field_face_state(t->player,t->position)!=TF1_FACE_STATE_UP)
  return TF1_STATUS_TARGET_UNAVAILABLE;
 return monster_record(c,t,5795,2)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status tf1_resolve_declare_card_name(Tf1EffectContext *c,Tf1InputResult *out)
{
 unsigned value;
 if(!c||!out)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 *out=(Tf1InputResult){0,0,0};
 if(phase()==0x80){
#ifdef TF1_HOST_TEST
  extern void tf1_host_expansion_name_prompt(int,unsigned,unsigned,unsigned);
  tf1_host_expansion_name_prompt(get_effect_controller(c),0x4C,5789,0);
#else
  ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0x470F0u))(get_effect_controller(c),0x4C,5789,0);
#endif
  out->next_phase=0x7F;return TF1_STATUS_OK;
 }
 if(phase()!=0x7F)return TF1_STATUS_INVALID_ARGUMENT;
 value=*(volatile uint16_t *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 if(!value||value>8191)return TF1_STATUS_TARGET_UNAVAILABLE;
 #ifdef TF1_HOST_TEST
 {extern void tf1_host_expansion_name_notify(int,unsigned,unsigned);
 tf1_host_expansion_name_notify(1-get_effect_controller(c),c->card_id,value);}
#else
 ((void (*)(int,unsigned,unsigned))tf1_engine_address(0x2DFC8u))(1-get_effect_controller(c),c->card_id,value);
#endif
 out->ready=1;out->value=value;return TF1_STATUS_OK;
}
int tf1_resolve_declare_and_search(Tf1EffectContext *c)
{
 Tf1InputResult input;
 if(!c||!ready()||c->cardref_count||c->operand_count)return 0;
 if(phase()==0x7E){
  if((c->operand[4]&0xFFFEu)==0x4E00u){int p=c->operand[4]&1u;c->operand[4]=0;(void)effect_shuffle_deck_for_player(p);}
  return 0;
 }
 if(tf1_resolve_declare_card_name(c,&input)!=TF1_STATUS_OK)return 0;
 if(!input.ready)return (int)input.next_phase;
 (void)effect_add_named_deck_card_to_hand(c,(uint16_t)input.value);
 c->operand[4]=(uint16_t)(0x4E00u|get_effect_controller(c));return 0x7E;
}
int tf1_resolve_set_deck_spell(Tf1EffectContext *c,unsigned operand)
{
 Tf1OffFieldCard card;
 if(!c||!ready()||c->cardref_count>4||c->operand_count>4)return 0;
 if(phase()==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)!=TF1_STATUS_OK||card.player>1||
   effect_set_selected_deck_spell(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0x5E00u|card.player);return 0x7F;
 }
 if(phase()==0x7F&&(c->operand[4]&0xFFFEu)==0x5E00u){
  int p=c->operand[4]&1u;c->operand[4]=0;(void)effect_shuffle_deck_for_player(p);
 }
 return 0;
}
static int free_zones(int p)
{
#ifdef TF1_HOST_TEST
 extern int tf1_host_expansion_free_zones(int);
 return tf1_host_expansion_free_zones(p);
#else
 return ((int (*)(int))tf1_engine_address(0xE2BB0u))(p);
#endif
}
static int summon_gate(int p)
{
#ifdef TF1_HOST_TEST
 extern int tf1_host_expansion_summon_gate(int);
 return tf1_host_expansion_summon_gate(p);
#else
 return ((int (*)(int))tf1_engine_address(0xD8574u))(p);
#endif
}
static void batch(int begin)
{
#ifdef TF1_HOST_TEST
 extern void tf1_host_expansion_batch(int);
 tf1_host_expansion_batch(begin);
#else
 ((void (*)(void))tf1_engine_address(begin?0xC08C4u:0xC0A10u))();
#endif
}
int condition_can_summon_ojama_trio(Tf1EffectContext *c)
{
 int p;
 if(!c||!ready())return 0;
 p=get_effect_controller(c);return p>=0&&p<2&&summon_gate(p)&&free_zones(1-p)>=3;
}
int tf1_resolve_summon_ojama_trio(Tf1EffectContext *c)
{
 unsigned index;int p;uint32_t descriptor;
 if(!c||!ready()||c->cardref_count||c->operand_count)return 0;
 p=get_effect_controller(c);
 if(phase()==0x80){
  if(!condition_can_summon_ojama_trio(c))return 0;
  c->operand[3]=0;c->operand[4]=(uint16_t)(0x0A00u|p);batch(1);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFFFEu)!=0x0A00u)return 0;
 p=c->operand[4]&1u;index=c->operand[3];
 if(index>=3||free_zones(1-p)<=0||!summon_gate(p)){
  batch(0);c->operand[3]=c->operand[4]=0;return 0;
 }
 descriptor=5744u+index;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_expansion_token(int,const uint32_t *,int,int,unsigned);
 tf1_host_expansion_token(1-p,&descriptor,1,1,(5738u<<16)|1u);}
#else
 ((void (*)(int,const uint32_t *,int,int,unsigned))tf1_engine_address(0x219D8u))(
 1-p,&descriptor,1,1,(5738u<<16)|1u);
#endif
 c->operand[3]=(uint16_t)(index+1u);return 0x7F;
}
