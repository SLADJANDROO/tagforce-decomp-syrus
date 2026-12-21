#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_prevent_attack_declarations_until_end_turn(c,get_effect_controller(c));return 0;}
TF1_CARD_PROGRAM(4346,attack_declarations,TF1_CARD_ORIGINAL_GROUP_4346,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={attack_declarations};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: prevent own attack declarations this turn",programs);
