#include "tf1_card_program.h"
#include "tf1_player_rules.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return 2;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_grant_player_piercing_until_end_turn(c,get_effect_controller(c));return 0;}
TF1_CARD_PROGRAM(4344,rule,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={rule};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: piercing until End Turn",programs);
