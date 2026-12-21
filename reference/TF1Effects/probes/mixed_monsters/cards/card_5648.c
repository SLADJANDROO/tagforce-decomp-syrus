#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_monster_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,1,1)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return cost_pay_source_counters(c,1,1);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_draw(c,2);return 0;}
TF1_CARD_PROGRAM(5648,manual,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={manual};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White Magician: source counters cost, self Release=1, draw2",programs);
