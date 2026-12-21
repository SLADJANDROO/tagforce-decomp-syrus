#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_deck_tools.h"
#include "tf1_extended_tools.h"
enum {targets_mode=TF1_SPELL_OFFFIELD_SELECTION};
static const Tf1CardSelection targets={.kind=TF1_SPELL_OFFFIELD_SELECTION,.zone=TF1_ZONE_DECK,.accept_any=1u};
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_hidden_deck_banish(c,0);}
TF1_CARD_PROGRAM(4350,hidden,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={hidden};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(hidden)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4350,"Hinotama: banish selected own Deck card face-down without delayed return",programs,routes);
