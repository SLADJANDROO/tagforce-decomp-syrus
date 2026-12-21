#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_field_roles.h"
#include "tf1_counters.h"
static int own(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_controller(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
static int donor(Tf1EffectContext *c,int p,int pos){return own(c,p,pos)&&get_native_counter_count(p,pos)>0;}
static int receiver(Tf1EffectContext *c,int p,int pos)
{
 Tf1Target x;Tf1FieldIdentity a,b;
 return own(c,p,pos)&&get_selected_target(c,0,&x)==TF1_STATUS_OK&&
  tf1_capture_field_identity(x.player,x.position,&a)==TF1_STATUS_OK&&
  tf1_capture_field_identity(p,pos,&b)==TF1_STATUS_OK&&condition_can_transfer_native_counters(&a,&b,1);
}
static const Tf1FieldRolePlan plan={2,{donor,receiver}};
static int gate(Tf1EffectContext *c,int p,int pos){return tf1_field_role_accept(&plan,c,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q)
{
 int p=get_effect_controller(c),i,j;(void)q;
 for(i=0;i<5;++i)for(j=0;j<5;++j){Tf1FieldIdentity a,b;
  if(donor(c,p,i)&&own(c,p,j)&&tf1_capture_field_identity(p,i,&a)==TF1_STATUS_OK&&tf1_capture_field_identity(p,j,&b)==TF1_STATUS_OK&&condition_can_transfer_native_counters(&a,&b,1))return 2;}
 return 0;
}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_select_field_roles(&plan,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{
 Tf1Target x,y;Tf1FieldIdentity a,b;(void)p;
 if(!condition_effect_is_negated(c)&&tf1_get_field_role(&plan,c,0,&x)==TF1_STATUS_OK&&tf1_get_field_role(&plan,c,1,&y)==TF1_STATUS_OK&&
 tf1_capture_field_identity(x.player,x.position,&a)==TF1_STATUS_OK&&tf1_capture_field_identity(y.player,y.position,&b)==TF1_STATUS_OK)
  (void)effect_transfer_native_counters(c,&a,&b,1);
 return 0;
}
TF1_CARD_PROGRAM(4350,probe,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: transfer a counter between distinct physical Monsters",programs);
