#include "tf1_card_program.h"
#include "tf1_deck_tools.h"
enum {targets_mode=TF1_SPELL_OFFFIELD_SELECTION};
static const Tf1CardSelection targets={.kind=TF1_SPELL_OFFFIELD_SELECTION,.zone=TF1_ZONE_GRAVEYARD,.accept_any=1u,.opponent_pool=0u};
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_shuffle_selected_graveyard_into_deck(c,0);return 0;}
TF1_CARD_PROGRAM(4350,move,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={move};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(move)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4350,"Hinotama: shuffle one selected own Graveyard card into owner Deck",programs,routes);
