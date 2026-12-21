#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_GRAVEYARD,NULL,NULL,1,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_recover_then_disrupt(c,0);}
TF1_CARD_PROGRAM(4345,confirm_recovery,TF1_CARD_ORIGINAL_GROUP_4345,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={confirm_recovery};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(confirm_recovery)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4345,"Red Medicine: recover GY copy then conditional opponent random discard",programs,routes);
