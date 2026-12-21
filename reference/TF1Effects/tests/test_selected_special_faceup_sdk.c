#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned char *image;
static Tf1EffectContext ctx;
static unsigned player,live_player,zone,selected_key,index_live,calls,mutation;
static int capacity_ok=1,permission_ok=1,zone_ok=1,native_result=1;
static uint32_t descriptor(unsigned id,unsigned key){return id|((key&1)<<13)|((key>>1)<<22);}
static unsigned count_offset(unsigned z){switch(z){case TF1_ZONE_HAND:return TF1_DUEL_HAND_COUNT_OFFSET;case TF1_ZONE_GRAVEYARD:return TF1_DUEL_GRAVEYARD_COUNT_OFFSET;case TF1_ZONE_DECK:return TF1_DUEL_DECK_COUNT_OFFSET;default:assert(z==TF1_ZONE_BANISHED);return TF1_DUEL_BANISHED_COUNT_OFFSET;}}
static unsigned array_offset(unsigned z){switch(z){case TF1_ZONE_HAND:return TF1_DUEL_HAND_ARRAY_OFFSET;case TF1_ZONE_GRAVEYARD:return TF1_DUEL_GRAVEYARD_ARRAY_OFFSET;case TF1_ZONE_DECK:return TF1_DUEL_DECK_ARRAY_OFFSET;default:assert(z==TF1_ZONE_BANISHED);return TF1_DUEL_BANISHED_ARRAY_OFFSET;}}
static uint32_t *entry(void){return (uint32_t *)(image+TF1_DUEL_PLAYER_STATE_OFFSET+live_player*TF1_DUEL_PLAYER_STATE_STRIDE+array_offset(zone)+4*index_live);}
static uint32_t *count(void){return (uint32_t *)(image+TF1_DUEL_PLAYER_STATE_OFFSET+live_player*TF1_DUEL_PLAYER_STATE_STRIDE+count_offset(zone));}
static uint32_t identity(Tf1EffectContext *c,unsigned i){assert(c==&ctx&&!i);return selected_key;}
static uint32_t physical(uint32_t key){assert(key==selected_key);return live_player|(zone<<8)|(index_live<<16);}
static int capacity(int p){assert((unsigned)p==player);return capacity_ok;}
static int permission(int p){assert((unsigned)p==player);return permission_ok;}
static int monster(uint16_t id){return id==6312;}
static void mutate(void){
 unsigned raw=*entry();
 switch(mutation){
 case 1:*entry()=descriptor(6312,selected_key+1);break;
 case 2:*entry()=descriptor(4008,selected_key);break;
 case 3:index_live=0;*entry()=raw;break;
 case 4:++selected_key;*entry()=descriptor(6312,selected_key);break;
 case 5:ctx.source_event^=1;break;
 case 6:live_player^=1;*count()=2;*entry()=raw;break;
 case 7:zone=zone==TF1_ZONE_HAND?TF1_ZONE_DECK:TF1_ZONE_HAND;*count()=2;*entry()=raw;break;
 case 8:ctx.operand_count=0;break;
 case 9:ctx.card_id=0;break;
 }
}
static int hand_deck(int dest,uint16_t id,int flags){assert((unsigned)dest==player&&id==6312&&!flags);mutate();return zone_ok;}
static int other_zone(int dest,int source,int index){assert((unsigned)dest==player&&(unsigned)source==live_player&&(unsigned)index==index_live);mutate();return zone_ok;}
static int summon(int dest,const void *e,int face,int flags){assert((unsigned)dest==player&&e==entry()&&face==1&&!flags);++calls;return native_result;}
static void jump(unsigned off,uintptr_t target){unsigned char code[12]={0x48,0xB8};code[10]=0xFF;code[11]=0xE0;memcpy(code+2,&target,8);memcpy(image+off,code,12);}
static void setup(unsigned p,unsigned z){player=live_player=p;zone=z;selected_key=30+p;index_live=1;mutation=0;capacity_ok=permission_ok=zone_ok=1;memset(&ctx,0,sizeof(ctx));ctx.card_id=4348;ctx.source_event=(uint16_t)p;ctx.cardref_count=ctx.operand_count=1;*count()=2;*entry()=descriptor(6312,selected_key);}
int main(void){
 static const unsigned zones[]={TF1_ZONE_HAND,TF1_ZONE_GRAVEYARD,TF1_ZONE_DECK,TF1_ZONE_BANISHED};
 unsigned p,z,n,before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)identity);jump(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)physical);
 jump(TF1_DUEL_CARD_IS_MONSTER_OFFSET,(uintptr_t)monster);jump(TF1_DUEL_SPECIAL_SUMMON_CAPACITY_GATE_OFFSET,(uintptr_t)capacity);jump(TF1_DUEL_SPECIAL_SUMMON_PERMISSION_OFFSET,(uintptr_t)permission);
 jump(TF1_DUEL_SPECIAL_SUMMON_HAND_DECK_GATE_OFFSET,(uintptr_t)hand_deck);jump(TF1_DUEL_SPECIAL_SUMMON_GRAVEYARD_GATE_OFFSET,(uintptr_t)other_zone);jump(TF1_DUEL_SPECIAL_SUMMON_BANISHED_GATE_OFFSET,(uintptr_t)other_zone);jump(0x21BE4,(uintptr_t)summon);
 for(p=0;p<2;++p)for(z=0;z<4;++z){
  setup(p,zones[z]);assert(effect_special_summon_selected(&ctx,0,zones[z],TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_OK);
  index_live=0;*entry()=descriptor(6312,selected_key);assert(effect_special_summon_selected(&ctx,0,zones[z],TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_OK);
  for(n=0;n<6;++n){setup(p,zones[z]);before=calls;
   if(n==0)capacity_ok=0;
   if(n==1)permission_ok=0;
   if(n==2)zone_ok=0;
   if(n==3)*entry()=descriptor(4348,selected_key);
   if(n==4)*entry()=descriptor(6312,selected_key+1);
   if(n==5)ctx.operand_count=0;
   assert(effect_special_summon_selected(&ctx,0,zones[z],TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  }
  for(n=1;n<=9;++n){setup(p,zones[z]);mutation=n;before=calls;
   assert(effect_special_summon_selected(&ctx,0,zones[z],TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
  }
 }
 setup(0,TF1_ZONE_HAND);native_result=-1;assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_OK);assert(calls==17);
 /* Legacy C ignore-conditions policy survives; never exposed by Lua. */
 setup(0,TF1_ZONE_HAND);zone_ok=0;before=calls;
 assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before);
 assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS)==TF1_STATUS_OK&&calls==before+1);
 capacity_ok=0;
 assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before+1);
 capacity_ok=1;assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,(Tf1SpecialSummonAuthorization)99)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==before+1);
 assert(calls==18);
 assert(effect_special_summon_selected(NULL,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_INVALID_ARGUMENT);
 g_tf1_duel_text_addr=0;assert(effect_special_summon_selected(&ctx,0,TF1_ZONE_HAND,TF1_SPECIAL_SUMMON_STANDARD_EFFECT)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(image,0x120000);return 0;
}
