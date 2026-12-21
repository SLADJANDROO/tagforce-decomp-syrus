#include "tf1_card_program.h"
#include "tf1_native_procedures.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return get_off_field_zone_count(0,TF1_ZONE_HAND)>=0&&get_off_field_zone_count(1,TF1_ZONE_HAND)>=0&&(get_off_field_zone_count(0,TF1_ZONE_HAND)+get_off_field_zone_count(1,TF1_ZONE_HAND)>0);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_resolve_redraw_both_hands(c);}
TF1_CARD_PROGRAM(4347,procedure,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={procedure};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: discard both Hands then redraw",programs);
