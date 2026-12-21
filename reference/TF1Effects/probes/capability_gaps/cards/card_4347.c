#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_modes.h"
#include "tf1_field_roles.h"
#include "tf1_position.h"
#include "tf1_field_set.h"
#include "tf1_control.h"
#include "tf1_invocation.h"
#include "tf1_authoring_protocols.h"
static const Tf1ModeMenu menu={2,{TF1_MODE_CHANGE_POSITION,TF1_MODE_RELEASE_TAKE_CONTROL}};
static int own(Tf1EffectContext *c,int p,int pos){return p==get_effect_controller(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
static int donor(Tf1EffectContext *c,int p,int pos){Tf1FieldIdentity t;return own(c,p,pos)&&tf1_capture_field_identity(p,pos,&t)==TF1_STATUS_OK&&condition_can_release_field_identity(c,&t);}
static int enemy(Tf1EffectContext *c,int p,int pos){return p==get_effect_opponent(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos)&&condition_can_take_control(c,p,pos);}
static const Tf1FieldRolePlan branches[2]={{1,{own}},{2,{donor,enemy}}};
static const Tf1FieldRolePlan *plan(Tf1EffectContext *c){int m=tf1_get_chosen_mode(c,&menu);return m>=0?branches+m:NULL;}
static unsigned enabled(Tf1EffectContext *c){return (tf1_field_roles_available(branches,c)?1u:0u)|(tf1_field_roles_available(branches+1,c)?2u:0u);}
static int gate(Tf1EffectContext *c,int p,int pos){return tf1_field_role_accept(plan(c),c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q){(void)q;return enabled(c)?2:0;}
static int prepare(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_prepare_mode_choice(c,&menu,enabled(c));}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_select_field_roles(plan(c),c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target a,b;Tf1FieldIdentity t,foe;uint32_t mask;void *memory;Tf1MoveReceipt *receipt;int mode=tf1_get_chosen_mode(c,&menu);(void)p;
 if(condition_effect_is_negated(c)||mode<0){tf1_invocation_end(c);return 0;}
 if(tf1_authoring_resolution_phase()==0x80){
 if(tf1_get_field_role(branches+mode,c,0,&a)!=TF1_STATUS_OK||tf1_capture_field_identity(a.player,a.position,&t)!=TF1_STATUS_OK)return 0;
 if(mode==0){(void)effect_set_faceup_battle_position(c,&t,get_monster_battle_state(a.player,a.position));return 0;}
 if(tf1_get_field_role(branches+1,c,1,&b)!=TF1_STATUS_OK||tf1_invocation_begin(c,sizeof *receipt,&memory)!=TF1_STATUS_OK)return 0;
 receipt=memory;if(tf1_move_receipt_capture_field(&t,get_effect_controller(c),receipt)!=TF1_STATUS_OK||effect_release_monster_set(c,&t,1,&mask)!=TF1_STATUS_OK){tf1_invocation_end(c);return 0;}return 0x7F;}
 if(tf1_authoring_resolution_phase()==0x7F&&tf1_invocation_get(c,sizeof *receipt,&memory)==TF1_STATUS_OK&&tf1_move_receipt_observe(memory,TF1_ZONE_GRAVEYARD)==TF1_STATUS_OK&&get_revalidated_target(c,1,&b)==TF1_STATUS_OK&&tf1_capture_field_identity(b.player,b.position,&foe)==TF1_STATUS_OK)(void)effect_request_temporary_control(c,&foe);
 tf1_invocation_end(c);return 0;}
TF1_CARD_PROGRAM(4347,probe,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,prepare,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul: ONE native-labelled branch; different target cardinalities; observed resolution release",programs);
