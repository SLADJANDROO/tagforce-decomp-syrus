#include "tf1_card_program.h"
#include "tf1_native_procedures.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return get_off_field_zone_count(get_effect_opponent(c),TF1_ZONE_HAND)>0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_resolve_inspect_opponent_hand(c);}
TF1_CARD_PROGRAM(4350,procedure,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={procedure};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: inspect opponent Hand temporarily",programs);
