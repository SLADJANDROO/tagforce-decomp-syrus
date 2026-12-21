#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_return_all_spells_traps_to_hand(c);return 0;}
TF1_CARD_PROGRAM(4349,mass_return,TF1_CARD_ORIGINAL_GROUP_4349,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={mass_return};
TF1_CARD_REGISTER_PROGRAMS(4349,"Sparks: return both players Spells Traps to Hand",programs);
