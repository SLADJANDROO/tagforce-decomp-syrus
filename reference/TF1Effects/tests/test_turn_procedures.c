#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_player_rules.h"
#include "tf1_native_procedures.h"
#include "tf1_deck_tools.h"

volatile uint32_t g_tf1_duel_text_addr;
Tf1CardEffectEntry *volatile g_tf1_custom_group_table[4];
volatile uint32_t g_tf1_custom_group_count[4];
#define WORD(off) (*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+(off)))
static int hands[2],free_zones=1,summon_allowed=1,batch_depth;
static unsigned token_calls,discards,draws,flag_calls,record_calls,visibility_calls,ui_calls,wait_calls;
static int discarded_player[320],discarded_index[320],discarded_cause[320];
static int drawn_player[8];static unsigned drawn_count[8];
static int flag_player;static unsigned flag_id;
static int valid_identity=1,kind=1,banish_allowed=1,banish_applied=1,banish_calls;
static unsigned delayed_value;
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
int get_effect_opponent(const Tf1EffectContext *c){return 1-get_effect_controller(c);}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(p>=0&&p<2&&z==TF1_ZONE_HAND);return hands[p];}
void tf1_host_player_flag(int p,unsigned id,int set){assert(set==1);++flag_calls;flag_player=p;flag_id=id;}
void tf1_host_player_record(int p,unsigned id,unsigned cls,unsigned value)
{assert(p==1&&id==5618&&cls==1&&value==0);++record_calls;}
void tf1_host_procedure_batch(int begin){batch_depth+=begin?1:-1;assert(batch_depth>=0&&batch_depth<=1);}
int tf1_host_token_free_zones(int p){assert(p>=0&&p<2);return free_zones;}
int tf1_host_token_summon_gate(int p){assert(p>=0&&p<2);return summon_allowed;}
void tf1_host_create_token(int p,const uint32_t *descriptor,int defense,int faceup,int flags)
{
 assert(batch_depth==1&&p==1&&descriptor&&*descriptor==(5369u|(1u<<13)));
 assert(defense==1&&faceup==1&&flags==1);++token_calls;
}
void tf1_host_procedure_discard(int p,int index,int cause)
{
 assert(p>=0&&p<2&&index==hands[p]-1&&index>=0);
 discarded_player[discards]=p;discarded_index[discards]=index;discarded_cause[discards]=cause;
 ++discards;--hands[p];
}
Tf1Status effect_draw_for_player(int p,unsigned count)
{
 assert(batch_depth==1&&p>=0&&p<2&&count>0&&draws<8);
 drawn_player[draws]=p;drawn_count[draws++]=count;
 hands[p]+=(int)count;return TF1_STATUS_OK;
}
void tf1_host_hand_visibility(int p,int show)
{assert(p==1&&show==(visibility_calls%2==0));++visibility_calls;}
void tf1_host_inspection_ui(void){++ui_calls;}
void tf1_host_inspection_wait(unsigned n){assert(n==30);++wait_calls;}
uint16_t get_field_card_id(int p,int pos){return p==0&&pos==2?4008:0;}
Tf1FaceState get_field_face_state(int p,int pos){(void)p;(void)pos;return TF1_FACE_STATE_UP;}
int get_card_kind(uint16_t id){assert(id==4008);return kind;}
int condition_is_targetable_monster(Tf1EffectContext *c,int p,int pos){(void)c;return p==0&&pos==2;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{assert(t);return valid_identity?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
int tf1_host_delayed_banish_gate(int p,int pos){assert(p==0&&pos==2);return banish_allowed;}
int tf1_host_delayed_banish(Tf1EffectContext *c,int p,int pos,unsigned flags)
{assert(c&&p==0&&pos==2&&flags==0x40);++banish_calls;return banish_applied;}
int tf1_host_original_controller(int p,int pos,int mode){assert(p==0&&pos==2&&mode==1);return 1;}
void tf1_host_delayed_record(int p,unsigned id,unsigned cls,unsigned value)
{assert(p==0&&id==5132&&cls==0x21);delayed_value=value;++record_calls;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={0},a={0},b={0};
 Tf1FieldIdentity t={.card_id=4008,.serial=127,.player=0,.position=2};unsigned old;
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);
 g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 assert(effect_protect_player_in_battle_until_end_turn(&c,1)==TF1_STATUS_OK&&flag_calls==1&&flag_player==1&&flag_id==23);
 assert(effect_skip_next_normal_draw(&c,0)==TF1_STATUS_OK&&flag_calls==2&&flag_player==0&&flag_id==0);
 assert(effect_grant_player_piercing_until_end_turn(&c,1)==TF1_STATUS_OK&&record_calls==1);
 assert(effect_skip_next_normal_draw(&c,2)==TF1_STATUS_INVALID_ARGUMENT&&flag_calls==2);
 assert(effect_grant_player_piercing_until_end_turn(NULL,1)==TF1_STATUS_INVALID_ARGUMENT);
 c.source_event=1;WORD(0x10CF88)=0x80;free_zones=0;
 assert(!condition_can_summon_sheep_token(&c)&&!tf1_resolve_summon_sheep_token(&c)&&!batch_depth);
 free_zones=1;assert(tf1_resolve_summon_sheep_token(&c)==0x7F&&batch_depth==1);
 WORD(0x10CF88)=0x7F;summon_allowed=0;
 assert(!tf1_resolve_summon_sheep_token(&c)&&!batch_depth&&!token_calls&&!c.operand[4]);
 summon_allowed=1;WORD(0x10CF88)=0x80;assert(tf1_resolve_summon_sheep_token(&c)==0x7F);
 WORD(0x10CF88)=0x7F;assert(tf1_resolve_summon_sheep_token(&c)==0x7E&&token_calls==1&&batch_depth==1);
 WORD(0x10CF88)=0x7E;assert(!tf1_resolve_summon_sheep_token(&c)&&!batch_depth&&!c.operand[4]);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_summon_sheep_token(&c)&&!batch_depth&&token_calls==1);
 /* Discard immediately mutates the mock Hand: snapshots must precede moves. */
 memset(&c,0,sizeof(c));hands[0]=3;hands[1]=2;WORD(0x111C60)=1;WORD(0x10CF88)=0x80;
 assert(tf1_resolve_redraw_both_hands(&c)==0x7F&&!hands[0]&&!hands[1]&&discards==5);
 assert(discarded_player[0]==1&&discarded_index[0]==1&&discarded_cause[0]==1);
 assert(discarded_player[1]==1&&discarded_index[1]==0&&discarded_player[2]==0&&discarded_index[2]==2&&!discarded_cause[2]);
 assert(!draws&&!batch_depth&&c.operand[0]==3&&c.operand[1]==2&&c.operand[2]==1);
 WORD(0x10CF88)=0x7F;assert(tf1_resolve_redraw_both_hands(&c)==0x7E&&draws==1&&drawn_player[0]==1&&drawn_count[0]==2&&batch_depth==1);
 WORD(0x10CF88)=0x7E;assert(tf1_resolve_redraw_both_hands(&c)==0x7D&&draws==2&&drawn_player[1]==0&&drawn_count[1]==3&&!batch_depth);
 WORD(0x10CF88)=0x7D;assert(!tf1_resolve_redraw_both_hands(&c)&&!c.operand[4]);
 /* Distinct activations own their remembered counts; empty Hand draws zero. */
 hands[0]=1;hands[1]=0;WORD(0x10CF88)=0x80;WORD(0x111C60)=0;
 assert(tf1_resolve_redraw_both_hands(&a)==0x7F);
 hands[0]=0;hands[1]=4;assert(tf1_resolve_redraw_both_hands(&b)==0x7F);
 WORD(0x10CF88)=0x7F;assert(tf1_resolve_redraw_both_hands(&a)==0x7E&&drawn_count[2]==1);
 WORD(0x10CF88)=0x7E;assert(tf1_resolve_redraw_both_hands(&a)==0x7D&&draws==3&&!batch_depth);
 WORD(0x10CF88)=0x7F;assert(tf1_resolve_redraw_both_hands(&b)==0x7E&&draws==3);
 WORD(0x10CF88)=0x7E;assert(tf1_resolve_redraw_both_hands(&b)==0x7D&&draws==4&&drawn_player[3]==1&&drawn_count[3]==4&&!batch_depth);
 old=discards;WORD(0x10CF88)=0x80;hands[0]=-1;assert(!tf1_resolve_redraw_both_hands(&c)&&discards==old);
 hands[0]=1;c.operand_count=1;assert(!tf1_resolve_redraw_both_hands(&c)&&discards==old);c.operand_count=0;
 hands[1]=3;WORD(0x10C088)=0;assert(tf1_resolve_inspect_opponent_hand(&c)==0x7F&&visibility_calls==1&&ui_calls==1);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_inspect_opponent_hand(&c)&&visibility_calls==2);
 WORD(0x10CF88)=0x80;WORD(0x10C088)=1;assert(tf1_resolve_inspect_opponent_hand(&c)==0x7F&&wait_calls==1&&ui_calls==1);
 WORD(0x10CF88)=0x7F;assert(!tf1_resolve_inspect_opponent_hand(&c)&&visibility_calls==4);
 WORD(0x10CF88)=0x80;hands[1]=0;assert(!tf1_resolve_inspect_opponent_hand(&c)&&visibility_calls==4);
 assert(condition_can_banish_until_next_standby(&c,0,2));
 assert(effect_banish_until_next_standby(&c,&t)==TF1_STATUS_OK&&banish_calls==1&&delayed_value==255&&record_calls==2);
 {Tf1CardEffectEntry override={.card_id=5132};g_tf1_custom_group_table[1]=&override;g_tf1_custom_group_count[1]=1;
 assert(!condition_can_banish_until_next_standby(&c,0,2));g_tf1_custom_group_count[1]=0;g_tf1_custom_group_table[1]=NULL;}
 old=record_calls;banish_applied=0;assert(effect_banish_until_next_standby(&c,&t)==TF1_STATUS_TARGET_UNAVAILABLE&&record_calls==old);
 banish_applied=1;banish_allowed=0;old=banish_calls;assert(effect_banish_until_next_standby(&c,&t)==TF1_STATUS_TARGET_UNAVAILABLE&&banish_calls==(int)old);
 banish_allowed=1;kind=9;assert(!condition_can_banish_until_next_standby(&c,0,2));kind=1;
 valid_identity=0;assert(effect_banish_until_next_standby(&c,&t)==TF1_STATUS_TARGET_UNAVAILABLE&&banish_calls==(int)old);
 g_tf1_duel_text_addr=0;assert(effect_skip_next_normal_draw(&c,0)==TF1_STATUS_ENGINE_UNAVAILABLE&&!tf1_resolve_inspect_opponent_hand(&c));
 munmap(mem,0x120000);return 0;
}
