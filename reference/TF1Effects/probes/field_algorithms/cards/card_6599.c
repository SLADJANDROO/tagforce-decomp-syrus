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

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1FieldIdentity source,list[10],weak[10];unsigned n,k,i;const Tf1MonsterQuery q={2,1,-1,0};if(tf1_capture_effect_source_identity(c,&source)!=TF1_STATUS_OK)return 0;if(effect_set_faceup_battle_position(c,&source,0)!=TF1_STATUS_OK)return 0;if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK&&tf1_extreme_monsters(list,n,TF1_METRIC_BASE_ATK,0,weak,&k)==TF1_STATUS_OK)for(i=0;i<k;++i)(void)effect_set_faceup_battle_position(c,&weak[i],1);return 0;}
TF1_CARD_PROGRAM(6599,probe,TF1_CARD_ORIGINAL_GROUP_6599,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(6599,"Chainsaw: living source Defense and weakest enemy Attack",programs);
