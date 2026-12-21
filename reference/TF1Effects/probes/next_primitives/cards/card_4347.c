#include "tf1_card_program.h"
TF1_CARD_TARGETS_FIELD(targets,condition_is_targetable_monster,NULL,NULL);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL);}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return tf1_card_select_cards(&targets,ctx,prev);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{Tf1Target t;(void)prev;if(get_revalidated_target(ctx,0,&t)==TF1_STATUS_OK)(void)effect_return_to_deck_bottom(ctx,t);return 0;}
TF1_CARD_PROGRAM(4347,movement,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={movement};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: return field monster to Deck bottom",programs);
