#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_field_algorithms.h"
#include "tf1_composition_tools.h"
#include "tf1_field_set.h"
#include "tf1_deck_tools.h"
#include "tf1_position.h"
#include "tf1_stats.h"
#include "tf1_resolution_inputs.h"
#include "tf1_expansion_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_counters.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,NULL,NULL,1,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_shuffle_hand_then_field_draw(c,0);}
TF1_CARD_PROGRAM(4345,probe,TF1_CARD_ORIGINAL_GROUP_4345,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(probe)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4345,"Red Medicine: shuffle Hand copy then draw face-up Monster count max3",programs,routes);
