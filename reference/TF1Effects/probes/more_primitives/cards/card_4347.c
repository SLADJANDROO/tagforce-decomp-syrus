#include "tf1_card_program.h"
#include "tf1_engine.h"
#include <pspkernel.h>
TF1_CARD_TARGETS_FIELD(targets,condition_is_targetable_monster,NULL,NULL);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL);}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return tf1_card_select_cards(&targets,ctx,prev);}
static void deck_snapshot(const char *phase)
{
 int p,i;for(p=0;p<2;++p){
 uintptr_t base=tf1_engine_address(0x10E4ECu)+(unsigned)p*0xFACu;
 int n=*(const volatile int *)(base+0x10u);
 sceKernelPrintf("[TF1M] deck-bottom %s p=%d count=%d\n",phase,p,n);
 if(n>=0&&n<=80)for(i=0;i<n;++i){unsigned word=*(const volatile unsigned *)(base+0x3A0u+(unsigned)i*4u);sceKernelPrintf("[TF1M] deck-bottom p=%d index=%d id=%u serial=%u\n",p,i,word&8191u,(((word>>22)&255u)<<1)|((word>>13)&1u));}
 }
}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{Tf1Target t;(void)prev;if(get_revalidated_target(ctx,0,&t)==TF1_STATUS_OK){deck_snapshot("before");Tf1Status status=effect_return_to_deck_bottom(ctx,t);sceKernelPrintf("[TF1M] deck-bottom dispatch=%d\n",status);deck_snapshot("after");}return 0;}
TF1_CARD_PROGRAM(4347,movement,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={movement};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: return field monster to Deck bottom",programs);
