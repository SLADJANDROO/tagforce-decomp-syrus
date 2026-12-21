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
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,tf1_monster_count_counter_price(c,3),0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_prepare_monster_count_counter_cost(c,3);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;unsigned paid=tf1_get_paid_count_counter_cost(c),n,k,i;Tf1FieldIdentity list[10],chosen[10];Tf1MonsterQuery q={1,1,-1,0};if(!paid)return 0;tf1_clear_count_counter_cost(c);if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK&&tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,0,chosen,&k)==TF1_STATUS_OK)for(i=0;i<k;++i)(void)effect_modify_stats_until_end_turn(c,&chosen[i],TF1_STAT_ATTACK,200*(int)paid);q.sides=2;if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK&&tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,1,chosen,&k)==TF1_STATUS_OK)for(i=0;i<k;++i)(void)effect_modify_stats_until_end_turn(c,&chosen[i],TF1_STAT_ATTACK,-150*(int)paid);return 0;}
TF1_CARD_PROGRAM(5648,probe,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White: paid count boosts own weakest and reduces enemy strongest",programs);
