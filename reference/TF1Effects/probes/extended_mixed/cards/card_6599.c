#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_FUSION_DECK,NULL,NULL,1,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_send_selected_fusion_deck_to_graveyard(c,0);return 0;}
TF1_CARD_PROGRAM(6599,battle,TF1_CARD_ORIGINAL_GROUP_6599,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={battle};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(battle)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(6599,"Chainsaw Insect: battle send selected own Fusion Deck card to GY",programs,routes);
