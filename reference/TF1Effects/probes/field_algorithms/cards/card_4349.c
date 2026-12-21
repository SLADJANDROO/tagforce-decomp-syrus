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

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1FieldIdentity all[10],best[10];unsigned n,k;uint32_t mask;const Tf1MonsterQuery q={3,1,-1,0};if(tf1_collect_monsters(c,&q,all,&n)==TF1_STATUS_OK&&tf1_extreme_monsters(all,n,TF1_METRIC_BASE_ATK,1,best,&k)==TF1_STATUS_OK&&k)(void)effect_move_monster_set(c,best,k,TF1_SET_RETURN_TO_OWNER_HAND,&mask);return 0;}
TF1_CARD_PROGRAM(4349,probe,TF1_CARD_ORIGINAL_GROUP_4349,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4349,"Sparks: return ALL tied maximum printed ATK face-up Monsters",programs);
