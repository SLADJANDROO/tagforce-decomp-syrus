#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_recover_then_summon_source(c);}
TF1_CARD_PROGRAM(6420,source_two_moves,TF1_CARD_ORIGINAL_GROUP_6420,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={source_two_moves};
TF1_CARD_REGISTER_PROGRAMS(6420,"Kozaky: source GY to Hand then standard Hand summon face-down",programs);
