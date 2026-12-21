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
static unsigned owner,zone,index_live,key,calls,expected_pos;
static uint32_t identity(Tf1EffectContext *c,unsigned i){assert(c&&!i);return key;}
static uint32_t physical(uint32_t k){assert(k==key);return owner|(zone<<8)|(index_live<<16);}
static int card_type(uint16_t id){return id==4348||id==4340?0x16:id==5183?0x17:1;}
static int icon(uint16_t id){return id==4340?2:0;}
static void set(int p,int source,unsigned serial,int dest,unsigned pos,unsigned face,unsigned flags){
 assert((unsigned)p==owner&&(unsigned)source==zone&&serial==key&&p==dest&&pos==expected_pos&&!face&&!flags);++calls;
}
static void jump(unsigned off,uintptr_t target){unsigned char code[12]={0x48,0xB8};code[10]=0xFF;code[11]=0xE0;memcpy(code+2,&target,8);memcpy(image+off,code,12);}
static uint32_t *word(unsigned off){return (uint32_t *)(image+off);}
static uint32_t descriptor(unsigned id){return id|((key&1)<<13)|((key>>1)<<22);}
int main(void){
 Tf1EffectContext c={0};Tf1OffFieldCard verified;unsigned z,type,before,pos;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)identity);jump(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)physical);
 jump(TF1_DUEL_CARD_BASE_TYPE_OFFSET,(uintptr_t)card_type);jump(TF1_DUEL_CARD_ICON_OFFSET,(uintptr_t)icon);jump(0xC440C,(uintptr_t)set);
 c.cardref_count=c.operand_count=1;
 for(owner=0;owner<2;++owner)for(z=0;z<2;++z)for(type=0;type<2;++type){
  unsigned base=TF1_DUEL_PLAYER_STATE_OFFSET+owner*TF1_DUEL_PLAYER_STATE_STRIDE;
  unsigned count=z?TF1_DUEL_GRAVEYARD_COUNT_OFFSET:TF1_DUEL_HAND_COUNT_OFFSET;
  unsigned array=z?TF1_DUEL_GRAVEYARD_ARRAY_OFFSET:TF1_DUEL_HAND_ARRAY_OFFSET;
  unsigned id=type?5183:4348;
  zone=z?TF1_ZONE_GRAVEYARD:TF1_ZONE_HAND;c.source_event=(uint16_t)owner;key=30+owner;index_live=1;expected_pos=5;
  memset(image+base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET,0,11*TF1_DUEL_FIELD_CARD_STRIDE);
  *word(base+count)=2;*word(base+array+4)=descriptor(id);
  assert(get_revalidated_selected_off_field_card_in_zone(&c,0,(Tf1OffFieldZone)zone,&verified)==TF1_STATUS_OK&&verified.identity==key&&verified.card_id==id);
  assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_OK);
  index_live=0;*word(base+array)=descriptor(id);
  for(expected_pos=5;expected_pos<10;++expected_pos){
   for(pos=5;pos<10;++pos)*word(base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+pos*TF1_DUEL_FIELD_CARD_STRIDE)=pos<expected_pos?6312:0;
   assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_OK);
  }
  before=calls;*word(base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+9*TF1_DUEL_FIELD_CARD_STRIDE)=6312;
  assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  memset(image+base+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE,0,5*TF1_DUEL_FIELD_CARD_STRIDE);expected_pos=5;
  *word(base+array)=descriptor(4340);assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  *word(base+array)=descriptor(6312);assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  *word(base+array)=descriptor(id);++key;verified.card_id=999;
  assert(get_revalidated_selected_off_field_card_in_zone(&c,0,(Tf1OffFieldZone)zone,&verified)==TF1_STATUS_TARGET_UNAVAILABLE&&verified.card_id==999);
  assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);--key;
  c.source_event^=1;assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);c.source_event^=1;
  *word(base+count)=0;assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);*word(base+count)=2;
  c.operand_count=0;assert(effect_set_selected_spell_trap(&c,0,(Tf1OffFieldZone)zone)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);c.operand_count=1;
 }
 assert(calls==48);before=calls;
 assert(get_revalidated_selected_off_field_card_in_zone(&c,0,TF1_ZONE_HAND,NULL)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_set_selected_spell_trap(NULL,0,TF1_ZONE_HAND)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_set_selected_spell_trap(&c,0,TF1_ZONE_BANISHED)==TF1_STATUS_INVALID_ARGUMENT&&calls==before);
 g_tf1_duel_text_addr=0;assert(effect_set_selected_spell_trap(&c,0,TF1_ZONE_HAND)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(image,0x120000);return 0;
}
