/* New family carrier: native temporary control policy4817. */
#include "tf1_card_program.h"
#include "tf1_control.h"
static int target_gate(Tf1EffectContext *ctx,int player,int position)
{return condition_is_opponent_targetable_monster(ctx,player,position)
    && condition_can_take_control(ctx,player,position);}
TF1_CARD_TARGETS_FIELD(targets,target_gate,NULL,NULL);
static int conditions(Tf1EffectContext *ctx,int query)
{return tf1_card_check_selection(&targets,ctx,query,NULL);}
static int control_select(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{return tf1_card_select_cards(&targets,ctx,previous);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{
 Tf1Target selected;Tf1FieldIdentity target;(void)previous;
 if(get_revalidated_target(ctx,0,&selected)!=TF1_STATUS_OK)return 0;
 if(tf1_capture_field_identity(selected.player,selected.position,&target)!=TF1_STATUS_OK)return 0;
 (void)effect_request_temporary_control(ctx,&target);return 0;
}
TF1_CARD_PROGRAM(4344,control_program,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,control_select,resolve);
static const Tf1Effect programs[]={control_program};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: native temporary control policy",programs);
