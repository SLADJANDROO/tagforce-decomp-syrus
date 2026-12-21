#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_control.h"
static int gate(Tf1EffectContext *c,int p,int pos)
{return pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos)&&condition_can_take_control(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target x;Tf1FieldIdentity t;(void)p;if(condition_effect_is_negated(c))return 0;
 if(get_revalidated_target(c,0,&x)==TF1_STATUS_OK&&tf1_capture_field_identity(x.player,x.position,&t)==TF1_STATUS_OK)
  (void)effect_request_persistent_control(c,&t);
 return 0;}
TF1_CARD_PROGRAM(6599,probe,TF1_CARD_ORIGINAL_GROUP_6599,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(6599,"Chainsaw: persistent instance-bound control after surviving battle",programs);
