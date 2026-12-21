#include "tf1_exchange.h"
#include "tf1_engine.h"
/* E7754/E77E0 recognizes this native policy, not arbitrary source CardIDs. */
#define EXCHANGE_POLICY 5162u
int condition_can_exchange_control(Tf1EffectContext *c,int p,int pos)
{
 typedef int (*Gate)(int,int,unsigned);typedef int (*Applies)(Tf1EffectContext *,int,int);Gate gate;Applies applies;
 if(!c||!g_tf1_duel_text_addr||p<0||p>1||pos<0||pos>=5||!get_field_card_id(p,pos))return 0;
#ifdef TF1_HOST_TEST
 extern int tf1_host_exchange_gate(int,int,unsigned);extern int tf1_host_exchange_applies(Tf1EffectContext *,int,int);gate=tf1_host_exchange_gate;applies=tf1_host_exchange_applies;
#else
 gate=(Gate)tf1_engine_address(0xE7B58u);applies=(Applies)tf1_engine_address(0xE7FD8u);
#endif
 return gate(p,pos,c->card_id)!=0&&applies(c,p,pos)==0;
}
Tf1Status effect_exchange_monster_control(Tf1EffectContext *c,const Tf1FieldIdentity *a,const Tf1FieldIdentity *b)
{
 typedef void (*Record)(int,int,unsigned,unsigned,unsigned);typedef void (*Swap)(int,unsigned,unsigned);Record record;Swap swap;Tf1Status s;
 if(!c||!a||!b||a->player>1||b->player>1||a->player==b->player||a->position>=5||b->position>=5)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=tf1_revalidate_field_identity(a);if(s!=TF1_STATUS_OK)return s;s=tf1_revalidate_field_identity(b);if(s!=TF1_STATUS_OK)return s;
 if(!condition_can_exchange_control(c,a->player,a->position)||!condition_can_exchange_control(c,b->player,b->position))return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern void tf1_host_exchange_record(int,int,unsigned,unsigned,unsigned);extern void tf1_host_exchange_swap(int,unsigned,unsigned);record=tf1_host_exchange_record;swap=tf1_host_exchange_swap;
#else
 record=(Record)tf1_engine_address(0xC14B4u);swap=(Swap)tf1_engine_address(0xC2F54u);
#endif
 s=tf1_revalidate_field_identity(a);if(s!=TF1_STATUS_OK)return s;
 s=tf1_revalidate_field_identity(b);if(s!=TF1_STATUS_OK)return s;
 record(a->player,a->position,EXCHANGE_POLICY,5u,b->player);record(b->player,b->position,EXCHANGE_POLICY,5u,a->player);
 swap(get_effect_controller(c),a->player|((unsigned)a->position<<8),b->player|((unsigned)b->position<<8));return TF1_STATUS_OK;
}
