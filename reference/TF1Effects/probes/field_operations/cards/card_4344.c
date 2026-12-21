#include "tf1_card_program.h"
#include "tf1_field_set.h"
TF1_CARD_TARGETS_FIELD(targets,condition_is_destroyable_monster,NULL,NULL);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL);}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return tf1_card_select_cards(&targets,ctx,prev);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{Tf1Target t;(void)prev;if(get_revalidated_target(ctx,0,&t)==TF1_STATUS_OK){Tf1FieldIdentity id;uint32_t mask;if(tf1_capture_field_identity(t.player,t.position,&id)==TF1_STATUS_OK)(void)effect_move_monster_set(ctx,&id,1,TF1_SET_DESTROY_AND_BANISH,&mask);}return 0;}
TF1_CARD_PROGRAM(4344,movement,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={movement};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: destroy and banish selected monster",programs);
