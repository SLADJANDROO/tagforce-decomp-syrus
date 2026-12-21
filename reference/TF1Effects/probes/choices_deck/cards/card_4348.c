#include "tf1_card_program.h"
#include "tf1_modes.h"
#include "tf1_position.h"
#include "tf1_control.h"
#include "tf1_exchange.h"
static const Tf1ModeMenu menu={2,{TF1_MODE_CHANGE_POSITION,TF1_MODE_RELEASE_TAKE_CONTROL}};
static int position_gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_opponent(c)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
static unsigned available(Tf1EffectContext *c)
{int p=get_effect_opponent(c),pos;unsigned mask=0;for(pos=0;pos<5;++pos){if(position_gate(c,p,pos))mask|=1u;if(condition_can_release(c,1)&&condition_can_exchange_control(c,p,pos)&&condition_is_targetable_monster(c,p,pos)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP)mask|=2u;}return mask;}
static int gate(Tf1EffectContext *c,int p,int pos)
{int mode=tf1_get_chosen_mode(c,&menu);if(mode==0)return position_gate(c,p,pos);if(mode==1)return condition_can_take_control(c,p,pos)&&condition_is_targetable_monster(c,p,pos);return 0;}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){(void)q;return available(c)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p)
{int result;(void)p;
 result=tf1_prepare_mode_choice(c,&menu,available(c));if(result!=1)return result;
 if(tf1_get_chosen_mode(c,&menu)==1)return cost_release(c,1);
 return 1;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target t;Tf1FieldIdentity id;int mode=tf1_get_chosen_mode(c,&menu);(void)p;
 if(get_revalidated_target(c,0,&t)!=TF1_STATUS_OK||tf1_capture_field_identity(t.player,t.position,&id)!=TF1_STATUS_OK)return 0;
 if(mode==0)(void)effect_set_faceup_battle_position(c,&id,get_monster_battle_state(t.player,t.position)==1);
 else if(mode==1)(void)effect_request_temporary_control(c,&id);
 return 0;}
TF1_CARD_PROGRAM(4348,modal,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={modal};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: choose position change OR release to take control",programs);
