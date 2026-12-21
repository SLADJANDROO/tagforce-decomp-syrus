#include "tf1_card_program.h"
#include "tf1_native_procedures.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return condition_can_summon_sheep_token(c);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_resolve_summon_sheep_token(c);}
TF1_CARD_PROGRAM(4348,procedure,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={procedure};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: summon one Sheep Token",programs);
