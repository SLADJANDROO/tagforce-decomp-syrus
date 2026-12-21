#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_monster_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_inspect_opponent_deck_top(c);}
TF1_CARD_PROGRAM(6599,battle,TF1_CARD_ORIGINAL_GROUP_6599,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={battle};
TF1_CARD_REGISTER_PROGRAMS(6599,"Chainsaw Insect: native battle trigger, inspect opponent Deck top",programs);
