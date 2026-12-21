#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

enum {targets_mode=TF1_SPELL_OFFFIELD_SELECTION};
static const Tf1CardFilter filter={.flags=TF1_CARD_FILTER_MONSTER|TF1_CARD_FILTER_LEVEL_MAX,.max_level=4};
static const Tf1CardSelection targets={.kind=TF1_SPELL_OFFFIELD_SELECTION,.zone=TF1_ZONE_DECK,.filter=&filter,.special_summon=1,.authorization=TF1_SPECIAL_SUMMON_STANDARD_EFFECT,.opponent_destination=1};
static int conditions(Tf1EffectContext *c,int q){return condition_can_special_summon_to_player(get_effect_opponent(c))?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_prepare_optional_activation(c,p);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_opponent_deck_recruit(c,0);}
TF1_CARD_PROGRAM(4930,recruit,TF1_CARD_ORIGINAL_GROUP_4930,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={recruit};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(recruit)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4930,"Mystic Tomato: battle GY recruit own Deck to opponent field then shuffle",programs,routes);
