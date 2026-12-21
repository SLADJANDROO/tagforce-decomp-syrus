#include "tf1_monster_rules.h"
#include "tf1_engine.h"
static const unsigned policies[TF1_MONSTER_RULE_COUNT]={4811u,5355u,6347u,5550u};
Tf1Status effect_apply_monster_rule_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1MonsterRule rule)
{
 typedef int (*Producer)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);
 Producer produce;Tf1Status s;unsigned value=0;
 if(!c||!t||t->player>1||t->position>=5||rule<0||rule>=TF1_MONSTER_RULE_COUNT)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x111C60u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;
 if(get_field_face_state(t->player,t->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
 if(rule==TF1_MONSTER_DRAGON_TYPE){
  /* Original D. Tribe uses the current native effect-order stamp, not a race
   * code. EEFxx selects the latest stamp then returns the fixed Dragon type. */
  value=*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111C5Cu)&65535u;
  if(!value)return TF1_STATUS_TARGET_UNAVAILABLE;
 }
#ifdef TF1_HOST_TEST
 {extern int tf1_host_monster_rule(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);produce=tf1_host_monster_rule;}
#else
 produce=(Producer)tf1_engine_address(0xC14E4u);
#endif
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;
 return produce(c,t->player,t->position,policies[rule],2u,value)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
