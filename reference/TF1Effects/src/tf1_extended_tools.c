#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_field_set.h"
#include "tf1_engine.h"
static int ready(void)
{return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x112910u;}
static Tf1Status record(Tf1EffectContext *c,int p,unsigned id,unsigned lifetime)
{
 if(!c||p<0||p>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern void tf1_host_extended_record(int,unsigned,unsigned,unsigned);
 tf1_host_extended_record(p,id,lifetime,0);
#else
 ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0xC04ECu))(p,id,lifetime,0);
#endif
 return TF1_STATUS_OK;
}
Tf1Status effect_reduce_hand_monster_levels_until_end_turn(Tf1EffectContext *c,int p)
{return record(c,p,5575u,1u);}
Tf1Status effect_prevent_attack_declarations_until_end_turn(Tf1EffectContext *c,int p)
{return record(c,p,6278u,1u);}
Tf1Status effect_skip_battle_phase_this_turn(Tf1EffectContext *c,int p)
{return record(c,p,5616u,1u);}
Tf1Status effect_apply_cold_wave_lock(Tf1EffectContext *c)
{return record(c,0,5127u,17u);}
static Tf1Status spells_traps(Tf1EffectContext *c,int destroy)
{
 unsigned p,pos,mask=0;Tf1FieldIdentity source;int has_source;
 if(!c)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 has_source=tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK;
 for(p=0;p<2;++p)for(pos=5;pos<=10;++pos){
  if(has_source&&p==source.player&&pos==source.position)continue;
  if(get_field_card_id_in_any_zone((int)p,(int)pos))mask|=1u<<(pos+16u*p);
 }
 if(!mask)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_extended_batch(Tf1EffectContext *,unsigned,int);tf1_host_extended_batch(c,mask,destroy);}
#else
 ((void (*)(Tf1EffectContext *,unsigned))tf1_engine_address(destroy?0xCA0C0u:0xCA5FCu))(c,mask);
#endif
 return TF1_STATUS_OK;
}
Tf1Status effect_return_all_spells_traps_to_hand(Tf1EffectContext *c)
{return spells_traps(c,0);}
Tf1Status effect_destroy_all_spells_traps(Tf1EffectContext *c)
{return spells_traps(c,1);}
int tf1_resolve_choose_source_attribute(Tf1EffectContext *c)
{
 Tf1FieldIdentity source;unsigned phase,attribute,stamp;
 if(!c||!ready()||tf1_capture_effect_source_identity(c,&source)!=TF1_STATUS_OK||
 source.position>=5||get_field_face_state(source.player,source.position)!=TF1_FACE_STATE_UP)return 0;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 if(phase==0x80){
#ifdef TF1_HOST_TEST
  extern unsigned tf1_host_extended_attribute(int,int);
  extern void tf1_host_extended_attribute_prompt(int,unsigned,unsigned,unsigned);
  attribute=tf1_host_extended_attribute(source.player,source.position);
#else
  attribute=((unsigned (*)(int,int))tf1_engine_address(0xEF7ACu))(source.player,source.position);
#endif
  if(attribute>7)return 0;
#ifdef TF1_HOST_TEST
  tf1_host_extended_attribute_prompt(get_effect_controller(c),c->card_id,1u,0xFFu^(1u<<attribute));
#else
  ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0x2DFDCu))(
   get_effect_controller(c),c->card_id,1u,0xFFu^(1u<<attribute));
#endif
  return 0x7F;
 }
 if(phase!=0x7F)return 0;
 attribute=*(volatile uint16_t *)(uintptr_t)(g_tf1_duel_text_addr+0x111D1Eu);
 stamp=*(volatile uint16_t *)(uintptr_t)(g_tf1_duel_text_addr+0x111C5Cu);
 if(attribute>7||!stamp||tf1_revalidate_field_identity(&source)!=TF1_STATUS_OK)return 0;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_extended_set_attribute(int,int,unsigned,unsigned);
  tf1_host_extended_set_attribute(source.player,source.position,attribute,stamp);}
#else
 ((void (*)(int,int,unsigned))tf1_engine_address(0xC4E64u))(source.player,source.position,attribute);
 ((void (*)(int,int,unsigned,unsigned,unsigned))tf1_engine_address(0xC14B4u))(
  source.player,source.position,6203u,3u,stamp);
#endif
 return 0;
}
int tf1_prepare_optional_activation(Tf1EffectContext *c,Tf1EffectContext *p)
{
 if(!c||!ready())return -1;
#ifdef TF1_HOST_TEST
 extern int tf1_host_extended_optional(Tf1EffectContext *,Tf1EffectContext *);
 return tf1_host_extended_optional(c,p);
#else
 return ((int (*)(Tf1EffectContext *,Tf1EffectContext *))tf1_engine_address(0x5C4D8u))(c,p);
#endif
}
int tf1_resolve_opponent_deck_recruit(Tf1EffectContext *c,unsigned operand)
{
 unsigned phase,p;Tf1OffFieldCard card;
 if(!c||!ready()||c->operand_count>4||c->cardref_count>4)return 0;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 if(phase==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)!=TF1_STATUS_OK||card.player>1||
   effect_special_summon_selected_deck_to_opponent(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0x6D00u|card.player);return 0x7F;
 }
 if(phase==0x7F&&(c->operand[4]&0xFFFEu)==0x6D00u){
  p=c->operand[4]&1u;c->operand[4]=0;(void)effect_shuffle_deck_for_player((int)p);
 }
 return 0;
}

int tf1_resolve_hidden_deck_banish(Tf1EffectContext *c,unsigned operand)
{
 unsigned phase,p;Tf1OffFieldCard card;
 if(!c||!ready()||c->operand_count>4||c->cardref_count>4)return 0;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 if(phase==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)!=TF1_STATUS_OK||card.player>1||
   effect_banish_selected_deck_facedown(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0x7D00u|card.player);return 0x7F;
 }
 if(phase==0x7F&&(c->operand[4]&0xFFFEu)==0x7D00u){
  p=c->operand[4]&1u;c->operand[4]=0;(void)effect_shuffle_deck_for_player((int)p);
 }
 return 0;
}
