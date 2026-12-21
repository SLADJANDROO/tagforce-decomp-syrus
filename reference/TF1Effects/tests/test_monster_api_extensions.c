#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_engine.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static int monster_allowed=1;
static int expected_dest,expected_face,expected_defense=1,grave_allowed=1,gyro_allowed=1;
static unsigned hand_banishes,sets,named_moves;
static int gy_cost_gate(unsigned serial){assert(serial==40||serial==42||serial==44);return gyro_allowed;}
static int grave_gate(int dest,int owner,int index){assert(!dest&&!owner&&index==2);return grave_allowed;}
static void hand_banish(int p,const void *e,unsigned flags);

static unsigned fusion_moves,level_records;
static void fusion_move(int p,unsigned serial,int flag){assert(!p&&serial==42&&!flag);++fusion_moves;}
static void hand_level(int p,unsigned key,unsigned lifetime,unsigned value){assert(!p&&key==6361&&lifetime==1&&value==(42u|(4u<<12)));++level_records;}
static unsigned live_batch_calls;
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *out)
{(void)c;(void)out;return TF1_STATUS_TARGET_UNAVAILABLE;}
void tf1_host_extended_batch(Tf1EffectContext *c,unsigned mask,int destroy)
{assert(c&&mask==((1u<<5)|(1u<<10))&&destroy==(int)live_batch_calls);++live_batch_calls;}
static unsigned mills,banishes;
static void mill_cost(int p,unsigned n,int source){assert(!p&&n==3&&!source);++mills;}
static void hidden_banish(int p,unsigned serial,unsigned flags){assert(!p&&serial==42&&flags==0x80);++banishes;}
static unsigned expected_serial=91;
static uint32_t descriptor(unsigned id,unsigned serial)
{return id|((serial&1u)<<13)|((serial>>1)<<22);}
static uint32_t physical;static int allowed=1,moved=1;static unsigned moves,summons;
static const void *expected_entry;
static void hand_banish(int p,const void *e,unsigned flags){assert(!p&&e==expected_entry&&flags==0x80);++hand_banishes;}
static int base_type(uint16_t id){assert(id==4344||id==4348||id==4008);return id==4008?0x15:0x16;}
static int spell_icon(uint16_t id){assert(id==4344||id==4348);return id==4344?2:0;}
static void set_spell(int p,int zone,unsigned serial,int dest,unsigned pos,unsigned a,unsigned b)
{assert(!p&&zone==TF1_ZONE_DECK&&serial==42&&!dest&&pos==5&&!a&&!b);++sets;}
static int name_equal(uint16_t a,uint16_t b){return a==b;}
static int named_move(int p,const void *e){assert(!p&&e==expected_entry);++named_moves;return 1;}

static uint32_t identity(unsigned id){assert(id==42||id==expected_serial);return physical;}
static uint32_t selected(Tf1EffectContext *c,unsigned index){assert(c&&index==0);return 42;}
static int move_source(Tf1EffectContext *c,int p,const void *e){assert(c->card_id==6420&&!p&&e==expected_entry);++moves;return moved;}
static int can_summon(int p){assert(p==expected_dest);return allowed;}
static int monster_type(uint16_t id){assert(id==4008||id==6420);return monster_allowed?0x15:0;}
static int card_gate(int p,uint16_t id,int mode){assert(p==expected_dest&&(id==4008||id==6420)&&!mode);return allowed;}
static int summon(int p,const void *e,int face,int defense,int flags)
{assert(p==expected_dest&&e==expected_entry&&face==expected_face&&defense==expected_defense&&!flags);++summons;return 1;}
/* Executable test doubles at the real backend offsets; production API is
 * linked unchanged. This host fixture requires x86_64, like existing MAP_32BIT fixtures. */
static void stub(unsigned offset,uintptr_t fn)
{
 unsigned char *p=(unsigned char *)(uintptr_t)(g_tf1_duel_text_addr+offset);
 intptr_t delta=(intptr_t)fn-(intptr_t)p-5;int32_t relative;
 assert(delta>=INT32_MIN&&delta<=INT32_MAX);relative=(int32_t)delta;
 p[0]=0xE9;memcpy(p+1,&relative,4);
}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=6420,.runtime_flags=(91u<<6)};Tf1OffFieldCard out={.card_id=999};
 unsigned char *state;uint32_t *entry;
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 stub(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)identity);
 stub(TF1_DUEL_GRAVEYARD_ENTRY_TO_HAND_OFFSET,(uintptr_t)move_source);
 state=(unsigned char *)mem+TF1_DUEL_PLAYER_STATE_OFFSET;
 *(uint32_t *)(state+TF1_DUEL_GRAVEYARD_COUNT_OFFSET)=3;
 entry=(uint32_t *)(state+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET+8);*entry=descriptor(6420,91);expected_entry=entry;
 physical=(2u<<16)|(TF1_ZONE_GRAVEYARD<<8);
 assert(get_effect_source_off_field(&c,TF1_ZONE_GRAVEYARD,&out)==TF1_STATUS_OK&&out.identity==91&&out.index==2&&out.card_id==6420);
 assert(descriptor(6420,511)==0x3FC03914u); /* native field/descriptor golden layout */
 {unsigned serial;for(serial=0;serial<512;++serial){
  expected_serial=serial;c.runtime_flags=(uint16_t)(serial<<6);*entry=descriptor(6420,serial);
  assert(get_effect_source_off_field(&c,TF1_ZONE_GRAVEYARD,&out)==TF1_STATUS_OK&&out.identity==serial);
 }}
 expected_serial=91;c.runtime_flags=(91u<<6);*entry=descriptor(6420,91);
 assert(effect_return_source_from_graveyard_to_hand(&c)==TF1_STATUS_OK&&moves==1);
 *entry=descriptor(6420,92);out.card_id=999;
 assert(get_effect_source_off_field(&c,TF1_ZONE_GRAVEYARD,&out)==TF1_STATUS_TARGET_UNAVAILABLE&&out.card_id==999);
 *entry=descriptor(4008,91);assert(effect_return_source_from_graveyard_to_hand(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&moves==1);
 *entry=descriptor(6420,91);physical=(3u<<16)|(TF1_ZONE_GRAVEYARD<<8);
 assert(effect_return_source_from_graveyard_to_hand(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&moves==1);
 physical=(2u<<16)|(TF1_ZONE_GRAVEYARD<<8);*(uint32_t *)(state+TF1_DUEL_GRAVEYARD_COUNT_OFFSET)=1000;
 assert(effect_return_source_from_graveyard_to_hand(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&moves==1);
 *(uint32_t *)(state+TF1_DUEL_GRAVEYARD_COUNT_OFFSET)=3;moved=0;
 assert(effect_return_source_from_graveyard_to_hand(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&moves==2);
 stub(TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)selected);
 stub(TF1_DUEL_SPECIAL_SUMMON_CAPACITY_GATE_OFFSET,(uintptr_t)can_summon);
 stub(TF1_DUEL_SPECIAL_SUMMON_PERMISSION_OFFSET,(uintptr_t)can_summon);
 stub(TF1_DUEL_CARD_IS_MONSTER_OFFSET,(uintptr_t)monster_type);
 stub(TF1_DUEL_SPECIAL_SUMMON_HAND_DECK_GATE_OFFSET,(uintptr_t)card_gate);
 stub(0x219D8u,(uintptr_t)summon);
 *(uint32_t *)(state+TF1_DUEL_DECK_COUNT_OFFSET)=2;
 entry=(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET+4);*entry=descriptor(4008,42);expected_entry=entry;
 physical=(1u<<16)|(TF1_ZONE_DECK<<8);c.card_id=4930;c.cardref_count=1;c.operand_count=1;
 assert(effect_special_summon_selected_facedown(&c,0,TF1_ZONE_DECK)==TF1_STATUS_OK&&summons==1);
 allowed=0;assert(effect_special_summon_selected_facedown(&c,0,TF1_ZONE_DECK)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==1);
 allowed=1;assert(effect_special_summon_selected_facedown(&c,0,TF1_ZONE_GRAVEYARD)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==1);
 stub(0xBEFECu,(uintptr_t)mill_cost);
 stub(0xD87B8u,(uintptr_t)gy_cost_gate);stub(0xBF72Cu,(uintptr_t)hidden_banish);
 assert(!cost_mill_top_deck(&c,3)&&!mills);
 *(uint32_t *)(state+TF1_DUEL_DECK_COUNT_OFFSET)=4;
 *(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET)=descriptor(4008,40);
 *(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET+8)=descriptor(4008,44);
 assert(cost_mill_top_deck(&c,3)==1&&mills==1);
 gyro_allowed=0;assert(!condition_can_mill_top_deck_cost(&c,3)&&!cost_mill_top_deck(&c,3)&&mills==1);gyro_allowed=1;
 stub(0xBEFF4u,(uintptr_t)mill_cost); /* also exercise the explicit banish adapter */
 assert(cost_banish_top_deck(&c,3)==1&&mills==2);
 assert(!cost_mill_top_deck(&c,0)&&!cost_mill_top_deck(&c,65536)&&mills==2);
 assert(effect_banish_selected_deck_facedown(&c,0)==TF1_STATUS_OK&&banishes==1);
 *entry=descriptor(4008,43);
 assert(effect_banish_selected_deck_facedown(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&banishes==1);
 *entry=descriptor(4008,42);physical=(1u<<16)|(TF1_ZONE_GRAVEYARD<<8);
 assert(effect_banish_selected_deck_facedown(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&banishes==1);
 stub(0xBEFFCu,(uintptr_t)fusion_move);stub(0xC04ECu,(uintptr_t)hand_level);
 physical=(1u<<16)|(TF1_ZONE_FUSION_DECK<<8);
 *(uint32_t *)(state+TF1_DUEL_FUSION_DECK_COUNT_OFFSET)=2;
 entry=(uint32_t *)(state+TF1_DUEL_FUSION_DECK_ARRAY_OFFSET+4);*entry=descriptor(4008,42);
 assert(effect_send_selected_fusion_deck_to_graveyard(&c,0)==TF1_STATUS_OK&&fusion_moves==1);
 *entry=descriptor(4008,43);
 assert(effect_send_selected_fusion_deck_to_graveyard(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&fusion_moves==1);
 physical=(1u<<16)|(TF1_ZONE_HAND<<8);
 *(uint32_t *)(state+TF1_DUEL_HAND_COUNT_OFFSET)=2;
 entry=(uint32_t *)(state+TF1_DUEL_HAND_ARRAY_OFFSET+4);*entry=descriptor(4008,42);
 assert(effect_set_selected_hand_level_until_end_turn(&c,0,4)==TF1_STATUS_OK&&level_records==1);
 assert(effect_set_selected_hand_level_until_end_turn(&c,0,0)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_set_selected_hand_level_until_end_turn(&c,0,13)==TF1_STATUS_INVALID_ARGUMENT&&level_records==1);
 *entry=descriptor(4008,43);assert(effect_set_selected_hand_level_until_end_turn(&c,0,4)==TF1_STATUS_TARGET_UNAVAILABLE&&level_records==1);
 physical=(1u<<16)|(TF1_ZONE_DECK<<8);
 entry=(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET+4);*entry=descriptor(4008,42);expected_entry=entry;
 expected_dest=1;expected_face=1;
 assert(effect_special_summon_selected_deck_to_opponent(&c,0)==TF1_STATUS_OK&&summons==2);
 allowed=0;assert(effect_special_summon_selected_deck_to_opponent(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==2);
 allowed=1;*entry=descriptor(4008,43);
 assert(effect_special_summon_selected_deck_to_opponent(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==2);
 /* Actual field reader, unlike the old all-zone mock, proves S/T positions. */
 *(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE)=4349;
 *(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+10*TF1_DUEL_FIELD_CARD_STRIDE)=5533;
 assert(get_field_card_id(0,5)==0&&get_field_card_id_in_any_zone(0,5)==4349);
 assert(get_field_card_id_in_any_zone(0,10)==5533&&!get_field_card_id_in_any_zone(0,11));
 assert(!get_field_card_id_in_any_zone(-1,5)&&!get_field_card_id_in_any_zone(2,5));
 stub(TF1_DUEL_CARD_BASE_TYPE_OFFSET,(uintptr_t)base_type);stub(0xFC108u,(uintptr_t)spell_icon);
 stub(0xC39D4u,(uintptr_t)hand_banish);stub(0xC440Cu,(uintptr_t)set_spell);
 stub(0xFC148u,(uintptr_t)name_equal);stub(TF1_DUEL_DECK_SELECTED_TO_HAND_OFFSET,(uintptr_t)named_move);
 physical=(1u<<16)|(TF1_ZONE_HAND<<8);entry=(uint32_t *)(state+TF1_DUEL_HAND_ARRAY_OFFSET+4);
 *entry=descriptor(4348,42);expected_entry=entry;
 assert(effect_banish_selected_hand_facedown(&c,0)==TF1_STATUS_OK&&hand_banishes==1);
 *entry=descriptor(4348,43);assert(effect_banish_selected_hand_facedown(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&hand_banishes==1);
 physical=(1u<<16)|(TF1_ZONE_DECK<<8);entry=(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET+4);
 *entry=descriptor(4348,42);expected_entry=entry;
 *(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE)=0;
 assert(condition_has_free_spell_trap_zone(0)&&effect_set_selected_deck_spell(&c,0)==TF1_STATUS_OK&&sets==1);
 {unsigned pos;for(pos=5;pos<10;++pos)*(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+pos*TF1_DUEL_FIELD_CARD_STRIDE)=4348;
 assert(!condition_has_free_spell_trap_zone(0)&&effect_set_selected_deck_spell(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&sets==1);
 for(pos=5;pos<10;++pos)*(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+pos*TF1_DUEL_FIELD_CARD_STRIDE)=0;}
 *entry=descriptor(4344,42);assert(effect_set_selected_deck_spell(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&sets==1);
 *entry=descriptor(4348,42);assert(effect_add_named_deck_card_to_hand(&c,4348)==TF1_STATUS_OK&&named_moves==1);
 assert(effect_add_named_deck_card_to_hand(&c,7777)==TF1_STATUS_TARGET_UNAVAILABLE&&named_moves==1);
 assert(get_named_card_count_in_zone(0,TF1_ZONE_DECK,4348)==1);
 *(uint32_t *)(state+TF1_DUEL_DECK_ARRAY_OFFSET+12)=descriptor(4348,46);
 assert(get_named_card_count_in_zone(0,TF1_ZONE_DECK,4348)==2);
 assert(get_named_card_count_in_zone(2,TF1_ZONE_DECK,4348)==-1);
 assert(get_named_card_count_in_zone(0,TF1_ZONE_DECK,0)==-1);
 *(uint16_t *)(state+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE)=4349;
 assert(effect_return_all_spells_traps_to_hand(&c)==TF1_STATUS_OK&&live_batch_calls==1);
 assert(effect_destroy_all_spells_traps(&c)==TF1_STATUS_OK&&live_batch_calls==2);
 physical=(1u<<16)|(TF1_ZONE_FUSION_DECK<<8);entry=(uint32_t *)(state+TF1_DUEL_FUSION_DECK_ARRAY_OFFSET+4);
 *entry=descriptor(4008,42);expected_entry=entry;expected_dest=0;expected_face=1;expected_defense=0;
 assert(effect_special_summon_selected_fusion_deck(&c,0)==TF1_STATUS_OK&&summons==3);
 allowed=0;assert(effect_special_summon_selected_fusion_deck(&c,0)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==3);allowed=1;
 stub(TF1_DUEL_SPECIAL_SUMMON_GRAVEYARD_GATE_OFFSET,(uintptr_t)grave_gate);
 c.card_id=6420;physical=(2u<<16)|(TF1_ZONE_GRAVEYARD<<8);
 entry=(uint32_t *)(state+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET+8);*entry=descriptor(6420,91);expected_entry=entry;
 expected_face=0;expected_defense=1;
 assert(effect_revive_source_facedown(&c)==TF1_STATUS_OK&&summons==4);
 monster_allowed=0;assert(effect_revive_source_facedown(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==4);monster_allowed=1;
 grave_allowed=0;assert(effect_revive_source_facedown(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==4);
 physical=(1u<<16)|(TF1_ZONE_HAND<<8);entry=(uint32_t *)(state+TF1_DUEL_HAND_ARRAY_OFFSET+4);
 *entry=descriptor(6420,91);expected_entry=entry;
 assert(effect_special_summon_source_hand_facedown(&c)==TF1_STATUS_OK&&summons==5);
 *entry=descriptor(6420,92);assert(effect_special_summon_source_hand_facedown(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&summons==5);
 g_tf1_duel_text_addr=0;assert(get_effect_source_off_field(&c,TF1_ZONE_GRAVEYARD,&out)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
