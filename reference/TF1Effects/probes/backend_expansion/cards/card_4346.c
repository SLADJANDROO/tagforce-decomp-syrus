#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_NONE(targets);
static const Tf1TokenBatchPlan plan={2,0,1,1100,700};
static int conditions(Tf1EffectContext *c,int q){(void)q;return tf1_token_batch_available(c,&plan);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_token_batch(c,&plan);}
TF1_CARD_PROGRAM(4346,tokens,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={tokens};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: configurable two Sheep-base Tokens 1100 700 Attack",programs);
