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

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1FieldIdentity own[10],foe[10];unsigned n,k,i;int sum;const Tf1MonsterQuery a={1,1,-1,1},b={2,1,-1,0};if(tf1_collect_monsters(c,&a,own,&n)==TF1_STATUS_OK&&tf1_sum_monster_metric(own,n,TF1_METRIC_BASE_LEVEL,&sum)==TF1_STATUS_OK&&sum>0&&sum<=327&&tf1_collect_monsters(c,&b,foe,&k)==TF1_STATUS_OK)for(i=0;i<k;++i)(void)effect_modify_stats_until_end_turn(c,&foe[i],TF1_STAT_ATTACK,-100*sum);return 0;}
TF1_CARD_PROGRAM(4507,probe,TF1_CARD_ORIGINAL_GROUP_4507,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4507,"Man-Eater Bug: own other level SUM reduces opposing ATK",programs);
