#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_set_hand_limit_seven_for_duel(c,get_effect_controller(c));return 0;}
TF1_CARD_PROGRAM(6599,hand_limit,TF1_CARD_ORIGINAL_GROUP_6599,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={hand_limit};
TF1_CARD_REGISTER_PROGRAMS(6599,"Chainsaw Insect: battle set own Hand limit seven for duel",programs);
