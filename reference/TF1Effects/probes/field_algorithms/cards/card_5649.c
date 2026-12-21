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
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,1,0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1FieldIdentity list[10];unsigned n,i;const Tf1MonsterQuery q={1,1,-1,1};if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK)for(i=0;i<n;++i)if(get_native_counter_capacity(list[i].card_id)>0)(void)effect_change_native_counters(c,&list[i],2);return 0;}
TF1_CARD_PROGRAM(5649,probe,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark: pay1 distribute2 counters to each other eligible ally",programs);
