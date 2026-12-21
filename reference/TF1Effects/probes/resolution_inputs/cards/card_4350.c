#include "tf1_card_program.h"
#include "tf1_resolution_inputs.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return get_off_field_zone_count(0,TF1_ZONE_GRAVEYARD)>0&&get_off_field_zone_count(1,TF1_ZONE_GRAVEYARD)>0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_exchange_decks_and_graveyards(c);return 0;}
TF1_CARD_PROGRAM(4350,exchange,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={exchange};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: exchange BOTH players Decks and Graveyards",programs);
