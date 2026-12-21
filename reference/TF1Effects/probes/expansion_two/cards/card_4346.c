#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_summon_ojama_trio(c);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_summon_ojama_trio(c);}
TF1_CARD_PROGRAM(4346,ojama,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={ojama};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: original Ojama Trio procedure to opponent",programs);
