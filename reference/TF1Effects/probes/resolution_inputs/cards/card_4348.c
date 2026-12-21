#include "tf1_card_program.h"
#include "tf1_modes.h"
#include "tf1_position.h"
#include "tf1_control.h"
static const Tf1ModeMenu menu={2,{TF1_MODE_CHANGE_POSITION,TF1_MODE_RELEASE_TAKE_CONTROL}};
static int gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_opponent(c)&&pos<5&&condition_is_targetable_monster(c,p,pos)&&condition_can_take_control(c,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){return condition_can_release(c,1)&&tf1_card_check_selection(&targets,c,q,NULL);}
/* Both branches share this activation cost; the choice itself is deferred. */
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_release(c,1);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target t;Tf1FieldIdentity id;int r,mode;(void)p;
 if(get_revalidated_target(c,0,&t)!=TF1_STATUS_OK||tf1_capture_field_identity(t.player,t.position,&id)!=TF1_STATUS_OK)return 0;
 r=tf1_resolve_mode_choice(c,&menu,3);if(r<0)return 0;if(!r)return 0x7F;
 mode=tf1_get_chosen_mode(c,&menu);
 if(mode==0)(void)effect_set_faceup_battle_position(c,&id,get_monster_battle_state(t.player,t.position)==1);
 else if(mode==1)(void)effect_request_temporary_control(c,&id);
 return 0;}
TF1_CARD_PROGRAM(4348,modal,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={modal};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: release, target, then choose effect during resolution",programs);
