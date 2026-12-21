#include "tf1_card_program.h"
#include "tf1_relations.h"
static int target_gate(Tf1EffectContext *ctx,int p,int pos)
{Tf1FieldIdentity s,t;return tf1_find_unique_equipment(get_effect_controller(ctx),&s,&t)==TF1_STATUS_OK
 && !(t.player==p&&t.position==pos)&&condition_is_targetable_monster(ctx,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,target_gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *ctx,int q){return tf1_card_check_selection(&targets,ctx,q,NULL);}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *p){return tf1_card_select_cards(&targets,ctx,p);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *p)
{Tf1FieldIdentity s,old,next;Tf1Target t;(void)p;
 if(get_revalidated_target(ctx,0,&t)!=TF1_STATUS_OK)return 0;
 if(tf1_find_unique_equipment(get_effect_controller(ctx),&s,&old)!=TF1_STATUS_OK)return 0;
 if(tf1_capture_field_identity(t.player,t.position,&next)==TF1_STATUS_OK){(void)effect_retarget_card_relation(&s,&next);}
 return 0;}
TF1_CARD_PROGRAM(4347,retarget,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={retarget};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: retarget one existing Equipment relation",programs);
