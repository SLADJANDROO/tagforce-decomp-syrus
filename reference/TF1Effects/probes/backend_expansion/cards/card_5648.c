#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_monster_tools.h"
#include "tf1_state.h"
#include "tf1_stats.h"
static int gate(Tf1EffectContext *c,int p,int pos)
{return pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q)
{return condition_can_pay_source_counters(c,1,0)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{
 Tf1Target x;Tf1FieldIdentity t,source;Tf1EffectiveMonsterState state;(void)p;
 if(condition_effect_is_negated(c))return 0;
 if(get_revalidated_target(c,0,&x)==TF1_STATUS_OK&&tf1_capture_field_identity(x.player,x.position,&t)==TF1_STATUS_OK&&
 tf1_read_effective_monster_state(&t,&state)==TF1_STATUS_OK&&tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK&&state.attack>0&&state.attack<=65535)
  (void)effect_modify_stats_until_end_turn(c,&source,TF1_STAT_DEFENSE,state.attack);
 return 0;
}
TF1_CARD_PROGRAM(5648,probe,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White: read effective target ATK including modifiers, add that DEF to source",programs);
