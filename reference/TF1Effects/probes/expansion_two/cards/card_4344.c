#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_FUSION_DECK,NULL,condition_card_is_monster,0,1,TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS);
static int conditions(Tf1EffectContext *c,int q){return condition_can_special_summon_to_player(get_effect_controller(c))?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_special_summon_selected_fusion_deck(c,0);return 0;}
TF1_CARD_PROGRAM(4344,fusion_deck,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={fusion_deck};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(fusion_deck)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4344,"Mooyan Curry: Special Summon own Fusion Deck ignoring card conditions",programs,routes);
