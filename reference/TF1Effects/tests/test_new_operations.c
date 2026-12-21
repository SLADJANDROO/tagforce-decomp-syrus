#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_attack.h"
#include "tf1_counters.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned records,commands,original_calls;
static int active,valid=1;
static uint32_t jit_saved;
static uint32_t *jit_site;
unsigned sceKernelCpuSuspendIntr(void){return 1;}
void sceKernelCpuResumeIntr(unsigned s){assert(s==1);}
void sceKernelDcacheWritebackInvalidateAll(void){}
void sceKernelIcacheInvalidateAll(void){}
void sceKernelIcacheInvalidateRange(void *p,unsigned n){assert(n==8);if(p==jit_site&&jit_site[0]==0x68001234u){jit_site[0]=jit_saved;jit_site=0;}}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){assert(t);return valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p==1&&pos==2);return TF1_FACE_STATE_UP;}
int tf1_host_counter_capacity(unsigned id){assert(id==4008);return 3;}
void tf1_host_counter_command(unsigned cmd,unsigned pos,unsigned delta,unsigned type)
{assert(cmd==0x803c&&pos==2&&type==0&&(delta==2||delta==65534));++commands;}
int tf1_host_attack_produce(Tf1EffectContext *ctx,int p,int pos,unsigned key,unsigned cls,unsigned val)
{assert(ctx&&p==1&&pos==2&&key==0x6001&&cls==2&&val==1);++records;return 1;}
int tf1_host_attack_record(int p,int pos,unsigned key){assert(p==1&&pos==2&&key==0x6001);return active;}
int tf1_attack_original(int p,int pos){assert(p==1&&pos==2);++original_calls;return 7;}
int main(void)
{
 void *m=mmap(0,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext ctx={0};Tf1FieldIdentity t={4008,9,1,2};uint32_t *w;
 assert(m!=MAP_FAILED&&(uintptr_t)m<=UINT32_MAX);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)m;
 w=(uint32_t *)((char *)m+0xE4994);w[0]=0x27bdffe0;w[1]=0xafbf001c;
 assert(effect_change_native_counters(&ctx,&t,2)==TF1_STATUS_OK);
 assert(effect_change_native_counters(&ctx,&t,-2)==TF1_STATUS_OK&&commands==2);
 assert(effect_change_native_counters(&ctx,&t,32768)==TF1_STATUS_INVALID_ARGUMENT);
 assert(get_native_counter_capacity(4008)==3);
 *(int *)((char *)m+0x10E4EC+0xFAC+0x30+2*0x14+12)=2;
 assert(get_native_counter_count(1,2)==2);
 assert(effect_prevent_attack_until_end_turn(&ctx,&t)==TF1_STATUS_OK&&records==1);
 assert(tf1_attack_gate(1,2)==7&&original_calls==1);
 active=1;assert(tf1_attack_gate(1,2)==1&&original_calls==1);
 active=0;assert(tf1_attack_gate(1,2)==7&&original_calls==2);
 assert(effect_prevent_attack_until_end_turn(&ctx,&t)==TF1_STATUS_OK&&records==2);
 jit_site=w;jit_saved=w[0];w[0]=0x68001234u;
 assert(effect_prevent_attack_until_end_turn(&ctx,&t)==TF1_STATUS_OK&&records==3);
 w[0]=123;assert(effect_prevent_attack_until_end_turn(&ctx,&t)==TF1_STATUS_ENGINE_UNAVAILABLE&&w[0]==123);
 valid=0;assert(effect_change_native_counters(&ctx,&t,2)==TF1_STATUS_TARGET_UNAVAILABLE&&commands==2);
 tf1_attack_backend_forget();munmap(m,0x120000);return 0;
}
