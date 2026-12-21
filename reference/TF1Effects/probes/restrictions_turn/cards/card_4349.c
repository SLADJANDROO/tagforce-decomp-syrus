#include "tf1_card_program.h"
#include "tf1_usage.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *ctx,int q){(void)q;return tf1_usage_is_available_this_turn(ctx,TF1_USAGE_CARD_NAME,1u);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{(void)previous;if(tf1_usage_consume_this_turn(ctx,TF1_USAGE_CARD_NAME,1u)==TF1_STATUS_OK)(void)effect_draw(ctx,1u);return 0;}
TF1_CARD_PROGRAM(4349,quota,TF1_CARD_ORIGINAL_GROUP_4349,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={quota};
TF1_CARD_REGISTER_PROGRAMS(4349,"Sparks: one draw resolution per CardID per turn",programs);
