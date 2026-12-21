#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_advanced_effects.h"
volatile uint32_t g_tf1_duel_text_addr;
typedef struct BridgeReloc {unsigned offset,type;} BridgeReloc;
typedef struct BridgeTemplate {uint32_t site,first,second,*code;unsigned bytes;const BridgeReloc *rel;unsigned count;} BridgeTemplate;
#include "../src/tf1_battle_templates.inc"
static Tf1FieldIdentity live={4008,42,0,1};static int face=1,records,blocked,mutate;
static unsigned key,value;
unsigned sceKernelCpuSuspendIntr(void){return 0;}
void sceKernelCpuResumeIntr(unsigned x){assert(!x);}
void sceKernelDcacheWritebackInvalidateAll(void){}
void sceKernelIcacheInvalidateAll(void){}
void sceKernelIcacheInvalidateRange(const void *p,unsigned n){(void)p;assert(n==8);}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){return memcmp(t,&live,sizeof live)?TF1_STATUS_TARGET_UNAVAILABLE:TF1_STATUS_OK;}
Tf1FaceState get_field_face_state(int p,int pos){assert(!p&&pos==1);return (Tf1FaceState)face;}
int tf1_stat_backend_bind(uint32_t base){assert(base==g_tf1_duel_text_addr);if(mutate)++live.serial;return 0;}
int tf1_host_advanced_lookup(int p,int pos,unsigned k){assert(!p&&pos==1&&k>=0x600D&&k<=0x6010);return blocked;}
int tf1_host_advanced_record(Tf1EffectContext *c,int p,int pos,unsigned k,unsigned cls,unsigned v){assert(c&&!p&&pos==1&&cls==2);++records;key=k;value=v;return 1;}
static void seed(void){unsigned i;for(i=0;i<15;++i){uint32_t *w=(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+bridges[i].site);w[0]=bridges[i].first;w[1]=bridges[i].second;}}
int main(void)
{
 void *mem=mmap((void *)0x08000000,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
 Tf1EffectContext c={.card_id=4348};Tf1FieldIdentity t=live;unsigned op,i;
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;seed();
 for(op=0;op<TF1_STAT_TRANSFORM_COUNT;++op){unsigned v=op<2?1700:0;assert(effect_transform_stats_until_end_turn(&c,&t,(Tf1StatTransform)op,v)==TF1_STATUS_OK&&key==0x2000+op&&value==v);}
 assert(records==6);face=0;assert(effect_transform_stats_until_end_turn(&c,&t,TF1_SET_CURRENT_ATK,5)==TF1_STATUS_TARGET_UNAVAILABLE);face=1;
 mutate=1;assert(effect_transform_stats_until_end_turn(&c,&t,TF1_SET_CURRENT_ATK,5)==TF1_STATUS_TARGET_UNAVAILABLE&&records==6);mutate=0;live=t;
 assert(effect_transform_stats_until_end_turn(&c,&t,TF1_HALF_CURRENT_ATK,5)==TF1_STATUS_INVALID_ARGUMENT);
 /* One mismatched site: no partial patch and no record. */
 *(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+bridges[7].site)=0;
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_ATTACK_EACH_MONSTER,0)==TF1_STATUS_ENGINE_UNAVAILABLE&&records==6);
 for(i=0;i<7;++i)assert(*(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+bridges[i].site)==bridges[i].first);
 seed();assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_SURVIVE_DESTRUCTION,0)==TF1_STATUS_OK&&key==0x600B);
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_ATTACK_EACH_MONSTER,0)==TF1_STATUS_OK&&key==0x600D);
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_ATTACK_PER_EQUIPMENT,0)==TF1_STATUS_OK&&key==0x600E);
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_ATTACK_PER_SAME_NAME_GY,0)==TF1_STATUS_OK&&key==0x600F);
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_MAX_MONSTER_ATTACKS,3)==TF1_STATUS_OK&&key==0x6010&&value==3);
 blocked=1;assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_ATTACK_EACH_MONSTER,0)==TF1_STATUS_TARGET_UNAVAILABLE&&records==11);blocked=0;
 assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_MAX_MONSTER_ATTACKS,0)==TF1_STATUS_INVALID_ARGUMENT);
 /* Check the actual relocated executable-template memory via installed J. */
#ifdef TF1_HOST_TEST_RELOCATIONS
 for(i=0;i<15;++i){unsigned j;uint32_t jump=*(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+bridges[i].site);uint32_t *code=(uint32_t *)(uintptr_t)((jump&0x3FFFFFFu)<<2);
  for(j=0;j<bridges[i].count;++j){BridgeReloc rel=bridges[i].rel[j];uint32_t old=bridges[i].code[rel.offset/4];
   if(rel.type==4)assert((code[rel.offset/4]&0x3FFFFFFu)==(((old&0x3FFFFFFu)+(g_tf1_duel_text_addr>>2))&0x3FFFFFFu));
   else if(rel.type==5){BridgeReloc low=bridges[i].rel[++j];uint32_t oldlow=bridges[i].code[low.offset/4];uint32_t address=((old&65535u)<<16)+(int16_t)(oldlow&65535u)+g_tf1_duel_text_addr;assert((code[rel.offset/4]&65535u)==((address+0x8000u)>>16));assert((code[low.offset/4]&65535u)==(address&65535u));}
  }
 }
#endif
 assert(!tf1_advanced_battle_restore());for(i=0;i<15;++i)assert(*(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+bridges[i].site)==bridges[i].first);
 /* Second module lifetime can bind and restore again. */
 tf1_advanced_battle_forget();assert(effect_grant_battle_policy_until_end_turn(&c,&t,TF1_BATTLE_MAX_MONSTER_ATTACKS,2)==TF1_STATUS_OK);assert(!tf1_advanced_battle_restore());
 munmap(mem,0x120000);return 0;
}
