#include "tf1_card_program.h"
#include "tf1_hand.h"
static const Tf1CardFilter filter={0};
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,&filter,NULL,0u,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{(void)p;(void)effect_send_selected_hand_to_graveyard(c,0);return 0;}
TF1_CARD_PROGRAM(4350,send_hand,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={send_hand};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(send_hand)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4350,"Hinotama: send selected own Hand card to Graveyard",programs,routes);
