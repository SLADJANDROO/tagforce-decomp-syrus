#include "tf1_card_program.h"
#include "tf1_chain.h"
TF1_CARD_TARGETS_NONE(targets);
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_return_source_from_graveyard_to_hand(c);return 0;}
TF1_CARD_PROGRAM(6420,destroyed,TF1_CARD_ORIGINAL_GROUP_6420,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={destroyed};
TF1_CARD_REGISTER_PROGRAMS(6420,"Giant Kozaky: native destruction trigger, return physical source from GY",programs);
