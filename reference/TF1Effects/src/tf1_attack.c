#include "tf1_attack.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
#define SITE 0xE4994u
static uint32_t bound, jump;
static int matches(uint32_t base,uint32_t first,uint32_t second)
{
 volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(base+SITE);
 if(w[0]!=first||w[1]!=second)sceKernelIcacheInvalidateRange((void *)w,8);
 return w[0]==first&&w[1]==second;
}
static int bind(void)
{
 uint32_t base=g_tf1_duel_text_addr;uintptr_t target;unsigned intr;
 volatile uint32_t *w;
 if(!base||(base&3)||base>UINT32_MAX-SITE-8)return -1;
 if(bound)return bound==base&&matches(base,jump,0)?0:-1;
 if(!matches(base,0x27BDFFE0u,0xAFBF001Cu))return -1;
 target=(uintptr_t)tf1_attack_gate;
#ifdef TF1_HOST_TEST
 target=base+0x1000;
#endif
 if((target^(base+SITE+4))&0xF0000000u)return -1;
 w=(volatile uint32_t *)(uintptr_t)(base+SITE);intr=sceKernelCpuSuspendIntr();
 if(w[0]!=0x27BDFFE0u||w[1]!=0xAFBF001Cu){sceKernelCpuResumeIntr(intr);return -1;}
 jump=0x08000000u|(((uint32_t)target>>2)&0x03ffffffu);bound=base;
 w[0]=jump;w[1]=0;sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;
}
int tf1_attack_gate(int player,int position)
{
 typedef int (*Lookup)(int,int,unsigned);Lookup lookup;
 extern int tf1_attack_original(int,int);
 if(bound&&bound==g_tf1_duel_text_addr&&player>=0&&player<2&&position>=0&&position<5){
#ifdef TF1_HOST_TEST
 extern int tf1_host_attack_record(int,int,unsigned);lookup=tf1_host_attack_record;
#else
 lookup=(Lookup)tf1_engine_address(0xDADC0u);
#endif
 if(lookup(player,position,0x6001u))return 1;
 }
 return tf1_attack_original(player,position);
}
Tf1Status effect_prevent_attack_until_end_turn(Tf1EffectContext *ctx,const Tf1FieldIdentity *target)
{
 typedef int (*Producer)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);
 Producer produce;Tf1Status status;
 if(!ctx||!target||target->player>1||target->position>=5)return TF1_STATUS_INVALID_ARGUMENT;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
 if(bind()<0)return TF1_STATUS_ENGINE_UNAVAILABLE;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
#ifdef TF1_HOST_TEST
 {extern int tf1_host_attack_produce(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);produce=tf1_host_attack_produce;}
#else
 produce=(Producer)tf1_engine_address(0xC14E4u);
#endif
 return produce(ctx,target->player,target->position,0x6001u,2u,1u)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
void tf1_attack_backend_forget(void){bound=jump=0;}
