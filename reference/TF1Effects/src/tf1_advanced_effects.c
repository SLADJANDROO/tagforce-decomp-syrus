#include "tf1_advanced_effects.h"
#include "tf1_stats.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
#include <string.h>
typedef struct BridgeReloc {unsigned offset,type;} BridgeReloc;
typedef struct BridgeTemplate {uint32_t site,first,second,*code;unsigned bytes;const BridgeReloc *rel;unsigned count;} BridgeTemplate;
#include "tf1_battle_templates.inc"
static uint32_t battle_base,jumps[15],original_code[8192];
static unsigned captured;
static void flush(void){sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();}
static int pair(BridgeTemplate *b,uint32_t a,uint32_t d)
{
 volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+b->site);
 if(w[0]!=a||w[1]!=d)sceKernelIcacheInvalidateRange((void *)w,8);
 return w[0]==a&&w[1]==d;
}
/* Source templates contain only local branches plus audited native J26 and
 * global HI16/LO16 references. Rebuild from an immutable copy at every bind. */
static int prepare_bridges(void)
{
 unsigned i,j,cursor=0;
 if(!captured){
  for(i=0;i<15;++i){BridgeTemplate *b=&bridges[i];if(cursor+b->bytes/4>8192)return -1;memcpy(original_code+cursor,b->code,b->bytes);cursor+=b->bytes/4;}
  captured=1;
 }
 cursor=0;
 for(i=0;i<15;++i){BridgeTemplate *b=&bridges[i];
  memcpy(b->code,original_code+cursor,b->bytes);
  for(j=0;j<b->count;++j){const BridgeReloc *r=&b->rel[j];uint32_t *w=b->code+r->offset/4;
   if(r->type==4){uint32_t dest=g_tf1_duel_text_addr+((*w&0x3ffffffu)<<2);
    if((((uintptr_t)w+4u)^dest)&0xF0000000u)return -1;
    *w=(*w&0xfc000000u)|((dest>>2)&0x3ffffffu);
   }else if(r->type==5){uint32_t *low;uint32_t address;
    if(j+1>=b->count||b->rel[j+1].type!=6)return -1;
    low=b->code+b->rel[++j].offset/4;
    address=((*w&65535u)<<16)+(int16_t)(*low&65535u)+g_tf1_duel_text_addr;
    *w=(*w&0xffff0000u)|((address+0x8000u)>>16);
    *low=(*low&0xffff0000u)|(address&65535u);
   }else return -1;
  }
  cursor+=b->bytes/4;
 }
 captured=1;return 0;
}
static int bind_battle(void)
{
 unsigned i,intr;uint32_t base=g_tf1_duel_text_addr;
 if(!base||(base&3)||base>UINT32_MAX-0x112910u)return -1;
 if(battle_base){if(battle_base!=base)return -1;for(i=0;i<15;++i)if(!pair(&bridges[i],jumps[i],0))return -1;return 0;}
 for(i=0;i<15;++i){BridgeTemplate *b=&bridges[i];uintptr_t target=(uintptr_t)b->code;
  if(!pair(b,b->first,b->second))return -1;
#if defined(TF1_HOST_TEST) && !defined(TF1_HOST_TEST_RELOCATIONS)
  target=base+0x1000u+i*16;
#endif
  if((target^(base+b->site+4u))&0xf0000000u)return -1;
  jumps[i]=0x08000000u|(((uint32_t)target>>2)&0x3ffffffu);
 }
#if !defined(TF1_HOST_TEST) || defined(TF1_HOST_TEST_RELOCATIONS)
 if(prepare_bridges()<0)return -1;
#else
 (void)prepare_bridges;
#endif
 intr=sceKernelCpuSuspendIntr();
 for(i=0;i<15;++i){volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(base+bridges[i].site);
  if(w[0]!=bridges[i].first||w[1]!=bridges[i].second){sceKernelCpuResumeIntr(intr);return -1;}}
 for(i=0;i<15;++i){volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(base+bridges[i].site);w[0]=jumps[i];w[1]=0;}
 battle_base=base;flush();sceKernelCpuResumeIntr(intr);return 0;
}
int tf1_advanced_battle_restore(void)
{
 unsigned i,intr;if(!battle_base||battle_base!=g_tf1_duel_text_addr)return -1;
 for(i=0;i<15;++i)if(!pair(&bridges[i],jumps[i],0))return -1;
 intr=sceKernelCpuSuspendIntr();
 for(i=0;i<15;++i){volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(battle_base+bridges[i].site);if(w[0]!=jumps[i]||w[1]){sceKernelCpuResumeIntr(intr);return -1;}}
 for(i=0;i<15;++i){volatile uint32_t *w=(volatile uint32_t *)(uintptr_t)(battle_base+bridges[i].site);w[0]=bridges[i].first;w[1]=bridges[i].second;}
 battle_base=0;flush();sceKernelCpuResumeIntr(intr);return 0;
}
void tf1_advanced_battle_forget(void){battle_base=0;}
static Tf1Status check(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{
 Tf1Status s;if(!c||!t||t->player>1||t->position>=5)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;
 return get_field_face_state(t->player,t->position)==TF1_FACE_STATE_UP?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
static Tf1Status record(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned key,unsigned value)
{
 typedef int (*Produce)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);Produce produce;
#ifdef TF1_HOST_TEST
 extern int tf1_host_advanced_record(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);produce=tf1_host_advanced_record;
#else
 produce=(Produce)tf1_engine_address(0xC14E4u);
#endif
 return produce(c,t->player,t->position,key,2,value)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_transform_stats_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1StatTransform op,unsigned value)
{
 Tf1Status s=check(c,t);if(op<0||op>=TF1_STAT_TRANSFORM_COUNT||value>65535||(op>=TF1_HALF_CURRENT_ATK&&value))return TF1_STATUS_INVALID_ARGUMENT;
 if(s!=TF1_STATUS_OK)return s;
 if(tf1_stat_backend_bind(g_tf1_duel_text_addr)<0)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=check(c,t);return s==TF1_STATUS_OK?record(c,t,0x2000u+(unsigned)op,value):s;
}
Tf1Status effect_grant_battle_policy_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1BattlePolicy op,unsigned maximum)
{
 static const unsigned keys[]={0x600Bu,0x600Du,0x600Eu,0x600Fu,0x6010u};
 typedef int (*Lookup)(int,int,unsigned);Lookup lookup;unsigned i;Tf1Status s=check(c,t);
 if(op<0||op>=TF1_BATTLE_POLICY_COUNT||(op==TF1_BATTLE_MAX_MONSTER_ATTACKS?(maximum<1||maximum>10):maximum!=0))return TF1_STATUS_INVALID_ARGUMENT;
 if(s!=TF1_STATUS_OK)return s;
#ifdef TF1_HOST_TEST
 extern int tf1_host_advanced_lookup(int,int,unsigned);lookup=tf1_host_advanced_lookup;
#else
 lookup=(Lookup)tf1_engine_address(0xDADC0u);
#endif
 /* Survival can coexist with one attack protocol; attack protocols cannot
  * stack with each other, including a second grant of the same protocol. */
 if(op!=TF1_BATTLE_SURVIVE_DESTRUCTION)for(i=1;i<TF1_BATTLE_POLICY_COUNT;++i)if(lookup(t->player,t->position,keys[i]))return TF1_STATUS_TARGET_UNAVAILABLE;
 if(bind_battle()<0)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=check(c,t);return s==TF1_STATUS_OK?record(c,t,keys[op],maximum):s;
}
