#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,NULL,condition_card_is_spell,0,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1OffFieldCard card;if(get_selected_off_field_card_in_zone(c,0,TF1_ZONE_HAND,&card)==TF1_STATUS_OK)(void)effect_forbid_named_spell_for_duel(c,get_effect_controller(c),card.card_id);return 0;}
TF1_CARD_PROGRAM(4345,name_lock,TF1_CARD_ORIGINAL_GROUP_4345,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={name_lock};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(name_lock)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4345,"Red Medicine: choose own Hand Spell forbid own name activations for duel",programs,routes);
