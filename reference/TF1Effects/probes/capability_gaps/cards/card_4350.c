#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_capability_extensions.h"
#include "tf1_authoring_protocols.h"
#include "tf1_relations.h"
#include "tf1_monster_tools.h"
#include "tf1_stat_formula_backend.h"
#include "tf1_position.h"
TF1_CARD_TARGETS_NONE(targets);
#include "tf1_counters.h"
#include "tf1_deck_tools.h"
static int payment(Tf1EffectContext *c,Tf1PaymentAtom *out){int pos,p=get_effect_controller(c);Tf1FieldIdentity t;unsigned chosen;
 Tf1PaymentAtom atoms[2]={{.kind=TF1_PAY_DECK_MILL,.amount=2},{.kind=TF1_PAY_DECK_MILL,.amount=2}};
 for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(p,pos,&t)==TF1_STATUS_OK&&condition_can_pay_field_counter_cost(&t,p,2,0)){atoms[0]=(Tf1PaymentAtom){TF1_PAY_FIELD_COUNTERS,2,t};break;}
 Tf1PaymentAlternative plans[2]={{atoms,1},{atoms+1,1}};
 if(tf1_choose_payment_alternative(c,plans,2,&chosen)!=TF1_STATUS_OK)return 0;
 *out=atoms[chosen];return 1;}
static int conditions(Tf1EffectContext *c,int q){Tf1PaymentAtom a;(void)q;return payment(c,&a)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){Tf1PaymentAtom a;Tf1PaymentReport r;(void)p;return payment(c,&a)&&tf1_pay_plan(c,&a,1,&r)==TF1_STATUS_OK?1:-1;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1FieldIdentity t;int pos,op=get_effect_opponent(c);(void)p;if(condition_effect_is_negated(c))return 0;for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(op,pos,&t)==TF1_STATUS_OK&&get_field_face_state(op,pos)==TF1_FACE_STATE_UP)(void)effect_set_faceup_battle_position(c,&t,0);return 0;}

TF1_CARD_PROGRAM(4350,probe,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: alternative payments, counters preferred, exact Deck cost fallback",programs);
