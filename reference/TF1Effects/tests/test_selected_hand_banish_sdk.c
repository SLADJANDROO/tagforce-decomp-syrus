#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned player,index_live,identity,zone=TF1_ZONE_HAND,calls;
static unsigned char *image;
static uint32_t get_identity(Tf1EffectContext *c,unsigned i){assert(c&&i==0);return identity;}
static uint32_t resolve_identity(uint32_t key){assert(key==identity);return player|(zone<<8)|(index_live<<16);}
static void banish(int p,const void *entry,unsigned flags){
 assert((unsigned)p==player && flags==0x80);
 assert(entry==image+TF1_DUEL_PLAYER_STATE_OFFSET+player*TF1_DUEL_PLAYER_STATE_STRIDE+
              TF1_DUEL_HAND_ARRAY_OFFSET+index_live*TF1_DUEL_OFFFIELD_CARD_STRIDE);
 ++calls;
}
static void jump(unsigned offset,uintptr_t target){
 unsigned char code[12]={0x48,0xB8,0,0,0,0,0,0,0,0,0xFF,0xE0};
 memcpy(code+2,&target,8);memcpy(image+offset,code,12);
}
static uint32_t *word(unsigned off){return (uint32_t *)(image+off);}
int main(void){
 Tf1EffectContext ctx={0};unsigned before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED && (uintptr_t)image<=UINT32_MAX-0x120000);
 g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)get_identity);
 jump(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)resolve_identity);
 jump(0xC39D4,(uintptr_t)banish);
 ctx.cardref_count=ctx.operand_count=1;
 for(player=0;player<2;++player){
  unsigned base=TF1_DUEL_PLAYER_STATE_OFFSET+player*TF1_DUEL_PLAYER_STATE_STRIDE;
  identity=18+player;index_live=1;
  *word(base+TF1_DUEL_HAND_COUNT_OFFSET)=2;
  *word(base+TF1_DUEL_HAND_ARRAY_OFFSET+4)=6312|((identity&1)<<13)|((identity>>1)<<22);
  assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_OK);
  index_live=0;*word(base+TF1_DUEL_HAND_ARRAY_OFFSET)=*word(base+TF1_DUEL_HAND_ARRAY_OFFSET+4);
  assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_OK);
  before=calls;identity=30+player; /* same ID, different physical reference */
  assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  identity=18+player;*word(base+TF1_DUEL_HAND_COUNT_OFFSET)=0;
  assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  *word(base+TF1_DUEL_HAND_COUNT_OFFSET)=2;
  ctx.operand_count=0;assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  ctx.operand_count=1;
 }
 g_tf1_duel_text_addr=0;
 assert(effect_banish_selected_hand_facedown(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
 assert(calls==4);munmap(image,0x120000);return 0;
}
