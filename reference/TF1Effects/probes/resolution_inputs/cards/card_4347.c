#include "tf1_card_program.h"
#include "tf1_field_roles.h"
#include "tf1_exchange.h"
static int own(Tf1EffectContext *c,int p,int pos)
{return pos<5&&p==get_effect_controller(c)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos)&&condition_can_exchange_control(c,p,pos);}
static int opposing(Tf1EffectContext *c,int p,int pos)
{return pos<5&&p==get_effect_opponent(c)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos)&&condition_can_exchange_control(c,p,pos);}
static const Tf1FieldRolePlan plan={2,{own,opposing}};
static int gate(Tf1EffectContext *c,int p,int pos){return tf1_field_role_accept(&plan,c,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){(void)q;return tf1_field_roles_available(&plan,c)?2:0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_select_field_roles(&plan,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target x,y;Tf1FieldIdentity a,b;(void)p;
 if(tf1_get_field_role(&plan,c,0,&x)==TF1_STATUS_OK&&tf1_get_field_role(&plan,c,1,&y)==TF1_STATUS_OK&&tf1_capture_field_identity(x.player,x.position,&a)==TF1_STATUS_OK&&tf1_capture_field_identity(y.player,y.position,&b)==TF1_STATUS_OK){(void)effect_exchange_monster_control(c,&a,&b);}
 return 0;}
TF1_CARD_PROGRAM(4347,exchange,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={exchange};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: choose own then opposing monster to exchange",programs);
