#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_resolution_inputs.h"
#include "tf1_field_roles.h"
#include "tf1_modes.h"
#include "tf1_deck_tools.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned requests,prompts,menus,discards,exchanges,rng_value;
static int hand_count=4,grave_count=3,select_done=1,legality=1;
static unsigned mode_arg,player_arg,arg_a,arg_b;
#define WORD(off) (*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+(off)))
#define HALF(off) (*(volatile uint16_t *)(uintptr_t)(g_tf1_duel_text_addr+(off)))
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(p>=0&&p<2);return z==TF1_ZONE_HAND?hand_count:grave_count;}
void tf1_host_input_request(int mode,int p,int a,int b){++requests;mode_arg=mode;player_arg=p;arg_a=(unsigned)a;arg_b=(unsigned)b;}
void tf1_host_coin_prompt(unsigned prompt){assert(prompt==0x38);++prompts;}
unsigned tf1_host_random(unsigned n){assert(n>0);return rng_value;}
void tf1_host_discard(int p,int i,int other){assert(p==1&&i==(int)rng_value&&other==1);++discards;}
void tf1_host_exchange_decks(void){++exchanges;}
void tf1_host_mode_menu(unsigned prompt,unsigned a,unsigned b,unsigned c,unsigned d,unsigned mask)
{assert(prompt==0x103&&a==0x1BE&&b==0x1BF&&!c&&!d&&mask==3);++menus;}
int select_target(Tf1EffectContext *c,Tf1EffectContext *previous)
{(void)previous;if(!select_done)return 0;++c->cardref_count;++c->operand_count;WORD(0x10CF98)=1;return 1;}
Tf1Status get_selected_target(Tf1EffectContext *c,unsigned i,Tf1Target *t)
{(void)c;t->player=(uint8_t)i;t->position=2;return legality?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
static int own(Tf1EffectContext *c,int p,int pos){(void)c;return legality&&p==0&&pos==2;}
static int opp(Tf1EffectContext *c,int p,int pos){(void)c;return legality&&p==1&&pos==2;}
int main(void)
{
 void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 Tf1EffectContext c={.source_event=6};Tf1InputResult r;unsigned prior;Tf1Target t;
 const Tf1FieldRolePlan plan={2,{own,opp}};
 const Tf1ModeMenu menu={2,{TF1_MODE_CHANGE_POSITION,TF1_MODE_RELEASE_TAKE_CONTROL}};
 assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;
 WORD(0x10CF88)=0x80;
 assert(tf1_resolve_native_input(&c,TF1_INPUT_DIE,0,&r)==TF1_STATUS_OK&&!r.ready&&r.next_phase==0x7F);
 assert(requests==1&&mode_arg==0x13&&player_arg==0&&arg_a==3);
 WORD(0x10CF88)=0x7F;HALF(0x111D1C)=6;
 assert(tf1_resolve_native_input(&c,TF1_INPUT_DIE,0,&r)==TF1_STATUS_OK&&r.ready&&r.value==6);
 HALF(0x111D1C)=7;assert(tf1_resolve_native_input(&c,TF1_INPUT_DIE,0,&r)==TF1_STATUS_TARGET_UNAVAILABLE);
 WORD(0x10CF88)=0x80;assert(tf1_resolve_native_input(&c,TF1_INPUT_DIE,1,&r)==TF1_STATUS_OK&&arg_a==UINT32_MAX);
 assert(tf1_resolve_native_input(&c,TF1_INPUT_LEVEL,1,&r)==TF1_STATUS_OK&&mode_arg==0x14&&player_arg==1&&arg_a==5530&&!arg_b);
 WORD(0x10CF88)=0x7F;HALF(0x111D1C)=12;assert(tf1_resolve_native_input(&c,TF1_INPUT_LEVEL,1,&r)==TF1_STATUS_OK&&r.ready&&r.value==12);
 HALF(0x111D1C)=0;assert(tf1_resolve_native_input(&c,TF1_INPUT_LEVEL,1,&r)==TF1_STATUS_TARGET_UNAVAILABLE);
 WORD(0x10CF88)=0x80;assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,0,&r)==TF1_STATUS_OK&&!r.ready&&prompts==1);
 WORD(0x10CF88)=0x7F;WORD(0x111CB4)=1;
 assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,0,&r)==TF1_STATUS_OK&&!r.ready&&r.next_phase==0x7E&&mode_arg==0x12&&arg_a==3&&arg_b==0x101);
 WORD(0x10CF88)=0x7E;HALF(0x111D1E)=0;assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,0,&r)==TF1_STATUS_OK&&r.ready&&!r.value);
 HALF(0x111D1E)=1;assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,0,&r)==TF1_STATUS_OK&&r.ready&&r.value==1);
 WORD(0x10CF88)=0x80;WORD(0x10C088)=1;rng_value=1;
 assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,0,&r)==TF1_STATUS_OK&&prompts==1&&WORD(0x111CB4)==1);
 assert(tf1_resolve_native_input(&c,TF1_INPUT_COIN,1,&r)==TF1_STATUS_INVALID_ARGUMENT);
 prior=requests;WORD(0x10CF88)=42;assert(tf1_resolve_native_input(&c,TF1_INPUT_LEVEL,0,&r)==TF1_STATUS_INVALID_ARGUMENT&&requests==prior);
 rng_value=3;assert(effect_discard_random_hand_card(&c,1)==TF1_STATUS_OK&&discards==1);
 hand_count=0;assert(effect_discard_random_hand_card(&c,1)==TF1_STATUS_TARGET_UNAVAILABLE&&discards==1);
 hand_count=4;rng_value=4;assert(effect_discard_random_hand_card(&c,1)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(effect_exchange_decks_and_graveyards(&c)==TF1_STATUS_OK&&exchanges==1);grave_count=0;assert(effect_exchange_decks_and_graveyards(&c)==TF1_STATUS_TARGET_UNAVAILABLE&&exchanges==1);
 assert(tf1_field_roles_available(&plan,&c)&&tf1_field_role_accept(&plan,&c,0,2)&&!tf1_field_role_accept(&plan,&c,1,2));
 select_done=0;assert(tf1_select_field_roles(&plan,&c,NULL)==0&&!c.cardref_count);
 select_done=1;assert(tf1_select_field_roles(&plan,&c,NULL)==0&&c.cardref_count==1&&WORD(0x10CF98)==0);
 assert(tf1_field_role_accept(&plan,&c,1,2)&&!tf1_field_role_accept(&plan,&c,0,2));
 assert(tf1_select_field_roles(&plan,&c,NULL)==1&&c.cardref_count==2&&WORD(0x10CF98)==1);
 assert(tf1_get_field_role(&plan,&c,0,&t)==TF1_STATUS_OK&&t.player==0);
 assert(tf1_get_field_role(&plan,&c,1,&t)==TF1_STATUS_OK&&t.player==1);
 legality=0;assert(!tf1_field_roles_available(&plan,&c)&&tf1_get_field_role(&plan,&c,0,&t)==TF1_STATUS_TARGET_UNAVAILABLE);legality=1;
 c.operand_count=3;assert(tf1_select_field_roles(&plan,&c,NULL)==-1);c.operand_count=2;
 WORD(0x10CF88)=0x80;WORD(0x10C088)=0;
 assert(tf1_resolve_mode_choice(&c,&menu,3)==0&&menus==1&&tf1_get_chosen_mode(&c,&menu)==-1);
 WORD(0x111CB4)=1;WORD(0x10CF88)=0x7F;
 assert(tf1_resolve_mode_choice(&c,&menu,1)==1&&tf1_get_chosen_mode(&c,&menu)==1); /* frozen mask */
 WORD(0x111CB4)=2;assert(tf1_resolve_mode_choice(&c,&menu,3)==-1);
 g_tf1_duel_text_addr=0;assert(tf1_resolve_native_input(&c,TF1_INPUT_DIE,0,&r)==TF1_STATUS_ENGINE_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
