#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <sys/mman.h>
#include "tf1_capability_extensions.h"
volatile uint32_t g_tf1_duel_text_addr;
static int stale,face=TF1_FACE_STATE_UP,overlap,calls,fail_record;
static unsigned last_key,last_value;
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){return t&&!stale?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){(void)p;(void)pos;return face;}
int tf1_host_extension_lookup(int p,int pos,unsigned key){assert(!p&&pos==1&&key==0x2006);return overlap;}
int tf1_host_extension_record(Tf1EffectContext *c,int p,int pos,unsigned key,unsigned cls,unsigned value){assert(c&&!p&&pos==1&&cls==2);last_key=key;last_value=value;++calls;return !fail_record;}
unsigned sceKernelCpuSuspendIntr(void){return 7;}
void sceKernelCpuResumeIntr(unsigned i){assert(i==7);}
void sceKernelDcacheWritebackInvalidateAll(void){}
void sceKernelIcacheInvalidateAll(void){}
void sceKernelIcacheInvalidateRange(const void *p,unsigned size){(void)p;assert(size==8);}
int main(void)
{
 const unsigned offsets[]={0xEEC40,0xEF16C,0x43198},words[]={0x10000059,0x10000066,0x50400003};
 void *mem=mmap((void *)0x09000000,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
 Tf1EffectContext c={0};Tf1FieldIdentity t={4008,33,0,1};unsigned i;
 assert(mem!=MAP_FAILED);g_tf1_duel_text_addr=(uintptr_t)mem;
 for(i=0;i<3;++i){uint32_t *p=(void *)((char *)mem+offsets[i]);p[0]=words[i];p[1]=i==2?0x8E430024:0;}
 *(uint32_t *)((char *)mem+offsets[1])=0;
 assert(tf1_capability_extensions_bind(g_tf1_duel_text_addr)<0&&*(uint32_t *)((char *)mem+offsets[0])==words[0]);
 *(uint32_t *)((char *)mem+offsets[1])=words[1];
 assert(effect_set_field_level_until_end_turn(&c,&t,0)==TF1_STATUS_INVALID_ARGUMENT&&!calls);
 stale=1;assert(effect_set_field_level_until_end_turn(&c,&t,7)==TF1_STATUS_TARGET_UNAVAILABLE&&!calls);stale=0;
 face=TF1_FACE_STATE_DOWN;assert(effect_set_field_level_until_end_turn(&c,&t,7)==TF1_STATUS_TARGET_UNAVAILABLE&&!calls);face=TF1_FACE_STATE_UP;
 assert(effect_set_field_level_until_end_turn(&c,&t,7)==TF1_STATUS_OK&&calls==1&&last_key==0x2006&&last_value==7);
 overlap=1;assert(effect_set_field_level_until_end_turn(&c,&t,8)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==1);
 assert(effect_set_field_type_until_end_turn(&c,&t,15)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==1);
 *(uint32_t *)((char *)mem+0x111C5C)=42;
 assert(effect_set_field_type_until_end_turn(&c,&t,15)==TF1_STATUS_OK&&last_key==0x210f&&last_value==42);
 assert(effect_set_field_type_until_end_turn(&c,&t,0)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_set_field_type_until_end_turn(&c,&t,22)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_grant_monster_piercing_until_end_turn(&c,&t)==TF1_STATUS_OK&&last_key==0x2008&&!last_value);
 assert(tf1_capability_extensions_bind(g_tf1_duel_text_addr)==0);
 {uint32_t *p=(void *)((char *)mem+offsets[2]);unsigned saved=p[0];p[0]=0;
 assert(tf1_capability_extensions_restore()<0&&*(uint32_t *)((char *)mem+offsets[0])!=words[0]);p[0]=saved;}
 assert(tf1_capability_extensions_restore()==0);
 for(i=0;i<3;++i)assert(*(uint32_t *)((char *)mem+offsets[i])==words[i]);
 assert(tf1_capability_extensions_bind(g_tf1_duel_text_addr)==0);assert(tf1_capability_extensions_restore()==0);
 tf1_capability_extensions_forget();munmap(mem,0x120000);return 0;
}
