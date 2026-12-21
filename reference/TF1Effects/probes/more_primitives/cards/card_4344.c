#include "tf1_card_program.h"
TF1_CARD_TARGETS_NONE(targets);
static const Tf1CardCost release_one={TF1_SPELL_COST_RELEASE,1u};
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,&release_one);}
static int cost(Tf1EffectContext *ctx,Tf1EffectContext *previous){(void)previous;return tf1_card_prepare_cost(ctx,&release_one);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous){(void)previous;(void)effect_draw(ctx,2u);return 0;}
TF1_CARD_PROGRAM(4344,release_draw,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={release_draw};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: Release one as cost, draw two",programs);
