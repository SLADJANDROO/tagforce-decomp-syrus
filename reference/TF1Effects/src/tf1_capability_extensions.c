#include "tf1_capability_extensions.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
typedef struct Site {unsigned offset,first,second;} Site;
static const Site sites[]={{0xEEC40,0x10000059,0},{0xEF16C,0x10000066,0},{0x43198,0x50400003,0x8E430024}};
static uint32_t bound,jumps[3];
static int matches(unsigned i,uint32_t a,uint32_t b){volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+sites[i].offset);if(p[0]!=a||p[1]!=b)sceKernelIcacheInvalidateRange((void *)p,8);return p[0]==a&&p[1]==b;}
int tf1_capability_extensions_bind(uint32_t base)
{
 unsigned i,intr;uintptr_t targets[3];
 if(!base||base!=g_tf1_duel_text_addr||(base&3)||base>UINT32_MAX-0x112910)return -1;
#ifdef TF1_HOST_TEST
 for(i=0;i<3;++i)targets[i]=base+0x3000+i*16;
#else
 extern void tf1_field_level_hook(void),tf1_field_type_hook(void),tf1_piercing_hook(void);
 targets[0]=(uintptr_t)tf1_field_level_hook;targets[1]=(uintptr_t)tf1_field_type_hook;targets[2]=(uintptr_t)tf1_piercing_hook;
#endif
 if(bound){if(bound!=base)return -1;for(i=0;i<3;++i)if(!matches(i,jumps[i],0))return -1;return 0;}
 for(i=0;i<3;++i){if(!matches(i,sites[i].first,sites[i].second)||((targets[i]^(base+sites[i].offset+4))&0xF0000000u))return -1;}
 intr=sceKernelCpuSuspendIntr();
 for(i=0;i<3;++i){volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(base+sites[i].offset);if(p[0]!=sites[i].first||p[1]!=sites[i].second){sceKernelCpuResumeIntr(intr);return -1;}}
 for(i=0;i<3;++i){volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(base+sites[i].offset);jumps[i]=0x08000000u|(((uint32_t)targets[i]>>2)&0x3FFFFFFu);p[0]=jumps[i];p[1]=0;}
 bound=base;sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;
}
int tf1_capability_extensions_restore(void)
{unsigned i,intr;if(!bound||bound!=g_tf1_duel_text_addr)return -1;for(i=0;i<3;++i)if(!matches(i,jumps[i],0))return -1;
 intr=sceKernelCpuSuspendIntr();for(i=0;i<3;++i){volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(bound+sites[i].offset);if(p[0]!=jumps[i]||p[1]){sceKernelCpuResumeIntr(intr);return -1;}}
 for(i=0;i<3;++i){volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(bound+sites[i].offset);p[0]=sites[i].first;p[1]=sites[i].second;}
 bound=0;sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;}
void tf1_capability_extensions_forget(void){bound=0;}
static Tf1Status validate(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{Tf1Status s;if(!c||!t||t->player>1||t->position>=5)return TF1_STATUS_INVALID_ARGUMENT;if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;return get_field_face_state(t->player,t->position)==TF1_FACE_STATE_UP?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
static Tf1Status grant(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned key,unsigned value)
{Tf1Status s=validate(c,t);if(s!=TF1_STATUS_OK)return s;if(tf1_capability_extensions_bind(g_tf1_duel_text_addr)<0)return TF1_STATUS_ENGINE_UNAVAILABLE;s=validate(c,t);if(s!=TF1_STATUS_OK)return s;
#ifdef TF1_HOST_TEST
 extern int tf1_host_extension_record(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned);
 return tf1_host_extension_record(c,t->player,t->position,key,2,value)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
#else
 return ((int (*)(Tf1EffectContext *,int,int,unsigned,unsigned,unsigned))tf1_engine_address(0xC14E4))(c,t->player,t->position,key,2,value)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
#endif
}
Tf1Status effect_set_field_level_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned level)
{Tf1Status s;if(!level||level>12)return TF1_STATUS_INVALID_ARGUMENT;s=validate(c,t);if(s!=TF1_STATUS_OK)return s;
#ifdef TF1_HOST_TEST
 extern int tf1_host_extension_lookup(int,int,unsigned);if(tf1_host_extension_lookup(t->player,t->position,0x2006))return TF1_STATUS_TARGET_UNAVAILABLE;
#else
 if(((int (*)(int,int,unsigned))tf1_engine_address(0xDADC0))(t->player,t->position,0x2006))return TF1_STATUS_TARGET_UNAVAILABLE;
#endif
 return grant(c,t,0x2006,level);}
Tf1Status effect_set_field_type_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned type)
{unsigned stamp;Tf1Status s;if(!type||type>21)return TF1_STATUS_INVALID_ARGUMENT;s=validate(c,t);if(s!=TF1_STATUS_OK)return s;stamp=*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111C5C)&65535;if(!stamp)return TF1_STATUS_TARGET_UNAVAILABLE;return grant(c,t,0x2100+type,stamp);}
Tf1Status effect_grant_monster_piercing_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t){return grant(c,t,0x2008,0);}
