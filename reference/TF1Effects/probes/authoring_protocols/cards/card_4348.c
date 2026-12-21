#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,NULL,condition_card_is_monster,0,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return condition_effect_is_negated(c)?0:tf1_resolve_normal_summon_selected(c,0,0);}
static void enumerate(int p,uint32_t id,uint32_t parameter){(void)parameter;if(id==4348)(void)candidates_add_normal_summon_hand(p,0);}
TF1_CARD_PROGRAM(4348,probe,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
static const Tf1CardCandidateRoute routes[]={{TF1_CARD_ORIGINAL_GROUP_4348,enumerate}};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4348,"Dian: additional Normal Summon procedure from selected physical Hand card",programs,routes);
