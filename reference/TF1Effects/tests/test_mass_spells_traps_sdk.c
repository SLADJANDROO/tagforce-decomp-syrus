#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_extended_tools.h"
#include "tf1_engine.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned char *image;
static Tf1EffectContext current;
static unsigned calls,expected_mask,expected_destroy;
static void destroy(Tf1EffectContext *c,unsigned mask){assert(c==&current&&mask==expected_mask&&expected_destroy==1);++calls;}
static void restore(Tf1EffectContext *c,unsigned mask){assert(c==&current&&mask==expected_mask&&expected_destroy==0);++calls;}
static void jump(unsigned off,uintptr_t target){unsigned char code[12]={0x48,0xB8};code[10]=0xFF;code[11]=0xE0;memcpy(code+2,&target,8);memcpy(image+off,code,12);}
static void put(unsigned p,unsigned pos,unsigned id,unsigned serial){
 uint32_t raw=id|((serial&1)<<13)|((serial>>1)<<22);
 memcpy(image+TF1_DUEL_PLAYER_STATE_OFFSET+p*TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+pos*TF1_DUEL_FIELD_CARD_STRIDE,&raw,4);
}
static Tf1Status run(Tf1EffectContext *c){return expected_destroy?effect_destroy_all_spells_traps(c):effect_return_all_spells_traps_to_hand(c);}
int main(void){
 static const unsigned sources[]={0,5,10,11};unsigned p,op,s,pos,side,before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(0xCA0C0,(uintptr_t)destroy);jump(0xCA5FC,(uintptr_t)restore);
 for(p=0;p<2;++p)for(op=0;op<2;++op){
  expected_destroy=op;
  for(s=0;s<4;++s){
   for(side=0;side<2;++side)for(pos=0;pos<11;++pos)put(side,pos,pos>=5?4348:6312,100+side*11+pos);
   memset(&current,0,sizeof(current));current.card_id=4348;current.source_event=(uint16_t)(p|(sources[s]<<1));current.runtime_flags=91u<<6;
   expected_mask=0x07E007E0u;
   if(sources[s]<11){put(p,sources[s],4348,91);if(sources[s]>=5)expected_mask&=~(1u<<(sources[s]+16*p));}
   before=calls;assert(run(&current)==TF1_STATUS_OK&&calls==before+1);
  }
  current.source_event=(uint16_t)(p|(5u<<1));expected_mask=0x07E007E0u;
  put(p,5,4348,92);assert(run(&current)==TF1_STATUS_OK); /* same ID, replacement copy included */
  put(p,5,5183,91);assert(run(&current)==TF1_STATUS_OK); /* different card, stale source context */
  for(side=0;side<2;++side)for(pos=5;pos<=10;++pos)put(side,pos,0,0);
  put(p,5,4348,91);before=calls;
  assert(run(&current)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  assert(run(NULL)==TF1_STATUS_INVALID_ARGUMENT&&calls==before);
 }
 assert(calls==24);g_tf1_duel_text_addr=0;assert(run(&current)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(image,0x120000);return 0;
}
