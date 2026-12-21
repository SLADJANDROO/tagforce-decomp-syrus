#include "tf1_card_program.h"
#include "tf1_field_set.h"
TF1_CARD_TARGETS_NONE(targets);
static unsigned capture(Tf1FieldIdentity *ids)
{unsigned n=0;int p,pos;for(p=0;p<2;++p)for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(p,pos,&ids[n])==TF1_STATUS_OK)++n;return n;}
static int conditions(Tf1EffectContext *ctx,int query)
{Tf1FieldIdentity ids[10];return capture(ids)>0&&tf1_card_check_selection(&targets,ctx,query,NULL);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{Tf1FieldIdentity ids[10];uint32_t mask;unsigned n=capture(ids);(void)previous;if(n)(void)effect_move_monster_set(ctx,ids,n,TF1_SET_RETURN_TO_OWNER_HAND,&mask);return 0;}
TF1_CARD_PROGRAM(4346,mass_program,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={mass_program};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: return all field monsters to owner Hands",programs);
