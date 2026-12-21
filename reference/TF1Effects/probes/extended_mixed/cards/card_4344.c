#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_reduce_hand_monster_levels_until_end_turn(c,get_effect_controller(c));return 0;}
TF1_CARD_PROGRAM(4344,levels,TF1_CARD_ORIGINAL_GROUP_4344,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={levels};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: own Hand monster Levels minus2 current turn",programs);
