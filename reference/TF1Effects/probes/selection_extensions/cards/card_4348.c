#include "tf1_card_program.h"
#include "tf1_relations.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *ctx,int q)
{Tf1FieldIdentity s,t;(void)q;return tf1_find_unique_equipment(get_effect_controller(ctx),&s,&t)==TF1_STATUS_OK;}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *p)
{Tf1FieldIdentity s,t;(void)p;if(tf1_find_unique_equipment(get_effect_controller(ctx),&s,&t)==TF1_STATUS_OK)(void)effect_remove_source_bound_records(&s,&t);return 0;}
TF1_CARD_PROGRAM(4348,detach,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={detach};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: remove one Equipment relation and its records",programs);
