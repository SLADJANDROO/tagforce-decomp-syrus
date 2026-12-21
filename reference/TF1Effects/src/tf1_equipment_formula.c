#include "tf1_stat_formula_backend.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
#define SITE 0xED9E8u
static uint32_t bound,jump;
static int matches(uint32_t a,uint32_t b)
{volatile uint32_t *p=(volatile uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+SITE);
 if(p[0]!=a||p[1]!=b||p[2]!=0x8FA30040u)sceKernelIcacheInvalidateRange((void *)p,12);
 return p[0]==a&&p[1]==b&&p[2]==0x8FA30040u;}
int tf1_equipment_formula_bind(uint32_t base)
{
 uintptr_t target;volatile uint32_t *p;unsigned intr;
 if(!base||base!=g_tf1_duel_text_addr||(base&3)||base>UINT32_MAX-SITE-12)return -1;
 if(bound)return bound==base&&matches(jump,0)?0:-1;
 if(!matches(0x24031917u,0x520301ADu))return -1;
#ifdef TF1_HOST_TEST
 target=base+0x2000;
#else
 extern void tf1_stat_equipment_hook(void);target=(uintptr_t)tf1_stat_equipment_hook;
#endif
 if((target^(base+SITE+4))&0xF0000000u)return -1;
 jump=0x08000000u|(((uint32_t)target>>2)&0x3FFFFFFu);p=(volatile uint32_t *)(uintptr_t)(base+SITE);
 intr=sceKernelCpuSuspendIntr();
 if(p[0]!=0x24031917u||p[1]!=0x520301ADu||p[2]!=0x8FA30040u){sceKernelCpuResumeIntr(intr);return -1;}
 p[0]=jump;p[1]=0;bound=base;sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;
}
int tf1_equipment_formula_restore(void)
{volatile uint32_t *p;unsigned intr;
 if(!bound||bound!=g_tf1_duel_text_addr||!matches(jump,0))return -1;
 p=(volatile uint32_t *)(uintptr_t)(bound+SITE);intr=sceKernelCpuSuspendIntr();
 if(p[0]!=jump||p[1]||p[2]!=0x8FA30040u){sceKernelCpuResumeIntr(intr);return -1;}
 p[0]=0x24031917u;p[1]=0x520301ADu;bound=jump=0;sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();sceKernelCpuResumeIntr(intr);return 0;}
void tf1_equipment_formula_forget(void){bound=jump=0;}

int tf1_equipment_formula_ready(void){return bound&&bound==g_tf1_duel_text_addr;}
