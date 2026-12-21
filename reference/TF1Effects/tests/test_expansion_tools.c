#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_expansion_tools.h"
#include "tf1_deck_tools.h"
volatile uint32_t g_tf1_duel_text_addr;
#define WORD(off) (*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+(off)))
static unsigned records,monster_records,prompts,notifications,searches,sets,shuffles,tokens;
static unsigned key,value,lifetime;
static int valid=1,faceup=1,producer_ok=1,spaces=3,permission=1,depth,set_ok=1;
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
int condition_card_is_spell(uint16_t id){return id==4348;}
void tf1_host_expansion_record(int p,unsigned k,unsigned cls,unsigned v)
{assert(p>=0&&p<2);key=k;lifetime=cls;value=v;++records;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{if(!valid||pos>0)return TF1_STATUS_TARGET_UNAVAILABLE;*out=(Tf1FieldIdentity){4008,(uint16_t)(42+p),(uint8_t)p,0};return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){assert(t);return valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p>=0&&p<2&&!pos);return faceup?TF1_FACE_STATE_UP:TF1_FACE_STATE_DOWN;}
int tf1_host_expansion_monster_record(Tf1EffectContext *c,int p,int pos,unsigned k,unsigned cls,unsigned v)
{assert(c&&p>=0&&p<2&&!pos&&!v);key=k;lifetime=cls;++monster_records;return producer_ok;}
void tf1_host_expansion_name_prompt(int p,unsigned mode,unsigned policy,unsigned flags)
{assert(!p&&mode==0x4C&&policy==5789&&!flags);++prompts;}
void tf1_host_expansion_name_notify(int p,unsigned source,unsigned name)
{assert(p==1&&source==4347&&name==4348);++notifications;}
Tf1Status effect_add_named_deck_card_to_hand(Tf1EffectContext *c,uint16_t name)
{assert(c&&name==4348);++searches;return TF1_STATUS_OK;}
Tf1Status effect_shuffle_deck_for_player(int p){assert(!p);++shuffles;return TF1_STATUS_OK;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone,Tf1OffFieldCard *out)
{assert(c&&!i&&zone==TF1_ZONE_DECK);*out=(Tf1OffFieldCard){.card_id=4348,.player=0,.zone=TF1_ZONE_DECK};return TF1_STATUS_OK;}
Tf1Status effect_set_selected_deck_spell(Tf1EffectContext *c,unsigned operand)
{assert(c&&!operand);if(!set_ok)return TF1_STATUS_TARGET_UNAVAILABLE;++sets;return TF1_STATUS_OK;}
int tf1_host_expansion_free_zones(int p){assert(p==1);return spaces;}
int tf1_host_expansion_summon_gate(int p){assert(!p);return permission;}
void tf1_host_expansion_batch(int begin){depth+=begin?1:-1;assert(depth>=0&&depth<=1);}
void tf1_host_expansion_token(int p,const uint32_t *descriptor,int defense,int face,unsigned flags)
{assert(p==1&&descriptor&&*descriptor==5744u+tokens&&defense==1&&face==1&&flags==((5738u<<16)|1u)&&depth==1);++tokens;--spaces;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=4347};Tf1FieldIdentity target={4008,42,0,0};Tf1InputResult input;
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 assert(effect_forbid_named_spell_for_duel(&c,0,4348)==TF1_STATUS_OK&&key==5853&&lifetime==5&&value==4348&&records==1);
 assert(effect_forbid_named_spell_for_duel(&c,0,4008)==TF1_STATUS_INVALID_ARGUMENT&&records==1);
 assert(effect_forbid_named_spell_for_duel(&c,2,4348)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_set_hand_limit_seven_for_duel(&c,0)==TF1_STATUS_OK&&key==5535&&lifetime==5&&!value&&records==2);
 assert(effect_return_all_monsters_to_owners(&c)==TF1_STATUS_OK&&monster_records==2&&key==6231&&lifetime==5);
 valid=0;assert(effect_return_all_monsters_to_owners(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&monster_records==2);valid=1;
 assert(effect_grant_direct_attack_400_until_end_turn(&c,&target)==TF1_STATUS_OK&&key==5795&&lifetime==2&&monster_records==3);
 target.player=1;assert(effect_grant_direct_attack_400_until_end_turn(&c,&target)==TF1_STATUS_TARGET_UNAVAILABLE&&monster_records==3);target.player=0;
 faceup=0;assert(effect_grant_direct_attack_400_until_end_turn(&c,&target)==TF1_STATUS_TARGET_UNAVAILABLE&&monster_records==3);faceup=1;
 WORD(0x10CF88)=0x80;assert(tf1_resolve_declare_card_name(&c,&input)==TF1_STATUS_OK&&!input.ready&&input.next_phase==0x7F&&prompts==1);
 WORD(0x10CF88)=0x7F;WORD(0x111CB4)=0xFFFF0000u|4348;
 assert(tf1_resolve_declare_card_name(&c,&input)==TF1_STATUS_OK&&input.ready&&input.value==4348&&notifications==1);
 WORD(0x111CB4)=0;assert(tf1_resolve_declare_card_name(&c,&input)==TF1_STATUS_TARGET_UNAVAILABLE&&notifications==1);
 WORD(0x111CB4)=4348;assert(tf1_resolve_declare_and_search(&c)==0x7E&&searches==1&&!shuffles);
 WORD(0x10CF88)=0x7E;assert(!tf1_resolve_declare_and_search(&c)&&shuffles==1&&!c.operand[4]);
 assert(!tf1_resolve_declare_and_search(&c)&&shuffles==1);
 WORD(0x10CF88)=0x80;set_ok=0;assert(!tf1_resolve_set_deck_spell(&c,0)&&!sets);set_ok=1;
 assert(tf1_resolve_set_deck_spell(&c,0)==0x7F&&sets==1&&shuffles==1);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_set_deck_spell(&c,0)&&shuffles==2&&!c.operand[4]);
 assert(!tf1_resolve_set_deck_spell(&c,0)&&shuffles==2);
 WORD(0x10CF88)=0x80;spaces=2;assert(!condition_can_summon_ojama_trio(&c)&&!tf1_resolve_summon_ojama_trio(&c)&&!depth);
 spaces=3;permission=0;assert(!condition_can_summon_ojama_trio(&c));permission=1;
 assert(tf1_resolve_summon_ojama_trio(&c)==0x7F&&depth==1);
 WORD(0x10CF88)=0x7F;
 assert(tf1_resolve_summon_ojama_trio(&c)==0x7F&&tokens==1);
 assert(tf1_resolve_summon_ojama_trio(&c)==0x7F&&tokens==2);
 assert(tf1_resolve_summon_ojama_trio(&c)==0x7F&&tokens==3);
 assert(!tf1_resolve_summon_ojama_trio(&c)&&!depth&&!c.operand[3]&&!c.operand[4]);
 assert(!tf1_resolve_summon_ojama_trio(&c)&&tokens==3&&!depth);
 WORD(0x10CF88)=0x80;spaces=3;assert(tf1_resolve_summon_ojama_trio(&c)==0x7F&&depth==1);
 WORD(0x10CF88)=0x7F;permission=0;assert(!tf1_resolve_summon_ojama_trio(&c)&&!depth&&tokens==3);
 g_tf1_duel_text_addr=0;assert(effect_set_hand_limit_seven_for_duel(&c,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
