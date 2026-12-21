#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_monster_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_negate_defense_monsters_until_end_turn(c);return 0;}
TF1_CARD_PROGRAM(4507,flip,TF1_CARD_ORIGINAL_GROUP_4507,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={flip};
TF1_CARD_REGISTER_PROGRAMS(4507,"Man-Eater Bug: Flip, Gorgon's Eye until End Turn",programs);
