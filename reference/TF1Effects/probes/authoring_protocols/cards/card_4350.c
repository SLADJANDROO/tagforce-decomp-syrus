#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
#include "tf1_counters.h"
#include "tf1_position.h"
TF1_CARD_TARGETS_NONE(targets);
static int payment(Tf1EffectContext *c,Tf1PaymentAtom out[3])
{Tf1FieldIdentity resource;int p=get_effect_controller(c),pos;
 for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(p,pos,&resource)==TF1_STATUS_OK&&
 get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&get_native_counter_count(p,pos)>=2){
  out[0]=(Tf1PaymentAtom){TF1_PAY_FIELD_COUNTERS,1,resource};out[1]=out[0];
  out[2]=(Tf1PaymentAtom){.kind=TF1_PAY_DECK_MILL,.amount=1};return 1;}
 return 0;}
static int conditions(Tf1EffectContext *c,int q){Tf1PaymentAtom plan[3];(void)q;return payment(c,plan)&&tf1_payment_plan_available(c,plan,3)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1PaymentAtom plan[3];Tf1PaymentReport report;(void)p;return payment(c,plan)&&tf1_pay_plan(c,plan,3,&report)==TF1_STATUS_OK?1:-1;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{int opponent=get_effect_opponent(c),pos;Tf1FieldIdentity target;(void)p;if(condition_effect_is_negated(c))return 0;
 for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(opponent,pos,&target)==TF1_STATUS_OK&&get_field_face_state(opponent,pos)==TF1_FACE_STATE_UP)(void)effect_set_faceup_battle_position(c,&target,0);
 return 0;}
TF1_CARD_PROGRAM(4350,probe,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: aggregate duplicate counter debits plus exact Deck mill before paying anything",programs);
