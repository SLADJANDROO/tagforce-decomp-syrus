#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_skip_battle_phase_this_turn(c,get_effect_controller(c));return 0;}
TF1_CARD_PROGRAM(4345,battle_phase,TF1_CARD_ORIGINAL_GROUP_4345,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={battle_phase};
TF1_CARD_REGISTER_PROGRAMS(4345,"Red Medicine: skip own Battle Phase this turn",programs);
