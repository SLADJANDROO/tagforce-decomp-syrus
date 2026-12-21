#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_DECK,NULL,condition_card_is_nonfield_spell,0,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return condition_has_free_spell_trap_zone(get_effect_controller(c))?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_prepare_optional_activation(c,p);}
static const Tf1CountStatPlan plan={.attack_zone=TF1_ZONE_HAND,.defense_zone=TF1_ZONE_HAND,.defense_per_card=150};

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_set_then_count_buff(c,0,&plan);}
TF1_CARD_PROGRAM(4930,set_confirm_formula,TF1_CARD_ORIGINAL_GROUP_4930,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={set_confirm_formula};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(set_confirm_formula)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4930,"Tomato: Set Deck Spell confirm physical copy then own area DEF150 ownHand",programs,routes);
