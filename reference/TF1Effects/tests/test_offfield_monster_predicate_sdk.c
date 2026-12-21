#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned char *image;
static unsigned properties,icons,inserts,last_index;
static int expected_player,expected_zone;
static int monster(uint16_t id){++properties;return id==6312;}
static int card_type(uint16_t id){++properties;return (id==4348 || id==4340)?22:id==5183?23:1;}
static int icon(uint16_t id){++icons;return (id==4340 || id==5183)?2:0;}
static void insert(int player,int zone,int index){assert(player==expected_player && zone==expected_zone);++inserts;last_index=(unsigned)index;}
static void jump(unsigned offset,uintptr_t target){
 unsigned char code[12]={0x48,0xB8};
 code[10]=0xFF;code[11]=0xE0;
 memcpy(code+2,&target,8);memcpy(image+offset,code,12);
}
int main(void){
 static const unsigned zones[]={TF1_ZONE_HAND,TF1_ZONE_GRAVEYARD,TF1_ZONE_DECK};
 static const unsigned counts[]={TF1_DUEL_HAND_COUNT_OFFSET,TF1_DUEL_GRAVEYARD_COUNT_OFFSET,TF1_DUEL_DECK_COUNT_OFFSET};
 static const unsigned arrays[]={TF1_DUEL_HAND_ARRAY_OFFSET,TF1_DUEL_GRAVEYARD_ARRAY_OFFSET,TF1_DUEL_DECK_ARRAY_OFFSET};
 unsigned player,i;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED && (uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 jump(TF1_DUEL_CARD_IS_MONSTER_OFFSET,(uintptr_t)monster);jump(TF1_DUEL_CARD_BASE_TYPE_OFFSET,(uintptr_t)card_type);jump(TF1_DUEL_CARD_ICON_OFFSET,(uintptr_t)icon);jump(TF1_DUEL_CANDIDATE_INSERT_OFFSET,(uintptr_t)insert);
 for(player=0;player<2;++player)for(i=0;i<3;++i){
  unsigned base=TF1_DUEL_PLAYER_STATE_OFFSET+player*TF1_DUEL_PLAYER_STATE_STRIDE;
  uint32_t *entries=(uint32_t *)(image+base+arrays[i]);
  static const Tf1CardPredicate predicates[]={condition_card_is_monster,condition_card_is_spell,
    condition_card_is_trap,condition_card_is_nonfield_spell,condition_card_is_field_spell,NULL};
  static const unsigned expected_counts[]={1,2,1,1,1,4},expected_last[]={0,3,2,1,3,3};
  unsigned k;
  *(uint32_t *)(image+base+counts[i])=5;
  entries[0]=6312;entries[1]=4348;entries[2]=5183;entries[3]=4340;entries[4]=0;
  expected_player=(int)player;expected_zone=(int)zones[i];
  for(k=0;k<6;++k) {
   properties=icons=inserts=0;
   assert(candidates_add_from_zone((int)player,(Tf1OffFieldZone)zones[i],predicates[k])==expected_counts[k]);
   assert(inserts==expected_counts[k] && last_index==expected_last[k]);
   assert(properties==(predicates[k]?4u:0u));
   assert(icons==((k==3 || k==4)?2u:0u));
  }
 }
 properties=icons=0;assert(!condition_card_is_monster(0) && properties==0);
 assert(!condition_card_is_field_spell(0) && !condition_card_is_nonfield_spell(0) && !condition_card_is_trap(0));
 assert(!properties && !icons);
 g_tf1_duel_text_addr=0;assert(!condition_card_is_monster(6312) && properties==0);
 assert(!condition_card_is_field_spell(4340) && !condition_card_is_nonfield_spell(4348));
 assert(!properties && !icons);
 munmap(image,0x120000);return 0;
}
