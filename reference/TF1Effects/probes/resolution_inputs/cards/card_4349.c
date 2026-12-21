#include "tf1_card_program.h"
#include "tf1_resolution_inputs.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return get_off_field_zone_count(get_effect_opponent(c),TF1_ZONE_HAND)>0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_discard_random_hand_card(c,get_effect_opponent(c));return 0;}
TF1_CARD_PROGRAM(4349,random_discard,TF1_CARD_ORIGINAL_GROUP_4349,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={random_discard};
TF1_CARD_REGISTER_PROGRAMS(4349,"Sparks: randomly discard one opponent Hand card",programs);
