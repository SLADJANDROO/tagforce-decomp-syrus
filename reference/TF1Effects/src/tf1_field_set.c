#include "tf1_field_set.h"
#include "tf1_engine.h"
Tf1Status effect_move_monster_set(Tf1EffectContext *ctx,const Tf1FieldIdentity *targets,unsigned count,
 Tf1MonsterSetAction action,uint32_t *applied)
{
 typedef uint32_t (*Move)(Tf1EffectContext *,uint32_t,unsigned,unsigned);
 Move move;uint32_t mask=0,result;unsigned i,destination,flags;
 if(!ctx||!targets||!count||count>10||!applied||action<TF1_SET_DESTROY_TO_GRAVEYARD||action>TF1_SET_DESTROY_AND_BANISH)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0xC9D80u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 for(i=0;i<count;++i){
  uint32_t bit;Tf1Status status;
  if(targets[i].player>1||targets[i].position>=5)return TF1_STATUS_INVALID_ARGUMENT;
  bit=1u<<((unsigned)targets[i].player*16u+targets[i].position);
  if(mask&bit)return TF1_STATUS_INVALID_ARGUMENT;
  status=tf1_revalidate_field_identity(&targets[i]);if(status!=TF1_STATUS_OK)return status;
  mask|=bit;
 }
 destination=action==TF1_SET_RETURN_TO_OWNER_HAND?0xBu:action==TF1_SET_DESTROY_AND_BANISH?0xFu:0xEu;
 flags=action==TF1_SET_RETURN_TO_OWNER_HAND?0u:2u;
#ifdef TF1_HOST_TEST
 {extern uint32_t tf1_host_field_set(Tf1EffectContext *,uint32_t,unsigned,unsigned);move=tf1_host_field_set;}
#else
 move=(Move)tf1_engine_address(0xC9D80u);
#endif
 result=move(ctx,mask,destination,flags);*applied=result&mask;
 return *applied?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_shuffle_deck_for_player(int player)
{
 typedef void (*Shuffle)(int);Shuffle shuffle;
 if(player<0||player>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0xC05F8u)return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_shuffle_deck(int);shuffle=tf1_host_shuffle_deck;}
#else
 shuffle=(Shuffle)tf1_engine_address(0xC05F8u);
#endif
 shuffle(player);return TF1_STATUS_OK;
}

Tf1Status effect_release_monster_set(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned count,uint32_t *applied)
{
 typedef uint32_t (*Move)(Tf1EffectContext *,uint32_t,unsigned,unsigned);
 typedef int (*Gate)(int,int,int);Move move;Gate gate;uint32_t mask=0;unsigned i;int actor;
 if(!c||!t||!applied||!count||count>10)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 actor=get_effect_controller(c);if(actor<0||actor>1)return TF1_STATUS_INVALID_ARGUMENT;
#ifdef TF1_HOST_TEST
 extern uint32_t tf1_host_field_set(Tf1EffectContext *,uint32_t,unsigned,unsigned);move=tf1_host_field_set;
 extern int tf1_host_effect_release_gate(int,int,int);gate=tf1_host_effect_release_gate;
#else
 move=(Move)tf1_engine_address(0xC9D80u);gate=(Gate)tf1_engine_address(0xE2F08u);
#endif
 for(i=0;i<count;++i){uint32_t bit;Tf1Status s;
  if(t[i].player>1||t[i].position>=5)return TF1_STATUS_INVALID_ARGUMENT;
  bit=1u<<(16u*t[i].player+t[i].position);if(mask&bit)return TF1_STATUS_INVALID_ARGUMENT;
  s=tf1_revalidate_field_identity(t+i);if(s!=TF1_STATUS_OK)return s;
  if(!gate(actor,t[i].player,t[i].position))return TF1_STATUS_TARGET_UNAVAILABLE;
  mask|=bit;
 }
 for(i=0;i<count;++i){Tf1Status s=tf1_revalidate_field_identity(t+i);if(s!=TF1_STATUS_OK)return s;}
 *applied=move(c,mask,0xEu,0x1000u)&mask;
 return *applied?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}

int condition_can_release_field_identity(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{int actor;if(!c||!t||t->player>1||t->position>=5||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u||tf1_revalidate_field_identity(t)!=TF1_STATUS_OK)return 0;actor=get_effect_controller(c);if(actor<0||actor>1)return 0;
#ifdef TF1_HOST_TEST
 extern int tf1_host_effect_release_gate(int,int,int);return tf1_host_effect_release_gate(actor,t->player,t->position)!=0;
#else
 return ((int (*)(int,int,int))tf1_engine_address(0xE2F08u))(actor,t->player,t->position)!=0;
#endif
}
