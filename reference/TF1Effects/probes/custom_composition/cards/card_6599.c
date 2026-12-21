#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_source_defense_then_mill(c);}
TF1_CARD_PROGRAM(6599,source_state_formula,TF1_CARD_ORIGINAL_GROUP_6599,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={source_state_formula};
TF1_CARD_REGISTER_PROGRAMS(6599,"Chainsaw: surviving source Defense then confirmed opponent mill1 plus Hand max4",programs);
