#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_FUSION_DECK,NULL,condition_card_is_monster,0,1,TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS);
static int conditions(Tf1EffectContext *c,int q){return condition_can_special_summon_to_player(get_effect_controller(c))?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult input;if(tf1_resolve_native_input(c,TF1_INPUT_DIE,get_effect_controller(c),&input)!=TF1_STATUS_OK)return 0;if(!input.ready)return (int)input.next_phase;if(input.value<=2)(void)effect_send_selected_fusion_deck_to_graveyard(c,0);else (void)effect_special_summon_selected_fusion_deck(c,0);return 0;}
TF1_CARD_PROGRAM(4344,die_fusion,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={die_fusion};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(die_fusion)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4344,"Mooyan Curry: selected Fusion die1..2 GY die3..6 Special Summon",programs,routes);
