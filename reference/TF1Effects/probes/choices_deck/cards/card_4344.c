#include "tf1_card_program.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_DECK)>0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_mill_top_deck(c,get_effect_controller(c),3);return 0;}
TF1_CARD_PROGRAM(4344,mill,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={mill};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: mill top three own Deck cards",programs);
