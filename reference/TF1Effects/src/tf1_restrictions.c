#include "tf1_restrictions.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
#include <string.h>
typedef struct Gate {uint32_t site,first,second,key;void (*hook)(void);} Gate;
#define HOOK(x) ((void (*)(void))(x))
static const Gate gates[TF1_RESTRICTION_COUNT]={
 {0xE4418u,0x27BDFFE0u,0xAFBF001Cu,0x6002u,HOOK(tf1_restrict_position_gate)},
 {0xE2F08u,0x27BDFFE0u,0xAFBF001Cu,0x600Au,HOOK(tf1_restrict_release_gate)},
 {0xE8290u,0x27BDFFE0u,0xAFBF001Cu,0x6005u,HOOK(tf1_restrict_destruction_gate)},
 {0xE7B58u,0x27BDFFF0u,0xAFBF000Cu,0x6009u,HOOK(tf1_restrict_control_gate)},
 {0xE80ACu,0x27BDFFF0u,0xAFBF000Cu,0x6004u,HOOK(tf1_restrict_target_gate)},
 {0xE858Cu,0x27BDFFF0u,0xAFBF000Cu,0x6006u,HOOK(tf1_restrict_banish_gate)}
};
static uint32_t bound[TF1_RESTRICTION_COUNT],jumps[TF1_RESTRICTION_COUNT];
static int matches(volatile uint32_t *w,uint32_t a,uint32_t b)
{
 if(w[0]!=a||w[1]!=b)sceKernelIcacheInvalidateRange((void *)w,8);
 return w[0]==a&&w[1]==b;
}
static int bind(Tf1Restriction kind)
{
 const Gate *g=&gates[kind];uint32_t base=g_tf1_duel_text_addr;uintptr_t target;
 volatile uint32_t *w;unsigned intr;uint32_t jump;
 if(!base||(base&3)||base>UINT32_MAX-g->site-8)return -1;
 w=(volatile uint32_t *)(uintptr_t)(base+g->site);
 if(bound[kind])return bound[kind]==base&&matches(w,jumps[kind],0)?0:-1;
 if(!matches(w,g->first,g->second))return -1;
 target=(uintptr_t)g->hook;
#ifdef TF1_HOST_TEST
 target=base+0x1000u+kind*16u;
#endif
 if((target^(base+g->site+4))&0xF0000000u)return -1;
 jump=0x08000000u|(((uint32_t)target>>2)&0x03FFFFFFu);
 intr=sceKernelCpuSuspendIntr();
 if(w[0]!=g->first||w[1]!=g->second){sceKernelCpuResumeIntr(intr);return -1;}
 bound[kind]=base;jumps[kind]=jump;w[0]=jump;w[1]=0;
 sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;
}
static int blocked(Tf1Restriction kind,int player,int position)
{
 typedef int (*Lookup)(int,int,unsigned);Lookup lookup;
 if(!bound[kind]||bound[kind]!=g_tf1_duel_text_addr||player<0||player>1||position<0||position>=5)return 0;
#ifdef TF1_HOST_TEST
 {extern int tf1_host_restriction_record(int,int,unsigned);lookup=tf1_host_restriction_record;}
#else
 lookup=(Lookup)tf1_engine_address(0xDADC0u);
#endif
 return lookup(player,position,gates[kind].key)!=0;
}
extern int tf1_restrict_position_original(int,int);
extern int tf1_restrict_release_original(int,int,int);
extern int tf1_restrict_destruction_original(Tf1EffectContext *,int,int,int);
extern int tf1_restrict_control_original(int,int);
extern int tf1_restrict_banish_original(int,int);
extern int tf1_restrict_target_original(Tf1EffectContext *,int,int);
int tf1_restrict_position_gate(int p,int pos)
{return blocked(TF1_RESTRICT_MANUAL_POSITION,p,pos)?0:tf1_restrict_position_original(p,pos);}
int tf1_restrict_release_gate(int actor,int p,int pos)
{return blocked(TF1_RESTRICT_RELEASE,p,pos)?0:tf1_restrict_release_original(actor,p,pos);}
int tf1_restrict_destruction_gate(Tf1EffectContext *c,int p,int pos,int mode)
{return mode==1&&blocked(TF1_RESTRICT_EFFECT_DESTRUCTION,p,pos)?0:tf1_restrict_destruction_original(c,p,pos,mode);}
int tf1_restrict_control_gate(int p,int pos)
{return blocked(TF1_RESTRICT_CONTROL_CHANGE,p,pos)?0:tf1_restrict_control_original(p,pos);}
int tf1_restrict_target_gate(Tf1EffectContext *c,int p,int pos)
{return blocked(TF1_RESTRICT_TARGETING,p,pos)?0:tf1_restrict_target_original(c,p,pos);}
int tf1_restrict_banish_gate(int p,int pos)
{return blocked(TF1_RESTRICT_BANISH,p,pos)?0:tf1_restrict_banish_original(p,pos);}
Tf1Status effect_restrict_until_end_turn(Tf1EffectContext *ctx,const Tf1FieldIdentity *target,Tf1Restriction kind)
{
 typedef int (*Producer)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);Producer produce;Tf1Status status;
 if(!ctx||!target||target->player>1||target->position>=5||kind<0||kind>=TF1_RESTRICTION_COUNT)return TF1_STATUS_INVALID_ARGUMENT;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
 if(bind(kind)<0)return TF1_STATUS_ENGINE_UNAVAILABLE;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
#ifdef TF1_HOST_TEST
 {extern int tf1_host_restriction_produce(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);produce=tf1_host_restriction_produce;}
#else
 produce=(Producer)tf1_engine_address(0xC14E4u);
#endif
 return produce(ctx,target->player,target->position,gates[kind].key,2u,1u)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
void tf1_restrictions_backend_forget(void)
{memset(bound,0,sizeof(bound));memset(jumps,0,sizeof(jumps));}
