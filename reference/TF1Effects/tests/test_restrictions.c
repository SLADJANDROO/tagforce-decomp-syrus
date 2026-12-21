#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_restrictions.h"
#include "tf1_hand.h"
volatile uint32_t g_tf1_duel_text_addr;
static int active,valid=1,original_calls,produced,moved;
static unsigned expected_key;
static uint32_t *jit_site,jit_saved;
unsigned sceKernelCpuSuspendIntr(void){return 7;}
void sceKernelCpuResumeIntr(unsigned s){assert(s==7);}
void sceKernelDcacheWritebackInvalidateAll(void){}
void sceKernelIcacheInvalidateAll(void){}
void sceKernelIcacheInvalidateRange(void *p,unsigned n)
{assert(n==8);if(p==jit_site&&jit_site[0]==0x68001234u){jit_site[0]=jit_saved;jit_site=0;}}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{assert(t);return valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
int tf1_host_restriction_record(int p,int pos,unsigned key)
{assert(p==1&&pos==2&&key==expected_key);return active;}
int tf1_host_restriction_produce(Tf1EffectContext *c,int p,int pos,unsigned key,unsigned cls,unsigned value)
{assert(c&&p==1&&pos==2&&key==expected_key&&cls==2&&value==1);++produced;return 1;}
int tf1_restrict_banish_original(int p,int pos){assert(p==1&&pos==2);++original_calls;return 9;}
int tf1_restrict_position_original(int p,int pos){assert(p==1&&pos==2);++original_calls;return 9;}
int tf1_restrict_release_original(int actor,int p,int pos){assert(actor==0&&p==1&&pos==2);++original_calls;return 9;}
int tf1_restrict_destruction_original(Tf1EffectContext *c,int p,int pos,int mode){assert(c&&p==1&&pos==2&&(mode==1||mode==2));++original_calls;return 9;}
int tf1_restrict_control_original(int p,int pos){assert(p==1&&pos==2);++original_calls;return 9;}
int tf1_restrict_target_original(Tf1EffectContext *c,int p,int pos){assert(c&&p==1&&pos==2);++original_calls;return 9;}
static int invoke(int kind,Tf1EffectContext *c)
{
 switch(kind){case 0:return tf1_restrict_position_gate(1,2);case 1:return tf1_restrict_release_gate(0,1,2);
 case 2:return tf1_restrict_destruction_gate(c,1,2,1);case 3:return tf1_restrict_control_gate(1,2);
 case 4:return tf1_restrict_target_gate(c,1,2);
 default:return tf1_restrict_banish_gate(1,2);}
}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out)
{assert(c&&i==0&&z==TF1_ZONE_HAND);if(!valid)return TF1_STATUS_TARGET_UNAVAILABLE;*out=(Tf1OffFieldCard){.player=1,.index=3};return TF1_STATUS_OK;}
void tf1_host_hand_to_graveyard(int p,int i){assert(p==1&&i==3);++moved;}
int main(void)
{
 static const unsigned sites[]={0xE4418,0xE2F08,0xE8290,0xE7B58,0xE80AC,0xE858C};
 static const unsigned keys[]={0x6002,0x600A,0x6005,0x6009,0x6004,0x6006};
 void *m=mmap(0,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={0};Tf1FieldIdentity t={4008,9,1,2};int k;
 assert(m!=MAP_FAILED&&(uintptr_t)m<=UINT32_MAX);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)m;
 for(k=0;k<TF1_RESTRICTION_COUNT;++k){
 uint32_t *w=(uint32_t *)((char *)m+sites[k]);int before=original_calls;
 expected_key=keys[k];w[0]=k<3?0x27BDFFE0u:0x27BDFFF0u;w[1]=k<3?0xAFBF001Cu:0xAFBF000Cu;
 active=0;assert(effect_restrict_until_end_turn(&c,&t,k)==TF1_STATUS_OK);
 assert(invoke(k,&c)==9&&original_calls==before+1);
 active=1;assert(invoke(k,&c)==0&&original_calls==before+1);
 if(k==2)assert(tf1_restrict_destruction_gate(&c,1,2,2)==9);
 jit_site=w;jit_saved=w[0];w[0]=0x68001234u;
 assert(effect_restrict_until_end_turn(&c,&t,k)==TF1_STATUS_OK);
 w[0]=123;assert(effect_restrict_until_end_turn(&c,&t,k)==TF1_STATUS_ENGINE_UNAVAILABLE&&w[0]==123);
 valid=0;assert(effect_restrict_until_end_turn(&c,&t,k)==TF1_STATUS_TARGET_UNAVAILABLE);valid=1;
 }
 assert(produced==12);
 assert(effect_restrict_until_end_turn(&c,&t,TF1_RESTRICTION_COUNT)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_send_selected_hand_to_graveyard(&c,0)==TF1_STATUS_OK&&moved==1);
 valid=0;assert(effect_send_selected_hand_to_graveyard(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&moved==1);
 tf1_restrictions_backend_forget();active=1;assert(tf1_restrict_position_gate(1,2)==9);
 munmap(m,0x120000);return 0;
}
