#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_revive_source_facedown(c);return 0;}
TF1_CARD_PROGRAM(6420,revive,TF1_CARD_ORIGINAL_GROUP_6420,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={revive};
TF1_CARD_REGISTER_PROGRAMS(6420,"Giant Kozaky: destruction trigger revive source face-down Defense",programs);
