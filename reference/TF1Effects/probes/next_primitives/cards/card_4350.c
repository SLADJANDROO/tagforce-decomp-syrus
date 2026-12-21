#include "tf1_card_program.h"
static const Tf1CardFilter filter={.flags=TF1_CARD_FILTER_MONSTER};
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_GRAVEYARD,&filter,NULL,0u,1,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL);}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return tf1_card_select_cards(&targets,ctx,prev);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{(void)prev;(void)effect_special_summon_selected(ctx,0u,TF1_ZONE_GRAVEYARD,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);return 0;}
TF1_CARD_PROGRAM(4350,revive,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={revive};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(revive)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4350,"Hinotama: ordinary Special Summon from own Graveyard",programs,routes);
