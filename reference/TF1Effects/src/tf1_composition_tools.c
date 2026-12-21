#include "tf1_composition_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_stats.h"
#include "tf1_position.h"
#include "tf1_resolution_inputs.h"
#include "tf1_engine.h"
#include "tf1_monster_tools.h"
static int ready(void){return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x112910u;}
static unsigned phase(void){return *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);}
static int room(Tf1EffectContext *c){return c&&ready()&&c->operand_count<=4&&c->cardref_count<=4;}
static void batch(int begin)
{
#ifdef TF1_HOST_TEST
 extern void tf1_host_composition_batch(int);tf1_host_composition_batch(begin);
#else
 ((void (*)(void))tf1_engine_address(begin?0xC08C4u:0xC0A10u))();
#endif
}
static int free_zones(int p)
{
#ifdef TF1_HOST_TEST
 extern int tf1_host_composition_free(int);return tf1_host_composition_free(p);
#else
 return ((int (*)(int))tf1_engine_address(0xE2BB0u))(p);
#endif
}
static int token_actor_permission(int p)
{
#ifdef TF1_HOST_TEST
 extern int tf1_host_composition_permission(int);return tf1_host_composition_permission(p);
#else
 return ((int (*)(int))tf1_engine_address(0xD8574u))(p);
#endif
}
static int token_plan(const Tf1TokenBatchPlan *p)
{return p&&p->count>=1&&p->count<=5&&p->to_opponent<=1&&p->attack<=1&&p->attack_value>=0&&p->attack_value<=32767&&p->defense_value>=0&&p->defense_value<=32767;}
int tf1_token_batch_available(Tf1EffectContext *c,const Tf1TokenBatchPlan *p)
{
 int dest;
 if(!c||!ready()||!token_plan(p))return 0;
 dest=get_effect_controller(c)^(int)p->to_opponent;
 return token_actor_permission(get_effect_controller(c))&&
 condition_can_special_summon_to_player(dest)&&free_zones(dest)>=(int)p->count;
}
static unsigned occupied(int p)
{unsigned i,mask=0;for(i=0;i<5;++i)if(get_field_card_id(p,(int)i))mask|=1u<<i;return mask;}
static int close_tokens(Tf1EffectContext *c){batch(0);c->operand[0]=c->operand[1]=c->operand[4]=0;return 0;}
int tf1_resolve_token_batch(Tf1EffectContext *c,const Tf1TokenBatchPlan *p)
{
 int dest;unsigned pos,new_count=0;Tf1FieldIdentity target={0};uint32_t descriptor;
 if(!room(c)||!token_plan(p)||c->operand_count||c->cardref_count)return 0;
 dest=get_effect_controller(c)^(int)p->to_opponent;
 if(phase()==0x80){
  if(!tf1_token_batch_available(c,p))return 0;
  c->operand[0]=(uint16_t)occupied(dest);c->operand[1]=0;c->operand[4]=0x7A00;batch(1);return 0x7F;
 }
 if(c->operand[4]!=0x7A00)return 0;
 if(phase()==0x7F){
  if(!condition_can_special_summon_to_player(dest)||free_zones(dest)<=0)return close_tokens(c);
  descriptor=5369u|((unsigned)dest<<13);
#ifdef TF1_HOST_TEST
  {extern void tf1_host_composition_token(int,const uint32_t *,int,int,unsigned);
  tf1_host_composition_token(dest,&descriptor,1,!p->attack,1);}
#else
  ((void (*)(int,const uint32_t *,int,int,unsigned))tf1_engine_address(0x219D8u))(dest,&descriptor,1,!p->attack,1);
#endif
  return 0x7E;
 }
 if(phase()!=0x7E)return close_tokens(c);
 /* Identify the newly occupied slot, never the first Sheep with same name. */
 for(pos=0;pos<5;++pos)if(!(c->operand[0]&(1u<<pos))&&get_field_card_id(dest,(int)pos)){
  Tf1FieldIdentity live;
  if(tf1_capture_field_identity(dest,(int)pos,&live)!=TF1_STATUS_OK||live.card_id!=5369)return close_tokens(c);
  target=live;++new_count;
 }
 if(new_count!=1)return close_tokens(c);
 c->operand[0]|=(uint16_t)(1u<<target.position);
 if(p->attack_value)(void)effect_modify_stats_while_face_up(c,&target,TF1_STAT_ATTACK,p->attack_value);
 if(p->defense_value)(void)effect_modify_stats_while_face_up(c,&target,TF1_STAT_DEFENSE,p->defense_value);
 if(++c->operand[1]>=p->count)return close_tokens(c);
 return 0x7F;
}
unsigned tf1_count_faceup_monsters(int player)
{unsigned pos,n=0;for(pos=0;pos<5;++pos)if(get_field_card_id(player,(int)pos)&&get_field_face_state(player,(int)pos)==TF1_FACE_STATE_UP)++n;return n;}
Tf1Status effect_snapshot_zone_count_stats(Tf1EffectContext *c,const Tf1CountStatPlan *p)
{
 int a,d,actor,dest,pos,queued=0;int64_t attack,defense;Tf1FieldIdentity t;
 if(!c||!p||p->attack_opponent>1||p->defense_opponent>1||p->recipient_opponent>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 actor=get_effect_controller(c);dest=actor^(int)p->recipient_opponent;
 a=get_off_field_zone_count(actor^(int)p->attack_opponent,p->attack_zone);
 d=get_off_field_zone_count(actor^(int)p->defense_opponent,p->defense_zone);
 if(a<0||d<0)return TF1_STATUS_TARGET_UNAVAILABLE;
 attack=(int64_t)a*p->attack_per_card;defense=(int64_t)d*p->defense_per_card;
 if(attack<-32767||attack>32767||defense<-32767||defense>32767)return TF1_STATUS_INVALID_ARGUMENT;
 for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(dest,pos,&t)==TF1_STATUS_OK&&get_field_face_state(dest,pos)==TF1_FACE_STATE_UP){
  if(attack)queued|=effect_modify_stats_until_end_turn(c,&t,TF1_STAT_ATTACK,(int)attack)==TF1_STATUS_OK;
  if(defense)queued|=effect_modify_stats_until_end_turn(c,&t,TF1_STAT_DEFENSE,(int)defense)==TF1_STATUS_OK;
 }
 return queued?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
int tf1_resolve_banish_hand_then_draw(Tf1EffectContext *c,unsigned operand,unsigned draw_count)
{
 Tf1OffFieldCard card;unsigned saved;
 if(!room(c)||!draw_count||draw_count>5)return 0;
 if(phase()==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_HAND,&card)!=TF1_STATUS_OK||card.identity>511||effect_banish_selected_hand_facedown(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xB000u|card.identity);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00u)!=0xB000u)return 0;
 saved=c->operand[4]&511u;c->operand[4]=0;
 if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_BANISHED,&card)==TF1_STATUS_OK&&card.identity==saved)(void)effect_draw(c,draw_count);
 return 0;
}
int tf1_resolve_recover_then_disrupt(Tf1EffectContext *c,unsigned operand)
{
 Tf1OffFieldCard card;unsigned saved;
 if(!room(c))return 0;
 if(phase()==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_GRAVEYARD,&card)!=TF1_STATUS_OK||card.identity>511||effect_move_selected_to_hand(c,operand,TF1_ZONE_GRAVEYARD)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xB200u|card.identity);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00u)!=0xB200u)return 0;
 saved=c->operand[4]&511u;c->operand[4]=0;
 if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_HAND,&card)==TF1_STATUS_OK&&card.identity==saved)(void)effect_discard_random_hand_card(c,get_effect_opponent(c));
 return 0;
}
int tf1_resolve_recover_then_summon_source(Tf1EffectContext *c)
{
 Tf1OffFieldCard card;unsigned saved;
 if(!room(c)||c->operand_count||c->cardref_count)return 0;
 if(phase()==0x80){
  if(get_effect_source_off_field(c,TF1_ZONE_GRAVEYARD,&card)!=TF1_STATUS_OK||effect_return_source_from_graveyard_to_hand(c)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xB400u|card.identity);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00u)!=0xB400u)return 0;
 saved=c->operand[4]&511u;c->operand[4]=0;
 if(get_effect_source_off_field(c,TF1_ZONE_HAND,&card)==TF1_STATUS_OK&&card.identity==saved)(void)effect_special_summon_source_hand_facedown(c);
 return 0;
}
int tf1_resolve_source_defense_then_mill(Tf1EffectContext *c)
{
 Tf1FieldIdentity source;unsigned saved;int hand;
 if(!room(c)||c->operand_count||c->cardref_count)return 0;
 if(phase()==0x80){
  if(tf1_capture_effect_source_identity(c,&source)!=TF1_STATUS_OK||effect_set_faceup_battle_position(c,&source,0)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xB600u|source.serial);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00u)!=0xB600u)return 0;
 saved=c->operand[4]&511u;c->operand[4]=0;
 if(tf1_capture_effect_source_identity(c,&source)!=TF1_STATUS_OK||source.serial!=saved||get_field_face_state(source.player,source.position)!=TF1_FACE_STATE_UP||get_monster_battle_state(source.player,source.position)!=1)return 0;
 hand=get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_HAND);
 if(hand>=0)(void)effect_mill_top_deck(c,get_effect_opponent(c),1u+(hand>3?3u:(unsigned)hand));
 return 0;
}
int tf1_resolve_set_then_count_buff(Tf1EffectContext *c,unsigned operand,const Tf1CountStatPlan *p)
{
 Tf1OffFieldCard card;Tf1FieldIdentity live;unsigned saved;int pos,found=0;
 Tf1Status result=TF1_STATUS_TARGET_UNAVAILABLE;
 if(!room(c)||!p)return 0;
 if(phase()==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)!=TF1_STATUS_OK||card.identity>511||effect_set_selected_deck_spell(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xB800u|card.identity);return 0x7F;
 }
 if((c->operand[4]&0xFE00u)!=0xB800u)return 0;
 if(phase()==0x7F){
  /* Finish the searched Deck operation before issuing stat records. */
  extern Tf1Status effect_shuffle_deck_for_player(int);
  (void)effect_shuffle_deck_for_player(get_effect_controller(c));return 0x7E;
 }
 if(phase()!=0x7E)return 0;
 saved=c->operand[4]&511u;c->operand[4]=0;
 for(pos=5;pos<10;++pos)if(tf1_capture_field_identity(get_effect_controller(c),pos,&live)==TF1_STATUS_OK&&live.serial==saved&&get_field_face_state(live.player,live.position)==TF1_FACE_STATE_DOWN){
  found=1;result=effect_snapshot_zone_count_stats(c,p);break;
 }
#ifndef TF1_HOST_TEST
 {extern int sceKernelPrintf(const char *,...);
  sceKernelPrintf("[TF1M] set-followup serial=%u found=%d hand=%d monsters=%u stats=%d\n",saved,found,
   get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_HAND),
   tf1_count_faceup_monsters(get_effect_controller(c)),(int)result);}
#else
 (void)found;(void)result;
#endif
 return 0;
}

unsigned tf1_monster_count_counter_price(Tf1EffectContext *c,unsigned maximum)
{
 unsigned n;if(!c||!maximum||maximum>5)return 0;
 n=tf1_count_faceup_monsters(get_effect_controller(c));return n>maximum?maximum:n?n:1;
}
int tf1_prepare_monster_count_counter_cost(Tf1EffectContext *c,unsigned maximum)
{
 unsigned n;int result;
 if(!c||c->operand_count>4||c->cardref_count>4)return -1;
 n=tf1_monster_count_counter_price(c,maximum);if(!n)return -1;
 result=cost_pay_source_counters(c,n,0);if(result==1)c->operand[4]=(uint16_t)(0xCB00u|n);
 return result;
}
unsigned tf1_get_paid_count_counter_cost(const Tf1EffectContext *c)
{
 unsigned n;if(!c||c->operand_count>4||c->cardref_count>4||(c->operand[4]&0xFF00u)!=0xCB00u)return 0;
 n=c->operand[4]&255u;return n>=1&&n<=5?n:0;
}
void tf1_clear_count_counter_cost(Tf1EffectContext *c)
{if(c&&(c->operand[4]&0xFF00u)==0xCB00u)c->operand[4]=0;}
