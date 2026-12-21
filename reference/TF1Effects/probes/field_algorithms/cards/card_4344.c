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

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult r;Tf1FieldIdentity list[10];unsigned n,i;const Tf1MonsterQuery q={1,1,-1,0};if(tf1_resolve_native_input(c,TF1_INPUT_COIN,get_effect_controller(c),&r)!=TF1_STATUS_OK)return 0;if(!r.ready)return (int)r.next_phase;if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK)for(i=0;i<n;++i)(void)effect_set_faceup_battle_position(c,&list[i],r.value?1:0);return 0;}
TF1_CARD_PROGRAM(4344,probe,TF1_CARD_ORIGINAL_GROUP_4344,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4344,"Curry: coin mass posture change own army",programs);
