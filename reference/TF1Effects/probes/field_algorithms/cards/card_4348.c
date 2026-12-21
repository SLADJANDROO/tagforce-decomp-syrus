#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_field_algorithms.h"
#include "tf1_composition_tools.h"
#include "tf1_field_set.h"
#include "tf1_deck_tools.h"
#include "tf1_position.h"
#include "tf1_stats.h"
#include "tf1_resolution_inputs.h"
#include "tf1_expansion_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_counters.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;int n=get_off_field_zone_count(get_effect_opponent(c),TF1_ZONE_HAND);return n<0?0:tf1_resolve_balance_hand(c,n>5?5:(unsigned)n);}
TF1_CARD_PROGRAM(4348,probe,TF1_CARD_ORIGINAL_GROUP_4348,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: normalize own Hand to opponent snapshot capped5",programs);
