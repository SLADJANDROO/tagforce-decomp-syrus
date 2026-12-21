#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
#include "../provider.h"
TF1_CARD_TARGETS_NONE(targets);
static int donor(Tf1EffectContext *c,Tf1FieldIdentity *out)
{Tf1FieldIdentity source;return tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK&&backend_find_counter_donor(get_effect_controller(c),&source,out);}
static int conditions(Tf1EffectContext *c,int q){Tf1FieldIdentity t;(void)q;return donor(c,&t)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1FieldIdentity t;(void)p;return donor(c,&t)?cost_pay_field_counters(c,&t,1,0):-1;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{
 Tf1FieldIdentity source;
 (void)p;
 if(!condition_effect_is_negated(c)&&tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK){
  (void)effect_modify_stats_until_end_turn(c,&source,TF1_STAT_ATTACK,350);
 }
 return 0;
}
TF1_CARD_PROGRAM(5649,probe,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark: pay a counter from ANOTHER controlled physical Monster",programs);
