#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
#include "tf1_monster_tools.h"
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,1,0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_return_all_monsters_to_owners(c);return 0;}
TF1_CARD_PROGRAM(5649,owners,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={owners};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark Magician: pay1 counter restore all Monster owners",programs);
