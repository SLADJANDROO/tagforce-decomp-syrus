#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_state.h"
#include "tf1_counters.h"
#include "tf1_field_set.h"
static int face=1,stale,mutate,capacity=3,release_allowed=1,calls;
static unsigned command_player[2],command_pos[2],command_delta[2];
volatile uint32_t g_tf1_duel_text_addr;
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{return stale||t->serial!=42?TF1_STATUS_TARGET_UNAVAILABLE:TF1_STATUS_OK;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p<2&&pos<5);return face;}
int get_effect_controller(const Tf1EffectContext *c){assert(c);return 0;}
void tf1_host_calculate_monster(int p,int pos,int *out)
{assert(p==0&&pos==0);out[0]=5648;out[1]=1;out[2]=5;out[4]=4;out[5]=2300;out[6]=1700;out[10]=1234;if(mutate)stale=1;}
int tf1_host_counter_capacity(unsigned id){assert(id==5648||id==5649);return capacity;}
void tf1_host_counter_command(unsigned a,unsigned pos,unsigned delta,unsigned last)
{assert(calls<2&&!last);command_player[calls]=a;command_pos[calls]=pos;command_delta[calls++]=delta;}
static unsigned masks,move_flags;
uint32_t tf1_host_field_set(Tf1EffectContext *c,uint32_t mask,unsigned dest,unsigned flags)
{assert(c&&dest==14);++calls;masks=mask;move_flags=flags;return mask;}
int tf1_host_effect_release_gate(int actor,int p,int pos){assert(actor==0&&p<2&&pos<5);return release_allowed;}
void tf1_host_shuffle_deck(int p){(void)p;}
static void counters(int a,int b)
{*(int *)(uintptr_t)(g_tf1_duel_text_addr+0x10E4EC+0x30+12)=a;*(int *)(uintptr_t)(g_tf1_duel_text_addr+0x10E4EC+0x30+0x14+12)=b;}
int main(void)
{
 void *mem=mmap((void *)0x09000000,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
 Tf1EffectContext c={0};Tf1FieldIdentity t[2]={{5648,42,0,0},{5649,42,0,1}};
 Tf1EffectiveMonsterState state={9,8,7,6,5},before=state;uint32_t applied=99;
 assert(mem!=MAP_FAILED);assert(tf1_read_effective_monster_state(t,&state)==TF1_STATUS_ENGINE_UNAVAILABLE);
 assert(!memcmp(&state,&before,sizeof state));g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 assert(tf1_read_effective_monster_state(t,&state)==TF1_STATUS_OK);
 assert(state.attack==2300&&state.defense==1700&&state.type==1&&state.attribute==5&&state.level==4);
 before=state;mutate=1;assert(tf1_read_effective_monster_state(t,&state)==TF1_STATUS_TARGET_UNAVAILABLE&&!memcmp(&state,&before,sizeof state));mutate=stale=0;
 face=0;assert(tf1_read_effective_monster_state(t,&state)==TF1_STATUS_TARGET_UNAVAILABLE);face=1;
 counters(2,1);assert(condition_can_transfer_native_counters(t,t+1,1));
 assert(effect_transfer_native_counters(&c,t,t+1,1)==TF1_STATUS_OK&&calls==2);
 assert(command_player[0]==0x3c&&command_player[1]==0x3c&&command_pos[0]==0&&command_pos[1]==1&&command_delta[0]==65535&&command_delta[1]==1);
 calls=0;counters(0,1);assert(effect_transfer_native_counters(&c,t,t+1,1)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==0);
 counters(2,3);assert(effect_transfer_native_counters(&c,t,t+1,1)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==0);
 counters(2,1);assert(effect_transfer_native_counters(&c,t,t,1)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==0);
 stale=1;assert(effect_transfer_native_counters(&c,t,t+1,1)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==0);stale=0;
 release_allowed=0;assert(effect_release_monster_set(&c,t,2,&applied)==TF1_STATUS_TARGET_UNAVAILABLE&&applied==99&&calls==0);release_allowed=1;
 assert(effect_release_monster_set(&c,t,2,&applied)==TF1_STATUS_OK&&applied==3&&masks==3&&move_flags==0x1000&&calls==1);
 t[1]=t[0];assert(effect_release_monster_set(&c,t,2,&applied)==TF1_STATUS_INVALID_ARGUMENT&&calls==1);
 munmap(mem,0x120000);return 0;
}
