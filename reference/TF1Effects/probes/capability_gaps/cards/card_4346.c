#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
#include "tf1_deck_tools.h"
static int trap(uint16_t id){return get_card_base_type(id)==0x17;}
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,NULL,trap,0,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return condition_has_free_spell_trap_zone(get_effect_controller(c))?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(!condition_effect_is_negated(c))(void)effect_set_selected_spell_trap(c,0,TF1_ZONE_HAND);return 0;}
TF1_CARD_PROGRAM(4346,probe,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(probe)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4346,"Cura: native Set of selected Hand Trap",programs,routes);
