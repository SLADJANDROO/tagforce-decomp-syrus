#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned player,index_live,identity,zone=TF1_ZONE_DECK,calls,expected_pos;
static unsigned char *image;
static uint32_t get_identity(Tf1EffectContext *c,unsigned i){assert(c&&i==0);return identity;}
static uint32_t resolve_identity(uint32_t key){assert(key==identity);return player|(zone<<8)|(index_live<<16);}
static int card_type(uint16_t id){return id==4348||id==4340?0x16:id==5183?0x17:1;}
static int icon(uint16_t id){return id==4340?2:0;}
static void set_spell(int p,int source,unsigned key,int dest,unsigned pos,unsigned face,unsigned flags){
 assert((unsigned)p==player && source==TF1_ZONE_DECK && key==identity);
 assert(dest==p && pos==expected_pos && face==0 && flags==0);++calls;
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
 jump(0xC440C,(uintptr_t)set_spell);
 jump(TF1_DUEL_CARD_BASE_TYPE_OFFSET,(uintptr_t)card_type);
 jump(TF1_DUEL_CARD_ICON_OFFSET,(uintptr_t)icon);
 ctx.cardref_count=ctx.operand_count=1;
 for(player=0;player<2;++player){
  unsigned base=TF1_DUEL_PLAYER_STATE_OFFSET+player*TF1_DUEL_PLAYER_STATE_STRIDE;
  ctx.source_event=player;expected_pos=5;
  identity=18+player;index_live=1;
  *word(base+TF1_DUEL_DECK_COUNT_OFFSET)=2;
  *word(base+TF1_DUEL_DECK_ARRAY_OFFSET+4)=4348|((identity&1)<<13)|((identity>>1)<<22);
  assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_OK);
  index_live=0;*word(base+TF1_DUEL_DECK_ARRAY_OFFSET)=*word(base+TF1_DUEL_DECK_ARRAY_OFFSET+4);
  assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_OK);
  /* Every S/T slot: choose the first free, never Monster/Field slots. */
  for(expected_pos=5;expected_pos<10;++expected_pos){
   unsigned pos;
   for(pos=5;pos<10;++pos)*word(base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+pos*TF1_DUEL_FIELD_CARD_STRIDE)=pos<expected_pos?6312:0;
   assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_OK);
  }
  *word(base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+9*TF1_DUEL_FIELD_CARD_STRIDE)=6312;
  before=calls;assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  memset(image+base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE,0,5*TF1_DUEL_FIELD_CARD_STRIDE);expected_pos=5;
  {unsigned id;static const unsigned rejected[]={4340,5183,6312};
   for(id=0;id<3;++id){*word(base+TF1_DUEL_DECK_ARRAY_OFFSET)=rejected[id]|((identity&1)<<13)|((identity>>1)<<22);
    assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
   }
  }
  *word(base+TF1_DUEL_DECK_ARRAY_OFFSET)=4348|((identity&1)<<13)|((identity>>1)<<22);
  ctx.source_event=player^1;assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);ctx.source_event=player;
  before=calls;identity=30+player; /* same ID, different physical reference */
  assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  identity=18+player;*word(base+TF1_DUEL_DECK_COUNT_OFFSET)=0;
  assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  *word(base+TF1_DUEL_DECK_COUNT_OFFSET)=2;
  ctx.operand_count=0;assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE && calls==before);
  ctx.operand_count=1;
 }
 g_tf1_duel_text_addr=0;
 assert(effect_set_selected_deck_spell(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
 assert(calls==14);munmap(image,0x120000);return 0;
}
