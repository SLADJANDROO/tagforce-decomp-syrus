#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_authoring_protocols.h"
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned char *image;
static unsigned owner,zone,index_live,key,calls;
static uint32_t identity(Tf1EffectContext *c,unsigned i){assert(c&&!i);return key;}
static uint32_t physical(uint32_t k){assert(k==key);return owner|(zone<<8)|(index_live<<16);}
static void reveal(unsigned command,unsigned identity,unsigned flags,unsigned extra){
 assert(command==0x2B&&identity==key&&!flags&&!extra);++calls;
}
static void jump(unsigned off,uintptr_t target){unsigned char code[12]={0x48,0xB8};code[10]=0xFF;code[11]=0xE0;memcpy(code+2,&target,8);memcpy(image+off,code,12);}
static uint32_t *word(unsigned off){return (uint32_t *)(image+off);}
static uint32_t descriptor(unsigned id){return id|((key&1)<<13)|((key>>1)<<22);}
int main(void){
 static const unsigned zones[]={TF1_ZONE_HAND,TF1_ZONE_GRAVEYARD,TF1_ZONE_DECK,TF1_ZONE_BANISHED};
 static const unsigned counts[]={TF1_DUEL_HAND_COUNT_OFFSET,TF1_DUEL_GRAVEYARD_COUNT_OFFSET,TF1_DUEL_DECK_COUNT_OFFSET,TF1_DUEL_BANISHED_COUNT_OFFSET};
 static const unsigned arrays[]={TF1_DUEL_HAND_ARRAY_OFFSET,TF1_DUEL_GRAVEYARD_ARRAY_OFFSET,TF1_DUEL_DECK_ARRAY_OFFSET,TF1_DUEL_BANISHED_ARRAY_OFFSET};
 Tf1EffectContext c={0};unsigned z,before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)identity);jump(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)physical);
 jump(0xCD700,(uintptr_t)reveal);c.cardref_count=c.operand_count=1;
 for(owner=0;owner<2;++owner)for(z=0;z<4;++z){
  unsigned base=TF1_DUEL_PLAYER_STATE_OFFSET+owner*TF1_DUEL_PLAYER_STATE_STRIDE;
  zone=zones[z];key=30+owner;index_live=1;
  *word(base+counts[z])=2;*word(base+arrays[z]+4)=descriptor(6312);
  assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_OK);
  index_live=0;*word(base+arrays[z])=descriptor(6312);
  assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_OK);
  before=calls;++key;
  assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);--key;
  *word(base+counts[z])=0;
  assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  *word(base+counts[z])=2;c.operand_count=0;
  assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);c.operand_count=1;
 }
 assert(calls==16);
 assert(effect_reveal_selected_off_field(NULL,0,TF1_ZONE_HAND)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_reveal_selected_off_field(&c,0,(Tf1OffFieldZone)0)==TF1_STATUS_INVALID_ARGUMENT);
 g_tf1_duel_text_addr=0;assert(effect_reveal_selected_off_field(&c,0,TF1_ZONE_HAND)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(image,0x120000);return 0;
}
