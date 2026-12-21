#include <assert.h>
#include "tf1_targeting.h"
volatile uint32_t g_tf1_duel_text_addr;
static int kind=13,applies,eligible=1,destructible=1;
static unsigned serial=2;
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{*out=(Tf1FieldIdentity){4909,serial,p,pos};return TF1_STATUS_OK;}
int get_card_kind(uint16_t id){assert(id==4909);return kind;}
int tf1_host_st_applies(Tf1EffectContext *c,int p,int n){(void)c;(void)p;(void)n;return applies;}
int tf1_host_st_eligible(Tf1EffectContext *c,int p,int n){(void)c;(void)p;(void)n;return eligible;}
int tf1_host_st_destroy(Tf1EffectContext *c,int p,int n,int mode){(void)c;(void)p;(void)n;assert(mode==1);return destructible;}
int main(void)
{
 Tf1EffectContext ctx={.runtime_flags=9u<<6};
 assert(!condition_is_targetable_spell_trap(&ctx,0,5));g_tf1_duel_text_addr=0x09000000;
 assert(condition_is_destroyable_spell_trap(&ctx,0,5));kind=14;
 assert(condition_is_targetable_spell_trap(&ctx,1,10));
 assert(!condition_is_targetable_spell_trap(&ctx,0,4));kind=1;
 assert(!condition_is_targetable_spell_trap(&ctx,0,5));kind=13;
 serial=9;assert(!condition_is_targetable_spell_trap(&ctx,0,5));serial=2;
 applies=1;assert(!condition_is_targetable_spell_trap(&ctx,0,5));applies=0;
 eligible=0;assert(!condition_is_targetable_spell_trap(&ctx,0,5));eligible=1;
 destructible=0;assert(!condition_is_destroyable_spell_trap(&ctx,0,5));
 assert(condition_is_targetable_spell_trap(&ctx,0,5));return 0;
}
