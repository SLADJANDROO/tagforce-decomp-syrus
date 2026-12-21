#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,1,0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static const Tf1CountStatPlan plan={.attack_zone=TF1_ZONE_HAND,.defense_zone=TF1_ZONE_GRAVEYARD,.attack_opponent=1,.attack_per_card=100,.defense_per_card=75};

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_snapshot_zone_count_stats(c,&plan);return 0;}
TF1_CARD_PROGRAM(5649,zone_formula,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={zone_formula};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark: pay1 counter own area ATK100 oppHand DEF75 ownGY snapshot",programs);
