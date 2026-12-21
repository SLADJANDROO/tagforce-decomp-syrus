#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_field_roles.h"
#include "tf1_relations.h"
static int source(Tf1EffectContext *c,int p,int pos){Tf1FieldIdentity s,t;return p==get_effect_controller(c)&&pos>=5&&pos<10&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&tf1_capture_field_identity(p,pos,&s)==TF1_STATUS_OK&&tf1_get_equipment_target(&s,&t)==TF1_STATUS_OK;}
static int recipient(Tf1EffectContext *c,int p,int pos){return p==get_effect_controller(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
static const Tf1FieldRolePlan roles={2,{source,recipient}};
static int gate(Tf1EffectContext *c,int p,int pos){return tf1_field_role_accept(&roles,c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q){(void)q;return tf1_field_roles_available(&roles,c);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_select_field_roles(&roles,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target a,b;Tf1FieldIdentity s,t;(void)p;if(condition_effect_is_negated(c))return 0;if(tf1_get_field_role(&roles,c,0,&a)==TF1_STATUS_OK&&tf1_get_field_role(&roles,c,1,&b)==TF1_STATUS_OK&&tf1_capture_field_identity(a.player,a.position,&s)==TF1_STATUS_OK&&tf1_capture_field_identity(b.player,b.position,&t)==TF1_STATUS_OK)(void)effect_retarget_card_relation(&s,&t);return 0;}
TF1_CARD_PROGRAM(4507,probe,TF1_CARD_ORIGINAL_GROUP_4507,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4507,"Man-Eater: choose Equipment source among multiple; then independent recipient",programs);
