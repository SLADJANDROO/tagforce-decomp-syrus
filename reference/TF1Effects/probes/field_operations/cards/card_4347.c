#include "tf1_card_program.h"
#include "tf1_field_set.h"
#include "tf1_engine.h"
#include <pspkernel.h>
TF1_CARD_TARGETS_NONE(targets);
static void snapshot(int p,const char *phase)
{
 uintptr_t base=tf1_engine_address(0x10E4ECu)+(unsigned)p*0xFACu;
 int i,n=*(const volatile int *)(base+0x10u);
 sceKernelPrintf("[TF1M] shuffle %s player=%d count=%d\n",phase,p,n);
 if(n>=0&&n<=80)for(i=0;i<n;++i){unsigned id=*(const volatile unsigned *)(base+0x3A0u+(unsigned)i*4u)&8191u;sceKernelPrintf("[TF1M] shuffle %s index=%d id=%u\n",phase,i,id);}
}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{int p=get_effect_controller(ctx);(void)previous;snapshot(p,"before");(void)effect_shuffle_deck_for_player(p);snapshot(p,"after");return 0;}
TF1_CARD_PROGRAM(4347,shuffle,TF1_CARD_ORIGINAL_GROUP_4347,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={shuffle};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: shuffle own Deck",programs);
