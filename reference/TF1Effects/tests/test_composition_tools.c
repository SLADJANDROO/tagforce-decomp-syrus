#define _GNU_SOURCE
#include <assert.h>
#include <limits.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_composition_tools.h"
#include "tf1_stats.h"
#include "tf1_deck_tools.h"
volatile uint32_t g_tf1_duel_text_addr;
#define PHASE (*(unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u))
static Tf1FieldIdentity field[2][11];
static int down[2][11],defense[2][5],hand[2]={2,3},grave[2]={2,0},permission=1,depth;
static unsigned tokens,face_stats,turn_stats,draws,disrupts,moves,summons,mills,sets,shuffles;
static int last_attack,last_defense,last_mill,expected_dest,expected_defense,expected_attack_value=1100,expected_defense_value=700;
static Tf1OffFieldCard chosen={.card_id=4008,.player=0,.zone=TF1_ZONE_HAND,.identity=42};
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
int get_effect_opponent(const Tf1EffectContext *c){return 1-get_effect_controller(c);}
uint16_t get_field_card_id(int p,int pos){return p>=0&&p<2&&pos>=0&&pos<5?field[p][pos].card_id:0;}
Tf1FaceState get_field_face_state(int p,int pos){return down[p][pos]?TF1_FACE_STATE_DOWN:TF1_FACE_STATE_UP;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{if(!field[p][pos].card_id)return TF1_STATUS_TARGET_UNAVAILABLE;*out=field[p][pos];return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{return field[t->player][t->position].serial==t->serial&&field[t->player][t->position].card_id==t->card_id?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *out)
{unsigned p=(c->source_event>>1)&31;if(p>=5||field[0][p].card_id!=c->card_id||field[0][p].serial!=((c->runtime_flags>>6)&511))return TF1_STATUS_TARGET_UNAVAILABLE;*out=field[0][p];return TF1_STATUS_OK;}
int tf1_host_composition_free(int p);
int tf1_host_composition_permission(int p){assert(p==0||p==1);return permission;}
int condition_can_special_summon_to_player(int p){assert(p==0||p==1);return permission&&tf1_host_composition_free(p)>0;}
int tf1_host_composition_free(int p){int pos,n=0;for(pos=0;pos<5;++pos)if(!field[p][pos].card_id)++n;return n;}
void tf1_host_composition_batch(int begin){depth+=begin?1:-1;assert(depth>=0&&depth<=1);}
void tf1_host_composition_token(int p,const uint32_t *d,int face,int def,unsigned flags)
{int pos;assert(p==expected_dest&&d&&*d==(5369u|((unsigned)p<<13))&&def==expected_defense&&face==1&&flags==1&&depth==1);for(pos=0;pos<5&&field[p][pos].card_id;++pos){}assert(pos<5);field[p][pos]=(Tf1FieldIdentity){5369,(uint16_t)(100+2*tokens),(uint8_t)p,(uint8_t)pos};down[p][pos]=!face;defense[p][pos]=def;++tokens;}
Tf1Status effect_modify_stats_while_face_up(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1Stat stat,int n)
{assert(c&&t->serial>=100&&!down[t->player][t->position]&&tf1_revalidate_field_identity(t)==TF1_STATUS_OK);assert((stat==TF1_STAT_ATTACK&&n==expected_attack_value)||(stat==TF1_STAT_DEFENSE&&n==expected_defense_value));++face_stats;return TF1_STATUS_OK;}
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1Stat stat,int n)
{assert(c&&tf1_revalidate_field_identity(t)==TF1_STATUS_OK);if(stat==TF1_STAT_ATTACK)last_attack=n;else last_defense=n;++turn_stats;return TF1_STATUS_OK;}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(p==0||p==1);return z==TF1_ZONE_HAND?hand[p]:z==TF1_ZONE_GRAVEYARD?grave[p]:-1;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out)
{assert(c&&!i);if(z!=chosen.zone)return TF1_STATUS_TARGET_UNAVAILABLE;*out=chosen;return TF1_STATUS_OK;}
Tf1Status effect_banish_selected_hand_facedown(Tf1EffectContext *c,unsigned i){assert(c&&!i);++moves;return TF1_STATUS_OK;}
Tf1Status effect_move_selected_to_hand(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z){assert(c&&!i&&z==TF1_ZONE_GRAVEYARD);++moves;return TF1_STATUS_OK;}
Tf1Status effect_draw(Tf1EffectContext *c,unsigned n){assert(c&&n==1);++draws;return TF1_STATUS_OK;}
Tf1Status effect_discard_random_hand_card(Tf1EffectContext *c,int p){assert(c&&p==1);++disrupts;return TF1_STATUS_OK;}
Tf1Status get_effect_source_off_field(Tf1EffectContext *c,Tf1OffFieldZone z,Tf1OffFieldCard *out){return get_selected_off_field_card_in_zone(c,0,z,out);}
Tf1Status effect_return_source_from_graveyard_to_hand(Tf1EffectContext *c){assert(c);++moves;return TF1_STATUS_OK;}
Tf1Status effect_special_summon_source_hand_facedown(Tf1EffectContext *c){assert(c);++summons;return TF1_STATUS_OK;}
Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *c,const Tf1FieldIdentity *s,int attack){assert(c&&s&&!attack);return TF1_STATUS_OK;}
int get_monster_battle_state(int p,int pos){return defense[p][pos];}
Tf1Status effect_mill_top_deck(Tf1EffectContext *c,int p,unsigned n){assert(c&&p==1);last_mill=(int)n;++mills;return TF1_STATUS_OK;}
Tf1Status effect_set_selected_deck_spell(Tf1EffectContext *c,unsigned i){assert(c&&!i);++sets;return TF1_STATUS_OK;}
Tf1Status effect_shuffle_deck_for_player(int p){assert(!p);++shuffles;return TF1_STATUS_OK;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.card_id=4346};Tf1TokenBatchPlan plan={2,0,1,1100,700},bad=plan;
 Tf1CountStatPlan formula={.attack_zone=TF1_ZONE_HAND,.defense_zone=TF1_ZONE_GRAVEYARD,.attack_opponent=1,.attack_per_card=100,.defense_per_card=75};
 unsigned before;
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 field[0][0]=(Tf1FieldIdentity){5369,12,0,0}; /* old same-name Token must not be buffed */
 bad.count=6;assert(!tf1_token_batch_available(&c,&bad));permission=0;assert(!tf1_token_batch_available(&c,&plan));permission=1;
 PHASE=0x80;assert(tf1_resolve_token_batch(&c,&plan)==0x7F&&depth==1);
 PHASE=0x7F;assert(tf1_resolve_token_batch(&c,&plan)==0x7E&&tokens==1&&!face_stats);
 PHASE=0x7E;assert(tf1_resolve_token_batch(&c,&plan)==0x7F&&face_stats==2);
 PHASE=0x7F;assert(tf1_resolve_token_batch(&c,&plan)==0x7E&&tokens==2);
 PHASE=0x7E;assert(!tf1_resolve_token_batch(&c,&plan)&&face_stats==4&&!depth&&!c.operand[4]);
 assert(tf1_count_faceup_monsters(0)==3);
 assert(effect_snapshot_zone_count_stats(&c,&formula)==TF1_STATUS_OK&&last_attack==300&&last_defense==150&&turn_stats==6);
 before=turn_stats;formula.attack_per_card=INT_MAX;assert(effect_snapshot_zone_count_stats(&c,&formula)==TF1_STATUS_INVALID_ARGUMENT&&turn_stats==before);formula.attack_per_card=100;
 c.operand_count=c.cardref_count=1;PHASE=0x80;chosen.zone=TF1_ZONE_HAND;
 assert(tf1_resolve_banish_hand_then_draw(&c,0,1)==0x7F);PHASE=0x7F;
 assert(!tf1_resolve_banish_hand_then_draw(&c,0,1)&&!draws); /* dispatch did not prove arrival */
 PHASE=0x80;assert(tf1_resolve_banish_hand_then_draw(&c,0,1)==0x7F);PHASE=0x7F;chosen.zone=TF1_ZONE_BANISHED;
 assert(!tf1_resolve_banish_hand_then_draw(&c,0,1)&&draws==1);assert(!tf1_resolve_banish_hand_then_draw(&c,0,1)&&draws==1);
 PHASE=0x80;chosen.zone=TF1_ZONE_HAND;assert(tf1_resolve_banish_hand_then_draw(&c,0,1)==0x7F);PHASE=0x7F;chosen.zone=TF1_ZONE_BANISHED;chosen.identity=43;
 assert(!tf1_resolve_banish_hand_then_draw(&c,0,1)&&draws==1);chosen.identity=42;
 PHASE=0x80;chosen.zone=TF1_ZONE_GRAVEYARD;assert(tf1_resolve_recover_then_disrupt(&c,0)==0x7F);
 PHASE=0x7F;chosen.zone=TF1_ZONE_HAND;assert(!tf1_resolve_recover_then_disrupt(&c,0)&&disrupts==1);
 c.operand_count=c.cardref_count=0;PHASE=0x80;chosen.zone=TF1_ZONE_GRAVEYARD;assert(tf1_resolve_recover_then_summon_source(&c)==0x7F);
 PHASE=0x7F;chosen.zone=TF1_ZONE_HAND;assert(!tf1_resolve_recover_then_summon_source(&c)&&summons==1);
 assert(!tf1_resolve_recover_then_summon_source(&c)&&summons==1);
 field[0][4]=(Tf1FieldIdentity){6599,200,0,4};c.card_id=6599;c.source_event=8;c.runtime_flags=200u<<6;
 PHASE=0x80;assert(tf1_resolve_source_defense_then_mill(&c)==0x7F);PHASE=0x7F;assert(!tf1_resolve_source_defense_then_mill(&c)&&!mills);
 PHASE=0x80;assert(tf1_resolve_source_defense_then_mill(&c)==0x7F);PHASE=0x7F;defense[0][4]=1;
 assert(!tf1_resolve_source_defense_then_mill(&c)&&mills==1&&last_mill==3);assert(!tf1_resolve_source_defense_then_mill(&c)&&mills==1);
 c.cardref_count=c.operand_count=1;c.source_event=0;chosen.zone=TF1_ZONE_DECK;chosen.card_id=4348;
 PHASE=0x80;assert(tf1_resolve_set_then_count_buff(&c,0,&formula)==0x7F&&sets==1);
 before=turn_stats;PHASE=0x7F;assert(tf1_resolve_set_then_count_buff(&c,0,&formula)==0x7E&&shuffles==1);PHASE=0x7E;assert(!tf1_resolve_set_then_count_buff(&c,0,&formula)&&turn_stats==before);
 PHASE=0x80;assert(tf1_resolve_set_then_count_buff(&c,0,&formula)==0x7F);
 field[0][5]=(Tf1FieldIdentity){4348,42,0,5};down[0][5]=1;PHASE=0x7F;
 assert(tf1_resolve_set_then_count_buff(&c,0,&formula)==0x7E&&shuffles==2);PHASE=0x7E;
 assert(!tf1_resolve_set_then_count_buff(&c,0,&formula)&&turn_stats>before&&shuffles==2);
 before=turn_stats;assert(!tf1_resolve_set_then_count_buff(&c,0,&formula)&&turn_stats==before&&shuffles==2);
 c.cardref_count=c.operand_count=0;plan.count=1;PHASE=0x80;assert(tf1_resolve_token_batch(&c,&plan)==0x7F);
 PHASE=0x7F;assert(tf1_resolve_token_batch(&c,&plan)==0x7E);
 /* Replace the new Token before continuation: no modifier on replacement. */
 field[0][3].card_id=4008;PHASE=0x7E;assert(!tf1_resolve_token_batch(&c,&plan)&&face_stats==4&&!depth);
 /* A second, genuinely different plan also works with actor field FULL. */
 expected_dest=1;expected_defense=1;expected_attack_value=500;expected_defense_value=900;
 plan=(Tf1TokenBatchPlan){2,1,0,500,900};assert(!tf1_host_composition_free(0));
 PHASE=0x80;assert(tf1_resolve_token_batch(&c,&plan)==0x7F);
 PHASE=0x7F;assert(tf1_resolve_token_batch(&c,&plan)==0x7E);
 PHASE=0x7E;assert(tf1_resolve_token_batch(&c,&plan)==0x7F);
 PHASE=0x7F;assert(tf1_resolve_token_batch(&c,&plan)==0x7E);
 PHASE=0x7E;assert(!tf1_resolve_token_batch(&c,&plan)&&face_stats==8&&!depth&&field[1][0].card_id==5369);
 g_tf1_duel_text_addr=0;assert(!tf1_token_batch_available(&c,&plan));munmap(mem,0x120000);return 0;
}
