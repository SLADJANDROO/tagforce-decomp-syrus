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

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_source_recover_then_defense(c);}
TF1_CARD_PROGRAM(6420,probe,TF1_CARD_ORIGINAL_GROUP_6420,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(6420,"Kozaky: recover physical source then own army Defense",programs);
