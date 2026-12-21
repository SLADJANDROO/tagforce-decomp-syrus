#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"

static const Tf1CardFilter filter={.flags=TF1_CARD_FILTER_MONSTER};
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,&filter,NULL,0,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return condition_can_pay_source_counters(c,1,0)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;(void)effect_set_selected_hand_level_until_end_turn(c,0,4);return 0;}
TF1_CARD_PROGRAM(5648,hand_level,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={hand_level};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(hand_level)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(5648,"Skilled White Magician: pay1 counter set selected Hand monster Level4 this turn",programs,routes);
