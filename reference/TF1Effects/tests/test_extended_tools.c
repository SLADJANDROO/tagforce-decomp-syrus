#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "../probes/extended_mixed/provider.h"
volatile uint32_t g_tf1_duel_text_addr;
#define WORD(off) (*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+(off)))
static unsigned records,batches,prompts,attribute_changes,summons,shuffles,banishes;
static unsigned record_id,record_lifetime,last_mask,last_destroy;
static int valid=1,faceup=1,summon_ok=1,optional_result;
static uint16_t field[2][11];
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
uint16_t get_field_card_id_in_any_zone(int p,int pos){assert(p>=0&&p<2&&pos>=0&&pos<11);return field[p][pos];}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *s)
{if(!valid)return TF1_STATUS_TARGET_UNAVAILABLE;*s=(Tf1FieldIdentity){c->card_id,91,0,(uint8_t)(c->source_event?5:2)};return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *s){assert(s);return valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(!p&&pos==2);return faceup?TF1_FACE_STATE_UP:TF1_FACE_STATE_DOWN;}
void tf1_host_extended_record(int p,unsigned id,unsigned lifetime,unsigned value)
{assert(p>=0&&p<2&&!value);record_id=id;record_lifetime=lifetime;++records;}
void tf1_host_extended_batch(Tf1EffectContext *c,unsigned mask,int destroy)
{assert(c);last_mask=mask;last_destroy=(unsigned)destroy;++batches;}
unsigned tf1_host_extended_attribute(int p,int pos){assert(!p&&pos==2);return 3;}
void tf1_host_extended_attribute_prompt(int p,unsigned id,unsigned mode,unsigned mask)
{assert(!p&&id==5649&&mode==1&&mask==0xF7);++prompts;}
void tf1_host_extended_set_attribute(int p,int pos,unsigned attribute,unsigned stamp)
{assert(!p&&pos==2&&attribute==4&&stamp==31);++attribute_changes;}
int tf1_host_extended_optional(Tf1EffectContext *c,Tf1EffectContext *p)
{assert(c&&!p);return optional_result;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out)
{assert(c&&!i&&z==TF1_ZONE_DECK);*out=(Tf1OffFieldCard){.player=0,.zone=TF1_ZONE_DECK};return TF1_STATUS_OK;}
Tf1Status effect_special_summon_selected_deck_to_opponent(Tf1EffectContext *c,unsigned i)
{assert(c&&!i);if(!summon_ok)return TF1_STATUS_TARGET_UNAVAILABLE;++summons;return TF1_STATUS_OK;}
Tf1Status effect_banish_selected_deck_facedown(Tf1EffectContext *c,unsigned i)
{assert(c&&!i);++banishes;return TF1_STATUS_OK;}
Tf1Status effect_shuffle_deck_for_player(int p){assert(!p);++shuffles;return TF1_STATUS_OK;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=5649};
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 assert(effect_reduce_hand_monster_levels_until_end_turn(&c,1)==TF1_STATUS_OK&&record_id==5575&&record_lifetime==1);
 assert(effect_prevent_attack_declarations_until_end_turn(&c,0)==TF1_STATUS_OK&&record_id==6278&&record_lifetime==1);
 assert(effect_skip_battle_phase_this_turn(&c,1)==TF1_STATUS_OK&&record_id==5616&&record_lifetime==1);
 assert(effect_apply_cold_wave_lock(&c)==TF1_STATUS_OK&&record_id==5127&&record_lifetime==17&&records==4);
 assert(effect_skip_battle_phase_this_turn(&c,2)==TF1_STATUS_INVALID_ARGUMENT&&records==4);
 assert(effect_apply_cold_wave_lock(NULL)==TF1_STATUS_INVALID_ARGUMENT&&records==4);
 /* Include both players' Field zones; exclude resolving source and Monsters. */
 c.source_event=5u<<1;field[0][5]=4349;field[0][0]=4008;field[0][10]=5000;field[1][6]=6000;field[1][10]=5001;
 assert(effect_return_all_spells_traps_to_hand(&c)==TF1_STATUS_OK&&batches==1&&last_destroy==0);
 assert(last_mask==((1u<<10)|(1u<<22)|(1u<<26)));
 assert(effect_destroy_all_spells_traps(&c)==TF1_STATUS_OK&&batches==2&&last_destroy==1);
 field[0][10]=field[1][6]=field[1][10]=0;
 assert(effect_destroy_all_spells_traps(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&batches==2);
 c.source_event=0;WORD(0x10CF88)=0x80;
 assert(tf1_resolve_choose_source_attribute(&c)==0x7F&&prompts==1&&!attribute_changes);
 WORD(0x10CF88)=0x7F;*(uint16_t *)((char *)mem+0x111D1E)=4;*(uint16_t *)((char *)mem+0x111C5C)=31;
 assert(!tf1_resolve_choose_source_attribute(&c)&&attribute_changes==1);
 valid=0;assert(!tf1_resolve_choose_source_attribute(&c)&&attribute_changes==1);valid=1;
 faceup=0;assert(!tf1_resolve_choose_source_attribute(&c)&&attribute_changes==1);faceup=1;
 *(uint16_t *)((char *)mem+0x111D1E)=8;assert(!tf1_resolve_choose_source_attribute(&c)&&attribute_changes==1);
 optional_result=0;assert(tf1_prepare_optional_activation(&c,NULL)==0);optional_result=1;assert(tf1_prepare_optional_activation(&c,NULL)==1);
 optional_result=-1;assert(tf1_prepare_optional_activation(&c,NULL)==-1);
 WORD(0x10CF88)=0x80;summon_ok=0;
 assert(!tf1_resolve_opponent_deck_recruit(&c,0)&&!summons&&!shuffles&&!c.operand[4]);summon_ok=1;
 assert(tf1_resolve_opponent_deck_recruit(&c,0)==0x7F&&summons==1&&!shuffles&&c.operand[4]==0x6D00);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_opponent_deck_recruit(&c,0)&&shuffles==1&&!c.operand[4]);
 assert(!tf1_resolve_opponent_deck_recruit(&c,0)&&shuffles==1);
 WORD(0x10CF88)=0x80;assert(tf1_resolve_hidden_deck_banish(&c,0)==0x7F&&banishes==1&&shuffles==1);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_hidden_deck_banish(&c,0)&&shuffles==2&&!c.operand[4]);
 assert(!tf1_resolve_hidden_deck_banish(&c,0)&&shuffles==2);
 c.cardref_count=5;WORD(0x10CF88)=0x80;assert(!tf1_resolve_opponent_deck_recruit(&c,0)&&summons==1);
 g_tf1_duel_text_addr=0;assert(effect_apply_cold_wave_lock(&c)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
